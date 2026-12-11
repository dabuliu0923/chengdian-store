---
name: single-file-app-debug-hardening
version: 1.0.0
display_name: "单文件应用·白屏诊断与零依赖加固"
display_name_en: "Single-File App Debug & Hardening"
description_zh: "专治单文件 HTML/JS 应用（file:// 双击即开）的两类疑难杂症：①白屏 / 点击无反应 / 预览面板打不开——提供『环境先于代码』的诊断顺序和状态条自检法；②把依赖 Chart.js/SheetJS/CDN 的应用改造成零外部依赖的自包含版（纯 CSS 图表 + Blob CSV + 静态骨架 + 防御性兜底）。来自一个岗位智能体从 V1.0 迭代到 V2.0 的真实血泪教训，与 single-file-app-workflow 互补。"
description_en: "Diagnose and harden self-contained single-file HTML/JS apps. Part 1 fixes white-screen / dead-click / broken-preview via an environment-first triage and a JS status indicator. Part 2 converts CDN-dependent apps (Chart.js/SheetJS) into true zero-dependency builds with CSS charts, Blob CSV, static skeleton, and defensive guards. Complements single-file-app-workflow."
description: |
  UseWhen:
  1. 单文件 HTML 应用出现白屏、右侧无内容、点击导航无反应
  2. 用户在 WorkBuddy / 内嵌 WebView 预览面板里打不开带 JS 的页面
  3. 用户说「F12 打不开 / Console 没东西 / 什么都没有」，无法提供报错
  4. 需要把依赖 CDN（Chart.js、SheetJS、jsDelivr）的网页改成离线零依赖
  5. 交付给他人使用，要求双击 index.html 就能跑、不受网络和缓存影响
  6. 用户反复反馈同一问题未解决，需要停止瞎改、按决策树系统排查
  7. 中文关键词：白屏、打不开、点击没反应、切换不了、预览面板、零依赖、离线、双击即开、加固
  8. English: white screen, blank page, dead click, preview panel, zero dependency, offline, self-contained, file://
agent_created: true
---

# 单文件应用 · 白屏诊断与零依赖加固

## 这个技能解决什么

单文件 HTML 应用（`file://` 双击即开）有一类是最费时的：**页面白屏、按钮点了没反应、用户又说不出报错**。根因往往不在业务代码，而在**环境**或**外部依赖**。本技能把这类问题固化成一套可执行决策树，并给出"一次到位"的零依赖加固方案。

**与 `single-file-app-workflow` 的分工**：那个技能管"从需求到交付的全流程"；本技能管"页面打不开/跑不稳时的专项诊断与加固"。遇到白屏先来这里，确认能跑后再回那个技能做迭代和打包。

---

## 第一部分：白屏诊断（环境先于代码）

### 铁律

> **用户说"F12 打不开 / Console 什么都没有"，说明 JS 根本没在目标环境执行。这是环境/加载问题，不是业务逻辑 bug。此时改业务代码 = 白费功夫，先定位运行环境。**

### 决策树（按顺序，不要跳步）

```
Step 0  问清楚：你在哪里看的？
        ├─ WorkBuddy / 内嵌 WebView 预览面板
        │    → 极可能是渲染器不支持重度 JS。别改代码。
        │      让用户用真实浏览器打开（双击 index.html 或 localhost URL）。
        │      若必须支持该面板：转 Part 2 做静态骨架 + 状态条兜底。
        └─ 真实浏览器（Chrome / Edge / Firefox）
             → Step 1

Step 1  看页面右下角 / 顶部的 JS 状态条（本技能要求所有应用都加）
        ├─ 🟢 绿色"JS 已运行" → JS 正常，问题在具体模块/按钮 → 转 Step 2
        ├─ 🟡 黄色"启动中"卡住 → init() 卡死或抛错被吞 → 转 Step 3
        └─ 🔴 红色"初始化失败" → 读状态条里的错误文字，直接定位

Step 2  JS 正常但某模块空白 / 按钮无效
        ├─ 用 jsdom 对该 view 函数逐个点击渲染，看哪个抛异常
        ├─ 检查 viewXxx 是否注册进 render 映射 + bindByView 映射
        └─ 检查是否旧 localStorage 数据字段不兼容（加字段默认值兜底）

Step 3  JS 卡住 / 全局无响应
        ├─ 检查是否有 CDN <script> 同步阻塞（无 defer/async）
        ├─ 检查浏览器缓存：file:// 也缓存旧 HTML → 硬刷新 Ctrl+Shift+R
        └─ 检查 init() 内同步抛错：加 window.onerror 全局捕获
```

### 三条诊断原则

1. **先问环境，再看代码。** "在预览面板还是自己浏览器"这个答案，决定 80% 的排查方向。
2. **状态条是给非技术用户的仪表盘。** 别让用户开 F12——他开不了、也看不懂。让他告诉你状态条颜色即可。
3. **同一症状反馈两次以上，立刻停止小修小补。** 说明方向错了，回到 Step 0 重来，不要再加一个 try/catch 碰运气。

---

## 第二部分：零依赖加固（一次做对）

当确认"外部 CDN 不可靠"或"要交付给他人离线使用"，按下面四步改造成自包含版。**这四步一起做，不要挤牙膏式一次改一处**——用户耐心是有限的。

### 2.1 删掉所有 CDN 引用

```html
<!-- 删除这类行 -->
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js"></script>
```

验证：`grep -c 'cdn.jsdelivr' index.html` 应为 `0`。

> 注意：只加 `defer` 是缓解，不是根治。CDN 被墙或超时照样影响体验。真正的根治是删掉。

### 2.2 图表改纯 CSS（不依赖任何库）

把 `<canvas>` 换成 `<div>`，用宽度百分比画柱状图：

```js
function drawCssBar(boxId, labels, values, colors){
  const box = document.getElementById(boxId);
  if(!box) return;
  const mx = Math.max.apply(null, values.concat([1]));
  box.innerHTML = '<div style="padding:6px 4px;">' + labels.map((lb,i)=>{
    const pct = Math.max(3, Math.round(values[i]/mx*100));
    return '<div style="display:flex;align-items:center;gap:8px;margin:4px 0;font-size:11px;">'
         + '<div style="width:80px;color:#6b7280;">'+lb+'</div>'
         + '<div style="flex:1;background:#f3f4f6;height:16px;border-radius:3px;overflow:hidden;">'
         + '<div style="width:'+pct+'%;background:'+(colors[i]||'#2563eb')+';height:100%;"></div></div>'
         + '<div style="width:70px;font-weight:600;">'+values[i]+'</div></div>';
  }).join('') + '</div>';
}
```

### 2.3 导出改 Blob CSV（浏览器原生 API）

```js
function exportCsv(rows, filename){
  const csv = rows.map(r => r.map(c => '"'+String(c==null?'':c).replace(/"/g,'""')+'"').join(',')).join('\r\n');
  const blob = new Blob(['\ufeff'+csv], {type:'text/csv;charset=utf-8;'}); // BOM 防中文乱码
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  document.body.appendChild(a); a.click(); document.body.removeChild(a);
  setTimeout(()=>URL.revokeObjectURL(a.href), 1000);
}
```

导入 CSV 用 FileReader + 手写逗号解析（注意处理引号包裹的字段）。验证：`grep -c 'XLSX\\.' index.html` 应为 `0`。

### 2.4 静态骨架 + 状态条 + 兜底（防御三件套）

**A. 静态骨架**——把导航链接和首屏内容写死进 HTML，JS 不跑也有东西看、有链接点：

```html
<nav class="nav" id="nav">
  <a href="#" data-v="dashboard">📊 概览</a>
  <a href="#" data-v="analysis">📈 分析</a>
  <a href="#" data-v="settings">⚙️ 设置/数据</a>
  <!-- ... -->
</nav>
<div id="view">
  <!-- 预渲染一段首屏静态内容 -->
  <div class="card">应用加载中，若长时间无变化请查看右下角状态条</div>
</div>
<div id="jsStatus" style="position:fixed;bottom:8px;right:8px;z-index:9999;font:12px sans-serif;padding:4px 8px;border-radius:4px;background:#f59e0b;color:#fff;">⏳ JS 启动中…</div>
```

**B. 状态条三态更新**——init 开头、成功结尾、`window.onerror` 三处都要写：

```js
function setStatus(msg, color){
  const s=document.getElementById('jsStatus');
  if(s){ s.textContent=msg; s.style.background=color; }
}
// init 开头
window.onerror=(msg,url,line)=>{ setStatus('❌ 初始化失败: '+msg+' @L'+line, '#dc2626'); };
// init 成功末尾
setStatus('✅ JS 已运行 · '+new Date().toLocaleTimeString(), '#059669');
```

**C. localStorage 兜底**——隐私模式 / iframe / file:// 下存储可能抛错，包一层：

```js
const LS={
  set(k,v){ try{ localStorage.setItem(k, JSON.stringify(v)); }catch(e){ console.warn('LS disabled',e); } },
  get(k,d){ try{ const v=localStorage.getItem(k); return v?JSON.parse(v):d; }catch(e){ return d; } }
};
```

**D. no-cache meta**——放进 `<head>`，避免改了 HTML 用户还在跑旧缓存：

```html
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
<meta http-equiv="Pragma" content="no-cache">
<meta http-equiv="Expires" content="0">
```

---

## 第三部分：验证清单

改完后按顺序验证，**不要只跑语法检查就宣布完成**：

1. `node --check` 内联 JS 语法通过。
2. grep 残留：`cdn.jsdelivr` / `new Chart(` / `XLSX.` / `<canvas` 全部应为 `0`。
3. jsdom 加载页面（**不要剔除生产依赖**，或明确标注差异），逐个 `data-v` 点击，断言每个模块 innerHTML 长度 > 20 且不含"页面渲染出错"。
4. 断言状态条最终变绿（含"JS 已运行"字样）。
5. 给非技术用户的四问验证：①标签标题是否新版号？②有无版本横幅？③左侧导航项是否可见？④右侧首屏内容是否出现？——四问全"是"才算交付。

---

## 交付话术模板

> 请用**真实浏览器**（Chrome / Edge）双击 `index.html` 打开，**不要用 WorkBuddy 预览面板**（该面板对 JS 重度应用渲染不可靠）。
> 打开后看右下角状态条：🟢 绿色"JS 已运行"即正常，点左侧导航可切换全部模块。
> 若仍是 🔴 红色，请把状态条错误文字复制给我；🟡 黄色卡住则按 Ctrl+Shift+R 硬刷新再试。

---

## 详细参考

- `references/triage-playbook.md` —— 完整诊断问答脚本、真实案例复盘、常见误判对照表。
