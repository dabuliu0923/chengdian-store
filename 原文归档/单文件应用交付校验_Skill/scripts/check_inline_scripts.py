# -*- coding: utf-8 -*-
"""
提取 HTML 中所有内联 <script> 块，逐个执行 node --check。
只依赖 Python 标准库。

用法:
  python check_inline_scripts.py --html path/to/index.html
  python check_inline_scripts.py --html path/to/index.html --node "C:/node.exe" --verbose
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

SCRIPT_RE = re.compile(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', re.S | re.I)


def find_node(explicit=None):
    if explicit:
        return explicit
    found = shutil.which("node")
    if found:
        return found
    candidates = [
        "C:/Users/ASUS/.workbuddy/binaries/node/versions/22.22.2/node.exe",
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    return None


def main():
    ap = argparse.ArgumentParser(description="检查 HTML 内联脚本语法")
    ap.add_argument("--html", required=True, help="HTML 文件路径")
    ap.add_argument("--node", default=None, help="node 可执行文件路径（可选）")
    ap.add_argument("--verbose", action="store_true", help="输出每块首行与字节数")
    args = ap.parse_args()

    node = find_node(args.node)
    if not node or not os.path.isfile(node):
        print("[ERROR] 未找到 node，请用 --node 指定绝对路径", file=sys.stderr)
        return 2

    with open(args.html, encoding="utf-8") as f:
        html = f.read()

    blocks = SCRIPT_RE.findall(html)
    if not blocks:
        print("[WARN] 未发现内联 script 块")
        return 0

    print("发现内联 script 块:", len(blocks))
    failed = 0
    tmpdir = tempfile.mkdtemp(prefix="inline_check_")
    try:
        for i, code in enumerate(blocks, 1):
            tmp = os.path.join(tmpdir, "block_%d.js" % i)
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(code)
            r = subprocess.run([node, "--check", tmp], capture_output=True, text=True)
            lines = code.count("\n") + 1
            ok = r.returncode == 0
            status = "OK" if ok else "FAIL"
            extra = ""
            if args.verbose:
                first = code.strip().split("\n")[0][:60] if code.strip() else "(空)"
                extra = " | 行=%d 字节=%d 首行=%s" % (lines, len(code.encode("utf-8")), first)
            print("  block %d [%s]%s" % (i, status, extra))
            if not ok:
                failed += 1
                print("    " + (r.stdout or r.stderr).strip().replace("\n", "\n    "))
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    if failed:
        print("\n[FAIL] %d/%d 个内联脚本语法检查未通过" % (failed, len(blocks)))
        return 1
    print("\n[PASS] 全部 %d 个内联脚本语法检查通过" % len(blocks))
    return 0


if __name__ == "__main__":
    sys.exit(main())
