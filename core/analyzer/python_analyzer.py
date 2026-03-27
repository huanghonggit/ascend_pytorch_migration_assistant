# -*- coding: utf-8 -*-
"""
PyTorch 代码分析器
分析 PyTorch CUDA 代码，检测需要迁移的 API 使用
"""

import ast
import re
from pathlib import Path
from typing import List, Dict, Set, Optional, Tuple
from dataclasses import dataclass, field

from knowledge_base import get_knowledge_base, MigrationRule, ConfidenceLevel


@dataclass
class APICall:
    """API调用"""
    api_name: str
    line_number: int
    column: int
    context: str  # 代码上下文
    matched_rule: Optional[MigrationRule] = None
    is_cuda_api: bool = True


@dataclass
class FileAnalysisResult:
    """文件分析结果"""
    file_path: str
    imports: List[str] = field(default_factory=list)
    cuda_api_calls: List[APICall] = field(default_factory=list)
    unknown_apis: List[APICall] = field(default_factory=list)
    dependencies: Set[str] = field(default_factory=set)
    warnings: List[str] = field(default_factory=list)
    can_auto_migrate: bool = True
    requires_manual_review: bool = False


@dataclass
class ProjectAnalysisResult:
    """项目分析结果"""
    project_path: str
    files: List[FileAnalysisResult] = field(default_factory=list)
    total_cuda_apis: int = 0
    auto_migratable_count: int = 0
    requires_manual_count: int = 0
    warnings_count: int = 0
    complexity_score: str = "low"  # low, medium, high
    estimated_effort: str = "几分钟"  # 预估工作量


class PyTorchAnalyzer:
    """PyTorch CUDA 代码分析器"""

    # CUDA 相关导入模式
    CUDA_IMPORT_PATTERNS = [
        r"torch\.cuda",
        r"from\s+torch\s+import\s+cuda",
        r"import\s+torch\.cuda",
    ]

    # 已知的 CUDA API 模式（单一显式列表，避免同一位置被多个 pattern 重复匹配）
    CUDA_API_PATTERNS = [
        # torch.cuda.XXX(...) 完整调用（显式枚举known函数名，无歧义）
        r"torch\.cuda\.(?:is_available|device_count|current_device|set_device|device|get_device_name|synchronize|empty_cache|memory_allocated|memory_reserved|manual_seed)\s*\(",
        r"torch\.cuda\.\w+\s*\(",                # 其他 torch.cuda.XXX(...) 调用（兜底）
        r"\.cuda\(",
        r"to\s*\(\s*['\"]cuda['\"]",
        r"device\s*=\s*['\"]cuda['\"]",
    ]

    # 需要关注的第三方库（可能有CUDA依赖）
    THIRD_PARTY_PATTERNS = [
        r"import\s+deepspeed",
        r"import\s+accelerate",
        r"import\s+xformers",
        r"from\s+deepspeed",
        r"from\s+accelerate",
        r"import\s+apex",
    ]

    # 昇腾已支持的库
    SUPPORTED_THIRD_PARTY = [
        "transformers", "timm", "torchvision", "numpy", "pandas",
        "scipy", "sklearn", "pillow", "opencv-python"
    ]

    def __init__(self):
        self.knowledge_base = get_knowledge_base()

    def analyze_file(self, file_path: str) -> FileAnalysisResult:
        """分析单个 Python 文件"""
        result = FileAnalysisResult(file_path=file_path)

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 解析 AST
            tree = ast.parse(content)

            # 分析导入
            result.imports = self._analyze_imports(tree)

            # 检测 CUDA API 使用
            result.cuda_api_calls = self._detect_cuda_apis(content)

            # 检测依赖
            result.dependencies = self._detect_dependencies(tree)

            # 检测未知 API
            result.unknown_apis = self._detect_unknown_apis(result.cuda_api_calls)

            # 评估可自动迁移性
            result.can_auto_migrate = all(
                api.matched_rule is None or api.matched_rule.can_auto_apply()
                for api in result.cuda_api_calls
            )
            result.requires_manual_review = any(
                api.matched_rule is None or api.matched_rule.requires_manual_review()
                for api in result.cuda_api_calls
            )

            # 生成警告
            self._generate_warnings(result, content)

        except Exception as e:
            result.warnings.append(f"分析文件时出错: {str(e)}")

        return result

    def analyze_project(self, project_path: str) -> ProjectAnalysisResult:
        """分析整个项目"""
        result = ProjectAnalysisResult(project_path=project_path)

        # 查找所有 Python 文件
        project_dir = Path(project_path)
        python_files = list(project_dir.rglob("*.py"))

        # 排除测试文件和虚拟环境
        python_files = [
            f for f in python_files
            if not any(x in str(f) for x in ['__pycache__', '.venv', 'venv', 'test_', '_test.py'])
        ]

        for py_file in python_files:
            file_result = self.analyze_file(str(py_file))
            result.files.append(file_result)
            result.total_cuda_apis += len(file_result.cuda_api_calls)
            result.warnings_count += len(file_result.warnings)

            if file_result.requires_manual_review:
                result.requires_manual_count += len([
                    api for api in file_result.cuda_api_calls
                    if api.matched_rule and api.matched_rule.requires_manual_review()
                ])

        # 计算统计
        result.auto_migratable_count = result.total_cuda_apis - result.requires_manual_count

        # 评估复杂度
        result.complexity_score = self._calculate_complexity(result)
        result.estimated_effort = self._estimate_effort(result)

        return result

    def _analyze_imports(self, tree: ast.AST) -> List[str]:
        """分析导入语句"""
        imports = []

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imports.append(node.module)

        return imports

    def _detect_cuda_apis(self, content: str) -> List[APICall]:
        """检测 CUDA API 使用"""
        api_calls = []
        seen: Set[Tuple[int, str]] = set()  # 去重: (行号, API名)

        # 按行分析
        lines = content.split('\n')

        for line_num, line in enumerate(lines, 1):
            for pattern in self.CUDA_API_PATTERNS:
                matches = list(re.finditer(pattern, line))
                for match in matches:
                    api_name = match.group()
                    # 去掉末尾的 () 再查找规则（规则模式不带 ()）
                    api_name_for_match = api_name.rstrip('(')

                    # 去重: 同一行同一API只报告一次
                    key = (line_num, api_name_for_match)
                    if key in seen:
                        continue
                    seen.add(key)

                    # 查找匹配的规则
                    matched_rule = self._find_matching_rule(api_name_for_match)

                    api_call = APICall(
                        api_name=api_name_for_match,
                        line_number=line_num,
                        column=match.start(),
                        context=line.strip(),
                        matched_rule=matched_rule,
                        is_cuda_api=True
                    )
                    api_calls.append(api_call)

        return api_calls

    def _find_matching_rule(self, api_name: str) -> Optional[MigrationRule]:
        """查找匹配的迁移规则"""
        for rule in self.knowledge_base:
            if self._pattern_matches(rule.source_pattern, api_name):
                return rule
        return None

    def _pattern_matches(self, pattern: str, text: str) -> bool:
        """检查模式是否匹配

        规则 source_pattern 末尾可能有 ()，而正则提取的 api_name 没有。
        先去掉末尾的 () 再做匹配，忽略有无括号的差异。
        """
        # 去掉末尾 ()：先 ) 再 (，避免 "torch.cuda.is_available()" → "torch.cuda.is_available("
        # 也去掉 pattern 末尾的 \(（来自正则如 \.cuda\()），避免规则含 ( 但 api_name 不含
        p = pattern.rstrip(')').rstrip('(').rstrip('\\').rstrip('(')
        t = text.rstrip(')').rstrip('(')

        # 优先精确前缀匹配（规则应完整覆盖 API 名）
        if t.startswith(p):
            return True

        # 再用正则（转义后以单词边界结束，避免部分匹配）
        escaped = re.escape(p) + r'\b'
        try:
            return bool(re.search(escaped, t))
        except re.error:
            return p in t

    def _detect_dependencies(self, tree: ast.AST) -> Set[str]:
        """检测项目依赖"""
        deps = set()

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    deps.add(alias.name.split('.')[0])
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    deps.add(node.module.split('.')[0])

        return deps

    def _detect_unknown_apis(self, api_calls: List[APICall]) -> List[APICall]:
        """检测未知 API（知识库中没有的）"""
        unknown = []

        for api in api_calls:
            if api.matched_rule is None:
                unknown.append(api)

        return unknown

    def _generate_warnings(self, result: FileAnalysisResult, content: str):
        """生成警告信息"""
        # 检查是否有第三方库可能需要关注
        for pattern in self.THIRD_PARTY_PATTERNS:
            if re.search(pattern, content):
                # 检查是否是被支持的库
                lib_name = pattern.split()[-1]
                if lib_name not in self.SUPPORTED_THIRD_PARTY:
                    result.warnings.append(
                        f"检测到第三方库 '{lib_name}'，可能需要额外迁移步骤"
                    )

    def _calculate_complexity(self, result: ProjectAnalysisResult) -> str:
        """计算迁移复杂度"""
        if result.requires_manual_count > 20:
            return "high"
        elif result.requires_manual_count > 5:
            return "medium"
        return "low"

    def _estimate_effort(self, result: ProjectAnalysisResult) -> str:
        """预估工作量"""
        if result.complexity_score == "high":
            return "数小时到数天"
        elif result.complexity_score == "medium":
            return "30分钟到2小时"
        return "几分钟到30分钟"
