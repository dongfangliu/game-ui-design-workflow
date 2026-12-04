# 阶段 3：屏幕地图与玩家旅程延展（Screen Extension）

从核心玩法循环与玩家真实旅程推导必需页面，输出结构化 `contracts/screen-contract.yaml` 与 `plan.md` 生成路线，拒绝无差别堆砌“大而全”的模板系统。

需要做全品类查漏补缺审计时，按需阅读同目录下的 [screen-taxonomy.md](screen-taxonomy.md)；常规项目延展无需全量载入。

## 延展方法

1. **闭合核心循环**：先画出「首次进入 → 主界面大厅 → 战前准备/编队 → 核心对局 HUD → 结算奖励 → 角色/装备成长 → 回到大厅或下一局」的闭环，识别当前缺失的断点页面。
2. **合并低频孤岛**：若某个功能只有单一低频动作（如兑换码、简单公告），优先合并进设置页或活动中心弹窗，避免大厅堆满次级图标。大厅一级常驻入口控制在核心高频动作内。
3. **划分三级优先级**：
   - `must-have`：跑通核心循环或首版可玩交付必不可少的屏幕
   - `genre-specific`：品类深度专属界面（如卡牌构筑、SLG 沙盘编队、射击改枪台）
   - `optional`：长线留存、社交炫耀或商业化扩展界面（如通行证、皮肤衣橱、赛季排行）
4. **按依赖与复用度排期（写入 `plan.md`）**：
   - **第 1 批（基准锚点页）**：主界面 `home` 或核心玩法准备页，用于锚定全局视觉语言与公共顶栏/底栏。
   - **第 2 批（高复用核心系统页）**：背包、编队/角色、商城、战斗 HUD 与结算页，最大化验证卡片、列表、货币栏与主次按钮组件复用。
   - **第 3 批（运营与外围页）**：抽卡、活动中心、设置等。

## `contracts/screen-contract.yaml` 必填契约字段

每个屏幕条目必须包含：

- `id`：稳定小写 `kebab-case`（如 `home`、`battle-hud`、`shop`）
- `priority`：`must-have` | `genre-specific` | `optional`
- `status`：`planned` | `draft` | `approved` | `stale`
- `purpose`：本页解决的玩家核心目标（一句话）
- `entry_points`：上游入口页面或触发条件列表
- `primary_actions`：首屏 3 秒内必须被识别的 1–3 个核心操作
- `dependencies`：前置系统或数据依赖
- `layout`：顶栏、主内容区、底栏、悬浮层的分区职责
- `components`：引用的跨页公共组件与本页专属组件列表
- `states`：需覆盖的关键界面态（如 `default`、`loading`、`empty`、`locked`、`claimable`、`insufficient-currency`、`network-error`）
- `output`：预留 `brief`、`prompt`、`image` 路径映射

## 质量自检

- 没有任何页面是“无入口”或“无返回/下一步出口”的死胡同。
- 商城、抽卡等商业化界面明确预留价格、货币余额、规则/概率说明与确认态区域。
- HUD 类界面明确标注核心操作区与视野禁遮挡区。
- 在批量生成多张页面视觉前，先向用户展示屏幕清单与生成批次并确认范围。
