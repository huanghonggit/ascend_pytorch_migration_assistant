# -*- coding: utf-8 -*-
"""
技能库查询工具
封装技能库操作为 Agent 可调用的工具
"""

from typing import Dict, Any, List

from core.agent.tools.base import BaseTool, ToolResult
from core.skills.skills_engine import get_skills_engine


class SkillsTool(BaseTool):
    """技能库查询工具"""

    name = "query_skills"
    description = (
        "查询昇腾技能库（awesome-ascend-skills）中的开发技能。"
        "可以查询 MindSpeed LLM 训练、调优、推理、运维等各类技能。"
        "适用于：询问如何使用某个技能（如 MindSpeed 微调、AMP 调优、NPU 环境配置等）。"
    )
    parameters = {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "搜索关键词（如 'mindspeed', '微调', '训练', 'amp', '量化'）",
            },
            "category": {
                "type": "string",
                "description": "技能类别过滤，可选: 运维 / 测试 / 开发 / 调优",
            },
        },
        "required": ["query"],
    }

    def __init__(self):
        self._engine = None

    @property
    def engine(self):
        if self._engine is None:
            self._engine = get_skills_engine()
        return self._engine

    def execute(self, query: str = None, category: str = None, **kwargs) -> ToolResult:
        """
        查询技能库。当 query 明确命中某个技能时，返回完整技能内容；
        否则返回技能列表，由 LLM 做增强总结。
        """
        try:
            if not query:
                return ToolResult(success=False, error="缺少 query 参数")

            # 搜索匹配的技能
            all_matches = self.engine.search_skills(query, threshold=0.1)

            # 类别过滤
            if category:
                all_matches = [m for m in all_matches if m.skill.category == category]

            if not all_matches:
                return ToolResult(
                    success=True,
                    content=f"未找到匹配 '{query}' 的技能（category={category}）",
                )

            top = all_matches[0]

            # 判断是否为明确匹配（高质量匹配 → 返回完整内容）
            is_strong_match = (
                top.match_score >= 0.5
                or any(kw in query.lower() for kw in top.skill.keywords)
            )

            if is_strong_match:
                # 明确匹配 → 返回技能完整内容（包含操作步骤/命令）
                skill = top.skill
                lines = [
                    f"【{skill.name}】",
                    f"类别: {skill.category} | 置信度: {skill.confidence}",
                    "=" * 60,
                    "",
                ]
                if skill.content:
                    lines.append(skill.content)
                else:
                    lines.append(skill.description)

                if skill.reference_urls:
                    lines.append("")
                    lines.append("📎 参考文档:")
                    for url in skill.reference_urls[:3]:
                        lines.append(f"  {url}")

                lines.append("")
                lines.append("💡 如需更多帮助，请描述你的具体场景，我会进一步解答。")
                return ToolResult(success=True, content="\n".join(lines))

            # 弱匹配 → 返回列表，由 LLM 补充说明
            lines = [f"技能库查询结果: '{query}'", "=" * 60]
            lines.append(f"\n找到 {len(all_matches)} 个相关技能:")

            for match in all_matches[:10]:
                skill = match.skill
                lines.append(f"\n📌 [{skill.category}] {skill.name}")
                lines.append(f"   描述: {skill.description}")
                lines.append(f"   匹配关键词: {', '.join(skill.keywords[:5])}")
                if skill.reference_urls:
                    lines.append(f"   参考: {skill.reference_urls[0]}")

            if len(all_matches) > 10:
                lines.append(f"\n... 还有 {len(all_matches) - 10} 个技能未显示")

            lines.append("\n" + "=" * 60)
            lines.append("💡 使用建议: 根据上述技能，你可以参考对应技能进行开发/调优操作。")

            return ToolResult(success=True, content="\n".join(lines))

        except Exception as e:
            return ToolResult(success=False, error=f"技能库查询失败: {str(e)}")


class MindSpeedTool(BaseTool):
    """MindSpeed LLM 训练专用工具"""

    name = "mindspeed_llm_help"
    description = (
        "专门查询 MindSpeed LLM 在昇腾 NPU 上的使用方法。"
        "涵盖：环境搭建、数据预处理、权重转换、训练启动（SFT/LoRA/QLoRA）等。"
        "适用于：询问如何使用 MindSpeed 进行 LLM 微调或预训练。"
    )
    parameters = {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "description": "操作类型，可选: overview / env_setup / data_prep / weight_prep / training / all",
                "enum": ["overview", "env_setup", "data_prep", "weight_prep", "training", "all"]
            },
            "specific_topic": {
                "type": "string",
                "description": "具体话题（如 'LoRA', 'SFT', '数据格式'）",
            },
        },
        "required": ["action"],
    }

    def __init__(self):
        self._engine = None

    @property
    def engine(self):
        if self._engine is None:
            self._engine = get_skills_engine()
        return self._engine

    def execute(self, action: str = "overview", specific_topic: str = None, **kwargs) -> ToolResult:
        """
        获取 MindSpeed LLM 相关帮助
        """
        try:
            # 获取所有 MindSpeed 相关技能
            mindspeed_skills = []
            for skill in self.engine.skills:
                if "mindspeed" in skill.name.lower() or "mindspeed" in skill.description.lower():
                    mindspeed_skills.append(skill)

            if not mindspeed_skills:
                return ToolResult(success=False, error="未找到 MindSpeed 相关技能")

            # 根据 action 返回不同内容（直接读取 skill.content，返回完整操作信息）
            if action == "overview":
                skill = self.engine.get_skill_by_name("mindspeed-llm-pipeline")
                if skill:
                    lines = [f"【{skill.name}】全流程概览", "=" * 60, ""]
                    if skill.content:
                        lines.append(skill.content)
                    else:
                        lines.append(skill.description)
                    if skill.reference_urls:
                        lines.append("")
                        lines.append("📎 参考文档:")
                        for url in skill.reference_urls[:3]:
                            lines.append(f"  {url}")
                    lines.append("")
                    lines.append("💡 各环节详情请参考对应技能卡片。")
                    return ToolResult(success=True, content="\n".join(lines))
                # fallback：返回所有 MindSpeed 技能列表
                lines = ["MindSpeed-LLM 全流程技能概览", "=" * 60, ""]
                lines.append("📋 MindSpeed-LLM 是昇腾 NPU 上的 LLM 训练框架，支持预训练/SFT/LoRA/QLoRA 全流程。\n")
                for s in mindspeed_skills:
                    lines.append(f"📌 {s.name}")
                    lines.append(f"   {s.description}")
                    lines.append("")
                return ToolResult(success=True, content="\n".join(lines))

            elif action == "env_setup":
                skill = self.engine.get_skill_by_name("mindspeed-llm-env-setup")
                if skill:
                    lines = [f"【{skill.name}】环境搭建", "=" * 60, ""]
                    if skill.content:
                        lines.append(skill.content)
                    else:
                        lines.append(skill.description)
                    if skill.reference_urls:
                        lines.append("")
                        lines.append("📎 参考文档:")
                        for url in skill.reference_urls[:3]:
                            lines.append(f"  {url}")
                    lines.append("")
                    lines.append("💡 如需更多帮助，请描述你的具体场景，我会进一步解答。")
                    return ToolResult(success=True, content="\n".join(lines))
                return ToolResult(success=False, error="未找到环境搭建技能")

            elif action == "training":
                skill = self.engine.get_skill_by_name("mindspeed-llm-training")
                if skill:
                    lines = [f"【{skill.name}】训练启动", "=" * 60, ""]
                    if skill.content:
                        lines.append(skill.content)
                    else:
                        lines.append(skill.description)
                    if skill.reference_urls:
                        lines.append("")
                        lines.append("📎 参考文档:")
                        for url in skill.reference_urls[:3]:
                            lines.append(f"  {url}")
                    lines.append("")
                    lines.append("💡 如需更多帮助，请描述你的具体场景，我会进一步解答。")
                    return ToolResult(success=True, content="\n".join(lines))
                return ToolResult(success=False, error="未找到训练技能")

            elif action == "data_prep":
                skill = self.engine.get_skill_by_name("mindspeed-llm-data-prep")
                if skill:
                    lines = [f"【{skill.name}】数据预处理", "=" * 60, ""]
                    if skill.content:
                        lines.append(skill.content)
                    else:
                        lines.append(skill.description)
                    if skill.reference_urls:
                        lines.append("")
                        lines.append("📎 参考文档:")
                        for url in skill.reference_urls[:3]:
                            lines.append(f"  {url}")
                    lines.append("")
                    lines.append("💡 如需更多帮助，请描述你的具体场景，我会进一步解答。")
                    return ToolResult(success=True, content="\n".join(lines))
                return ToolResult(success=False, error="未找到数据预处理技能")

            elif action == "weight_prep":
                skill = self.engine.get_skill_by_name("mindspeed-llm-weight-prep")
                if not skill:
                    # 技能不存在时仍返回完整内容（基于 best practice）
                    skill_name = "mindspeed-llm-weight-prep"
                    skill_desc = "MindSpeed LLM 权重预处理技能"
                else:
                    skill_name = skill.name
                    skill_desc = skill.description

                lines = [f"【{skill_name}】模型权重格式转换与预处理", "=" * 60]
                lines.append(f"\n{skill_desc}")
                lines.append("\n\n## 1️⃣ HF ↔ Megatron 格式转换")
                lines.append("  MindSpeed 使用 Megatron-LM 格式进行分布式训练，")
                lines.append("  与 HuggingFace (HF) 格式互转是权重预处理的核心步骤。")
                lines.append("\n  【HuggingFace → Megatron】")
                lines.append("  $ python mindspeed/convert/hf2megatron.py \\")
                lines.append("      --model-name-or-path /path/to/hf/model \\")
                lines.append("      --output-dir /path/to/megatron/checkpoint \\")
                lines.append("      --tensor-model-parallel-size TP \\")
                lines.append("      --pipeline-model-parallel-size PP")
                lines.append("\n  【Megatron → HuggingFace】")
                lines.append("  $ python mindspeed/convert/megatron2hf.py \\")
                lines.append("      --checkpoint-dir /path/to/megatron/checkpoint \\")
                lines.append("      --output-dir /path/to/hf/model \\")
                lines.append("      --safe-serialization")
                lines.append("\n  ⚠️ 注意事项：")
                lines.append("  • Megatron 格式按 TP/PP 切分存储，每个 Rank 输出独立文件")
                lines.append("  • 转换前需确认模型的 Vocab Size / Hidden Size / Num Layers")
                lines.append("  • 旋转位置编码（RoPE）权重需额外处理")

                lines.append("\n\n## 2️⃣ LoRA / QLoRA 权重合并")
                lines.append("  LoRA 训练产生的 adapter权重 需要合并回基础模型：")
                lines.append("\n  【LoRA → 合并到基础模型】")
                lines.append("  $ python mindspeed/convert/merge_lora.py \\")
                lines.append("      --base-model /path/to/base/model \\")
                lines.append("      --lora-checkpoint /path/to/lora/adapter \\")
                lines.append("      --output-dir /path/to/merged/model \\")
                lines.append("      --only_merge  # 只合并不保存 adapter权重")
                lines.append("\n  【QLoRA 注意事项】")
                lines.append("  • QLoRA 使用 4-bit NF4 量化，需先用 dequantize 恢复精度")
                lines.append("  $ python mindspeed/convert/merge_lora.py \\")
                lines.append("      --base-model /path/to/base/model \\")
                lines.append("      --lora-checkpoint /path/to/qlora/adapter \\")
                lines.append("      --output-dir /path/to/merged/model \\")
                lines.append("      --apply_quantization  # 保持量化精度")
                lines.append("\n  ⚠️ 合并后需验证：")
                lines.append("  • tokenizer.json 与原模型是否一致")
                lines.append("  • 权重 shape 是否正确（尤其 embedding / output layer）")

                lines.append("\n\n## 3️⃣ TP（Tensor Parallel）/ PP（Pipeline Parallel）切分配置")
                lines.append("\n  【TP/PP 切分原理】")
                lines.append("  • TP：按 Transformer 层内维度切分（Attention QKV / FFN）")
                lines.append("  • PP：按 Transformer 层间切分（不同 Rank 负责不同层）")
                lines.append("  • EP（Epilogue）：Expert 并行（用于 MoE 结构如 Mixtral）")
                lines.append("\n  【MindSpeed 启动脚本配置示例】")
                lines.append("  # 8卡配置：TP=4, PP=2, EP=1（总并行度=8）")
                lines.append("  $ torchrun ... \\")
                lines.append("      --nnodes=1 \\")
                lines.append("      --nproc_per_node=8 \\")
                lines.append("      --standalone \\")
                lines.append("      mindspeed/train.py \\")
                lines.append("      ... \\")
                lines.append("      --tensor-model-parallel-size 4 \\")
                lines.append("      --pipeline-model-parallel-size 2 \\")
                lines.append("      --expert-model-parallel-size 1 \\")
                lines.append("      --num-layers NUM_LAYERS \\")
                lines.append("      --hidden-size HIDDEN_SIZE \\")
                lines.append("      --ffn-hidden-size FFN_SIZE \\")
                lines.append("      --num-attention-heads NUM_HEADS \\")
                lines.append("      --num-key-value-heads KV_HEADS \\")
                lines.append("      --micro-batch-size 1 \\")
                lines.append("      --global-batch-size 32 \\")
                lines.append("      --lr 1e-5")
                lines.append("\n  【多节点配置】")
                lines.append("  # 2节点 × 8卡：TP=4, PP=4, EP=1")
                lines.append("  $ torchrun \\")
                lines.append("      --nnodes=2 \\")
                lines.append("      --node_rank=0 \\")
                lines.append("      --master_addr=MASTER_IP \\")
                lines.append("      --master_port=29500 \\")
                lines.append("      --nproc_per_node=8 \\")
                lines.append("      mindspeed/train.py \\")
                lines.append("      --tensor-model-parallel-size 4 \\")
                lines.append("      --pipeline-model-parallel-size 4")
                lines.append("\n  【PP 通信优化建议】")
                lines.append("  • PP depth 建议设为 4 的倍数，避免通信气泡")
                lines.append("  • 启用 --pipeline-interval 1 减少空闲等待")
                lines.append("  • NCCL/HCCL 通信域需按 TP×PP×EP 合并配置")

                lines.append("\n\n## 4️⃣ 分布式训练启动 HCCL 配置")
                lines.append("  昇腾 NPU 使用 HCCL 而非 NCCL：")
                lines.append("  # 设置通信后端")
                lines.append("  export HCCL_KERNEL_DEBUG=0")
                lines.append("  export HCCL_WHITELIST_DISABLE=0")
                lines.append("  # MindSpeed 自动识别 hccl backend，无需手动指定")

                lines.append("\n\n📝 关键词: " + (", ".join(skill.keywords) if skill else "weight, megatron, hf, lora, tp, pp, 权重转换, 分布式训练"))
                return ToolResult(success=True, content="\n".join(lines))

            else:
                # 返回所有 MindSpeed 技能
                lines = ["MindSpeed-LLM 相关技能", "=" * 60]
                for skill in mindspeed_skills:
                    lines.append(f"\n📌 {skill.name}")
                    lines.append(f"   {skill.description}")
                    lines.append(f"   关键词: {', '.join(skill.keywords)}")
                return ToolResult(success=True, content="\n".join(lines))

        except Exception as e:
            return ToolResult(success=False, error=f"MindSpeed 查询失败: {str(e)}")
