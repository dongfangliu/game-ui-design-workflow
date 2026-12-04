# 阶段 5：UI 组件拆解与无文字雪碧图生成（Component Breakdown）

将**已批准（`approved: true`）**的页面视觉拆解为可复用、无文字、边缘干净的独立组件资产或标准组件雪碧图，为后续 `game-ui-asset-pipeline` 的切图、9-Slice 与图集导出提供标准输入。

组件语义命名细则见同目录 [naming-conventions.md](naming-conventions.md)。

## 前置门禁

- 源页面在 `contracts/asset-manifest.yaml` 中必须为 `approved: true`（若用户在轻量探索轨刚生成了原型页，需先确认批准该页面，并补齐基础 `component-contract.yaml`）。
- 同步读取 `contracts/style-contract.yaml`、`contracts/screen-contract.yaml` 与 `contracts/component-contract.yaml`。

## 组件分类与默认规范

| 类别 (`category`) | 典型元素 | 背景要求 | 默认切图策略 (`slice.type`) |
|---|---|---|---|
| `background` | 完整无控件场景底图 | 不透明，无 UI 控件/文字/前景角色遮挡 | `full` |
| `button` / `control` | 主按钮、次按钮、返回、页签、开关 | 透明通道（RGBA），**严禁烘焙文字** | `9-slice` 或 `full` |
| `panel` / `frame` / `popup` / `container` | 弹窗底板、列表框、货币槽、对话框 | 透明通道，留出干净内容排版区 | `9-slice` |
| `progress` | 血条、经验条、加载进度槽与填充条 | 透明通道，底槽与填充层分离 | `9-slice` |
| `card` / `badge` | 商品卡底板、稀有度角标、头像框 | 透明通道，无固定业务文案 | `full` |
| `icon` / `currency` | 金币、体力、宝石、系统功能图标 | 透明通道，统一透视视角与描边，小尺寸可辨识 | `1:1` |
| `character` / `npc` | 看板娘、商人立绘、头像 | 透明通道，轮廓完整无裁切，原创无侵权 | `full` |
| `decoration` / `texture` | 云纹角花、光效丝带、可平铺底纹 | 透明通道（可平铺纹理除外），无矩形黑底/白底残留 | `full` / `tile` |

## 两种资产产出路径

根据项目规模与当前生图工具特性选择其一：

### 路径 A：标准组件雪碧图模式（推荐用于批量切图与图集管线）
先生成一张**高隔离度组件合图（Sprite Sheet）**，随后交接给 `game-ui-asset-pipeline` 自动像素切分、打包 ZIP 与导出引擎图集：
1. **排版铁律**：所有组件完整独立、彼此留出充足间距（≥16px），严禁重叠或阴影跨界粘连。
2. **纯净背景**：使用透明背景（RGBA）或高对比度单一纯色背景（便于边缘采样抠图）。
3. **零文字零标尺**：**禁止出现任何标题、按钮文案、数字编号、辅助网格线、指示箭头或水印**（`text_policy: remove-all`）。
4. **状态对齐**：同一组件的 `normal` / `hover` / `pressed` / `disabled` 按固定顺序排列，保持外轮廓尺寸一致。
5. 提示词保存至 `prompts/components/<pack-id>-sheet.md`，雪碧图保存至 `assets/sprites/<pack-id>-sheet.png`，并在 `asset-manifest.yaml` 登记 `kind: sprite-sheet`。

### 路径 B：单组件逐一生图模式（适合高精度大尺寸独立素材）
为每个组件单独编写 `prompts/components/<component-id>.md`，逐个调用生图工具输出 `assets/components/<component-id>-<state>-v<版本号>.png`，并在 `asset-manifest.yaml` 中逐条登记 `kind: component`。

## 9-Slice 预声明与交接

- 对 `button`、`panel`、`frame`、`popup`、`progress` 等可拉伸容器，在 `contracts/component-contract.yaml` 中填写 `slice: { type: 9-slice, margins: [left, right, top, bottom] }`，确保 `left + right < target_width` 且 `top + bottom < target_height`，四角雕花与圆角完全落在保角区内。
- 完成雪碧图或组件生成后，指引调用 `game-ui-asset-pipeline` 执行像素级拆分、无文字核验、图集打包与 Godot / Unity / Cocos / UrhoX / Web 清单导出。
