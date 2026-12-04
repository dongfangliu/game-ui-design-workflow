# 发布与安装指南

## 安装方式

1. **Git 克隆 + 跨平台安装器（推荐）**：
   ```bash
   git clone https://github.com/dongfangliu/game-ui-design-workflow.git
   cd game-ui-design-workflow
   python -m pip install -r requirements.txt
   python install.py --global --agent all --mode link
   ```
2. **从 GitHub Release 压缩包安装**：
   下载最新 `game-ui-design-workflow-vX.Y.Z.zip` 解压后执行：
   ```bash
   python install.py --project /path/to/your-game --agent all
   ```
3. **`npx skills` 安装**：
   ```bash
   npx skills add dongfangliu/game-ui-design-workflow -g
   ```

## 版本号规范（SemVer）

- **Patch**：文档优化、提示词改进、跨平台路径修复，不改变技能名与契约结构。
- **Minor**：新增向后兼容导出引擎、内置参考手册或 CLI 参数。
- **Major**：技能拆分拓扑重构或不兼容的 `schema_version` 升级（需同步更新 `plugin.json`、`.claude-plugin/plugin.json`、`.claude-plugin/marketplace.json` 与 `MIGRATION.md`）。

## 发布前必跑检查清单

```bash
python -m unittest discover -s tests -v
python scripts/validate_skills.py
python scripts/validate_project.py examples/guofeng-card-rpg --strict
python scripts/validate_project.py examples/moon-palace-rpg --strict
python scripts/validate_project.py examples/factory-v2-shop --strict
```

确认全部通过且 Ubuntu + Windows CI 绿灯后再创建 `vX.Y.Z` Tag 与 Release。
