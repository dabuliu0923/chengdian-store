---
name: single-file-app-delivery
description: 单文件 HTML 或「前端加后端代理」双形态应用对外分发前的校验与打包工作流。用于发布前检查、内联脚本语法校验、白名单打包、凭据泄漏扫描、交付包完整性校验、版本迭代交付闭环。触发词包括打包交付、发布前检查、分发包、交付包、上线前校验、node --check、泄漏扫描、白名单打包、内联脚本报错。
---

# 单文件应用交付校验

面向单文件 HTML 应用、或前端加 Node 代理双形态应用的发布前质量把关。目标是把「每轮迭代都要做、且做错一次就上线事故」的检查固化成固定动作。

## 适用场景

- 双击 HTML 离线运行，同时提供在线后端代理形态的项目。
- 前端有大型内联脚本、内联 JSON 数据、模板字符串或提示词常量。
- 交付包要发给非技术用户，必须排除真实环境配置与内部信息。
- 每轮迭代都要重复做语法检查、接口冒烟、打包与脱敏扫描。

## 核心原则

1. **前端脚本与后端脚本同等对待**。浏览器解析失败等于全部功能失效，属于阻断级缺陷。
2. **不靠记忆判断，靠工具验证**。所有「通过」结论必须来自实际执行的检查命令。
3. **白名单打包**。只打包明确列出的文件，禁止用黑名单排除。
4. **未验证就如实标注**。计划测试、部分测试、完整测试分开写。
5. **修复与记录同步**。每次缺陷修复都要同步变更日志与活动日志。

## 标准流程

### 第一步 静态语法校验

对 HTML 中每个非 `src` 引用的内联 `<script>` 块逐个做 `node --check`，后端每个 `.js` 也做一遍。

```bash
python scripts/check_inline_scripts.py --html <项目路径>/index.html
python scripts/check_inline_scripts.py --html <项目路径>/index.html --node <node绝对路径> --verbose
```

要点

- 必须逐块检查并单独报告，不能只检查最大那个块。
- 大文件里 `node --check` 报的行号常是级联假象，要把可疑块单独写到临时文件再定位。
- 报错指向字符串起始位置时，优先怀疑字符串未闭合。普通双引号字符串不能跨物理行，长文本追加内容时不要把转义换行写成真实换行。

### 第二步 后端脚本校验

```bash
for f in server/*.js; do node --check "$f" || exit 1; done
```

### 第三步 关键锚点计数

核对导航项、面板、新增函数名、CSS 媒体查询、关键 DOM id 的出现次数是否符合预期。锚点缺失往往比语法错误更隐蔽。

### 第四步 接口冒烟

- 确认网关要求。统一 401 先检查 API Key 或用户令牌，不要先改业务代码。
- 每条链路都要测一条成功路径和一条失败路径，例如登录成功与错误密码、越权访问返回 403。
- 有真实数据源时必须在真实源上跑一遍，不能只跑演示数据。

### 第五步 schema 兼容检查

真实库字段与演示数据字段经常不一致。聚合函数要做字段探测与多字段回退。

```js
// 金额示例：字符串金额必须先 parseFloat
function rowAmount(r) {
  if (r.debit_amount != null) return parseFloat(r.debit_amount) || 0;
  if (r.debit != null) return parseFloat(r.debit) || 0;
  if (r.amount != null) return parseFloat(r.amount) || 0;
  return 0;
}
// 期间示例：YYYYMM 需切成 YYYY-MM
function rowMonth(r) {
  if (r.period) {
    const p = String(r.period);
    return p.length === 6 ? p.slice(0, 4) + '-' + p.slice(4) : p.slice(0, 7);
  }
  return String(r.date || r.docDate || r.entry_date || '').slice(0, 7);
}
```

聚合出来全空时，第一步永远先看字段名和类型，再看聚合逻辑。

### 第六步 白名单打包与泄漏扫描

准备一个 JSON 白名单配置。

```json
{
  "source": "C:/path/to/project",
  "output": "C:/path/to/交付包.zip",
  "files": [
    "index.html",
    "CHANGELOG.md",
    "README.md",
    "server/server.js",
    "server/.env.example"
  ],
  "denyPatterns": [".env$", "node_modules", "\\.log$"]
}
```

执行。

```bash
python scripts/package_whitelist.py --config release.json
```

脚本会做三件事

- 只按白名单加入文件，不做递归全量复制。
- 打包后执行 `testzip` 完整性校验。
- 扫描 API Key、密码赋值、私钥头、内网 IP 等模式并列出命中位置。

对扫描结果要人工判断。示例配置里的占位符和文档中的内部地址属于非凭据信息，但对外分发时同样建议脱敏。

### 第七步 文档与日志同步

- 变更日志写入本轮改动、验证结果、缺陷与修复。
- 用户活动日志追加本轮操作摘要与达标结论。
- 测试报告与交付包同轮生成。
- 本机工作记录写一条 lasting value 的简要笔记。

## 高频缺陷速查表

| 现象 | 优先怀疑 | 处理 |
| --- | --- | --- |
| 整页功能全失效 | 某个内联字符串未闭合 | 逐块 `node --check`，定位字符串起始行 |
| 接口全部 401 | 缺 API Key 或用户令牌 | 检查请求头与启动日志 |
| 聚合结果全空 | 真实库 schema 与演示数据不同 | 打印一行原始记录，核对字段名与类型 |
| `node --check` 报的行号很怪 | 级联错误 | 隔离可疑块单独检查 |
| 打包后包里有密钥 | 用了黑名单或递归复制 | 改成白名单，重新打包并扫描 |
| 分发包被安全软件拦截 | 含内网地址或敏感字样 | 脱敏后重打 |

## 脚本说明

- `scripts/check_inline_scripts.py` 提取 HTML 内联脚本并逐个做语法检查，支持指定 node 路径与详细输出。
- `scripts/package_whitelist.py` 按白名单打包，执行完整性校验与凭据泄漏扫描。

两个脚本只依赖 Python 标准库，node 检查需要本机有 Node 可执行文件。脚本不绑定任何具体项目路径，通过命令行参数或配置文件驱动。
