# 旧版归档：single-file-app-workflow

这里保存的是 2026-12-11 13:05 已安装在本机 `~/.workbuddy/skills/single-file-app-workflow` 的**旧版本**，与 `../skills/single-file-app-workflow/`（本次归档的新版）同名但不是同一份。

## 为什么要单独留一份

- 旧版是真实装过、被 WorkBuddy 加载过的版本，有它自己的历史价值：英文描述、纯文档结构、4 个文件。
- 新版是本次从 21 份材料归并出来的产物：中文描述、9 个文件（含 3 个脚本、1 个 asset、1 篇补充参考）。
- 两者同名。若直接把新版复制进技能目录会覆盖旧版，留一份备份可以随时回滚或对照。

## 两版差异

| 项 | 旧版（本目录） | 新版（../skills/single-file-app-workflow） |
|---|---|---|
| 安装位置 | `~/.workbuddy/skills/single-file-app-workflow`（本机现存） | 未安装，仅归档 |
| 描述语言 | 英文 | 中文 |
| SKILL.md 大小 | 6669 字节 | 5000 字节左右 |
| 文件数 | 4（SKILL.md + 3 references） | 9（SKILL.md + 4 references + 3 scripts + 1 asset） |
| 脚本 | 无 | check_inline_scripts.py、package_whitelist.py、validate_single_file_html.py |
| 补充资源 | 无 | delivery-checklist-template.md、offline-analytics-details.md |
| frontmatter | name + description + agent_created | name + description（为通过严格校验已移除额外字段） |
| 严格校验器 | 会因 agent_created 失败 | 7/7 通过 |

## 文件清单与来源

| 文件 | 字节 | 来源 |
|---|---:|---|
| SKILL.md | 6669 | 本机已装旧版 |
| references/architecture-and-implementation.md | 3746 | 同上 |
| references/delivery-and-git.md | 2682 | 同上 |
| references/pitfalls.md | 3567 | 同上 |

复制时间：2026-12-11。四个文件均已做 SHA-256 哈希比对，与源文件逐字节一致。

## 使用建议

- **不要**把本目录当成可安装技能包直接复制——它缺少新版才有的脚本，覆盖安装会让你"找不到脚本"。
- 它只作对照与回滚备份。真要回滚，把本目录内容复制回 `~/.workbuddy/skills/single-file-app-workflow` 即可（先备份当前目录）。
- 新版的安装说明见 `../README.md` 的"版本与安装"章节。
