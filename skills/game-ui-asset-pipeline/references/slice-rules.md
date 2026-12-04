# 切图方式、去文字审查与 9-Slice 规范（Slice & Text-Free Rules）

默认切图规则见本技能内置配置 [assets/config/slice-rules.yaml](../assets/config/slice-rules.yaml)。

## 1. 四类标准切图策略（`slice.type`）

| 策略 | 适用组件类别 | 说明 |
|---|---|---|
| `9-slice` | `button`、`frame`、`popup`、`panel`、`control`、`container`、`progress` | 九宫格保角拉伸，四角与外描边固定，仅拉伸十字中心区域 |
| `full` | `card`、`badge`、`character`、`npc`、`background`、`decoration` | 完整原比例渲染，不做局部九宫格变形 |
| `1:1` | `icon`、`currency` | 等比方形或固定像素图标，无拉伸边距 |
| `tile` | `texture` | 无缝二方/四方连续平铺纹理 |

## 2. 9-Slice 边距格式与合法性约束

在 `mappings/<pack-id>.yaml`、`component-contract.yaml` 或 `sprite-contract.yaml` 中统一使用 **`[left, right, top, bottom]`** 像素整数数组：

```yaml
slice:
  type: 9-slice
  margins: [36, 36, 28, 28]
```

**硬性数学与视觉要求**：
1. 四个值均为非负整数，且满足 `left + right < sprite_width`、`top + bottom < sprite_height`（否则中心无可拉伸像素，校验脚本会直接报错）。
2. 圆角弧度、金属铆钉、角花雕刻、外发光和底部立体厚度（bevel/shadow overhang）必须完全包裹在 `left / right / top / bottom` 保角区内，中心拉伸带纹理需水平/垂直均匀。
3. 内置工具只保存并校验 `margins`，不从像素自动猜测九宫格线；交付前需结合实际最小/最大目标尺寸人工核对。

## 3. 无文字铁律（`text_policy: remove-all`）

游戏运行时按钮文案、货币数字、多语言标签均由引擎字体系统动态渲染，**切片 PNG 内绝不能残留烘焙文字**：
- 若输入雪碧图含标题、按钮字、数字角标、尺寸标注线或水印：
  1. 优先退回重新生成干净的无文字组件雪碧图；
  2. 无法重生时，必须先用图像编辑/修复工具（如 `edit_image` 或蒙版纹理修复）抹除文字并补齐底板肌理，严禁直接挖出透明窟窿或留下涂抹色块。
- 只有确认全部切片无文字残影后，才能将 `sprite-contract.yaml` 中的 `review.text_free` 设为 `true`。
