# 贡献指南

感谢参与改进 Game UI Design Workflow。

## 本地开发与验证环境

支持 Windows、macOS 与 Linux（Python 3.9+）：

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/validate_skills.py
python scripts/validate_project.py examples/guofeng-card-rpg --strict
python scripts/validate_project.py examples/moon-palace-rpg --strict
python scripts/validate_project.py examples/factory-v2-shop --strict
```

提交 PR 前请确保上述命令全部零报错通过。

## 现代技能编写准则（v2.0）

1. **100% 目录自包含**：每个 `skills/<name>/` 必须独立包含其运行所需的 `scripts/`、`assets/`、`references/` 与 `agents/openai.yaml`。严禁在技能内通过 `../../` 越界引用仓库根目录文件（`validate_skills.py` 会自动拦截）。
2. **渐进式披露**：主 `SKILL.md` 控制在 500 行以内，详细阶段规范放入同技能的 `references/*.md` 按需读取。
3. **高区分度双语 `description`**：同时写清正向能力、典型中英文触发短语与反向边界（`SKIP when`），且总长度不超过 1024 字符。
4. **多端中立与跨平台路径**：不绑定单一编辑器的私有语法；所有脚本写入 YAML/JSON 的相对路径统一使用 `Path.as_posix()` 正斜杠。
5. **同步更新评测与清单**：修改触发范围或核心流程时，同步更新 `evals/evals.json`、`evals/trigger-evals.json` 及根插件清单版本号。
