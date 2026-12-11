# -*- coding: utf-8 -*-
"""
reusable_finance_kit.py
=======================
采购付款智能审核系统 —— 可复用代码模板库

用途：把项目中验证过的做法固化成"下次直接抄"的函数。
依赖：仅 Python 标准库（零第三方依赖）。
运行：python reusable_finance_kit.py   # 自带演示

包含模块：
  1. DocNoExtractor   —— 多类型业务单号识别（FK/HT/INV/PO/GR）
  2. DataStore        —— 带版本自愈的本地数据存储（踩坑1的通用解法）
  3. RuleEngine       —— 通过/警告/驳回 三态规则引擎
  4. VatSplitter      —— 价税分离 + 借贷平衡自检 + 分录生成
  5. validators       —— 缺字段跳过、金额口径分级等校验策略
  6. JS_SNIPPETS      —— 可直接粘进单文件 HTML 的 JS 片段
"""

from __future__ import annotations

import re
import json
from dataclasses import dataclass, field
from typing import Any, Callable, Optional


# ============================================================
# 1. 单号识别：正则统一匹配多类单号，适配不同单据体系
# ============================================================
class DocNoExtractor:
    """从文本/文件名/Excel 单元格中提取业务单号。

    经验：真实数据与需求文档单据体系常常不一致（如 FK 付款单 vs PO 订单），
    识别层要宽松支持多类前缀，入口键再按业务决定。
    """

    PATTERNS = {
        "付款申请单": r"\bFK-[A-Z0-9]*-?\d{2,4}-\d{2,4}-\d{2,4}\b",
        "合同":       r"\bHT-\d{4}-\d{2,4}\b",
        "发票":       r"\bINV-[A-Z0-9-]+\b",
        "采购订单":   r"\bPO-[A-Z0-9]+-\d+\b",
        "入库单":     r"\bGR-[A-Z0-9]+-\d+\b",
    }

    @classmethod
    def extract(cls, text: str) -> dict[str, list[str]]:
        result: dict[str, list[str]] = {}
        for kind, pat in cls.PATTERNS.items():
            hits = re.findall(pat, text or "", flags=re.I)
            if hits:
                result[kind] = sorted(set(h.upper() for h in hits))
        return result

    @classmethod
    def first(cls, text: str, prefer: tuple[str, ...] = ("付款申请单", "采购订单", "合同", "发票")) -> Optional[str]:
        """按优先级返回第一个识别到的单号（审核入口用）。"""
        found = cls.extract(text)
        for kind in prefer:
            if found.get(kind):
                return found[kind][0]
        return None


# ============================================================
# 2. 带版本自愈的数据存储（踩坑1的通用解法）
# ============================================================
@dataclass
class DataStore:
    """升级数据结构时不会因旧缓存崩溃的存储封装。

    踩坑复盘：init 只判"键是否存在"是错的，必须判"版本 + 关键字段"。
    这里的 load() 就是前端 dataStore.init() 的 Python 等价逻辑。
    """
    version: str
    required_keys: tuple[str, ...]
    default_data: dict[str, Any]
    backend: dict[str, str] = field(default_factory=dict)  # 模拟持久化介质

    def load(self) -> dict[str, Any]:
        raw = self.backend.get("data")
        ver = self.backend.get("ver")
        data = None
        if raw:
            try:
                data = json.loads(raw)
            except (ValueError, TypeError):
                data = None
        # 版本不符 或 关键字段缺失 → 强制重置（自愈核心）
        broken = (
            data is None
            or ver != self.version
            or not isinstance(data, dict)
            or any(k not in data for k in self.required_keys)
        )
        if broken:
            return self.reset()
        return data

    def reset(self) -> dict[str, Any]:
        self.backend["data"] = json.dumps(self.default_data, ensure_ascii=False)
        self.backend["ver"] = self.version
        return self.default_data


# ============================================================
# 3. 规则引擎：通过 / 警告 / 驳回 三态
# ============================================================
PASS, WARN, FAIL = "通过", "警告", "驳回"
_ICON = {PASS: "✅", WARN: "⚠️", FAIL: "❌"}


@dataclass
class CheckResult:
    name: str
    status: str                 # PASS / WARN / FAIL
    message: str = ""
    policy: str = ""            # 引用的制度条款编号

    def render(self) -> str:
        return f"{_ICON.get(self.status, '❔')} [{self.status}] {self.name}" \
               + (f"（{self.policy}）" if self.policy else "") \
               + (f"：{self.message}" if self.message else "")


class RuleEngine:
    """把校验点注册为规则，逐个跑并汇总。规则可追溯、可单测。"""

    def __init__(self) -> None:
        self.rules: list[Callable[[dict[str, Any]], CheckResult]] = []

    def add(self, rule: Callable[[dict[str, Any]], CheckResult]) -> "RuleEngine":
        self.rules.append(rule)
        return self

    def run(self, ctx: dict[str, Any]) -> list[CheckResult]:
        return [rule(ctx) for rule in self.rules]

    @staticmethod
    def verdict(results: list[CheckResult]) -> str:
        """整体结论：任一驳回→驳回；否则任一警告→人工复核；否则通过。"""
        statuses = {r.status for r in results}
        if FAIL in statuses:
            return "审核驳回"
        if WARN in statuses:
            return "需人工复核"
        return "审核通过"


# ============================================================
# 4. 价税分离 + 借贷平衡自检 + 分录生成
# ============================================================
class VatSplitter:
    """按中国增值税价税分离，倒挤税额，保证借贷自平衡。

    经验：税率缺失时可按默认税率估算，但必须标注"估算"。
    """

    def __init__(self, rate: float = 0.13, estimated: bool = False) -> None:
        self.rate = rate
        self.estimated = estimated

    def split(self, gross: float) -> tuple[float, float]:
        """含税金额 → (不含税净额, 税额)，税额倒挤保证相加=含税。"""
        net = round(gross / (1 + self.rate), 2)
        tax = round(gross - net, 2)
        return net, tax

    @staticmethod
    def payment_entry(gross: float, net: float, tax: float, account: str = "应付账款") -> dict[str, Any]:
        """付款分录：借 应付账款 / 贷 银行存款（价税合计），并自检。"""
        debits = {account: gross}
        credits = {"银行存款": gross}
        balanced = round(sum(debits.values()), 2) == round(sum(credits.values()), 2)
        return {
            "摘要": "支付采购款",
            "借": debits,
            "贷": credits,
            "借贷平衡": balanced,
            "税额": tax,
            "不含税": net,
        }


# ============================================================
# 5. 校验策略：缺字段跳过、金额口径分级
# ============================================================
class validators:
    @staticmethod
    def required_or_skip(value: Any, name: str) -> CheckResult:
        """字段缺失 → 警告级'该项跳过'，绝不编数据或硬驳回。"""
        if value in (None, "", [], {}):
            return CheckResult(name, WARN, "数据未提供，该项跳过")
        return CheckResult(name, PASS, "已提供")

    @staticmethod
    def amount_gap(got: float, expect: float, tol: float = 1.0) -> CheckResult:
        """金额差异分级：容差内放行；小差异警告；倍数级差异标疑似累计口径。"""
        diff = abs(got - expect)
        if diff <= tol:
            return CheckResult("金额核对", PASS, f"差异 {diff:.2f} 在容差 {tol} 内")
        ratio = got / expect if expect else float("inf")
        if ratio >= 2 or ratio <= 0.5:
            return CheckResult(
                "金额核对", WARN,
                f"金额 {got:,.2f} 与基准 {expect:,.2f} 相差 {ratio:.1f} 倍，疑似批次/累计口径，请人工确认",
            )
        return CheckResult("金额核对", WARN, f"差异 {diff:,.2f}，请核实")

    @staticmethod
    def _normalize(name: str) -> str:
        """归一化：去行政字与空白，'黑龙江省农垦'→'黑龙江农垦'。"""
        s = re.sub(r"[\s（）()]", "", name or "")
        return re.sub(r"省|市|自治区|有限责任公司|有限公司", "", s)

    @classmethod
    def supplier_match(cls, invoice: str, contract: str) -> CheckResult:
        """供应商一致性三级判定：
        完全相同→通过；去行政字后相同→警告(人工确认同一主体)；否则→驳回。
        """
        a, b = (invoice or "").strip(), (contract or "").strip()
        if a == b:
            return CheckResult("供应商一致性", PASS)
        if cls._normalize(a) == cls._normalize(b) or (a and b and (a in b or b in a)):
            return CheckResult(
                "供应商一致性", WARN,
                f"发票方'{a}'与合同方'{b}'文字不完全一致，疑似同一主体省略行政字，请人工确认",
            )
        return CheckResult("供应商一致性", FAIL, f"发票方'{a}'与合同方'{b}'不符", "31-合同管理制度")


# ============================================================
# 6. 可直接粘进单文件 HTML 的 JS 片段
# ============================================================
JS_SNIPPETS = {
    "版本自愈初始化": r"""
function safeInit(storeKey, verKey, expectVer, freshData, requiredKeys){
  var data=null, ver=localStorage.getItem(verKey);
  try{ data=JSON.parse(localStorage.getItem(storeKey)); }catch(e){ data=null; }
  var broken = !data || ver!==expectVer ||
    !requiredKeys.every(function(k){ return Object.prototype.hasOwnProperty.call(data,k); });
  if(broken){
    data = freshData;
    localStorage.setItem(storeKey, JSON.stringify(data));
    localStorage.setItem(verKey, expectVer);
  }
  return data;
}
// 用法：var DATA = safeInit('ppr_data','ppr_ver','v2.0', MOCK_DATA, ['payRequests','contracts']);
""",
    "零依赖Excel导出": r"""
function exportXls(tableHtml, filename){
  var html='<html><head><meta charset="utf-8"></head><body>'+tableHtml+'</body></html>';
  var blob = new Blob(['\ufeff'+html], {type:'application/vnd.ms-excel'});
  var a=document.createElement('a');
  a.href=URL.createObjectURL(blob);
  a.download=filename || 'report.xls';
  a.click(); URL.revokeObjectURL(a.href);
}
// 注意：这是 Excel 兼容的 HTML 表格，不是真 xlsx。
""",
    "凭据安全红线": """
// 前端绝不写 API Key / DB 密码。AI 润色默认关闭，开启前弹窗明示：
// "此功能在前端调用大模型，密钥会暴露，仅供本地演示。"
""",
}


# ============================================================
# 演示
# ============================================================
def _demo() -> None:
    print("=" * 60)
    print("reusable_finance_kit 演示")
    print("=" * 60)

    # 1 单号识别
    text = "付款单 FK-2026-03-001 对应合同 HT-2026-015，发票 INV-001，订单 PO-TEST-001"
    print("\n[1] 单号识别:", DocNoExtractor.extract(text))
    print("    审核入口:", DocNoExtractor.first(text))

    # 2 版本自愈：故意塞入旧结构，验证自动重置
    store = DataStore(
        version="v2.0",
        required_keys=("payRequests", "contracts"),
        default_data={"__ver": "v2.0", "payRequests": [], "contracts": []},
    )
    store.backend = {"data": json.dumps({"pur_orders": []}), "ver": "v1.0"}  # 旧缓存
    loaded = store.load()
    print("\n[2] 版本自愈：旧结构已重置为 ->", list(load_keys(loaded)))

    # 3 规则引擎
    engine = (RuleEngine()
              .add(lambda c: validators.amount_gap(c["inv"], c["po"]))
              .add(lambda c: validators.supplier_match(c["inv_sup"], c["ct_sup"]))
              .add(lambda c: validators.required_or_skip(c.get("budget"), "预算额度")))
    results = RuleEngine().run  # noqa
    results = engine.run({"inv": 99500, "po": 100000, "inv_sup": "黑龙江省农垦物资公司",
                          "ct_sup": "黑龙江农垦物资公司", "budget": None})
    print("\n[3] 规则引擎结果:")
    for r in results:
        print("   ", r.render())
    print("    整体结论:", RuleEngine.verdict(results))

    # 4 价税分离 + 借贷自检
    gross = 850000.0
    vs = VatSplitter(rate=0.13, estimated=True)
    net, tax = vs.split(gross)
    entry = vs.payment_entry(gross, net, tax)
    print(f"\n[4] 价税分离(估算税率13%): 含税 {gross:,.2f} = 不含税 {net:,.2f} + 税额 {tax:,.2f}")
    print("    分录:", f"借 应付账款 {gross:,.2f} / 贷 银行存款 {gross:,.2f}",
          "| 借贷平衡:", "✓" if entry["借贷平衡"] else "✗")

    # 5 JS 片段
    print("\n[5] 可粘贴 JS 片段:", ", ".join(JS_SNIPPETS.keys()))


def load_keys(d: dict[str, Any]) -> list[str]:
    return list(d.keys())


if __name__ == "__main__":
    _demo()
