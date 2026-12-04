---
name: game-ui-design
description: >-
  游戏 UI 全链路设计与视觉生成工作流（Game UI Design System & Visual Workflow）：覆盖游戏策划方案（GDD）、产品需求（PRD）、UI 交互状态机、视觉规范与 Design Tokens、屏幕地图延展、单页界面提示词与生图（大厅/商城/背包/编队/抽卡/战斗 HUD/结算等）、以及可复用透明 UI 组件与无文字雪碧图拆解。支持“快速单页原型探索”与“完整多页契约交付”双轨模式。当用户想要设计游戏界面、制定游戏 UI 规范、切换画风（国风/二次元/科幻/美式卡通/像素等）、规划游戏页面体系、生成游戏 UI 视觉稿或将界面拆解为独立组件素材时必须使用本技能。SKIP when：纯网页/SaaS 前端开发（非游戏 UI）、仅编写游戏引擎逻辑代码且无需视觉/规范设计、2D 角色骨骼或序列帧动画生成（如 Spine/DragonBones/sprite-gen）、或已有现成组件雪碧图仅需像素切分与图集导出（请改用 game-ui-asset-pipeline）。
---

# 游戏 UI 设计与视觉生成工作流（Game UI Design）

将模糊的游戏创意或风格参考图转化为**结构化、可复现、跨页面风格统一**的游戏 UI 设计文档、契约、界面视觉稿与组件素材。所有项目事实落盘到目标工作区的 `specs/<project-id>/` 中，避免依赖易失的对话上下文。

## 路径约定（自包含执行）

本技能目录内已完整内置脚本、模板、Schema 与阶段手册。执行命令时，始终以**本 `SKILL.md` 所在目录**（记作 `<skill-dir>`）定位脚本，以用户当前项目根目录（记作 `<workspace>`）存放产出（Windows 下用 `python`，macOS/Linux 下可用 `python3` 或 `python`）：

- 初始化脚本：[scripts/init_project.py](scripts/init_project.py)
- 项目校验脚本：[scripts/validate_project.py](scripts/validate_project.py)
- 内置模板与 Schema：`assets/templates/spec-kit/`、`assets/templates/contracts/`、`assets/schemas/`

---

## 第一步：选择工作流轨道（自适应双轨机制）

根据用户诉求的轻重缓急选择匹配轨道，既不让快速脑暴陷入繁琐文档，也不让大型多页项目因缺乏契约而风格失控：

| 轨道模式 | 适用场景 | 启动与门禁规则 |
|---|---|---|
| **轻量探索轨（Fast-Track）** | 用户说“先出一张首页概念看看”、“试试国风/赛博画风对比”、单页面原型验证或快速风格定调 | 执行 `init_project.py <project-id> --workspace "<workspace>" --track fast`；仅需填写最小 `spec.md`、`style-contract.yaml` 与目标页 `screen-contract.yaml` 即可直接生图探索，无需先写满 GDD/PRD/Interaction 三份长文档。待用户决定批量延展多页或拆解组件定稿时，再平滑补齐契约。 |
| **完整契约轨（Studio-Track）** | 从零立项多页面体系、团队协作交付、或明确要求“先做策划/PRD/交互再生图” | 执行 `init_project.py <project-id> --workspace "<workspace>" --track studio`；按「策划三文档 → 视觉规范 → 屏幕地图 → 逐页生图 → 组件拆解」推进，关键节点停顿请用户确认。 |
| **单阶段直达（Targeted Stage）** | 已有 `specs/<project-id>/`，仅需修改规范、新增页面、重绘某页或拆解已批准页面 | 直接读取现有 `contracts/` 契约并跳转对应阶段手册，不重复执行已完成前置步骤。 |

---

## 阶段路由与渐进式披露手册

**按需读取对应阶段的参考手册**，不要一次性将无关手册全部载入上下文：

1. **策划 · PRD · 交互逻辑（Studio-Track 第 1 步）** → 阅读 [references/product-design.md](references/product-design.md)
   - 产出：`gdd.md`、`prd.md`、`interaction.md`（及 `spec.md` 摘要）。
   - 门禁原因：没有闭合的核心循环与异常态定义，生图极易遗漏关键货币栏、返回入口或购买确认态。
2. **视觉规范与 Design Tokens** → 阅读 [references/specification-and-tokens.md](references/specification-and-tokens.md)
   - 产出：`research.md`（参考图拆解，严禁抄袭受保护角色/商标）与 `contracts/style-contract.yaml`（唯一视觉与 Token 事实源）。
   - 门禁原因：先锁定精确 `#RRGGBB` 色值、材质词汇、统一主光方向与圆角等级，防止每张页面变成不同画风。
3. **屏幕地图与玩家旅程延展** → 阅读 [references/screen-extension.md](references/screen-extension.md)（全品类查漏审计时按需查阅 [references/screen-taxonomy.md](references/screen-taxonomy.md)）
   - 产出：`plan.md`（按依赖与组件复用度分批）与 `contracts/screen-contract.yaml`。
   - 门禁原因：在消耗生图配额批量渲染前，先与用户对齐页面范围与 `must-have` 优先级。
4. **单页提示词与视觉生图** → 阅读 [references/page-generation.md](references/page-generation.md)
   - 产出：`prompts/pages/<screen-id>.md`、`assets/pages/<screen-id>-v<N>.png`（工具可用时）与 `contracts/asset-manifest.yaml` 记录。
   - 核心原则：**一次只精做一页**（优先完成基准锚点页如 `home` 并获批，再延展其余页面）。
5. **组件拆解与无文字雪碧图生成** → 阅读 [references/component-breakdown.md](references/component-breakdown.md) 与 [references/naming-conventions.md](references/naming-conventions.md)
   - 产出：`contracts/component-contract.yaml`、`prompts/components/*.md`、以及无文字高隔离度雪碧图 `assets/sprites/<pack-id>-sheet.png`（或单组件透明 PNG）。
   - 下游衔接：雪碧图生成后，调用兄弟技能 `game-ui-asset-pipeline` 完成像素级切图、ZIP 打包、9-Slice 校验、Atlas 图集与引擎 JSON 导出。

---

## 跨端交互与工具适配准则（Claude / Antigravity / Codex）

### 1. 原生结构化门禁交互（告别复制口令）
到达阶段检查点（如策划定稿、画风选型、屏幕范围确认、页面验收）时：
- 简明列出**本步变更文件链接**、**核心设计决策摘要**与**待确认检查项**。
- 优先调用当前 Agent 环境的原生交互提问工具（如 Claude Code 的 `AskUserQuestion`、Antigravity 的 `ask_question` 等）提供清晰选项（如“批准并进入下一步”、“调整配色/布局”、“切换至快速探索轨”）；若当前环境无提问工具，则给出简短的 1–3 个数字选项等待用户回复。
- 存在待确认门禁时**必须停下等待用户真实反馈**，不要在同一轮把后续批量生图或拆件一次性跑完。

### 2. 多端生图工具自动探测与诚实降级
需要生成页面视觉或组件雪碧图时：
1. 检查当前会话是否具备图像生成工具（如 MCP 的 `generate_image` / `edit_image`、Antigravity 的 `image-generator` 子代理或工作区配置的生图脚本）。
2. **工具可用时**：按契约比例调用生图，将产物保存至 `specs/<project-id>/assets/...`，读取**真实图片像素尺寸与透明通道**写入 `contracts/asset-manifest.yaml`。若 AI 生成的小字号中文出现乱码，不得标记为 `approved`，应重新生成无文字干净底板并标注客户端后期排字。
3. **工具不可用时**：落盘完整可复现的正反向提示词文件，将 `asset-manifest.yaml` 中对应资产标记为 `status: pending-generation`、`approved: false`。**严禁用纯色矩形或简陋占位图伪造已生成资产**。

### 3. 契约一致性与版本演化
- `contracts/` 内所有路径统一使用 POSIX 正斜杠（如 `assets/pages/home-v1.png`），所有 ID 遵守小写 `kebab-case`（`^[a-z0-9]+(?:-[a-z0-9]+)*$`）。
- 不直接覆盖已获批（`approved: true`）的历史图像资产；迭代视觉时递增版本号（如 `home-v2.png`），若修改了上游 `style-contract.yaml`，将下游受影响资产置为 `status: stale`。

---

## 初始化与质量校验命令

### 初始化新项目
```bash
# 完整契约轨（默认）
python "<skill-dir>/scripts/init_project.py" <project-id> --workspace "<workspace>"

# 轻量探索轨（快速单页/画风原型）
python "<skill-dir>/scripts/init_project.py" <project-id> --workspace "<workspace>" --track fast
```

### 运行契约与资产真实性校验
每次更新契约或登记图像资产后，必须运行内置校验脚本（检查跨文件 ID 引用、PNG 真实宽高与 Alpha 通道、SVG 视口、9-Slice 可拉伸中心及状态合法性）：

```bash
# 阶段推进期常规校验
python "<skill-dir>/scripts/validate_project.py" "<workspace>/specs/<project-id>"

# 最终交付前严格校验（将未填完的草稿项与警告视为错误）
python "<skill-dir>/scripts/validate_project.py" "<workspace>/specs/<project-id>" --strict
```

修复全部 `ERROR` 后方可向用户交付当前阶段成果。
