# Game UI Design Workflow

[![Validate](https://github.com/dongfangliu/game-ui-design-workflow/actions/workflows/validate.yml/badge.svg)](https://github.com/dongfangliu/game-ui-design-workflow/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/dongfangliu/game-ui-design-workflow)](https://github.com/dongfangliu/game-ui-design-workflow/releases)
[![License](https://img.shields.io/github/license/guiguiyan930-source/game-ui-design-workflow)](LICENSE)

![Game UI Design Workflow](docs/assets/social-preview.png)

一个面向 **Claude Code**、**Antigravity**、**Codex**（同时兼容 `npx skills` 与 Cursor）的现代化游戏 UI 设计与资产生产技能仓库。

仓库收敛为 **2 个 100% 目录自包含的核心技能**，所有脚本、模板、Schema 与渐进式参考手册均随技能目录内聚分发，脱离本仓库安装到任意游戏工程即可直接运行：

1. **`game-ui-design`（游戏 UI 全链路设计与视觉生成）**
   - 支持 **轻量探索轨（Fast-Track）**：一句话快速出主界面原型或切换国风/二次元/科幻画风，无需先审批长篇文档。
   - 支持 **完整契约轨（Studio-Track）**：游戏策划（GDD）/ PRD / 交互状态机 → 视觉规范与 Design Tokens → 屏幕地图延展 → 单页提示词与生图 → 无文字可复用组件拆解。
2. **`game-ui-asset-pipeline`（雪碧图切分、9-Slice 图集与六端导出）**
   - 支持 **单图免建项直出（Standalone CLI）** 与 **契约衔接模式（Contract Mode）**。
   - 自动连通域像素分离 / 纯色去底 → 语义重命名与去文字审查 → 9-Slice 保角拉伸校验 → 不旋转 RGBA 图集打包 → 导出 **Godot / Unity / Cocos / UrhoX（`urhox-libs/UI`）/ Web（CSS `border-image`）/ Generic** 确定性 JSON 清单。

---

## 30 秒安装（Claude / Antigravity / Codex）

### 方式一：跨平台安装器（推荐，支持 Copy 与实时热更新 Link/Junction）

```bash
# 安装到当前游戏工作区（同时覆盖 .agents/skills 与 .claude/skills）
python install.py --project /path/to/your-game --agent all

# 安装到本机全局（覆盖 Claude Code、Antigravity、Codex），使用软链 / Windows Junction 实时同步更新
python install.py --global --agent all --mode link

# 将整包作为 Antigravity 插件安装到 ~/.gemini/config/plugins/game-ui-design-workflow
python install.py --global --plugin-bundle --mode link
```

Windows PowerShell 与 macOS/Linux Shell 也可直接调用 `./install.ps1` 或 `./install.sh`（参数完全一致）；从 1.x 旧版升级时可追加 `--force --clean-legacy` 自动清理旧的 7 个拆分技能目录。

### 方式二：Open Agent Skills CLI（`npx skills`）

```bash
npx skills add dongfangliu/game-ui-design-workflow -g
```

### 方式三：Claude Code 原生插件市场

仓库内置 `.claude-plugin/plugin.json` 与 `.claude-plugin/marketplace.json`，可在 Claude Code 中直接添加并安装：
```text
/plugin marketplace add dongfangliu/game-ui-design-workflow
/plugin install game-ui-design-workflow@game-ui-design-workflow
```

---

## 快速使用示例

### 1. 快速单页原型探索（Fast-Track）
在任意 Agent 对话中直接输入：
```text
使用 game-ui-design，帮我为一款竖屏 9:16 赛博修仙肉鸽卡牌游戏快速探索一张主城首页原型视觉，走轻量探索轨，先不用写长篇 GDD。
```

### 2. 完整多页面立项交付（Studio-Track）
```text
使用 game-ui-design（完整契约轨），为一款横屏 16:9 国风卡牌 RPG 建立 UI 项目：
先梳理核心循环 GDD、P0 PRD 与交互状态机，确认后制定 style-contract 视觉规范、延展屏幕地图并逐页生成视觉与组件雪碧图。
```

### 3. 单张雪碧图免建项一键切图 + 图集 + 六端导出
```text
使用 game-ui-asset-pipeline，将这张无文字 UI 组件雪碧图切分为独立透明 PNG 并打包 ZIP，按 9-slice 规则生成图集，导出 Unity、UrhoX 和 Web/CSS 清单。
```

也可直接调用内置单命令 CLI：
```bash
python scripts/run_pipeline.py examples/factory-v2-shop/assets/sprites/shop-components-sheet.png \
  --output-dir .tmp/shop-bundle \
  --pack-id shop-ui \
  --mapping examples/factory-v2-shop/mappings/shop-components.yaml \
  --engines godot,unity,cocos,urhox,web,generic \
  --force
```

更多操作示例见 [多端技能调用指南](docs/SKILL_USAGE.zh-CN.md)。

---

## 仓库目录结构

```text
plugin.json                       # Antigravity 插件清单
.claude-plugin/                   # Claude Code 插件与市场清单
assets/logo.svg                   # 插件矢量图标
skills/
  game-ui-design/                 # 核心技能 1：设计体系、双轨工作流、生图与拆件
    SKILL.md
    agents/openai.yaml            # Codex UI 元数据
    scripts/                      # 内置 init_project.py & validate_project.py
    assets/templates/             # 内置 spec-kit/*.md & contracts/*.yaml
    assets/schemas/               # 内置 JSON Schemas
    references/                   # 7 份按需渐进加载的阶段规范手册
  game-ui-asset-pipeline/         # 核心技能 2：像素切图、9-Slice 图集与六端导出
    SKILL.md
    agents/openai.yaml
    scripts/                      # 内置 split / build_atlas / export / run_pipeline
    assets/config/                # 内置切图与导出参数配置
    references/                   # 9-slice 规则与六端导出字段手册
scripts/                          # 跨平台安装器、技能合规校验器及向后兼容 CLI 包装
evals/                            # 任务评测集 (evals.json) 与正负向触发评测集 (trigger-evals.json)
examples/                         # 完整基准验证案例（云阙列传、月宫列传、欧美卡通生存商店等）
tests/                            # 跨平台自动化单元测试套件
install.py / install.ps1 / install.sh
```

---

## 展示案例与文档

- [多端技能调用指南](docs/SKILL_USAGE.zh-CN.md)
- [多端与跨平台兼容性说明](docs/COMPATIBILITY.md)
- [云阙列传：国风卡牌 RPG 完整交付案例](examples/guofeng-card-rpg/README.md)
- [Factory v2 欧美卡通生存商店案例](examples/factory-v2-shop/README.md)
- [月宫列传与专项示例索引](examples/README.md)
- [视觉对比与效果演示](docs/DEMO.zh-CN.md)
- [Factory v2 架构说明](docs/GAME_UI_FACTORY_V2.zh-CN.md)
- [版本升级与契约迁移指南（含 1.x → 2.0）](docs/MIGRATION.md)

---

## 质量检查（Windows / macOS / Linux）

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/validate_skills.py
python scripts/validate_project.py examples/guofeng-card-rpg --strict
python scripts/validate_project.py examples/moon-palace-rpg --strict
python scripts/validate_project.py examples/factory-v2-shop --strict
```

GitHub Actions 在每次 Push 与 PR 时自动在 **Ubuntu** 与 **Windows** 双平台矩阵上运行上述全部检查。

## 项目来源与演进

本仓库由作者早期维护的四个独立游戏 UI 技能演进整合而来，并在 v2.0 升级为面向现代多 Agent 生态的自包含双技能架构。详见 [ORIGIN.md](ORIGIN.md)、[CHANGELOG.md](CHANGELOG.md) 与 [CONTRIBUTING.md](CONTRIBUTING.md)。
