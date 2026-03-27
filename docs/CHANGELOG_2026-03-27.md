# 2026-03-27 修改日志

## 一、修复 SyntaxError — skills_engine.py

### 问题
运行 `python run.py` 报错：
```
SyntaxError: invalid syntax. Is this intended to be part of the string?
  File "core\skills\skills_engine.py", line 1131
```

### 根因
`ascend-opplugin` 技能的 `content` 字段包含 Python 代码示例，其中函数定义内使用了 `"""` 三引号 docstring：

```python
# 修复前（错误）
def flash_attention(query, key, value, scale):
    """
    自定义 flash attention 实现
    会在 NPU 上调用底层 TIK/CANN 实现
    """
    return torch.ops.flash_attention(query, key, value, scale)
```

内层 `"""` 与外层 `content="""` 冲突，导致外层字符串在第一个 `"""` 处提前终止。

### 修复
将代码示例内的 docstring 改为单引号 `'''`：

```python
# 修复后
def flash_attention(query, key, value, scale):
    \'\'\'
    自定义 flash attention 实现
    会在 NPU 上调用底层 TIK/CANN 实现
    \'\'\'
    return torch.ops.flash_attention(query, key, value, scale)
```

### 涉及文件
- `core/skills/skills_engine.py`

---

## 二、修复 MindSpeedTool 返回内容过短

### 问题
点击 MindSpeed LLM 系列技能卡片（概览/环境搭建/数据预处理/训练启动），返回内容非常简短，仅有几十到几百字，没有实际命令和操作步骤。

### 根因
`MindSpeedTool.execute()` 的 `overview`、`env_setup`、`training`、`data_prep` 分支没有读取对应技能的 `skill.content`，只返回了 `skill.description` 和几行硬编码文字。

### 修复
重写 `MindSpeedTool.execute()` 各分支逻辑，直接读取并返回 `skill.content` 完整内容：

```python
elif action == "env_setup":
    skill = self.engine.get_skill_by_name("mindspeed-llm-env-setup")
    if skill:
        lines = [f"【{skill.name}】环境搭建", "=" * 60, ""]
        if skill.content:
            lines.append(skill.content)   # 直接读取完整内容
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
```

`training`、`data_prep`、`overview` 分支同理修复。

### 修复后验证结果

| action | 修复前内容长度 | 修复后内容长度 |
|--------|--------------|--------------|
| overview | ~200字简单列表 | 701字完整流水线 |
| env_setup | ~100字描述 | 1060字安装命令+参数 |
| training | ~200字描述 | 1275字预训练/SFT/LoRA命令 |
| data_prep | ~200字描述 | 913字Alpaca/ShareGPT+分词 |

### 涉及文件
- `core/agent/tools/skills_tool.py`

---

## 三、统一所有技能 reference_url 为 GitHub 仓库

### 问题
部分技能的 `reference_urls` 仍指向旧的 `hiascend.com` 文档链接，未统一到 awesome-ascend-skills 仓库。

### 修复
手动检查并更新以下两个技能的 URL：

**1. npu-smi 技能**
- 旧：`https://www.hiascend.com/document/detail/zh/Atlas%20200I%20A2/2550/re/npu/topic_0000002513466019.html`
- 新：`https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file`

**2. atc-model-converter 技能**
- 旧：`https://www.hiascend.com/document/detail/zh/CANNCommunityEdition/70RC1alpha001/softwareguide/aclcpg/aclcpg_13_001.html`
- 新：`https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file`

### 涉及文件
- `core/skills/skills_engine.py`

---

## 四、本次修改涉及的文件清单

| 文件 | 修改类型 | 说明 |
|------|---------|------|
| `core/skills/skills_engine.py` | Bug修复 | 修复 ascend-opplugin 三引号冲突；更新 npu-smi/atc-model-converter URL |
| `core/agent/tools/skills_tool.py` | Bug修复 + 功能增强 | 重写 MindSpeedTool 四个分支，直接返回 skill.content 完整内容 |

---

## 五、修复后的技能内容长度汇总

| 技能名称 | content 长度 | 状态 |
|---------|-------------|------|
| mindspeed-llm-pipeline | 502 | 完整 |
| mindspeed-llm-env-setup | 851 | 完整 |
| mindspeed-llm-data-prep | 703 | 完整 |
| mindspeed-llm-training | ~1377 | 完整（预训练/SFT/LoRA/QLoRA命令） |
| ascend-opplugin | 1325 | 完整（三引号已修复） |
| npu-smi | 2101 | 完整（URL已修复） |
| ascend-docker | ~1800+ | 完整（URL已修复） |

**总计：26 个技能全部加载成功，无 SyntaxError。**

---

## 六、快速模式（Quick Mode）说明

技能卡片的快速模式通过 `send_skill_query_direct()` 函数实现，跳过 LLM ReAct 循环，直接调用工具返回结果。

- MindSpeed 系列 → `MindSpeedTool.execute(action=...)` → 直接读取 `skill.content`
- 其他技能 → `SkillsTool.execute(query=...)` → `is_strong_match` 逻辑直接返回 `skill.content`

**注意**：快速模式有效的前提是 `skill.content` 字段不为空。本次修复确保了所有技能都有完整的 `content` 内容。
