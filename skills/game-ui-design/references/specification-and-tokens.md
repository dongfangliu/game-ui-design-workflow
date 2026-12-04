# 阶段 2：视觉规范与 Design Tokens（Specification & Tokens）

将抽象的风格参考图或关键词转化为可被页面提示词、组件拆解和前端/客户端开发共同消费的结构化契约 `contracts/style-contract.yaml`。

## 单一事实来源与三层 Token 结构

`contracts/style-contract.yaml` 是全局视觉与设计 Token 的唯一来源（结构参考内置 `assets/schemas/ui-token.schema.json`），禁止建立与之冲突的平行 Token 文件：

1. **原始基础层（Primitives）**：`platform`、`visual`、`colors`、`typography`、`geometry`、`effects`
2. **语义别名层（Semantic Tokens）**：`tokens.color`、`tokens.spacing`、`tokens.radius`、`tokens.motion`（一律使用小写 `kebab-case`，例如 `action-primary`、`surface-card`）
3. **组件绑定层（Component Bindings）**：下游 `component-contract.yaml` 中的 `style_dependencies` 引用上述语义名

> 术语区分：设计变量统一称 **Design Token**；API 密钥或登录态一律称**凭据（Credentials）**，避免检索混淆。

## 必填规范维度

### 1. 平台、安全区与布局骨架（`platform`）
- 目标设备（手游竖屏 `9:16` 如 `[1080, 1920]`、手游横屏 `16:9` 如 `[1920, 1080]`、PC/主机 `16:9` 或宽屏）
- 顶/右/底/左安全边距（刘海屏、灵动岛、手势横条、手柄边缘安全区）
- 顶部资源栏、中心主视觉/交互舞台、底部导航栏与悬浮活动入口的空间配比

### 2. 视觉母题与光影材质（`visual` & `effects`）
- 明确主题（如水墨鎏金国风、战术硬边机甲、美式厚涂卡通）、情绪关键词与信息密度等级
- **统一主光源方向**（如左上 45° 受光）、高光锐度、投影偏移与模糊规则，防止后续生图各页面光向打架
- 参考图抽象原则：只提取色相比例、材质肌理、圆角/描边规律与排版密度，严禁复刻受版权保护的角色立绘、商业 Logo 或原图构图，并在 `research.md` 记录拆解结论

### 3. 色彩体系（`colors` & `tokens.color`）
- 必须填写明确的 `#RRGGBB` / `#RRGGBBAA` 色值，不得只写“高级暗金”等模糊形容词
- 覆盖 `primary`、`secondary`、`accent`、`background`、`surface`、`text_primary`、`text_secondary`、`warning`、`reward`、`disabled` 及稀有度色阶（N/R/SR/SSR/UR）
- 确保主操作按钮与背景、正文/数字与容器底板具备足够明度对比度

### 4. 字体与生图排字策略（`typography`）
- 标题、模块小标、正文、货币数值、按钮文案的字号层级、字重、描边与投影规则
- **中文生图容错策略**：AI 图像模型渲染小字号中文易产生乱码。原型探索允许短词验证层级；正式交付底板与组件素材优先采用**无文字留白底板 + 客户端运行时排字**策略

### 5. 几何尺度与交互态（`geometry`）
- 按钮、小组件、卡片、大弹窗的分级圆角半径与描边粗细
- 最小触控热区（移动端交互热区建议 ≥ 44×44 pt / 88×88 px）
- 统一组件状态集：`default`/`normal`、`hover`、`pressed`、`selected`/`active`、`disabled`、`locked`、`claimed`；同一组件状态在全局只保留一套视觉定义

## 变更控制

- 初次探索（如轻量探索轨切换多套画风对比）时，`style-contract.yaml` 可保持 `status: draft`。
- 用户选定视觉方向后，将 `status` 设为 `approved`。
- 若中途修改已批准的 `style-contract.yaml`，必须将下游受影响的已生成页面与组件在 `asset-manifest.yaml` 中标记为 `status: stale`，提示重新生成而非静默混用旧风格。
