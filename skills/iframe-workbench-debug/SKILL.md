---
name: iframe-workbench-debug
description: srcdoc 多窗口工作台的构建、联动与真实浏览器调试规范。当需要在单个 HTML 里做多 iframe 仪表盘、窗口拖拽贴靠、跨窗口选中联动、移动端降级，或排查"按钮有监听器却点不动""列表 0 条但计数正常""窗口改了样式没生效"时使用。
metadata:
  version: "1.0.0"
---

# srcdoc 多窗口工作台构建与调试

## Overview

用父页面 + 多个 srcdoc iframe 组装工作台：父页面持有一份数据总线，各窗口只读；消息总线负责选中联动。调试必须用真实浏览器的命中测试，不能用 `contentDocument` 直调冒充用户点击。

## 何时使用

- 做多面板/多窗口的本地 HTML 仪表盘，窗口可拖拽、贴靠、最小化。
- 排查死按钮、遮挡、跨域限制、srcdoc 注入失效、移动端断点错乱。
- 需要把单文档报告后处理成工作台而不改原渲染逻辑。

## 构建纪律

1. **后处理包装**：保留原报告渲染逻辑，在生成 HTML 后统一包装；从被丢弃的 header/footer 里把横幅、徽章捞回概览窗。必须保留 run-id 之类的 meta 标签。
2. **srcdoc 三坑**：
   - 注入必须 `setAttribute('srcdoc', ...)`，`innerHTML` 会二次解码。
   - JS 注释里禁止写 `</script>` 字面量，会截断父页面。
   - 数据用 `json.dumps` 后只把 `<`/`>` 换成 `\\u003c`/`\\u003e`；**不可再手动转义反斜杠**，否则把转义序列变成字面量。
3. **单一真源**：断点值、窗口清单、统计窗口键值、版本戳、常量探针全部从一个模块生成，CSS/media/JS/探针四端回读校验；任何一端写死都会漂移。
4. **CSS 生成器**：按规则攒到 `}` 再解析，否则多行规则里的 `display:none` 会被整行吞掉。
5. **构建期断言**：包装后缺数据 blob 或多出 script 直接抛错；关键计数缺失直接抛错且不产出半成品。

## 数据总线与联动

- 父页面把 JSON blob 以 `<script type="application/json">` 的 `textContent` 注入，避免 JS 字符串转义问题。
- ready/data 握手：`wb:ready` / `wb:data`，带 `win` 标识只给对应窗口注入其需要的 blob。
- 依赖 blob 的业务 JS 必须等数据到位再执行；窗口自己有 `__wbBoot` 就不重复包裹。
- 选中消息带 `{source, itemId, label}`（来源窗口 / 条目唯一标识 / 显示名，字段名按业务自定义）+ 总闸；后开窗口靠缓存的 `lastSelection` 补发；目标窗口已开时只高亮不重复创建。
- 新窗补发要去重：只有"已打开"才直接 postMessage，否则同一条数据会被消费两次。

## 真实浏览器调试（最重要）

- **逻辑层直调 ≠ 真实可点**：`contentDocument.getElementById(...).click()` 全绿但用户点不到，是遮挡。必须用 `elementFromPoint()` 做命中测试，断言落点就是目标元素。
- 三视口回归：桌面 / 窄平板 / 手机三个宽度都跑一遍；手机形态下隐藏或重排会遮挡浮窗的按钮。
- 浮窗测试前先 `mousedown` 置顶，否则层叠导致伪失败；sticky 筛选条遮挡时滚动换落点重试。
- 拖拽穿越 iframe 后要断言全局拖拽态已清空（Esc 立即复位）。
- resize 全部走同一个 `place()`，别在多个监听里各算一套坐标。
- 贴靠用原生 `dblclick`，`PointerEvent.detail` 在 Chromium 里恒为 0。
- 故障注入验收：人为加遮挡层、改 CSS 断点，验收必须 FAIL；只测正常路径的验收没有意义。

## 环境坑

- Edge headless 最小视口约 481px；要测更窄屏幕就用 iframe 构造真实视口，别直接 `--window-size=390` 然后误判成布局 bug。
- 截图路径写绝对路径；`textContent` 比截图更可信，把溢出检测写进报告本体。
- 隐私模式下引用、搜索键要同时支持当前名与脱敏别名。

## Resources

- `references/checks.md`：必跑的验收项清单与故障注入样例。
