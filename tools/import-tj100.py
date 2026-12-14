# -*- coding: utf-8 -*-
"""把「痛经100条」解析进 L5 表二（疗效证据）+ L2 表3（药物频次）"""
import warnings, io, os, re
warnings.filterwarnings("ignore")
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
from collections import Counter, defaultdict

ROOT = r"C:\Users\admin\Documents\WPSDrive\26731835\WPS云盘\中医量化系统数据库"
TJ = os.path.join(ROOT, "痛经")
L5P = os.path.join(TJ, "L5和L6科学循证群体基线", "L5静态疗效数据库-痛经.xlsx")
L2P = os.path.join(TJ, "L2师门心印", "03-常用医案集频率分析-痛经.xlsx")
SRC = io.open(r"C:\Users\admin\Documents\deepseek-harness\default-workspace\tmp\tj_path.txt", encoding="utf-8-sig").read().strip()

HDR = Font(bold=True, color="FFFFFF")
BLUE = PatternFill("solid", fgColor="2E75B6")
OK = PatternFill("solid", fgColor="E2EFDA")
NEW = PatternFill("solid", fgColor="FFF2CC")
GREY = PatternFill("solid", fgColor="F2F2F2")

# ---------- 读源表 ----------
wb = openpyxl.load_workbook(SRC, data_only=True)
ws = wb["Sheet1"]
rows = []
for r in range(2, ws.max_row + 1):
    v = [ws.cell(r, c).value for c in range(1, 17)]
    if v[0] is None and not v[1]:
        continue
    rows.append(v)
wb.close()

def num(x):
    if isinstance(x, (int, float)):
        return x
    s = str(x or "")
    m = re.search(r"(\d+)", s)
    return float(m.group(1)) if m else None

def rate(x):
    if isinstance(x, (int, float)):
        return float(x)
    s = str(x or "")
    m = re.search(r"(\d+(?:\.\d+)?)\s*%", s)
    if m:
        return float(m.group(1)) / 100
    m = re.search(r"0\.\d+", s)
    return float(m.group(0)) if m else None

def is_ctrl(name):
    s = str(name or "")
    if s.startswith("对照组") or s.startswith("安慰剂"):
        return True
    if "模拟剂" in s and ("中药" not in s and "定坤丹" not in s and "汤" not in s and "方" not in s):
        return True
    if ("西药" in s or "布洛芬" in s or "双氯芬酸" in s) and not any(k in s for k in ["中药", "联合", "汤", "散", "丸", "颗粒", "灸", "贴", "埋"]):
        return True
    return False

def is_herbal(vals):
    s = " ".join(str(v or "") for v in vals)
    return any(k in s for k in ["中药", "汤", "散", "丸", "颗粒", "胶囊", "口服液", "针", "灸", "贴敷", "埋针", "足浴"])

def days_of(txt):
    s = str(txt or "")
    m = re.search(r"(\d+)\s*天", s)
    if m:
        return int(m.group(1))
    m = re.search(r"(\d+)\s*个?月经周期", s)
    if m:
        return int(m.group(1)) * 28
    m = re.search(r"(\d+)\s*周", s)
    if m:
        return int(m.group(1)) * 7
    return None

def secondary(dis):
    s = str(dis or "")
    return any(k in s for k in ["子宫内膜异位", "腺肌病", "继发性"])

# 按标题分组
groups = defaultdict(list)
for v in rows:
    title = str(v[1] or "").strip()
    groups[title].append(v)

# ---------- 组方案 ----------
l5_rows = []      # 每标题一行（中医方案）
skipped = []
for title, vs in groups.items():
    dis = str(vs[0][3] or "").strip()
    herbs = [v for v in vs if not is_ctrl(v[5])]
    ctrls = [v for v in vs if is_ctrl(v[5])]
    if not herbs:
        skipped.append((title[:40], "无中医方案"))
        continue
    # 取人数最大的中医组
    herbs.sort(key=lambda v: -(num(v[9]) or 0))
    h = herbs[0]
    n = num(h[9]); eff = num(h[10]); cure = num(h[11])
    if not n:
        skipped.append((title[:40], "缺总人数"))
        continue
    ctrl = ctrls[0] if ctrls else None
    l5_rows.append(dict(
        title=title, dis=dis, sec=secondary(dis),
        plan=str(h[5] or "").strip(), regimen=str(h[6] or "").strip(),
        freq=str(h[7] or "").strip(), days=days_of(h[8]),
        n=n, eff=eff or 0, cure=cure or 0,
        rate_eff=rate(h[13]), rate_cure=rate(h[14]),
        ctrl_n=num(ctrl[9]) if ctrl else None,
        ctrl_eff=num(ctrl[10]) if ctrl else None,
        source=str(h[2] or "").strip(),
    ))

print(f"标题 {len(groups)} 个；入表 {len(l5_rows)} 行；跳过 {len(skipped)}")

# ---------- 写 L5 表二 ----------
wb = openpyxl.load_workbook(L5P)
if "表二疗效证据数据" in wb.sheetnames:
    del wb["表二疗效证据数据"]
ws2 = wb.create_sheet("表二疗效证据数据")
ws2.append(["表二　疗效证据数据（来源：痛经100条 · 102 组 → 按文献归并为方案行）"])
ws2.cell(1, 1).font = Font(bold=True, size=12)
H = ["疾病", "继发/原发", "方案名称", "治疗方案（组方）", "文献来源", "研究类型",
     "总人数", "有效人数", "痊愈人数", "有效率", "痊愈率", "疗程(天)",
     "对照人数", "对照有效人数", "OCEBM", "GRADE", "证据灯", "状态"]
for i, h in enumerate(H, 1):
    c = ws2.cell(2, i); c.value = h; c.font = HDR; c.fill = BLUE
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

r = 3
for d in sorted(l5_rows, key=lambda x: (x["sec"], -x["n"])):
    eff_rate = round((d["eff"] / d["n"]) * 100, 1) if d["n"] else None
    cure_rate = round((d["cure"] / d["n"]) * 100, 1) if d["n"] else None
    rct = d["ctrl_n"] is not None
    ocebm = 2 if rct else 4
    grade = "低" if rct and d["n"] >= 30 else "极低"
    if rct and d["n"] >= 30:
        light = "🟢"
    elif ocebm == 4 and d["n"] >= 100 and rct:
        light = "🟢"
    else:
        light = "🟡"
    vals = [d["dis"], "继发性" if d["sec"] else "原发性", d["plan"], d["regimen"], d["source"],
            "RCT/对照" if rct else "病例系列/单组", d["n"], d["eff"], d["cure"],
            f"{eff_rate}%" if eff_rate is not None else "缺",
            f"{cure_rate}%" if cure_rate is not None else "缺",
            d["days"] if d["days"] else "缺",
            d["ctrl_n"] if d["ctrl_n"] else "—",
            d["ctrl_eff"] if d["ctrl_eff"] else "—",
            ocebm, grade, light, "待核"]
    for i, v in enumerate(vals, 1):
        c = ws2.cell(r, i); c.value = v
        c.fill = GREY if d["sec"] else (OK if "🟢" in str(light) else NEW)
        c.alignment = Alignment(wrap_text=True, vertical="top")
    r += 1

widths = [18, 10, 22, 44, 30, 14, 8, 8, 8, 9, 9, 9, 9, 11, 8, 8, 8, 8]
for i, w in enumerate(widths, 1):
    ws2.column_dimensions[get_column_letter(i)].width = w
ws2.freeze_panes = "A3"

# 统计说明
r += 1
stat = Counter(("继发" if d["sec"] else "原发") for d in l5_rows)
light = Counter()
for d in l5_rows:
    rct = d["ctrl_n"] is not None
    light["🟢" if (rct and d["n"] >= 30) else "🟡"] += 1
ws2.cell(r, 1).value = "统计"
ws2.cell(r, 2).value = (f"共 {len(l5_rows)} 行：原发 {stat['原发']}、继发 {stat['继发']}；"
                        f"证据灯 🟢{light['🟢']} / 🟡{light['🟡']}；"
                        f"有对照组 {sum(1 for d in l5_rows if d['ctrl_n'])} 行")
ws2.cell(r, 1).font = Font(bold=True)
ws2.merge_cells(start_row=r, start_column=2, end_row=r, end_column=10)

wb.save(L5P)
wb.close()
print("L5 表二 已写", len(l5_rows), "行")

# ---------- 药物频次 ----------
HERB_RE = re.compile(r"([\u4e00-\u9fa5]{2,4})\s*(\d+(?:\.\d+)?)\s*(?:g|克)")
cnt = Counter()
for d in l5_rows:
    for m in HERB_RE.finditer(d["regimen"]):
        name = m.group(1)
        if any(k in name for k in ["治疗", "观察", "对照", "每日", "每次", "水煎", "口服", "月经"]):
            continue
        cnt[name] += 1

wb = openpyxl.load_workbook(L2P)
if "表3药物频次" in wb.sheetnames:
    del wb["表3药物频次"]
ws3 = wb.create_sheet("表3药物频次")
ws3.append(["表3　药物频次（从痛经100条 的「治疗方案」文本提取；仅统计写到剂量的药味）"])
ws3.cell(1, 1).font = Font(bold=True, size=12)
for i, h in enumerate(["药材", "出现次数", "占比", "备注"], 1):
    c = ws3.cell(2, i); c.value = h; c.font = HDR; c.fill = BLUE
    c.alignment = Alignment(horizontal="center", vertical="center")
total = sum(cnt.values()) or 1
r = 3
for name, k in cnt.most_common(60):
    ws3.cell(r, 1).value = name
    ws3.cell(r, 2).value = k
    ws3.cell(r, 3).value = f"{k/total*100:.1f}%"
    ws3.cell(r, 4).value = "待归一到母版药名"
    for c in range(1, 5):
        ws3.cell(r, c).alignment = Alignment(wrap_text=True, vertical="top")
    r += 1
for i, w in enumerate([14, 10, 10, 26], 1):
    ws3.column_dimensions[get_column_letter(i)].width = w
wb.save(L2P)
wb.close()
print("L2 表3 已写", len(cnt), "味药")

# ---------- 输出摘要 ----------
out = [f"标题 {len(groups)}；入表 {len(l5_rows)}；跳过 {len(skipped)}", ""]
out.append("■ 跳过清单")
for t, why in skipped[:10]:
    out.append(f"  {why} | {t}")
out.append("")
out.append("■ 原发/继发")
for k, v in Counter(("继发" if d["sec"] else "原发") for d in l5_rows).items():
    out.append(f"  {k}: {v}")
out.append("")
out.append("■ 前 10 味药")
for name, k in cnt.most_common(10):
    out.append(f"  {name}: {k}")
io.open(r"C:\Users\admin\Documents\deepseek-harness\default-workspace\tmp\tj100_build.txt", "w", encoding="utf-8").write("\n".join(out))
print("ok")
