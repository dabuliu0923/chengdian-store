---
name: pyodide-local-compute
description: 浏览器内用 Pyodide 复用既有 Python 算法链的落地与排错规范。当需要在前端本地计算（不上传服务器、不另写 JS 版算法）、拖入数据文件后在浏览器出报告，或排查 Pyodide 导入失败、sqlite3 缺失、srcdoc 路径解析失败、缓存旧源码、异步数据总线竞态时使用。
metadata:
  version: "1.0.0"
---

# 浏览器内 Pyodide 本地计算链

## Overview

核心策略：**不重写 JS 版算法**。在 Pyodide 里 monkeypatch 既有 Python 模块的数据加载函数与输出路径，再调用原 `main()`，让浏览器与本机跑同一份算法源码。所有排错围绕"让同一份源码在 WASM 环境里原样跑起来"。

## 何时使用

- 已有成熟的 Python 分析引擎，需要在网页里给最终用户本地跑，且数据不许出网。
- 用户拖入数据文件 → 浏览器解析 → 出可视化报告的产品形态。
- 排查 Pyodide 相关报错：`No module named 'sqlite3'`、`Failed to fetch dynamically imported module`、`baseURI` 解析失败、改了源码浏览器还在跑旧版。

## 落地步骤

1. **随包运行时齐全**：`pyodide.js`、`pyodide.mjs`、`pyodide.asm.js`、`pyodide.asm.wasm`、`python_stdlib.zip`、`pyodide-lock.json` 一个都不能少。`pyodide.asm.js` 是 Emscripten glue，缺它必报动态 import 失败，而且最容易漏出包的白名单。
2. **零外传声明**：加载后显式把 CDN 置空（如 `py.setCdnUrl('')`），只用随包 stdlib、不装任何包；用探针记录已锁定，避免"不靠运气"的隐私承诺。
3. **源码加载基准 URL**：srcdoc iframe 里 `document.baseURI` 是 `about:srcdoc`，`new URL(rel, document.baseURI)` 必失败。写 `baseUrl(rel)` 助手，base 为空时回退 `location.href`。
4. **提前注入 sys.path**：`import_driver` 自己写 `sys.path.insert(0,'/tools')` 没用——它得先被找到才能执行那行。import 前就先从父页面注入路径与环境变量。
5. **可选依赖惰性化**：Pyodide stdlib 没有 `sqlite3`。把顶层 `import sqlite3` 改成惰性 `_get_sqlite3()`：取不到就返回带 `Error`（必须是 `Exception` 子类）与 `connect()`（抛可被原 `except sqlite3.Error` 捕获的异常）的替身，让原有降级分支生效。任何本机专属依赖都照此处理。
6. **接管数据源与输出**：在驱动模块里替换 `load_messages/load_contacts` 等函数、重定向 `OUT_*` 与消息计数常量。注意赋给**真实存在的模块变量名**——给不存在的属性赋值不报错，只会继续读本机路径，症状像"改了没用"。
7. **ASCII/中文边界**：驱动入口与包装层用 ASCII，中文话术由独立模块输出；Windows 下 `.ps1` 必须纯 ASCII + UTF-8 BOM。

## 缓存（最容易误诊的一类）

Chromium 即使响应头 `no-store` 也会复用**已落盘**的旧缓存条目，`fetch(...,{cache:'no-store'})` 有时才生效。根治办法是给源码 URL 加指纹：指纹取随包源码的 mtime+size 短哈希，注入前端常量，fetch 时带 `?v=<指纹>`。源码一改 URL 就变，缓存必然失效。配套服务端也加 no-store 并拦截条件请求，永不回 304。

现象对照：同一 URL，Python 请求拿到新版本、浏览器拿到旧版本，报错行号对不上 → 一定是缓存，不是"改错了地方"。

## 异步数据交接（多 iframe 场景）

- 业务 IIFE 若早于数据注入执行，会拿到空数据，症状是"计数有但列表 0 条"。让业务代码统一走 `__wbBoot(fn)` 等待数据就绪信号后再渲染；已声明依赖但未自行 boot 的窗口由装配层自动包裹。
- 新窗口靠 iframe load 补发一次数据；只有已打开的窗口才直接 postMessage，否则同一人被塞进两个槽位。
- 生成新 HTML 后交给父页面替换时，必须在父页面消息处理器里实现**接收分支**。只发 `wb:import-done` 而无接收方、或只在 iframe 内 `location.reload()`（只重载 iframe 自身），父页面永远不会切换。这是"解析完成但界面没变"的典型根因。
- `sessionStorage` 交接大 HTML 时要先清旧值再写，避免超配额。

## fail-closed 在浏览器链同样生效

本机链能跑通不代表浏览器链能跑通：本机有消息文件、有快照计数，浏览器里没有。所有"缺计数就拒绝写 null 快照"的校验必须对浏览器链同样触发，并用浏览器端实测确认，不能只跑本机测试就宣称通过。

## Resources

- `references/failure_catalog.md`：报错 → 根因 → 修法对照表。
