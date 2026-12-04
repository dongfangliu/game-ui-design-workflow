# Changelog

本项目遵循 [Semantic Versioning](https://semver.org/)。

## [2.0.0] - 2026-12-04

### Breaking Changes

- **8 技能收敛为 2 个高内聚自包含技能**：将原有的 8 个强耦合拆分技能重构为 `game-ui-design`（全链路设计、规范、延展、生图与拆件）与 `game-ui-asset-pipeline`（像素切图、9-Slice 图集打包与多端导出），彻底解决多技能抢触发及脱离本仓库后找不到 `scripts/` 与 `templates/` 的问题。
- **清理重复工作区目录**：移除与 `examples/guofeng-card-rpg/` 重复追踪的 `specs/guofeng-card-rpg/`，将 `specs/` 设为干净的运行期工作目录；模板、Schema 与配置文件全部内聚迁入各自技能的 `assets/` 目录（根 `scripts/*.py` 保留向后兼容转发包装）。

### Added

- **Claude Code / Antigravity / Codex 全生态支持**：新增 Antigravity `plugin.json` + `assets/logo.svg`、Claude Code `.claude-plugin/plugin.json` + `marketplace.json`、Codex `skills/*/agents/openai.yaml`，并原生兼容 `npx skills`。
- **跨平台多端安装器**：新增零外部依赖的 `scripts/install_skills.py`（提供 `install.py`、`install.ps1`、`install.sh` 统一入口），支持 `--agent claude|antigravity|codex|cursor|all`、`--mode copy|link`（Windows 自动支持免管理员权限的 NTFS Junction 并安全卸载）、`--plugin-bundle` 与 `--clean-legacy`。
- **自适应双轨门禁（Fast-Track vs. Studio-Track）**：`game-ui-design` 新增 `--track fast` 轻量探索轨，支持快速生成单页原型或切换画风而无需先审批长篇 GDD/PRD；门禁交互适配多端原生提问工具。
- **单图免建项流水线与 UrhoX / Web 导出**：新增 `run_pipeline.py` 支持免建 Spec-Kit 项目一键切图、打包图集并导出清单；`export_engine_manifest.py` 与 `validate_project.py` 扩展支持 `urhox`（遵循 `urhox-libs/UI` ResourceCache 路径规范）与 `web`（预计算 CSS `background-position` 与 `border-image-slice`）。
- **技能评测集与双平台 CI**：升级 `validate_skills.py` 检查技能自包含边界与多端插件清单，新增 `evals/evals.json`、`evals/trigger-evals.json`、`tests/test_validate_skills.py`，并将 GitHub Actions 升级为 Ubuntu + Windows 双平台矩阵。

### Fixed

- 修复 `build_sprite_atlas.py`、`split_sprite_sheet.py` 与 `export_engine_manifest.py` 在 Windows 下写出反斜杠 `\` 污染 JSON/YAML 清单的问题，全面统一为 POSIX 正斜杠。
- 修复 `init_project.py` 将模板读取路径与工作区输出路径耦合导致外部工程无法初始化的问题。
- 修复 `tests/test_install.py` 在 Windows 下因硬编码调用 `sh` 直接报错以及硬编码旧技能数量的问题。

## [0.3.1] - 2026-08-05

- 在 Factory v2 商店案例中加入组件拆解板、商店页面和完整 UI 系统参考图片，并补充来源与版权边界。

## [0.3.0] - 2026-08-05

- 新增 Game UI Factory v2 欧美卡通生存商店完整案例、语义 mapping、9-slice 元数据、Atlas 打包与 Godot/Unity/Cocos JSON 导出。

## [0.2.1] - 2026-08-04

- 强制雪碧图元素去掉文字残影并要求通过 `review.text_free` 人工验收。

## [0.2.0] - 2026-08-04

- 新增雪碧图连通域拆分脚本、兼容性/安全/迁移文档与安装脚本测试。

## [0.1.0] - 2026-08-04

- 首个公开版本，包含初始多阶段 UI 技能、Spec-Kit 契约体系与“月宫列传”案例。
