# 阶段 4：单页视觉设计与生图执行（Page Generation）

每次专注打磨**单个屏幕**（`screen-id`），严格继承 `contracts/style-contract.yaml` 的色彩、材质、光向与圆角规则，杜绝连续页面出现风格漂移。

## 前置检查

1. **轨道校验**：
   - **完整契约轨（Studio-Track）**：确认 `gdd.md`、`prd.md`、`interaction.md` 的状态均为 `approved`（否则先完成产品设计门禁或经用户同意切换至轻量探索轨）。
   - **轻量探索轨（Fast-Track）**：确认 `quickstart.md` 已标注 `- track: fast`，且 `style-contract.yaml` 与 `screen-contract.yaml` 已填入目标页面的最小必要定义。
2. **基准页对齐**：若项目中已有 `approved: true` 的基准页（如 `home`），读取其提示词与视觉稿，在本次生图中复用相同的顶栏货币区、底栏导航质感与光源角度。

## 提示词文档规范（`prompts/pages/<screen-id>.md`）

无论当前环境是否具备生图工具，都必须先落盘可复现的结构化提示词文件：

```markdown
# <页面中文名> (<screen-id>)

## 页面定位
## 视觉约束（继承自 style-contract）
## 布局与组件分区（顶栏 / 主舞台 / 底栏 / 悬浮层）
## 关键状态说明
## 图像生成提示词（Positive Prompt）
## 反向限制（Negative Constraints）
## 验收记录
```

### 正向提示词必填要素
- 游戏品类、目标平台、画幅比例（如 `9:16 vertical mobile game UI` 或 `16:9 widescreen game HUD`）与参考分辨率
- 顶/中/底/悬浮分区的明确空间占比与主操作焦点（如右下角高对比度主出击按钮）
- 从 `style-contract.yaml` 注入的精确色相搭配、材质词汇（如磨砂黑曜石、錾刻青铜描边）、统一光源方向、圆角与描边厚度
- 中文/文字处理策略：探索期可用极简大字号短词验证层级；正式交付底板要求按钮与标签留出干净排版区，避免密集小字乱码

### 反向限制必填要素
- 乱码文字（gibberish text, garbled Chinese characters）、水印、签名、第三方商业游戏 Logo 与受版权保护角色
- 控件透视扭曲、按钮粘连、核心交互区被特效遮挡、光向冲突、超出契约的杂乱荧光色

## 多端生图执行与安全降级

按当前运行环境的可用能力自动适配（Claude Code / Antigravity / Codex）：

1. **探测并调用可用生图能力**：
   - 若环境挂载了图像生成 MCP 工具（如 `generate_image` / `edit_image` 等）或内置图像子代理（如 Antigravity 的 `image-generator`），优先传入完整提示词与最接近目标画幅的比例生成图像。
   - 若存在已批准基准页且工具支持参考图引导（image-to-image / style reference），可将基准页作为风格参考输入以强化跨页一致性。
2. **文件落盘与真实元数据登记**：
   - 将生成的图片保存为 `assets/pages/<screen-id>-v<版本号>.png`（路径在 YAML/JSON 中一律使用 POSIX 正斜杠 `/`）。
   - 读取实际输出像素宽高（不可把目标尺寸直接冒充实际尺寸），登记到 `contracts/asset-manifest.yaml`（`kind: page`, `status: generated`, `approved: false`）。
3. **无生图工具时的诚实降级（严禁伪造文件）**：
   - 当环境无任何生图工具可用时，**绝对不要用纯色块或脚本拼凑假页面图冒充视觉稿**。
   - 保留完整的 `prompts/pages/<screen-id>.md`，在 `asset-manifest.yaml` 中将条目设为 `status: pending-generation`、`approved: false`，告知用户可直接将该提示词用于外部生图工具或挂载生图插件后继续。

## 页面验收标准

向用户展示生成的页面图（或提示词摘要），检查：
- 核心主操作是否在 3 秒内清晰可辨，安全区与导航是否合理
- 色彩、材质、光向、圆角是否与 `style-contract.yaml` 及基准页一致
- 是否存在影响交付的乱码文字或遮挡问题

用户确认通过后，再将 `asset-manifest.yaml` 中该页更新为 `status: approved`、`approved: true`，并同步更新 `screen-contract.yaml` 状态。未经批准的页面不得进入组件拆解阶段。
