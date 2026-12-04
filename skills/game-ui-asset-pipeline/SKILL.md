---
name: game-ui-asset-pipeline
description: >-
  游戏 UI 组件雪碧图切分、9-Slice 图集打包与多引擎交付流水线（Game UI Sprite Sheet Splitter, Atlas Packer & Multi-Engine Exporter）：将 UI 组件合图/雪碧图（透明底或纯色底）自动连通域切分为单元素透明 PNG 并打包 ZIP，执行语义重命名与去文字审查，校验九宫格（9-slice）边距，合并不旋转 RGBA 图集（Atlas PNG + JSON），并导出 Godot、Unity、Cocos、UrhoX（urhox-libs/UI）、Web/CSS 或 Generic 确定性 JSON 清单。既支持衔接 game-ui-design 的 specs/<id> 契约项目，也支持对单张现成雪碧图免建项一键直出。当用户提到切雪碧图、UI 切图、抠出按钮/图标单图、打 UI 图集（Atlas）、配置九宫格 9-slice / nine-patch、或导出 Unity/Godot/Cocos/UrhoX/Web UI 资源清单时必须使用本技能。SKIP when：用户尚无任何 UI 图且需要先从零做游戏策划/规范/界面生图（请先用 game-ui-design），或处理角色动作序列帧/骨骼动画（请用 sprite-gen / Spine / DragonBones）。
---

# 游戏 UI 切图、图集与多引擎交付管线（Game UI Asset Pipeline）

将组件雪碧图转化为**干净无文字的单元素透明 PNG、可下载 ZIP 包、不旋转 RGBA 图集（Atlas）以及面向六大目标平台的确定性 JSON 清单**。

## 路径约定（自包含执行）

本技能目录已内置全部图像处理、打包与导出脚本（依赖 `PyYAML` 与 `Pillow`）。始终以**本 `SKILL.md` 所在目录**（`<skill-dir>`）定位脚本：

- 一键直出流水线：[scripts/run_pipeline.py](scripts/run_pipeline.py)
- 雪碧图像素切分与 ZIP 打包：[scripts/split_sprite_sheet.py](scripts/split_sprite_sheet.py)
- 不旋转 RGBA 图集打包：[scripts/build_sprite_atlas.py](scripts/build_sprite_atlas.py)
- 六端清单导出器：[scripts/export_engine_manifest.py](scripts/export_engine_manifest.py)
- 规范参考：切图与无文字规则见 [references/slice-rules.md](references/slice-rules.md)；六端导出字段说明见 [references/engine-formats.md](references/engine-formats.md)

---

## 选择运行模式（双模式设计）

根据用户手头的输入形态选择最快路径，**不要为了切一张现成图片而强迫用户初始化全套策划文档**：

### 模式 A：单图免建项直出模式（Standalone CLI Mode）
适用于用户直接提供一张组件雪碧图（如 `ui-sheet.png`），希望快速切出独立透明 PNG、打成 Atlas 并拿到引擎 JSON（Godot / Unity / Cocos / UrhoX / Web / Generic）：

1. **前置检查源图**：确认图片元素互不粘连且**不含烘焙文字/编号/标尺**（若有文字，按 [references/slice-rules.md](references/slice-rules.md) 先重绘或修复抹除文字）。
2. **（推荐）先探测元素顺序并编写语义映射 YAML**：
   先试跑切图查看检测框顺序，再编写有序 `mapping.yaml` 为每个切片赋予 `semantic_name`、`component_id`、`category`、`state` 与 `slice`（如 `9-slice` 的 `[left, right, top, bottom]`）：
   ```yaml
   items:
     - semantic_name: shop-buy-button-normal
       component_id: shop-buy-button
       category: button
       state: normal
       slice: {type: 9-slice, margins: [36, 36, 28, 28]}
   ```
3. **单命令跑通全管线**：
   ```bash
   python "<skill-dir>/scripts/run_pipeline.py" "<source-sheet.png>" \
     --output-dir "<output-dir>" \
     --pack-id <pack-id> \
     --mapping "<mapping.yaml>" \
     --engines godot,unity,cocos,urhox,web,generic \
     --force
   ```
   一步产出：`items/*.png`、`items/sprite-manifest.yaml`、`packages/<pack-id>-png.zip`、`atlases/<pack-id>.png`、`atlases/<pack-id>.json`、`exports/<engine>/<pack-id>.json` 与汇总文件 `pipeline-summary.json`。

---

### 模式 B：Spec-Kit 契约衔接模式（Project Contract Mode）
适用于衔接 `game-ui-design` 创建的 `specs/<project-id>/` 项目，保持全链路契约可追踪与严格校验：

1. **雪碧图拆分与语义绑定**：
   ```bash
   python "<skill-dir>/scripts/split_sprite_sheet.py" "<project>/assets/sprites/<pack-id>-sheet.png" \
     --output-dir "<project>/assets/sprites/<pack-id>/items" \
     --zip "<project>/packages/<pack-id>-png.zip" \
     --mapping "<project>/mappings/<pack-id>.yaml" \
     --mode auto --force
   ```
   将切图结果与人工验收状态写入 `<project>/contracts/sprite-contract.yaml`（确认无文字、无裁断、无白边后设 `review.complete: true`、`review.text_free: true`、`status: approved`），并在 `asset-manifest.yaml` 登记 `sprite-sheet` 与 `package`。

2. **打包不旋转 RGBA 图集**：
   核对 `<project>/contracts/atlas-contract.yaml`（默认 `allow_rotation: false`, `power_of_two: true`, `padding: 2`），执行：
   ```bash
   python "<skill-dir>/scripts/build_sprite_atlas.py" "<project>" --force
   ```

3. **导出目标引擎 JSON 清单**：
   在 `<project>/contracts/export-contract.yaml` 配置所需 `targets`（支持 `godot`、`unity`、`cocos`、`urhox`、`web`、`generic`），执行：
   ```bash
   python "<skill-dir>/scripts/export_engine_manifest.py" "<project>" --force
   ```

---

## 切图阈值调优速查

当自动连通域检测结果不理想时，通过以下参数精准修正（切勿将粘连或裁断的错误切片直接标记为批准）：

| 现象 | 调优参数 | 原因说明 |
|---|---|---|
| 单个组件内部镂空/高光被拆碎成多块 | `--connect-gap 6`（调大膨胀桥接半径） | 将邻近像素团合并为同一连通域 |
| 相邻两个独立图标被粘成一张图 | `--connect-gap 0`（若仍粘连则需重新生成留白雪碧图） | 关闭邻域膨胀桥接 |
| 纯色背景边缘残留白边/色晕 | `--mode background --background-tolerance 28` | 提高边缘采样背景色容差 |
| 浅色/半透明描边被误抠空 | `--background-tolerance 10 --alpha-threshold 4` | 降低背景容差与 Alpha 截断阈值 |
| 极小状态点或装饰星芒被当作噪点丢弃 | `--min-area 16` | 降低最小连通像素面积过滤阈值 |
| 外发光柔和边缘被紧贴裁断 | `--padding 8` | 增加裁切框四周安全透明留白 |

---

## 人工验收与交付红线

在向用户交付最终 ZIP 包、Atlas 与引擎 JSON 前，逐项核实：
1. **一图一物**：每个 PNG 仅含单一完整元素，无相邻阴影串扰、无边缘硬裁断、无纯色矩形底残留。
2. **绝对无字**：不含任何烘焙文案、数字、占位符或水印（`text_free: true`）。
3. **9-Slice 可拉伸**：所有 `9-slice` 组件四角完整落在保角区内，中心留有合法拉伸空间（`left + right < width` 且 `top + bottom < height`）。
4. **跨平台路径纯净**：所有 JSON/YAML 清单内的相对路径均为 POSIX 正斜杠（`/`），且明确告知用户交付物为确定性 JSON 清单（非引擎私有二进制/GUID 资产）。
