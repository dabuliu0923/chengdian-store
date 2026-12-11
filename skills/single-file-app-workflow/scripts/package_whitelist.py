# -*- coding: utf-8 -*-
"""
按白名单打包 ZIP，执行完整性校验与凭据泄漏扫描。
只依赖 Python 标准库。

配置文件示例:
{
  "source": "/path/to/project",
  "output": "/path/to/delivery.zip",
  "files": ["index.html", "CHANGELOG.md", "server/server.js"],
  "denyPatterns": [".env$", "node_modules", "\\.log$"]
}

用法:
  python package_whitelist.py --config release.json
"""
import argparse
import json
import os
import re
import sys
import zipfile

DEFAULT_SCAN = [
    ("API_KEY=", re.compile(r'api[_-]?key\s*=\s*["\'][^"\'\s]{8,}', re.I)),
    ("PASSWORD=", re.compile(r'password\s*=\s*["\'][^"\'\s]{4,}', re.I)),
    ("PRIVATE_KEY", re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----')),
    ("INTERNAL_IP", re.compile(r'\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|'
                               r'172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|'
                               r'192\.168\.\d{1,3}\.\d{1,3}|'
                               r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})\b')),
]


def load_config(path):
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    for key in ("source", "output", "files"):
        if key not in cfg:
            raise ValueError("配置缺少必填字段: " + key)
    return cfg


def collect(cfg):
    source = cfg["source"]
    denies = [re.compile(p, re.I) for p in cfg.get("denyPatterns", [])]
    picked, skipped = [], []
    for rel in cfg["files"]:
        full = os.path.join(source, rel.replace("/", os.sep))
        if not os.path.isfile(full):
            skipped.append((rel, "文件不存在"))
            continue
        if any(p.search(rel) for p in denies):
            skipped.append((rel, "命中 denyPatterns"))
            continue
        picked.append((rel, full))
    return picked, skipped


def leak_scan(zf, extra_patterns=None):
    patterns = list(DEFAULT_SCAN)
    for name, pat in (extra_patterns or []):
        patterns.append((name, re.compile(pat, re.I)))
    hits = []
    for name in zf.namelist():
        if name.endswith((".png", ".jpg", ".gif", ".ico", ".pdf")):
            continue
        try:
            text = zf.read(name).decode("utf-8", errors="ignore")
        except Exception:
            continue
        for label, pat in patterns:
            for m in pat.finditer(text):
                line = text.count("\n", 0, m.start()) + 1
                hits.append((name, line, label, m.group(0)[:60]))
    return hits


def main():
    ap = argparse.ArgumentParser(description="白名单打包 + 完整性校验 + 泄漏扫描")
    ap.add_argument("--config", required=True, help="JSON 配置文件路径")
    ap.add_argument("--no-scan", action="store_true", help="跳过泄漏扫描")
    args = ap.parse_args()

    cfg = load_config(args.config)
    picked, skipped = collect(cfg)

    print("白名单文件: %d 个" % len(picked))
    for rel, _ in skipped:
        print("  [SKIP] %s (%s)" % (rel, _))
    if not picked:
        print("[ERROR] 没有可打包文件", file=sys.stderr)
        return 2

    out = cfg["output"]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel, full in picked:
            zf.write(full, rel)

    with zipfile.ZipFile(out) as zf:
        bad = zf.testzip()
        if bad:
            print("[FAIL] 完整性校验失败: %s" % bad, file=sys.stderr)
            return 1
        print("[PASS] 完整性校验通过")
        print("输出: %s (%d 条目, %d 字节)" %
              (out, len(zf.namelist()), os.path.getsize(out)))
        if not args.no_scan:
            hits = leak_scan(zf)
            if not hits:
                print("[PASS] 泄漏扫描未发现命中")
            else:
                print("[WARN] 泄漏扫描命中 %d 处，请逐条人工判断" % len(hits))
                for name, line, label, val in hits:
                    print("  %s:%d [%s] %s" % (name, line, label, val))
    return 0


if __name__ == "__main__":
    sys.exit(main())
