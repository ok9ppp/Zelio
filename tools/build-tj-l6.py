# -*- coding: utf-8 -*-
"""痛经 L6 重建：族归并 + 经典方剂量算药费 + 五维排名"""
import warnings, io, os, re
warnings.filterwarnings("ignore")
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
from collections import defaultdict

ROOT = r"C:\Users\admin\Documents\WPSDrive\26731835\WPS云盘\中医量化系统数据库"
TJ = os.path.join(ROOT, "痛经")
L5P = os.path.join(TJ, "L5和L6科学循证群体基线", "L5静态疗效数据库-痛经.xlsx")
L6P = os.path.join(TJ, "L5和L6科学循证群体基线", "L6方案汇总表-痛经.xlsx")
FEEP = os.path.join(TJ, "L5和L6科学循证群体基线", "静态费用表-痛经.xlsx")
L4M = os.path.join(ROOT, "结构表", "L4静态中医不良反应数据库.xlsx")

HDR = Font(bold=True, color="FFFFFF"); BLUE = PatternFill("solid", fgColor="2E75B6")
OK = PatternFill("solid", fgColor="E2EFDA"); NEW = PatternFill("solid", fgColor="FFF2CC")

# ---------- 价格（元/kg） ----------
PRICE = {}
for line in io.open(r"C:\Users\admin\Documents\deepseek-harness\default-workspace\tmp\tj_prices.txt", encoding="utf-8").read().split("\n"):
    m = re.match(r"(.+?):\s*([\d.]+)\s*元/kg", line.strip())
    if m:
        PRICE[m.group(1)] = float(m.group(2))
PRICE.update({"熟地黄": 33.0, "元胡": PRICE.get("延胡索", 52.0), "丹皮": PRICE.get("牡丹皮", 72.0)})
for k in ["人参", "阿胶", "通草", "大枣", "生姜", "牡丹皮", "乌药"]:
    PRICE.setdefault(k, 60.0)

# ---------- 经典方组成（教材/药典常用量，g） ----------
COMP = {
 "少腹逐瘀汤族": {"小茴香":3,"干姜":6,"延胡索":9,"没药":6,"当归":9,"川芎":6,"肉桂":3,"赤芍":9,"蒲黄":9,"五灵脂":9},
 "温经汤族": {"吴茱萸":9,"当归":6,"白芍":6,"川芎":6,"人参":6,"桂枝":6,"阿胶":9,"牡丹皮":6,"生姜":6,"甘草":6,"半夏":6,"麦冬":9},
 "膈下逐瘀汤族": {"五灵脂":6,"当归":9,"川芎":6,"桃仁":9,"牡丹皮":6,"赤芍":6,"乌药":6,"延胡索":3,"甘草":9,"香附":5,"红花":9,"枳壳":5},
 "当归四逆汤族": {"当归":9,"桂枝":9,"白芍":9,"细辛":3,"甘草":6,"通草":6},
 "当归芍药散族": {"当归":9,"白芍":18,"川芎":6,"茯苓":12,"白术":12,"泽泻":12},
 "四逆汤族": {"附子":9,"干姜":9,"甘草":6},
 "痛消饮族": None,
 "内异止痛方族": None,
 "调周法族": None,
 "定坤丹族": None,
 "自拟方族": None,
 "艾灸类族": None,
 "针刺类族": None,
 "外敷类族": None,
}

# ---------- L4 ----------
wb4 = openpyxl.load_workbook(L4M, data_only=True); ws4 = wb4["表1不良反应总表"]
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

# ---------- L5 ----------
wb = openpyxl.load_workbook(L5P, data_only=True); ws = wb["表二疗效证据数据"]
L5 = []
for r in range(3, ws.max_row + 1):
    d = str(ws.cell(r, 2).value or "")
    if not d:
        continue
    L5.append(dict(sec=d == "继发性", plan=str(ws.cell(r, 3).value or ""),
                   regimen=str(ws.cell(r, 4).value or ""), n=ws.cell(r, 7).value or 0,
                   eff=ws.cell(r, 8).value or 0, days=ws.cell(r, 12).value,
                   light=str(ws.cell(r, 17).value or "")))
wb.close()

def fam(x):
    s = x["plan"] + " " + x["regimen"]
    for k, name in [("少腹逐瘀", "少腹逐瘀汤族"), ("温经汤", "温经汤族"), ("膈下逐瘀", "膈下逐瘀汤族"),
                    ("当归四逆", "当归四逆汤族"), ("当归芍药", "当归芍药散族"), ("痛消饮", "痛消饮族"),
                    ("内异止痛", "内异止痛方族"), ("四逆汤", "四逆汤族"), ("调周法", "调周法族"),
                    ("定坤丹", "定坤丹族")]:
        if k in s:
            return name
    if any(k in s for k in ["灸", "雷火"]):
        return "艾灸类族"
    if any(k in s for k in ["针", "埋线", "揿针", "浮针"]):
        return "针刺类族"
    if any(k in s for k in ["热奄包", "封包", "贴敷", "足浴", "熏蒸", "热罨", "离子导入", "蜡疗"]):
        return "外敷类族"
    return "自拟方族"

groups = defaultdict(list)
for x in L5:
    if not x["sec"]:
        groups[fam(x)].append(x)

def parse_herbs(txt):
    got = {}
    for m in re.finditer(r"([\u4e00-\u9fa5]{2,4})\s*(\d+(?:\.\d+)?)\s*(?:g|克)", txt):
        nm = m.group(1)
        if any(k in nm for k in ["治疗", "观察", "对照", "每日", "每次", "水煎", "口服", "月经", "连续"]):
            continue
        d = float(m.group(2))
        if 1 <= d <= 60:
            got[nm] = max(got.get(nm, 0), d)
    return got

THERAPY = {"艾灸类族", "针刺类族", "外敷类族"}
SUM = []
for name, xs in groups.items():
    N = sum(x["n"] for x in xs if isinstance(x["n"], (int, float)))
    E = sum(x["eff"] for x in xs if isinstance(x["eff"], (int, float)))
    days = [x["days"] for x in xs if isinstance(x["days"], (int, float)) and x["days"] > 0]
    dmed = sorted(days)[len(days) // 2] if days else None
    # 组方：优先经典方，否则取能解析出药味最多的一行
    comp = COMP.get(name)
    comp_src = "教材/药典常用量"
    if not comp:
        best = None
        for x in xs:
            h = parse_herbs(x["regimen"])
            if h and (best is None or len(h) > len(best)):
                best = h
        comp = best or {}
        comp_src = "文献原文剂量"
    if name in THERAPY:
        unit = 100.0                     # 理疗 100 元/项
        total = unit * 21                # 每周期 7 次 × 3 周期
        market = None
    else:
        market = sum(PRICE.get(k, 60.0) / 1000 * v for k, v in comp.items()) if comp else None
        unit = round(market * 2, 2) if market else None
        total = round(unit * dmed, 1) if (unit and dmed) else None
    R = 0.0
    for h in comp:
        for lv in ADR.get(h, []):
            if lv != "禁用":
                R += W[lv] * PP[lv]
    rate_v = round(E / N * 100, 1) if (N and E and E > 0) else None
    SUM.append(dict(name=name, k=len(xs), N=N, E=E, rate=rate_v,
                    days=dmed, n_herbs=len(comp), comp_src=comp_src,
                    market=round(market, 2) if market else None, unit=unit, total=total,
                    R=round(min(R, 1), 6),
                    light="🟢" if any("🟢" in x["light"] for x in xs) else "🟡"))

SUM.sort(key=lambda s: -(s["rate"] or 0))

# ---------- 表6 ----------
wb = openpyxl.load_workbook(FEEP)
if "表6药材单价参考" in wb.sheetnames:
    del wb["表6药材单价参考"]
ws = wb.create_sheet("表6药材单价参考")
ws.append(["表6　痛经药材单价 + 各族费用（市场价：康美中药网 2026-12-12；饮片售价=成本×2）"])
ws.cell(1, 1).font = Font(bold=True, size=12)
for i, h in enumerate(["药材", "市场价(元/kg)", "成本(元/g)", "售价(元/g)", "来源"], 1):
    c = ws.cell(2, i); c.value = h; c.font = HDR; c.fill = BLUE
    c.alignment = Alignment(horizontal="center", vertical="center")
r = 3
for k in sorted(PRICE):
    ws.cell(r, 1).value = k; ws.cell(r, 2).value = PRICE[k]
    ws.cell(r, 3).value = round(PRICE[k] / 1000, 4); ws.cell(r, 4).value = round(PRICE[k] / 1000 * 2, 4)
    ws.cell(r, 5).value = "估" if k in ("熟地黄", "人参", "阿胶", "通草", "大枣", "生姜", "牡丹皮", "乌药") else "康美"
    for c in (2, 3, 4):
        ws.cell(r, c).number_format = "0.000"
    r += 1
r += 1
ws.cell(r, 1).value = "■ 各族费用"; ws.cell(r, 1).font = Font(bold=True, size=11)
r += 1
for i, h in enumerate(["方案族", "篇数", "样本", "药味数", "组方来源", "单剂/单次(元)", "疗程天", "疗程费(元)"], 1):
    c = ws.cell(r, i); c.value = h; c.font = Font(bold=True); c.fill = PatternFill("solid", fgColor="DEEBF7")
r += 1
for s in SUM:
    vals = [s["name"], s["k"], s["N"], s["n_herbs"] or "—", s["comp_src"],
            s["unit"] if s["unit"] else "—", s["days"] or "缺", s["total"] if s["total"] else "缺"]
    for i, v in enumerate(vals, 1):
        c = ws.cell(r, i); c.value = v; c.fill = OK if s["unit"] else NEW
        c.alignment = Alignment(wrap_text=True, vertical="top")
    r += 1
for i, w in enumerate([16, 8, 8, 8, 20, 14, 9, 12], 1):
    ws.column_dimensions[get_column_letter(i)].width = w
wb.save(FEEP); wb.close()

# ---------- L6 ----------
wb = openpyxl.load_workbook(L6P)
for sn in ("表1方案数据", "表2五维加权", "表3统计", "表5待补维度"):
    if sn in wb.sheetnames:
        del wb[sn]
w1 = wb.create_sheet("表1方案数据", 1)
w1.append(["表1　方案数据（族归并；来源：痛经100条 44 篇）"]); w1.cell(1, 1).font = Font(bold=True, size=12)
H1 = ["方案ID", "疾病", "方案族", "疗效(%)", "篇数", "样本", "疗程(天)", "单次费用", "痊愈费用",
      "风险R", "便利", "五维齐全", "证据灯", "费用来源"]
for i, h in enumerate(H1, 1):
    c = w1.cell(2, i); c.value = h; c.font = HDR; c.fill = BLUE
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
IDS = {}
r = 3
for idx, s in enumerate(SUM, 1):
    pid = f"TJ{idx:02d}"
    IDS[s["name"]] = pid
    conv = 0.6 if (s["name"] in THERAPY) else 0.9
    full = "齐全" if (s["rate"] and s["days"] and s["unit"]) else "不全"
    vals = [pid, "痛经（原发性）", s["name"], s["rate"] if s["rate"] is not None else "缺",
            s["k"], s["N"], s["days"] or "缺", s["unit"] or "缺", s["total"] or "缺",
            s["R"], conv, full, s["light"], s["comp_src"]]
    for i, v in enumerate(vals, 1):
        c = w1.cell(r, i); c.value = v
        c.fill = OK if full == "齐全" else NEW
        c.alignment = Alignment(wrap_text=True, vertical="top")
    r += 1
for i, w in enumerate([8, 14, 18, 9, 7, 8, 9, 11, 11, 10, 7, 9, 8, 18], 1):
    w1.column_dimensions[get_column_letter(i)].width = w

w2 = wb.create_sheet("表2五维加权", 2)
w2.append(["表2　五维加权（五维齐全才排名）"]); w2.cell(1, 1).font = Font(bold=True, size=12)
H2 = ["方案ID", "方案族", "疗效", "时间", "金钱", "风险", "便利", "加权总分", "优势", "劣势", "排名"]
for i, h in enumerate(H2, 1):
    c = w2.cell(2, i); c.value = h; c.font = HDR; c.fill = BLUE
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
MAXD = max([s["days"] for s in SUM if s["days"]] or [90])
r = 3; ranks = []
for s in SUM:
    if not (s["rate"] and s["days"] and s["unit"]):
        continue
    v_eff = s["rate"] / 100
    v_time = 1 - s["days"] / MAXD
    v_money = 1 / (1 + s["total"] / 1000)
    v_risk = 1 - s["R"]
    v_conv = 0.6 if s["name"] in THERAPY else 0.9
    sc = v_eff * .25 + v_time * .15 + v_money * .15 + v_risk * .35 + v_conv * .10
    dims = {"疗效": v_eff, "时间": v_time, "金钱": v_money, "风险": v_risk, "便利": v_conv}
    vals = [IDS[s["name"]], s["name"], round(v_eff, 4), round(v_time, 4), round(v_money, 4),
            round(v_risk, 6), v_conv, round(sc, 4), max(dims, key=dims.get), min(dims, key=dims.get), ""]
    for i, v in enumerate(vals, 1):
        c = w2.cell(r, i); c.value = v
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for c in (3, 4, 5):
        w2.cell(r, c).number_format = "0.000"
    ranks.append((r, sc, s["name"]))
    r += 1
ranks.sort(key=lambda x: -x[1])
for rank, (rr, sc, nm) in enumerate(ranks, 1):
    w2.cell(rr, 11).value = rank
    if rank <= 3:
        for c in range(1, 12):
            w2.cell(rr, c).fill = OK if rank == 1 else PatternFill("solid", fgColor="D9E1F2")
for i, w in enumerate([8, 18, 8, 8, 8, 8, 7, 10, 8, 8, 7], 1):
    w2.column_dimensions[get_column_letter(i)].width = w

w3 = wb.create_sheet("表3统计", 3)
w3.append(["表3　统计"]); w3.cell(1, 1).font = Font(bold=True, size=12)
for i, h in enumerate(["统计项", "值", "说明"], 1):
    c = w3.cell(2, i); c.value = h; c.font = HDR; c.fill = BLUE
total_n = sum(s["N"] for s in SUM)
stats = [
 ["方案族数", len(SUM), "44 篇文献归并"],
 ["参与排名族数", len(ranks), "五维齐全"],
 ["文献篇数", sum(s["k"] for s in SUM), ""],
 ["样本合计（人次）", total_n, "同族多篇相加"],
 ["最高分族", ranks[0][2] if ranks else "—", f"{ranks[0][1]:.4f}" if ranks else "—"],
 ["最低分族", ranks[-1][2] if ranks else "—", f"{ranks[-1][1]:.4f}" if ranks else "—"],
 ["平均加权总分", f"{sum(x[1] for x in ranks)/len(ranks):.4f}" if ranks else "—", ""],
 ["疗程费区间", f"{min(s['total'] for s in SUM if s['total'])}–{max(s['total'] for s in SUM if s['total'])} 元", "含理疗"],
]
r = 3
for row in stats:
    for i, v in enumerate(row, 1):
        w3.cell(r, i).value = v
        w3.cell(r, i).alignment = Alignment(wrap_text=True, vertical="top")
    r += 1
for i, w in enumerate([18, 30, 30], 1):
    w3.column_dimensions[get_column_letter(i)].width = w

wb.save(L6P); wb.close()

out = ["■ 族（按有效率排序）"]
for s in SUM:
    out.append(f"{s['name']}: {s['k']}篇 n={s['N']} 有效率{s['rate']}% 疗程{s['days']}天 "
               f"{s['n_herbs']}味({s['comp_src']}) 单次{s['unit']} 疗程费{s['total']} R={s['R']} {s['light']}")
out.append("")
out.append("■ L6 排名")
for rank, (rr, sc, nm) in enumerate(ranks, 1):
    out.append(f"{rank}. {nm} {sc:.4f}")
io.open(r"C:\Users\admin\Documents\deepseek-harness\default-workspace\tmp\tj_final.txt", "w", encoding="utf-8").write("\n".join(out))
print("ok", len(SUM), len(ranks))
