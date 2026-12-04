# 游戏 UI 多端技能调用指南（Claude / Antigravity / Codex）

本文说明如何在 **Claude Code**、**Antigravity** 与 **Codex** 中安装、触发和组合本仓库的两个自包含核心技能。

## 1. 技能职责速览

| 技能名称 | 核心覆盖范围 | 何时触发 |
|---|---|---|
| `game-ui-design` | GDD / PRD / UI 交互状态机、视觉规范与 Design Tokens、屏幕地图延展、单页提示词与生图、可复用组件与无文字雪碧图拆解 | 从想法或参考图做游戏 UI 规范、画风探索、界面生成或组件拆解方案 |
| `game-ui-asset-pipeline` | 连通域切图 / 纯色去底、单元素透明 PNG + ZIP、语义命名映射、9-Slice 校验、不旋转 RGBA 图集打包、Godot/Unity/Cocos/UrhoX/Web/Generic 清单导出 | 手头已有组件雪碧图（或刚由上游拆解生成），需要像素级切分、打图集和导出引擎 JSON |

---

## 2. 安装方式

### 安装到游戏工程（团队共享）
```bash
python install.py --project /path/to/your-game --agent all
```
将在目标工程创建 `.agents/skills/`（供 Antigravity 与 Codex 识别）和 `.claude/skills/`（供 Claude Code 识别），并完整拷入内置脚本与模板。

### 安装到本机全局（个人跨项目复用）
```bash
# 推荐开发期使用 --mode link（Windows 自动创建 NTFS Junction，macOS/Linux 创建软链）
python install.py --global --agent all --mode link

# 或作为单个 Antigravity 插件包安装（支持在 Customizations 面板一键开关）
python install.py --global --plugin-bundle --mode link
```

如果此前安装过本仓库 1.x 的 8 个拆分技能，首次升级请加 `--force --clean-legacy` 自动移除旧目录。

---

## 3. 场景化调用模板

现代 Agent 支持自动意图触发，也支持在对话中直接点名技能。无需使用特定编辑器的私有 `@` 语法，直接写出相对路径或拖入参考图即可：

### 场景 A：快速探索单张界面或对比画风（轻量探索轨 Fast-Track）
```text
使用 game-ui-design（轻量探索轨），为一款竖屏 9:16 暗黑国风卡牌手游建立项目 dark-card-proto，
参考 docs/assets/home-jade-v2.png 的材质密度（不复制原图角色），快速出一张主城首页的视觉方案和生图。
```

### 场景 B：严谨多页面立项交付（完整契约轨 Studio-Track）
```text
使用 game-ui-design（完整契约轨），新建横屏 16:9 废土生存建造手游 wasteland-ui：
1. 先输出 GDD 核心循环、P0 页面 PRD 与交互状态机，停下等我评审；
2. 批准后依次制定 style-contract 规范、延展屏幕地图、生成基准首页与商店页；
3. 页面批准后拆解无文字组件雪碧图。
```

### 场景 C：单张雪碧图免建项直出图集与多引擎 JSON
```text
使用 game-ui-asset-pipeline，把 assets/ui-buttons-sheet.png 切分成独立透明 PNG 并打包 ZIP，
为按钮配置 9-slice 边距，打包成不旋转图集，同时导出 UrhoX、Unity 和 Web/CSS 的 JSON 清单。
```

---

## 4. 常用内置 CLI 命令速查

即使不经过对话，也可直接运行内置脚本进行批处理或 CI 校验：

```bash
# 1. 在任意工作区初始化项目（自动读取技能内置模板，无需外部拷贝 templates/）
python scripts/init_project.py my-game-ui --workspace /path/to/your-game --track fast

# 2. 单命令跑通：雪碧图切分 -> 图集打包 -> 六端导出
python scripts/run_pipeline.py path/to/sheet.png \
  --output-dir path/to/output \
  --pack-id main-hud \
  --engines godot,unity,cocos,urhox,web,generic \
  --force

# 3. 校验项目契约与图像真实宽高 / Alpha 通道 / 9-Slice 合法性
python scripts/validate_project.py /path/to/your-game/specs/my-game-ui --strict
```
