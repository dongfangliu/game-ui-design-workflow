# 六大导出目标格式规范（Engine & Platform Handoff Formats）

`export_engine_manifest.py` 与 `run_pipeline.py` 生成确定性、全平台统一 POSIX 正斜杠路径（`/`）的 JSON 交付清单。参数默认值见 [assets/config/export-params.yaml](../assets/config/export-params.yaml)。

> **边界声明**：内置导出器产出确定性 JSON 元数据清单，供游戏工程导入脚本或运行时 UI 库直接读取；不直接伪造引擎私有的二进制/GUID 工程文件（如 Unity `.meta`、Godot `.tres`/`.tscn`、Cocos `.plist`）。

## 1. `urhox`（面向 UrhoX `urhox-libs/UI`）
专为 UrhoX 声明式 Yoga + NanoVG UI 系统定制：
- 自动遵循 UrhoX 资源路径规则（ResourceCache 根目录起算，自动剥离前导 `assets/` 前缀生成 `resource_path`）。
- 结构示例：
  ```json
  {
    "schema_version": 1,
    "engine": "urhox",
    "atlas_id": "shop-ui",
    "atlas_size": [1024, 512],
    "texture": "assets/atlases/shop-ui.png",
    "resource_path": "atlases/shop-ui.png",
    "ui_library": "urhox-libs/UI",
    "sprites": {
      "shop-buy-button-normal": {
        "resource_path": "atlases/shop-ui.png",
        "rect": [2, 2, 240, 84],
        "size": [240, 84],
        "pivot": [0.5, 0.5],
        "slice": {
          "type": "9-slice",
          "margins": { "left": 36, "right": 36, "top": 28, "bottom": 28 }
        },
        "component_id": "shop-buy-button",
        "state": "normal"
      }
    }
  }
  ```

## 2. `unity`（面向 Unity Sprite Multiple）
- `spriteMode: "Multiple"`，每个切片含 `name`、`rect: [x, y, w, h]`、`pivot: [0.5, 0.5]`、`border: [left, right, top, bottom]` 与 `pixelsPerUnit: 100`，可直接由 Editor `TextureImporter` 脚本批量写入 `spritesheet`。

## 3. `godot`（面向 Godot `AtlasTexture` / `NinePatchRect`）
- `resources[name]` 包含 `texture`、`region: [x, y, w, h]`、`patch_margins: [left, right, top, bottom]`、`component_id` 与 `state`。

## 4. `cocos`（面向 Cocos Creator `SpriteFrame`）
- `frames[name]` 包含 `rect: {x, y, width, height}`、`offset: {x: 0, y: 0}`、`originalSize: {width, height}` 与 `capInsets: [left, right, top, bottom]`。

## 5. `web`（面向 Web / H5 / CSS 游戏 HUD 与原型）
- 为每个切片预计算精确像素级 `css` 对象：
  - 普通与平铺组件：`width`、`height`、`backgroundImage`、`backgroundPosition`、`backgroundSize`、`backgroundRepeat`
  - `9-slice` 组件：自动将 `[left, right, top, bottom]` 换算为标准 CSS 顺序 `borderImageSlice: "<top> <right> <bottom> <left> fill"` 与 `borderImageWidth`。

## 6. `generic`（通用引擎无关格式）
- 保留原始 `sprites` 映射表（含 `region`、`pivot`、`rotated: false`、`source_path` 与 `slice`），适合自研引擎或跨工具二次转换。
