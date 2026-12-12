# Pyodide 浏览器链报错对照表

| 报错 / 症状 | 真根因 | 修法 |
|---|---|---|
| `Failed to fetch dynamically imported module` | 缺 `pyodide.asm.js`（Emscripten glue） | 随包补齐六个运行时文件，并加入打包白名单+MUST 清单 |
| `No module named 'sqlite3'` | Pyodide stdlib 未内置 sqlite3，顶层 import 拖崩整条链 | 惰性获取；替身类 `Error` 必须是 `Exception` 子类，`connect()` 抛的异常能被原 `except sqlite3.Error` 接住 |
| `No module named 'import_driver'` | srcdoc 里 `document.baseURI` 为空，相对路径解析失败 | `baseUrl()` 回退 `location.href`；import 前先注入 sys.path |
| `ModuleNotFoundError` 但本机 import 正常 | 浏览器拿到的是旧缓存源码 | URL 带源码指纹（mtime+size），服务端禁缓存 + 禁 304 |
| 改了源码但报错行号对不上 | 同上，Chromium 复用已落盘缓存 | 换 URL 指纹；验证用干净 user-data-dir |
| `die(2)` / 读本机路径 | 赋给了模块里不存在的属性名 | 核对真实变量名，静态检查断言赋值目标存在 |
| `快照必需计数缺失：messages_total` | 消息计数硬编码本机文件路径 | 模块级 OVERRIDE 常量，浏览器链覆盖 |
| `file://` 下 WASM 不加载 | 浏览器安全策略 | 必须 http 服务打开本地页面 |
| 解析完成但界面不切换 | `wb:import-done` 只有发送端，或 reload 只作用于 iframe | 父页面消息处理器加接收分支，用 sessionStorage 交接后替换父文档 |
| 列表 0 条但计数正常 | 业务 IIFE 早于异步数据注入 | `__wbBoot` 等待数据就绪再渲染 |
| 两槽位被同一人占满 | 新窗直接 postMessage + load 补发重复 | 只有已打开窗口直接发，新窗靠 load 补发一次 |
| 英文裸异常甩给用户 | catch 兜底缺失 | 中文兜底话术 + 原始串留日志，终端不打印堆栈 |
