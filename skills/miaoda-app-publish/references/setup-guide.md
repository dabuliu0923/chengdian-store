# 妙搭 CLI 配置指南

## 依赖：lark-cli（官方包 @larksuite/cli）

- 用途：本地仓库初始化、git 凭证配置、创建发布、轮询上线状态。
- 支持版本：官方 npm 包 `@larksuite/cli`，当前稳定版以 npm 页面为准；最低可用版本以 CLI 报错提示为准，不硬编码。
- 官方主页：https://www.npmjs.com/package/@larksuite/cli
- 官方文档：https://github.com/larksuite/cli
- 官方中文文档：https://github.com/larksuite/cli/blob/HEAD/README.zh.md
- 企业嵌入文档：https://open.larksuite.com/document/mcp_open_tools/feishu-cli/embed-feishu-cli-in-agent
- 下载地址：不需要单独下载，通过 npm 安装。
- 登录网址：https://open.feishu.cn/ ——不需要独立网页登录，CLI 的 `auth login` 会给出浏览器授权链接；在浏览器中完成授权。
- Token/Key/OAuth 入口：https://open.feishu.cn/ 的应用后台创建应用凭证；CLI 的 `config init --new` 会引导配置。
- 登录后路径：运行登录命令 → 复制 CLI 输出的授权 URL → 浏览器打开并同意授权 → 回到 CLI 等待自动完成。
- 权限与 scope：只申请当前命令需要的最小 scope；不同命令域可分别用 `--domain` 限定。
- 配置步骤：
  1. 安装：`npx @larksuite/cli@latest install`，或 `npm install -g @larksuite/cli`。注意 npm 上裸包 `lark-cli` 是他人占用，不是官方包，勿装。
  2. 配置应用：`lark-cli config init --new`，按 CLI 输出在浏览器完成设置，命令在用户完成后自动退出。
  3. 登录：`lark-cli auth login --recommend`，需要 agent 模式时用 `--no-wait` 取授权 URL 再轮询。
  4. 验证：`lark-cli auth status` 查看登录状态与已授权 scope；`lark-cli whoami` 确认身份。
  5. 读取权威命令文档：`lark-cli skills read lark-apps` 及其 references。任何命令以这里为准，不使用第三方整理的"踩坑笔记"替代官方内置文档。
- 凭据存储：由 CLI 写入系统密钥链 / 本地配置，并通过 git URL 作用域 helper 提供 git 凭证；本技能不读取、不回显、不落盘任何凭据值。
- 验证方式：`lark-cli auth status`、`lark-cli whoami`、`git credential fill`（观察是否自动应答，不打印密钥内容）。
- 过期、权限、额度处理：`auth status` 显示失效时重新 `auth login`；scope 不足时按命令域补充最小 scope；额度或服务异常区分平台故障，两次同类失败即停。
- 轮换和撤销：`lark-cli auth logout` 登出并移除存储凭据；应用密钥在开放平台应用后台轮换或撤销；git 凭证可用 `+git-credential-init` 重新初始化。
- 核验日期：2026-12-11。

## git 凭证初始化

- 命令：`lark-cli apps +git-credential-init --app-id <app_id> --as user`
- 场景：git clone / pull / push 报凭证错误时先刷新；GCM 弹窗要的是短期 PAT，不是飞书登录密码。
- 验证：`git credential fill` 能自动应答即配置成功。
- 失败处理：若密钥链在沙箱中不可用（macOS Keychain、Linux 加密目录不可写等），停止并报告环境限制，不改走 `+html-publish`。

## 发布命令清单（以 CLI 内置文档为准）

- 本地初始化：`lark-cli apps +init`，执行前读 `lark-apps-local-dev.md`。
- 创建发布：`lark-cli apps +release-create`；`frontend` / `full_stack` 传 `--apply-reason`，`html` 不传。
- 查询发布：`lark-cli apps +release-get`，轮询到 `finished` 取 `online_url`，`failed` 取 `error_logs`；历史用 `+release-list`。
- 废弃链路：`+html-publish` 仅兼容旧版无 Git 管理的存量应用，新建 html / 创意模式 / creative-design 产物禁用。
- app_id 解析：`lark-cli apps +get`；创意模式 `/page/<meta_token>` 链接可直接用于查看类命令。

## 分支与构建约定

- `sprint/default`：工作分支，发布内容来自这里已推送的提交。
- `main`：发布态快照，服务端快进推进，禁止直推与 force-push。
- `full_stack` 构建需要 `dist/client` 与 `dist/server`（后者空目录即可）。
- 创意模式 html 应用开发态与发布态是同一个 `/page/<meta_token>` 链接。

## 安全提示

- 不在对话中粘贴完整 Token、密码、Cookie 或私钥。
- 发布前列出应用、改动与环境影响并取得明确确认。
- 命令输出含密钥时只描述状态，不复述原文。
