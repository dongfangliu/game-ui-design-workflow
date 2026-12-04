# 多端与跨平台兼容性说明

## 支持的 Agent 生态

本仓库遵循现代 Agent Skills 自包含规范（渐进式披露 + 内置 `scripts/` / `assets/` / `references/`），原生支持以下平台：

| 平台 | 项目级路径 | 全局/个人级路径 | 专属增强清单 |
|---|---|---|---|
| **Antigravity** | `<workspace>/.agents/skills/<skill>/` | `~/.gemini/config/skills/<skill>/` 或插件 `~/.gemini/config/plugins/game-ui-design-workflow/` | 根目录 `plugin.json` + `assets/logo.svg` |
| **Claude Code** | `<workspace>/.claude/skills/<skill>/` | `~/.claude/skills/<skill>/` | `.claude-plugin/plugin.json` + `marketplace.json` |
| **Codex** | `<workspace>/.agents/skills/<skill>/` | `~/.codex/skills/<skill>/` | 各技能内 `agents/openai.yaml` |
| **`npx skills`** | 自动识别根 `skills/*/SKILL.md` | 自动分发至已安装的各 Agent 目录 | 标准 Frontmatter |
| **Cursor**（可选兼容） | `<workspace>/.cursor/skills/<skill>/` | `~/.cursor/skills/<skill>/`（勿装入 `skills-cursor`） | `--agent cursor` |

### 生图与交互工具自适应
- **结构化门禁提问**：优先调用当前环境的原生提问工具（如 Claude Code `AskUserQuestion`、Antigravity `ask_question`），无该工具时自动退化为简洁编号选项。
- **图像生成**：自动探测会话内可用的图像生成工具（MCP `generate_image`/`edit_image`、Antigravity `image-generator` 子代理等）。无生图工具时不伪造占位假图，保留可复现提示词并标记 `status: pending-generation`。

## 操作系统与 Python 环境

- **支持系统**：Windows 10/11（PowerShell 5.1+ / pwsh）、macOS、Linux
- **安装器**：`install.py` / `install.ps1` / `install.sh` 均调用零第三方依赖的 Python 标准库实现；`--mode link` 在 Windows 下自动降级使用无需管理员权限的 NTFS Directory Junction（`mklink /J`），卸载时安全解除重解析点，绝不误删源目录文件。
- **管线脚本依赖**：Python 3.9+（CI 验证 3.11），依赖 `PyYAML` 与 `Pillow`：
  ```bash
  python -m pip install -r requirements.txt
  ```
- **跨平台路径一致性**：所有生成的 YAML 与 JSON 清单统一输出 POSIX 正斜杠（`/`）相对路径，避免在 Windows 上生成含反斜杠 `\` 的跨平台污染产物。

## 导出目标与资源边界

内置资产管线支持真实文件与结构检查：
- **PNG**：校验 IHDR 真实像素宽高与 Alpha / `tRNS` 透明通道
- **SVG**：校验 `width`/`height` 或 `viewBox`
- **ZIP**：校验雪碧图拆分包可解压性与单元素完整性
- **Atlas**：不旋转 RGBA PNG 图集（可选 2 的幂补齐）与对应 JSON
- **六类导出目标**：`godot`、`unity`、`cocos`、`urhox`（自动剥离 `assets/` 前缀适配 `urhox-libs/UI` ResourceCache）、`web`（预计算 CSS `background-position` 与 `border-image-slice`）、`generic`

> 内置导出器输出确定性 JSON 交付清单，不直接生成带私有 GUID 的原生引擎二进制工程文件（如 `.meta`、`.tres`、`.plist`）。

## 中文文字与契约版本

- AI 生图模型对密集小字号中文可靠性有限：原型探索期可用短词验证层级；正式交付底板与切片组件遵循 `text_policy: remove-all`（无烘焙文字，交由客户端动态排字）。
- 当前契约模板统一使用 `schema_version: 1`，从 1.x 旧版升级至 2.0 双技能架构的方法见 [MIGRATION.md](MIGRATION.md)。
