#!/usr/bin/env python3
"""Static validator for single-file offline HTML analytics artifacts.

Usage:
    python validate_single_file_html.py <index.html> [--strict]

The script reports PASS, WARN, and FAIL. It never replaces browser testing.
Exit code is 1 when any FAIL exists, or with --strict when any WARN exists.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


def add(results: list[tuple[str, str, str]], status: str, label: str, detail: str = "") -> None:
    results.append((status, label, detail))


def validate(html_path: Path, strict: bool) -> int:
    results: list[tuple[str, str, str]] = []

    if not html_path.is_file():
        print(f"[FAIL] 文件不存在: {html_path}")
        return 1

    content = html_path.read_text(encoding="utf-8", errors="ignore")
    size_kb = html_path.stat().st_size / 1024

    add(results, "PASS", "文件存在", f"{html_path} ({size_kb:.1f} KB)")

    # External resource references.
    external = re.findall(
        r"<(?:script|link|img|iframe)[^>]+(?:src|href)\s*=\s*[\"'](https?://[^\"']+)",
        content,
        flags=re.IGNORECASE,
    )
    if not external:
        add(results, "PASS", "无外部资源引用")
    else:
        add(results, "FAIL", "发现外部资源引用", f"共 {len(external)} 处，例如 {external[0][:100]}")

    # Tab visibility rules.
    has_tab_pane = ".tab-pane" in content
    has_hidden = bool(re.search(r"\.tab-pane\s*\{[^}]*display\s*:\s*none", content, re.IGNORECASE | re.DOTALL))
    has_active = bool(re.search(r"\.tab-pane\.active\s*\{[^}]*display\s*:\s*block", content, re.IGNORECASE | re.DOTALL))
    if has_tab_pane and has_hidden and has_active:
        add(results, "PASS", "Tab 显隐规则存在")
    elif has_tab_pane:
        add(results, "FAIL", "Tab 显隐规则不完整", f"hidden={has_hidden}, active={has_active}")
    else:
        add(results, "WARN", "未发现 Tab 结构", "若应用不使用 Tab，可忽略")

    # localStorage version handling.
    has_ls = "localStorage" in content
    version_tokens = ("VERSION", "schemaVersion", "数据版本", "version mismatch", "版本不匹配")
    has_version = any(token in content for token in version_tokens)
    if has_ls and has_version:
        add(results, "PASS", "localStorage 版本治理迹象存在")
    elif has_ls:
        add(results, "WARN", "使用 localStorage 但未发现版本治理标记")
    else:
        add(results, "WARN", "未发现 localStorage 使用", "根据项目需求判断是否必要")

    # Render isolation.
    try_count = len(re.findall(r"\btry\s*\{", content))
    render_count = len(re.findall(r"\b\w+Render\s*\(", content))
    if try_count == 0:
        add(results, "WARN", "未发现异常隔离", "至少为核心渲染调用添加 try/catch")
    elif render_count and try_count >= 1:
        add(results, "PASS", "存在异常隔离", f"try={try_count}, render-like={render_count}")
    else:
        add(results, "WARN", "异常隔离数量无法判断", f"try={try_count}, render-like={render_count}")

    # Events and charts.
    event_count = len(re.findall(r"addEventListener\s*\(", content))
    add(results, "PASS" if event_count else "WARN", "事件绑定检查", f"addEventListener={event_count}")

    chart_libs = {
        "echarts": bool(re.search(r"\becharts\b", content, re.IGNORECASE)),
        "dayjs": bool(re.search(r"\bdayjs\b", content, re.IGNORECASE)),
        "marked": bool(re.search(r"\bmarked\b", content, re.IGNORECASE)),
    }
    detected = ", ".join(name for name, found in chart_libs.items() if found) or "none"
    add(results, "PASS" if detected != "none" else "WARN", "依赖使用检测", f"检测到: {detected}")

    # Version mark.
    has_semver = bool(re.search(r"V\d+\.\d+", content))
    add(results, "PASS" if has_semver else "WARN", "版本号标记", "已发现" if has_semver else "未发现 Vx.y 格式")

    # Credential heuristic.
    secret_patterns = [
        r"sk-[A-Za-z0-9]{16,}",
        r"mysql://[^\s\"']+:[^\s\"']+@",
        r"(?:password|passwd|pwd)\s*[:=]\s*[\"'][^\"']{6,}[\"']",
    ]
    hits = []
    for pattern in secret_patterns:
        hits.extend(re.findall(pattern, content, re.IGNORECASE))
    if hits:
        add(results, "FAIL", "疑似硬编码凭据", f"发现 {len(hits)} 处，请立即核查")
    else:
        add(results, "PASS", "未发现明显硬编码凭据")

    # Companion files.
    for filename in ("CHANGELOG.md", "useractivity.log"):
        found = (html_path.parent / filename).exists()
        add(results, "PASS" if found else "WARN", f"配套文件 {filename}", "存在" if found else "同目录未找到")

    # Output.
    widths = max(len(label) for _, label, _ in results)
    for status, label, detail in results:
        print(f"[{status:<4}] {label:<{widths}}  {detail}")

    fails = sum(1 for status, _, _ in results if status == "FAIL")
    warns = sum(1 for status, _, _ in results if status == "WARN")
    passes = sum(1 for status, _, _ in results if status == "PASS")
    print(f"\n汇总: PASS={passes}, WARN={warns}, FAIL={fails}")
    print("提示: 静态检查不能替代浏览器实测。")

    if fails:
        return 1
    if strict and warns:
        return 1
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a single-file offline HTML artifact.")
    parser.add_argument("html", type=Path, help="Path to index.html")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures")
    args = parser.parse_args()
    return validate(args.html, args.strict)


if __name__ == "__main__":
    sys.exit(main())
