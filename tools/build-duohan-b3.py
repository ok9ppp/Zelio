# -*- coding: utf-8 -*-
"""A1 结果合并 → 最终 L5/L6（缺维度不排名）"""
import json
import os
import re
import warnings

warnings.filterwarnings("ignore")
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
from collections import defaultdict

TMP = r"C:\Users\admin\Documents\deepseek-harness\default-workspace\tmp"
SRC = os.path.join(TMP, "wf_duohan_all.json")
FTRES = os.path.join(TMP, "dh_fulltext_result.json")
PRICEP = os.path.join(TMP, "wf_prices.json")
ROOT = r"C:\Users\admin\Documents\WPSDrive\26731835\WPS云盘\中医量化系统数据库"
L5P = os.path.join(ROOT, "多汗", "L5和L6科学循证群体基线", "L5静态疗效数据库-多汗.xlsx")
L6P = os.path.join(ROOT, "多汗", "L5和L6科学循证群体基线", "L6方案汇总表-多汗.xlsx")
FEEP = os.path.join(ROOT, "多汗", "L5和L6科学循证群体基线", "静态费用表-多汗.xlsx")
L4M = os.path.join(ROOT, "结构表", "L4静态中医不良反应数据库.xlsx")

HDR = Font(bold=True, color="FFFFFF")
BLUE = PatternFill("solid", fgColor="2E75B6")
OK = PatternFill("solid", fgColor="E2EFDA")
NEW = PatternFill("solid", fgColor="FFF2CC")

PRICE = {k: v["price"] for k, v in json.load(open(PRICEP, encoding="utf-8")).items()}
for k, v in {"防风": 25, "熟地黄": 33, "生姜": 8, "大枣": 20, "饴糖": 12,
             "龙骨": 45, "麻黄根": 40, "浮小麦": 6}.items():
    PRICE.setdefault(k, v)

COMP = {
    "玉屏风散族": {"黄芪": 30, "白术": 15, "防风": 10},
    "生脉散族": {"人参": 9, "麦冬": 12, "五味子": 6},
    "桂枝汤族": {"桂枝": 9, "白芍": 9, "甘草": 6, "生姜": 9, "大枣": 3},
    "桂枝加龙骨牡蛎汤族": {"桂枝": 9, "白芍": 9, "甘草": 6, "生姜": 9, "大枣": 3, "龙骨": 30, "牡蛎": 30},
    "黄芪建中汤族": {"黄芪": 30, "桂枝": 9, "白芍": 18, "甘草": 6, "生姜": 9, "大枣": 3, "饴糖": 30},
    "六君子汤族": {"人参": 9, "白术": 9, "茯苓": 9, "甘草": 6, "陈皮": 6, "半夏": 9},
    "参麦止汗汤族": {"人参": 9, "麦冬": 12, "五味子": 6, "黄芪": 30, "浮小麦": 30, "麻黄根": 15},
    "当归六黄汤族": {"当归": 9, "地黄": 12, "熟地黄": 12, "黄芩": 9, "黄连": 6, "黄柏": 9, "黄芪": 30},
    "免煎颗粒族": {"黄芪": 30, "白术": 15, "防风": 10},
}

wb4 = openpyxl.load_workbook(L4M, data_only=True)
ws4 = wb4["表1不良反应总表"]
ADR = defaultdict(list)
for r in range(3, ws4.max_row + 1):
    if str(ws4.cell(r, 1).value or "").strip() != "中药":
        continue
    nm = str(ws4.cell(r, 2).value or "").strip()
    g = str(ws4.cell(r, 7).value or "")
    if nm:
        ADR[nm].append("禁用" if "禁用" in g else "高危" if "高危" in g else "中危" if "中危" in g else "低危")
wb4.close()
W = {"高危": 1.0, "中危": 0.0085, "低危": 0.0015}
PP = {"高危": 0.0005, "中危": 0.005, "低危": 0.05}


def s1(x):
    return x[0] if isinstance(x, list) and x else (x or "")


def days_of(t):
    for pat, mul in ((r"(\d{1,2})\s*周", 7), (r"(\d{1,2})\s*个月", 30), (r"(\d{1,3})\s*天", 1)):
        m = re.search(pat, t)
        if m:
            return int(m.group(1)) * mul
    return None


data = json.load(open(SRC, encoding="utf-8"))
ft = {x["id"]: x for x in json.load(open(FTRES, encoding="utf-8"))}

recs = []
for d in data["documents"]:
    p = d.get("Periodical") or {}
    title = s1(p.get("Title"))
    if "汗" not in title:
        continue
    ab = " ".join(p.get("Abstract") or [])
    ns = [float(x) for x in re.findall(r"(\d{1,5})\s*例", ab + title)]
    rates = [float(x) for x in re.findall(r"总有效率[^0-9]{0,6}(\d{1,3}(?:\.\d+)?)\s*%", ab)]
    if not rates:
        rates = [float(x) for x in re.findall(r"有效率[^0-9]{0,6}(\d{1,3}(?:\.\d+)?)\s*%", ab)]
    if not (ns and rates):
        continue
    did = p.get("Id") or ""
    days = days_of(ab)
    src = "摘要" if days else ""
    if not days and did in ft and ft[did].get("days"):
        dd = ft[did]["days"]
        if 7 <= dd <= 180:
            days, src = dd, "全文"
    fm = re.findall(r"([\u4e00-\u9fa5]{2,10}(?:汤|散|丸|饮|颗粒|口服液|膏|煎))", title)
    recs.append(dict(title=title, authors="、".join((p.get("Creator") or [])[:3]),
                     journal=s1(p.get("PeriodicalTitle")), year=p.get("PublishYear") or "",
                     n=int(max(ns)), rate=max(rates), days=days, days_src=src or "缺",
                     plan=fm[0] if fm else "", abstract=ab, doi=p.get("DOI") or "",
                     core="、".join(p.get("CorePeriodical") or []), id=did))

print(f"有效 {len(recs)}；有疗程 {sum(1 for x in recs if x['days'])}（摘要 {sum(1 for x in recs if x['days_src']=='摘要')}，全文 {sum(1 for x in recs if x['days_src']=='全文')}）")


def fam(x):
    s = x["plan"] + " " + x["title"]
    for k, v in [("玉屏风", "玉屏风散族"), ("生脉", "生脉散族"), ("参麦", "参麦止汗汤族"),
                 ("桂枝加龙骨牡蛎", "桂枝加龙骨牡蛎汤族"), ("桂枝汤", "桂枝汤族"),
                 ("黄芪建中", "黄芪建中汤族"), ("六君子", "六君子汤族"),
                 ("当归六黄", "当归六黄汤族"), ("颗粒", "免煎颗粒族")]:
        if k in s:
            return v
    return "其他自拟方族"


groups = defaultdict(list)
for x in recs:
    groups[fam(x)].append(x)

SUMMARY = []
for name, xs in groups.items():
    N = sum(x["n"] for x in xs)
    rate = round(sum(x["rate"] * x["n"] for x in xs) / N, 1)
    ds = [x["days"] for x in xs if x["days"]]
    days = sorted(ds)[len(ds) // 2] if ds else None
    comp = COMP.get(name) or {}
    if comp:
        unit = round(sum(PRICE.get(k, 30.0) / 1000 * v for k, v in comp.items()) * 2, 2)
    else:
        herbs = {}
        for x in xs:
            for m in re.finditer(r"([\u4e00-\u9fa5]{2,4})\s*(\d+(?:\.\d+)?)\s*g", x["abstract"]):
                nm, dd = m.group(1), float(m.group(2))
                if 3 <= dd <= 60:
                    herbs.setdefault(nm, dd)
        unit = round(sum(PRICE.get(k, 30.0) / 1000 * v for k, v in herbs.items()) * 2, 2) if herbs else None
    total = round(unit * days, 1) if (unit and days) else None
    R = 0.0
    for h in (comp or {}):
        for lv in ADR.get(h, []):
            if lv != "禁用":
                R += W[lv] * PP[lv]
    SUMMARY.append(dict(name=name, k=len(xs), N=N, rate=rate, days=days, days_k=len(ds),
                        unit=unit, total=total, R=round(min(R, 1), 6), herbs=len(comp)))

SUMMARY.sort(key=lambda s: -(s["rate"] or 0))

# ---- L5 ----
wb = openpyxl.load_workbook(L5P)
for sn in ("表二疗效证据数据", "表三候选与摘要"):
    if sn in wb.sheetnames:
        del wb[sn]
ws = wb.create_sheet("表二疗效证据数据")
ws.append(["表二　疗效证据数据（多汗；万方 5067 条 → 45 条有效；疗程来源标注）"])
ws.cell(1, 1).font = Font(bold=True, size=12)
H = ["序号", "疾病", "方案族", "方案名称", "文献题名", "期刊", "年", "核心库",
     "总人数", "有效率(%)", "疗程(天)", "疗程来源", "DOI", "证据灯", "五维齐全", "状态"]
for i, h in enumerate(H, 1):
    c = ws.cell(2, i); c.value = h; c.font = HDR; c.fill = BLUE
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
r = 3
for i, x in enumerate(sorted(recs, key=lambda z: -(z["rate"] or 0)), 1):
    full = "是" if x["days"] else "否"
    for j, v in enumerate([i, "多汗（汗证）", fam(x), x["plan"] or "缺", x["title"], x["journal"],
                           x["year"], x["core"] or "—", x["n"], x["rate"], x["days"] or "缺",
                           x["days_src"], x["doi"], "🟢" if x["core"] else "🟡", full, "待核"], 1):
        c = ws.cell(r, j); c.value = v
        c.fill = OK if full == "是" else NEW
        c.alignment = Alignment(wrap_text=True, vertical="top")
    r += 1
for i, w in enumerate([6, 14, 16, 14, 44, 20, 7, 12, 8, 9, 9, 9, 26, 7, 8, 8], 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.freeze_panes = "C3"

# ---- 费用 ----
wb = openpyxl.load_workbook(FEEP) if os.path.exists(FEEP) else openpyxl.Workbook()
if "表6药材与族费用" in wb.sheetnames:
    del wb["表6药材与族费用"]
ws = wb.create_sheet("表6药材与族费用")
ws.append(["表6　多汗药材单价与族费用（康美市场价 2026-12-12；售价=成本×2）"])
ws.cell(1, 1).font = Font(bold=True, size=12)
for i, h in enumerate(["方案族", "文献数", "样本", "药味", "单剂(元)", "疗程(天)", "疗程费(元)", "风险R", "疗程来源"], 1):
    c = ws.cell(2, i); c.value = h; c.font = HDR; c.fill = BLUE
r = 3
for s in SUMMARY:
    for i, v in enumerate([s["name"], s["k"], s["N"], s["herbs"] or "—", s["unit"] or "缺",
                           s["days"] or "缺", s["total"] or "缺", s["R"],
                           f"{s['days_k']}/{s['k']}篇" if s["days"] else "缺"], 1):
        c = ws.cell(r, i); c.value = v
        c.fill = OK if s["unit"] else NEW
        c.alignment = Alignment(wrap_text=True, vertical="top")
    r += 1
r += 1
ws.cell(r, 1).value = "■ 药材单价"
r += 1
for i, h in enumerate(["药材", "市场价(元/kg)", "售价(元/g)"], 1):
    c = ws.cell(r, i); c.value = h; c.font = Font(bold=True)
r += 1
for k in sorted(PRICE):
    ws.cell(r, 1).value = k
    ws.cell(r, 2).value = PRICE[k]
    ws.cell(r, 3).value = round(PRICE[k] / 1000 * 2, 4)
    r += 1
for i, w in enumerate([20, 8, 8, 7, 10, 9, 12, 12, 12], 1):
    ws.column_dimensions[get_column_letter(i)].width = w
wb.save(FEEP)
wb.close()

# ---- L6 ----
wb = openpyxl.load_workbook(L6P) if os.path.exists(L6P) else openpyxl.Workbook()
for sn in ("表1方案数据", "表2五维加权", "表3统计"):
    if sn in wb.sheetnames:
        del wb[sn]
w1 = wb.create_sheet("表1方案数据", 0)
w1.append(["表1　方案数据（多汗）"]); w1.cell(1, 1).font = Font(bold=True, size=12)
for i, h in enumerate(["方案ID", "方案族", "疗效(%)", "文献数", "样本", "疗程(天)", "单次费用",
                       "疗程费用", "风险R", "便利", "五维齐全"], 1):
    c = w1.cell(2, i); c.value = h; c.font = HDR; c.fill = BLUE
    c.alignment = Alignment(horizontal="center", wrap_text=True)
IDS = {}
r = 3
for idx, s in enumerate(SUMMARY, 1):
    pid = f"DH{idx:02d}"
    IDS[s["name"]] = pid
    full = "齐全" if (s["rate"] and s["days"] and s["unit"]) else "不全"
    for i, v in enumerate([pid, s["name"], s["rate"], s["k"], s["N"], s["days"] or "缺",
                           s["unit"] or "缺", s["total"] or "缺", s["R"], 0.9, full], 1):
        c = w1.cell(r, i); c.value = v
        c.fill = OK if full == "齐全" else NEW
        c.alignment = Alignment(wrap_text=True, vertical="top")
    r += 1
for i, w in enumerate([8, 20, 9, 8, 8, 9, 10, 12, 10, 7, 9], 1):
    w1.column_dimensions[get_column_letter(i)].width = w

w2 = wb.create_sheet("表2五维加权", 1)
w2.append(["表2　五维加权（缺任一维度不排名）"]); w2.cell(1, 1).font = Font(bold=True, size=12)
for i, h in enumerate(["方案ID", "方案族", "疗效", "时间", "金钱", "风险", "便利", "加权总分", "优势", "劣势", "排名"], 1):
    c = w2.cell(2, i); c.value = h; c.font = HDR; c.fill = BLUE
    c.alignment = Alignment(horizontal="center", wrap_text=True)
MAXD = max([s["days"] for s in SUMMARY if s["days"]] or [90])
r = 3
ranks = []
for s in SUMMARY:
    if not (s["rate"] and s["days"] and s["unit"]):
        continue
    v_eff = s["rate"] / 100
    v_time = 1 - s["days"] / MAXD
    v_money = 1 / (1 + s["total"] / 1000)
    v_risk = 1 - s["R"]
    sc = v_eff * .25 + v_time * .15 + v_money * .15 + v_risk * .35 + 0.9 * .10
    dims = {"疗效": v_eff, "时间": v_time, "金钱": v_money, "风险": v_risk, "便利": 0.9}
    for i, v in enumerate([IDS[s["name"]], s["name"], round(v_eff, 4), round(v_time, 4),
                           round(v_money, 4), round(v_risk, 6), 0.9, round(sc, 4),
                           max(dims, key=dims.get), min(dims, key=dims.get), ""], 1):
        c = w2.cell(r, i); c.value = v
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for c in (3, 4, 5):
        w2.cell(r, c).number_format = "0.000"
    ranks.append((r, sc, s["name"]))
    r += 1
ranks.sort(key=lambda x: -x[1])
for rank, (rr, sc, nm) in enumerate(ranks, 1):
    w2.cell(rr, 11).value = rank
    if rank == 1:
        for c in range(1, 12):
            w2.cell(rr, c).fill = OK
for i, w in enumerate([8, 20, 8, 8, 8, 8, 7, 10, 8, 8, 7], 1):
    w2.column_dimensions[get_column_letter(i)].width = w

w3 = wb.create_sheet("表3统计", 2)
for i, h in enumerate(["统计项", "值", "说明"], 1):
    c = w3.cell(1, i); c.value = h; c.font = HDR; c.fill = BLUE
stats = [["检索命中", 5067, "万方 2016–2026"], ["抓取", 5067, "全量"],
         ["有效证据", len(recs), "例数+有效率"], ["有疗程", sum(1 for x in recs if x["days"]), "摘要+全文"],
         ["全文下载", len(ft), "24 篇"],
         ["方案族", len(SUMMARY), ""], ["排名数", len(ranks), "五维齐全"]]
r = 2
for row in stats:
    for i, v in enumerate(row, 1):
        w3.cell(r, i).value = v
    r += 1
w3.column_dimensions["A"].width = 20
w3.column_dimensions["B"].width = 18
w3.column_dimensions["C"].width = 30
wb.save(L6P)
wb.close()

lines = ["■ 族"]
for s in SUMMARY:
    lines.append(f"{s['name']}: {s['k']}篇 n={s['N']} 有效率{s['rate']}% 疗程{s['days'] or '缺'}({s['days_k']}篇) 单剂{s['unit']} 疗程费{s['total'] or '缺'} R={s['R']}")
lines.append("")
lines.append("■ 排名")
for rank, (rr, sc, nm) in enumerate(ranks, 1):
    lines.append(f"{rank}. {nm} {sc:.4f}")
open(os.path.join(TMP, "dh_final3.txt"), "w", encoding="utf-8").write("\n".join(lines))
print("done")
