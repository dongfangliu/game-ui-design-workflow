# 版本与契约迁移指南

本指南覆盖从 **v1.x（8 个拆分技能）升级至 v2.0（2 个自包含技能）** 的目录迁移，以及项目级 YAML 契约的演进规则。

## 从 v1.x 升级到 v2.0（技能架构迁移）

### 1. 技能映射关系
| v1.x 旧技能（已废弃） | v2.0 新技能 | 对应内置阶段参考 |
|---|---|---|
| `game-ui-workflow` | `game-ui-design` | `SKILL.md` 主路由 |
| `game-ui-product-design` | `game-ui-design` | `references/product-design.md` |
| `game-ui-specification` | `game-ui-design` | `references/specification-and-tokens.md` |
| `game-ui-extension` | `game-ui-design` | `references/screen-extension.md` |
| `game-ui-page-generator` | `game-ui-design` | `references/page-generation.md` |
| `game-ui-component-breakdown` | `game-ui-design` | `references/component-breakdown.md` |
| `game-ui-sprite-sheet-splitter` | `game-ui-asset-pipeline` | `SKILL.md` + `scripts/split_sprite_sheet.py` |
| `game-ui-asset-pipeline` | `game-ui-asset-pipeline` | 新增 `urhox`/`web` 导出与 `run_pipeline.py` 免建项模式 |

### 2. 一键清理旧版残留并安装 v2.0
在升级已有项目或全局环境时，务必携带 `--force --clean-legacy`，防止旧的 7 个技能目录残留抢占触发：

```bash
python install.py --project /path/to/your-game --agent all --force --clean-legacy
python install.py --global --agent all --force --clean-legacy
```

### 3. 已有 `specs/<project-id>/` 项目的兼容性
- v2.0 保持 `schema_version: 1` **100% 向后兼容**：v1.x 创建的所有 `specs/<project-id>/` 与 `examples/*` 无需修改即可直接通过 `validate_project.py --strict`。
- 新增可选能力：
  - 在 `quickstart.md` 中添加 `- track: fast` 可显式启用轻量探索轨（免除探索期未审批 GDD/PRD 的告警）。
  - `component-contract.yaml` 的 `export_targets` 与 `export-contract.yaml` 的 `targets[].engine` 新增支持 `urhox` 与 `web`。

---

## 契约字段演进原则

1. **向后兼容扩展**：新增可选字段或枚举值（如新增导出引擎目标）时保持 `schema_version: 1`，在内置 `skills/game-ui-design/assets/templates/` 与校验器中提供清晰校验。
2. **破坏性变更**：修改已有字段名、ID 规则或批准语义时，必须递增 `schema_version` 并提供支持 `--dry-run` 的确定性迁移脚本。
3. **已批准资产保护**：修改上游 `style-contract.yaml` 或 `screen-contract.yaml` 导致既有图片不再匹配时，将受影响资产置为 `status: stale`、`approved: false`，生成新版本号文件而非直接覆盖历史图片。
