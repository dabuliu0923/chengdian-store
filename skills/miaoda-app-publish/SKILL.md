---
name: miaoda-app-publish
description: "妙搭（飞书/Lark 应用平台）应用的发布与排障工作流：git 凭证初始化、sprint/default 推送确认、release-create 与 release-get 轮询上线、白屏与 401 与构建失败的正确定位顺序。触发词：妙搭发布、上线应用、release-create、release-get、git 凭证、PAT、白屏、发布链接、部署到云端。"
version: 1.0.0
agent_created: true
---

# 妙搭应用发布与排障

## 这个技能解决什么

把本地开发的妙搭（飞书/Lark 应用平台）应用可靠发布上线，并在白屏、401、构建失败、凭证弹窗等常见故障中按正确顺序定位。核心纪律：发布的是远端已推送的代码，不是本地工作区；权威命令以 CLI 内置文档为准，不信agent自己写的踩坑笔记。

## 何时使用

- 用户要"部署""上线""发布到云端""给我一个可访问的链接"。
- 需要配置 git 凭证、创建发布、轮询发布状态、拿 `online_url`。
- 发布后白屏、错误日志一堆噪音、平台侧故障时判断该改代码还是等待。

## 第一步 依赖与配置检查

主流程前运行只读环境检查：

```bash
python scripts/check_environment.py --capability 查询应用与发布状态 --capability 本地仓库初始化与推送 --capability 创建发布与轮询上线
```

- `ready`：跳过配置引导，直接执行。
- `needs_setup`：只展示缺失项的配置步骤，完成后重检。
- `partial`：继续可用功能，只说明受影响功能与降级。
- `unavailable`：展示结构化故障原因与恢复步骤；没有可靠降级时停止。

安装与登录命令以官方为准，逐字核验见 `@references/setup-guide.md`。本技能不读取、不回显、不转发任何 Token、密码或私钥。

## 第二步 发布前确认代码已推送

1. 确认 `.spark/meta.json` 项目存在，解析 `app_id`；指认不到就问用户，不擅自新建应用。
2. 确认本轮改动已 `git commit` 且已 `git push` 到 `sprint/default`。`+release-create` 部署的是远端分支上的代码，未推送的改动不进发布。
3. `sprint/default` 是工作分支，`main` 是发布态快照；落后先 `git pull --rebase`，禁止强推或直接推 `main`。
4. 新建 HTML / 创意模式 / creative-design 产物走本地开发链路；`+html-publish` 是废弃旧链路，禁止用它硬传，否则资源路径 404 导致白屏。

git 操作报凭证错误时，先执行 `lark-cli apps +git-credential-init --app-id <id> --as user` 刷新凭证再重试；刷新也失败就停止并报告原始错误、刷新失败原因与可能的环境限制，不改走废弃链路。

## 第三步 创建发布并轮询

1. `+release-create` 创建发布。`frontend` / `full_stack` 必须传 `--apply-reason`（如实描述本轮已推送的改动），`html` 不得传该参数。
2. `+release-get` 轮询到终态：`finished` 取 `online_url`；`failed` 取 `error_logs`。
3. 若 `current_node_info.current_status=PENDING`，停止轮询并告知用户正在等待审批负责人，不假定当前用户或提交人是审批人。
4. 云端会话完成或列表标记已发布，都不等于最新内容已部署；只有 `+release-get` 的终态算数。
5. 仅当服务端明确提示客户端版本过旧时才建议 `lark-cli update` 并重试同一命令；不硬编码最低版本，不用 `--help` 做能力预检。

`full_stack` 构建通常需要 `dist/client`（静态产物）与 `dist/server`（空目录即可）；远端构建失败先核对这两项。

## 第四步 故障定位顺序

| 现象 | 优先怀疑 | 处理 |
|---|---|---|
| 发布后纯白屏 | 脚本压根没跑：资源用了绝对路径 `/assets/...` | 改相对路径 `./assets/`，容器挂在页面路径下时绝对路径会指向站点根导致 404 |
| 有 ErrorBoundary 但仍白屏 | 说明脚本未加载，不是运行时异常 | 查资源路径与网络请求，别在组件里加错误处理 |
| `+release-get` 日志一大堆 | 开头是 trustlayer 环境检查噪音 | 只看尾部，真正死因在末尾 |
| 平台侧 DNS / Bad Gateway | 代码无辜 | 同样失败两次即停，等平台恢复，不盲目重试 |
| 构建日志里没有 `npm_build` | 请求在网关就被挡回 | 不是代码问题，报告平台故障 |
| git 凭证弹窗要密码 | 那是短期 PAT，不是登录密码 | 用 CLI 提供的凭证初始化流程，不手输登录密码 |
| 跨工具路径报错 | Git Bash 的 `/c/...` 传给 Windows Python 会找不到文件 | 跨工具统一用 `C:/...` 风格路径 |

## 第五步 授权与停止条件

发布会改变线上状态，属于高影响操作。列出应用名、`app_id`、本轮已推送的改动与目标环境，取得用户明确确认后才执行 `+release-create`。

出现以下情况停止并回报：用户未确认发布、`sprint/default` 有未推送改动、凭证刷新也失败、平台连续两次同类故障、审批处于 PENDING、命令不在官方内置文档中。

## 详细参考

- 官方入口、安装、登录、权限、凭据存储、验证、轮换与撤销，以及命令清单见 `@references/setup-guide.md`
- 命令权威来源：`lark-cli skills read lark-apps` 及其 references；本技能内容与官方不一致时以官方为准
