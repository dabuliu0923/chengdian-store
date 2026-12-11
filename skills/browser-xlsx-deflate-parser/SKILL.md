---
name: browser-xlsx-deflate-parser
description: "在无 CDN、无 SheetJS、无服务器的浏览器里原生解析 XLSX：把文件当 ZIP 读中央目录、解压共享字符串与工作表 XML、打分定位表头、字段别名映射；提供纯 JS raw DEFLATE inflate 在 file:// 下的兼容方案与 zlib 对照自检。触发词：浏览器读 Excel、XLSX 解析、DEFLATE 解压、离线导入 Excel、表头识别、file:// 打不开、不用 SheetJS。"
version: 1.0.0
agent_created: true
---

# 浏览器端 XLSX 与 raw DEFLATE 解析

## 这个技能解决什么

在没有 SheetJS、没有 CDN、没有服务器的情况下，让浏览器自己读 XLSX 文件：把 XLSX 当 ZIP 解，定位中央目录，解压共享字符串与工作表 XML，处理单元格坐标与类型，并能在 `file://` 环境下工作。同时给出手写 DEFLATE inflate 的自检方法。

## 何时使用

- 单文件离线应用需要导入用户自己的 Excel 文件。
- `DecompressionStream('deflate-raw')` 在目标环境不可用或被禁。
- 表头不规范：有标题行、合计行、别名列、多张表，需要打分定位而不是写死列号。
- 需要把解析失败和跳过行如实呈现给用户。

## 第一步 确认 ZIP 结构

XLSX 是 ZIP 包，按顺序处理：

1. 读 ZIP 中央目录（End of Central Directory → Central Directory → Local File Header），按名字定位条目。
2. 解压 `xl/sharedStrings.xml`（若存在）。
3. 解压 `xl/workbook.xml` 与关系文件，把 sheet 名映射到 `xl/worksheets/sheetN.xml`。
4. 逐表解压工作表 XML，解析 row 与 cell，处理 `t="s"`（共享字符串索引）、`t="inlineStr"`、`t="str"`、数值与布尔。
5. Excel 序列号日期按工作簿日期系统换算。

## 第二步 DEFLATE 兼容策略

1. 优先尝试环境自带的 `DecompressionStream('deflate-raw')`，但不把它当唯一路径。
2. 需要零依赖时实现同步纯 JS raw DEFLATE inflate。
3. 用 Node 的 `zlib.inflateRawSync` 生成多组压缩样本，逐字节对比 inflate 输出；至少覆盖短文本、重复字符、长文本、二进制边界。
4. 重点排查这些已知 defect：
   - 用 `const` 声明却在循环里递减的计数变量；
   - 距离码 extra-bits 表写错；
   - 长度/距离重复展开的边界（off-by-one）；
   - 输出缓冲区扩容逻辑；
   - 输入截断与非法 block type。
5. 不要用网络下载 inflate 实现后直接执行；内联前核对来源、体积与全局对象。

## 第三步 表头打分定位

1. 从前 20 行构造候选表头。
2. 按结构化列打分：客户/往来方、到期日、金额、发票号、账龄桶、付款方式等命中的列数越多分越高。
3. 取最高分行；只含业务关键词但缺多个结构化列的标题行要排除（例如"融资方案对比分析"不能当表头）。
4. 建立字段别名表，中英文、大小写归一化；字段缺失时明确告知缺哪个，并指向数据格式说明。
5. 过滤标题行、合计行、空行、非业务行；跳过的行不静默丢弃，在界面列出。

## 第四步 错误可见与来源追溯

- 上传成功、失败、跳过行数、解析后事件数在界面显示。
- 每条归一化记录保留源文件名与源行号。
- 合并单元格、宏文件、非标准 XML、超大文件要在文档写明支持边界。
- 期初余额等关键参数源文件缺失时提示人工补录。

## 第五步 验证边界

1. 用 Node 对 inflate 做标准库对照测试（这是唯一可靠的算法正确性证据）。
2. 用 jsdom 测解析函数与按钮行为，捕获运行时异常。
3. 真实浏览器补测文件选择与下载行为——jsdom 无法完整模拟。
4. 至少用 3—5 个异构样本测解析器，避免单样本正则漏匹配。

## 停止条件

inflate 与标准库对照不一致、表头定位把标题行当数据、跳过行被静默吞掉、需要下载外部库才能工作——任一项未解决时不得交付。

## 参考

- ZIP/XLSX 结构、表头定位、DEFLATE 兼容与错误可见完整说明见 `@references/xlsx-file-protocol.md`
