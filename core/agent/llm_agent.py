# -*- coding: utf-8 -*-
"""
OrchestrationAgent - LLM Agent 核心调度器
整合规则引擎 + LLM 推理 + RAG 的统一入口
"""

import json
import re
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime

from core.agent.providers.base import LLMProvider
from core.agent.providers.minimax_provider import MiniMaxProvider
from core.agent.providers.ollama_provider import OllamaProvider
from core.agent.providers.openai_compatible import OpenAICompatibleProvider
from core.agent.tools.base import BaseTool, ToolResult
from core.agent.tools.analyze_tool import AnalyzeTool
from core.agent.tools.migrate_tool import MigrateTool
from core.agent.tools.tuning_tool import TuningTool
from core.agent.tools.knowledge_tool import KnowledgeTool
from core.agent.tools.skills_tool import SkillsTool, MindSpeedTool
from core.agent.prompts.migration_prompts import (
    SYSTEM_PROMPT,
    TOOL_RESULT_SUMMARIZER,
    UNKNOWN_API_ANALYSIS_PROMPT,
)


@dataclass
class ConversationMessage:
    """对话消息"""
    role: str  # user / assistant / system / tool
    content: str
    tool_call_id: Optional[str] = None
    tool_name: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)


class OrchestrationAgent:
    """
    昇腾 PyTorch 迁移 LLM Agent

    核心能力：
    1. 理解用户自然语言意图
    2. 自动选择合适工具（规则引擎 / LLM 推理）
    3. 多轮对话上下文管理
    4. RAG 增强（昇腾文档知识检索）
    """

    # 最大对话历史轮次
    MAX_HISTORY = 40

    def __init__(
        self,
        llm_provider: str = "minimax",
        api_key: str = None,
        model: str = None,
        base_url: str = None,
        enable_rag: bool = True,
        session_id: str = "default",
    ):
        """
        初始化 OrchestrationAgent

        Args:
            llm_provider: Provider 类型 ("minimax" / "ollama" / "openai")
            api_key: API 密钥（MiniMax/OpenAI 用）
            model: 模型名称（可选，覆盖默认值）
            base_url: API Base URL（可选）
            enable_rag: 是否启用 RAG
            session_id: 会话 ID
        """
        self.session_id = session_id
        self.enable_rag = enable_rag
        self.llm_provider_name = llm_provider

        # 初始化 LLM Provider
        self._llm: Optional[LLMProvider] = None
        self._llm_provider_name = llm_provider
        self._api_key = api_key
        self._model = model
        self._base_url = base_url

        # 初始化工具
        self.tools: List[BaseTool] = [
            AnalyzeTool(),
            MigrateTool(),
            TuningTool(),
            KnowledgeTool(),
            SkillsTool(),
            MindSpeedTool(),
        ]

        # 对话历史
        self._history: List[ConversationMessage] = []

        # RAG 检索器（延迟加载）
        self._doc_retriever = None

        # 注册默认工具
        self._tool_registry: Dict[str, BaseTool] = {t.name: t for t in self.tools}

    @property
    def llm(self) -> LLMProvider:
        """懒加载 LLM Provider"""
        if self._llm is None:
            self._llm = self._create_provider()
        return self._llm

    def _create_provider(self) -> LLMProvider:
        """创建 LLM Provider"""
        if self._llm_provider_name == "minimax":
            return MiniMaxProvider(
                api_key=self._api_key,
                model=self._model or "MiniMax-M2.7",
                base_url=self._base_url or "https://api.minimax.chat/v",
            )
        elif self._llm_provider_name == "ollama":
            return OllamaProvider(
                model=self._model or "qwen2.5-coder:14b",
                base_url=self._base_url or "http://localhost:11434",
            )
        elif self._llm_provider_name == "openai":
            return OpenAICompatibleProvider(
                api_key=self._api_key,
                model=self._model or "gpt-4",
                base_url=self._base_url or "https://api.openai.com/v1",
            )
        else:
            raise ValueError(f"不支持的 LLM Provider: {self._llm_provider_name}")

    @property
    def doc_retriever(self):
        """懒加载 RAG 检索器"""
        if self._doc_retriever is None and self.enable_rag:
            try:
                from core.agent.rag.doc_retriever import DocRetriever
                self._doc_retriever = DocRetriever()
            except Exception as e:
                print(f"Warning: RAG 加载失败: {e}")
                self._doc_retriever = None
        return self._doc_retriever

    # 无需工具的简单问候/闲聊关键词（快速路径）
    _SIMPLE_PATTERNS = (
        "你好", "您好", "hi", "hello", "hey", "嗨", "早上好", "晚上好",
        "谢谢", "thanks", "再见", "bye", "帮忙", "请问", "问一下",
        "做什么的", "干啥的", "有什么用", "怎么用", "帮助",
        "你是谁", "who are you", "介绍一下", "简介",
    )

    def chat(self, user_message: str, stream: bool = False) -> str:
        """
        处理用户消息（单轮对话）

        Args:
            user_message: 用户输入
            stream: 是否流式返回

        Returns:
            Agent 响应文本
        """
        # 添加用户消息到历史
        self._history.append(
            ConversationMessage(role="user", content=user_message)
        )

        # 快速路径：简单问候/闲聊不走 ReAct 循环，直接调用 LLM
        if self._is_simple_query(user_message):
            try:
                response = self._fast_chat(user_message)
            except Exception as e:
                response = f"⚠️ Agent 执行出错: {str(e)}"
        else:
            # 构建消息列表，走完整 ReAct 循环
            messages = self._build_messages(user_message)
            try:
                response = self._react_loop(messages)
            except Exception as e:
                response = f"⚠️ Agent 执行出错: {str(e)}\n\n请尝试描述您需要的操作，或联系管理员检查 LLM 服务状态。"

        # 添加助手响应到历史
        self._history.append(
            ConversationMessage(role="assistant", content=response)
        )

        # 截断历史
        self._trim_history()

        return response

    def chat_stream(self, user_message: str):
        """
        流式处理用户消息（生成器，逐步 yield 文本块）
        - 用户消息已在内部添加到历史
        - 流结束后 caller 负责把助手回复加入历史

        Yields:
            str: 文本片段
        """
        # 添加用户消息到历史
        self._history.append(
            ConversationMessage(role="user", content=user_message)
        )

        try:
            if self._is_simple_query(user_message):
                for chunk in self._fast_chat_stream(user_message):
                    yield chunk
            else:
                for chunk in self._react_loop_stream(user_message):
                    yield chunk
        except Exception as e:
            yield f"⚠️ Agent 执行出错: {str(e)}"

        # 截断历史（助手消息由 caller 添加）
        self._trim_history()

    def _fast_chat_stream(self, user_message: str):
        """快速路径：简单查询，直接流式调用 LLM"""
        messages = []
        system_content = SYSTEM_PROMPT
        if self.enable_rag and self.doc_retriever:
            system_content += "\n\n[RAG 增强]"
        messages.append({"role": "system", "content": system_content})
        for msg in self._history[-11:-1]:
            if msg.role in ("user", "assistant"):
                messages.append({"role": msg.role, "content": msg.content})
        messages.append({"role": "user", "content": user_message})

        for chunk in self.llm.chat_stream(messages):
            yield chunk

    def _react_loop_stream(self, user_message: str):
        """ReAct 循环流式版本：工具执行 blocking，最终回答流式 yield"""
        messages = self._build_messages(user_message)
        tool_schemas = [t.get_schema() for t in self.tools]

        iteration = 0
        while iteration < 10:
            iteration += 1

            result = self.llm.chat_with_tools(
                messages=messages,
                tools=tool_schemas,
                tool_choice="auto",
            )

            content = result.get("content", "")
            tool_calls = result.get("tool_calls", [])

            if not tool_calls and content.strip():
                # 无需工具 → 流式输出最终回答
                for chunk in self._stream_text(content):
                    yield chunk

                # 有工具历史 → 再做总结
                if any(m.role == "tool" for m in self._history[-5:]):
                    tool_results = self._collect_recent_tool_results()
                    summary_prompt = TOOL_RESULT_SUMMARIZER.format(results=tool_results)
                    messages.append({"role": "user", "content": summary_prompt})
                    for chunk in self.llm.chat_stream(messages):
                        yield chunk

                return  # 结束

            # 有工具调用 → 执行工具（blocking）
            if tool_calls:
                for tool_call in tool_calls:
                    func = tool_call.get("function", {})
                    tool_name = func.get("name", "")
                    arguments_str = func.get("arguments", "{}")

                    try:
                        if isinstance(arguments_str, dict):
                            arguments = arguments_str
                        elif isinstance(arguments_str, str):
                            arguments = json.loads(arguments_str) if arguments_str else {}
                        else:
                            arguments = {}
                    except (json.JSONDecodeError, TypeError):
                        arguments = {}

                    tool = self._tool_registry.get(tool_name)
                    if not tool:
                        tool_result = ToolResult(success=False, error=f"未知工具: {tool_name}")
                    else:
                        tool_result = tool.execute(**arguments)

                    tool_result_content = json.dumps(tool_result.to_dict(), ensure_ascii=False)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.get("id", ""),
                        "content": tool_result_content,
                    })
                    self._history.append(
                        ConversationMessage(
                            role="tool",
                            content=tool_result_content,
                            tool_call_id=tool_call.get("id", ""),
                            tool_name=tool_name,
                        )
                    )

        yield "⚠️ Agent 执行达到最大迭代次数，请尝试更具体的问题。"

    def _stream_text(self, text: str, chunk_size: int = 20):
        """将文本分块 yield，用于前端流式渲染"""
        # 按句子或空格分块，避免截断单词
        import re
        # 先按句子分割
        sentences = re.split(r'(?<=[。！？!?\n])', text)
        for sent in sentences:
            if sent:
                # 如果句子太长，按空格再拆分
                words = sent.split()
                buf = ""
                for w in words:
                    if len(buf) + len(w) + 1 <= chunk_size:
                        buf += (" " + w if buf else w)
                    else:
                        if buf:
                            yield buf
                        buf = w
                if buf:
                    yield buf

    def _is_simple_query(self, query: str) -> bool:
        """判断是否为简单查询（不走 ReAct 工具循环）"""
        q = query.strip().lower()
        # 纯短句问候
        if len(q) <= 10 and any(p in q for p in self._SIMPLE_PATTERNS):
            return True
        # 纯标点/数字
        if all(c in "，。、！？.。,!?！ \n\t" or c.isdigit() for c in q):
            return True
        return False

    def _fast_chat(self, user_message: str) -> str:
        """快速路径：简单查询直接调用 chat()，不走工具循环"""
        messages = []
        system_content = SYSTEM_PROMPT
        if self.enable_rag and self.doc_retriever:
            system_content += "\n\n[RAG 增强] 你可以检索昇腾官方文档来回答问题。"
        messages.append({"role": "system", "content": system_content})

        # 保留最近 5 轮对话历史作为上下文
        for msg in self._history[-11:-1]:
            if msg.role in ("user", "assistant"):
                messages.append({"role": msg.role, "content": msg.content})

        messages.append({"role": "user", "content": user_message})

        # 只调用普通 chat，不走 tool_use
        result = self.llm.chat(messages=messages)
        return result

    def _build_messages(self, user_message: str) -> List[Dict[str, str]]:
        """构建发送给 LLM 的消息列表"""
        messages = []

        # System prompt
        system_content = SYSTEM_PROMPT
        if self.enable_rag and self.doc_retriever:
            system_content += "\n\n[RAG 增强] 你可以检索昇腾官方文档来回答问题。"

        messages.append({"role": "system", "content": system_content})

        # 对话历史（不包括最后一轮）
        for msg in self._history[:-1]:
            if msg.role in ("user", "assistant"):
                messages.append({"role": msg.role, "content": msg.content})

        # 当前用户消息
        messages.append({"role": "user", "content": user_message})

        return messages

    def _react_loop(self, messages: List[Dict[str, str]], max_iterations: int = 10) -> str:
        """
        ReAct (Reason + Act) 循环

        流程：
        1. LLM 决定是否调用工具
        2. 执行工具，获取结果
        3. 将结果反馈给 LLM
        4. 重复直到 LLM 决定结束
        """
        tool_schemas = [t.get_schema() for t in self.tools]

        for iteration in range(max_iterations):
            # 调用 LLM
            result = self.llm.chat_with_tools(
                messages=messages,
                tools=tool_schemas,
                tool_choice="auto",
            )

            finish_reason = result.get("finish_reason", "stop")
            content = result.get("content", "")
            tool_calls = result.get("tool_calls", [])

            # 无需工具，直接返回
            if not tool_calls and content.strip():
                # 如果有工具调用历史，先总结
                if any(m.role == "tool" for m in self._history[-5:]):
                    # 构建总结 prompt
                    tool_results = self._collect_recent_tool_results()
                    summary_prompt = TOOL_RESULT_SUMMARIZER.format(results=tool_results)
                    messages.append({"role": "user", "content": summary_prompt})
                    # 再次调用 LLM 总结
                    final_result = self.llm.chat(messages=messages)
                    return final_result
                return content

            # 处理工具调用
            if tool_calls:
                for tool_call in tool_calls:
                    func = tool_call.get("function", {})
                    tool_name = func.get("name", "")
                    arguments_str = func.get("arguments", "{}")

                    # 解析参数
                    try:
                        if isinstance(arguments_str, dict):
                            arguments = arguments_str
                        elif isinstance(arguments_str, str):
                            arguments = json.loads(arguments_str) if arguments_str else {}
                        else:
                            arguments = {}
                    except (json.JSONDecodeError, TypeError):
                        arguments = {}

                    # 查找工具
                    tool = self._tool_registry.get(tool_name)
                    if not tool:
                        tool_result = ToolResult(
                            success=False,
                            error=f"未知工具: {tool_name}",
                        )
                    else:
                        # 执行工具
                        tool_result = tool.execute(**arguments)

                    # 将工具结果添加到消息
                    tool_result_content = json.dumps(tool_result.to_dict(), ensure_ascii=False)
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tool_call.get("id", ""),
                            "content": tool_result_content,
                        }
                    )

                    # 添加到历史
                    self._history.append(
                        ConversationMessage(
                            role="tool",
                            content=tool_result_content,
                            tool_call_id=tool_call.get("id", ""),
                            tool_name=tool_name,
                        )
                    )

        # 达到最大迭代次数
        return ("⚠️ Agent 执行达到最大迭代次数，请尝试更具体的问题。\n\n"
                "常用操作：\n"
                "  - 分析项目：analyze_project (project_path='路径')\n"
                "  - 查询规则：query_knowledge_base (query='关键词')\n"
                "  - 调优分析：tuning_analysis (project_path='路径')\n")

    def _collect_recent_tool_results(self) -> str:
        """收集最近的工具执行结果"""
        results = []
        for msg in self._history[-10:]:
            if msg.role == "tool":
                try:
                    data = json.loads(msg.content)
                    tool_name = msg.tool_name or "unknown"
                    if data.get("success"):
                        results.append(f"[{tool_name}] ✅ {data.get('content', '')[:300]}")
                    else:
                        results.append(f"[{tool_name}] ❌ {data.get('error', '')}")
                except Exception:
                    results.append(f"[{msg.tool_name}] {msg.content[:200]}")
        return "\n".join(results) if results else "无工具执行结果"

    def _trim_history(self):
        """截断对话历史"""
        if len(self._history) > self.MAX_HISTORY:
            self._history = self._history[-self.MAX_HISTORY:]

    def reset_session(self):
        """重置会话"""
        self._history.clear()

    def get_history(self) -> List[Dict[str, str]]:
        """获取对话历史"""
        return [
            {"role": m.role, "content": m.content, "timestamp": m.timestamp.isoformat()}
            for m in self._history
        ]

    def is_llm_available(self) -> bool:
        """检查 LLM 是否可用"""
        try:
            return self.llm.is_available()
        except Exception:
            return False

    def explain_unknown_api(self, api_name: str, context: str, file_path: str, line_number: int) -> str:
        """
        使用 LLM 分析未知 API 并给出迁移建议

        Args:
            api_name: 未知 API 名称
            context: 代码上下文
            file_path: 文件路径
            line_number: 行号

        Returns:
            LLM 分析结果
        """
        prompt = UNKNOWN_API_ANALYSIS_PROMPT.format(
            api_name=api_name,
            context=context,
            file_path=file_path,
            line_number=line_number,
        )

        try:
            response = self.llm.chat([{"role": "user", "content": prompt}])
            return response
        except Exception as e:
            return f"⚠️ LLM 分析失败: {str(e)}"

    def generate_report_summary(self, report_content: str) -> str:
        """
        使用 LLM 总结报告内容

        Args:
            report_content: 原始报告内容

        Returns:
            LLM 总结
        """
        prompt = TOOL_RESULT_SUMMARIZER.format(results=report_content)
        try:
            return self.llm.chat([{"role": "user", "content": prompt}])
        except Exception as e:
            return report_content  # 降级返回原始内容


def get_orchestration_agent(
    provider: str = "minimax",
    api_key: str = None,
    session_id: str = "default",
) -> OrchestrationAgent:
    """工厂函数：获取 OrchestrationAgent 单例（按 session_id）"""
    return OrchestrationAgent(
        llm_provider=provider,
        api_key=api_key,
        session_id=session_id,
    )
