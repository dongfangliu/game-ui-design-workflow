# 组件语义命名规范（Semantic Naming Conventions）

全仓库与所有契约统一使用**小写 `kebab-case`**（连字符分隔），禁止使用 `button1.png`、`切图_02.png` 或自动检测临时序号 `element-001.png` 作为最终批准交付名。

## 标准命名格式

```text
<scope>-<component>[-<variant>]-<state>.png
```

### 字段释义
- **`scope`**：所属页面或全局域，如 `global`、`home`、`shop`、`battle`、`inventory`。
- **`component`**：核心语义职责，如 `buy-button`、`primary-button`、`category-tab`、`product-card`、`currency-coin`。
- **`variant`**（可选）：层级、稀有度或材质变体，如 `gold`、`ssr`、`compact`；无变体时省略。
- **`state`**：交互或业务状态，统一词汇表：`default`、`normal`、`hover`、`pressed`、`active`、`inactive`、`selected`、`disabled`、`locked`、`claimed`。

## 命名示例

```text
global-currency-jade-default.png
home-primary-button-normal.png
home-primary-button-pressed.png
home-primary-button-disabled.png
shop-category-tab-active.png
shop-category-tab-inactive.png
shop-product-card-ssr-default.png
```

## 一致性约束

1. 同一组件的不同交互态必须共享同一个 `component_id`（例如 `shop-buy-button`），仅通过末尾 `<state>` 区分。
2. 雪碧图自动连通域切分产生的临时文件名（如 `shop-001.png`）仅作为识别中间态；必须通过有序 `mappings/<pack-id>.yaml` 绑定为语义文件名后，方可将 `sprite-contract.yaml` 标记为 `approved`。
3. 严禁混用下划线 `_` 或驼峰命名，确保与 `project_id`、`screen_id`、`component_id` 正则 `^[a-z0-9]+(?:-[a-z0-9]+)*$` 完全一致。
