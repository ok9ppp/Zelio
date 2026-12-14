# -*- coding: utf-8 -*-
"""L6 修正：① 补算 Z9 风险 ② 表2 只保留五维齐全方案并排名 ③ 新增表3待补维度清单"""
import warnings, glob, os
warnings.filterwarnings("ignore")
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
from collections import defaultdict

ROOT = r"C:\Users\admin\Documents\WPSDrive\26731835\WPS云盘\中医量化系统数据库"
DIS = os.path.join(ROOT, "儿童腺样体肥大")
P = os.path.join(DIS, "L5和L6科学循证群体基线", "L6方案汇总表-儿童腺样体肥大.xlsx")
L4 = [x for x in glob.glob(os.path.join(DIS, "L4*.xlsx")) if not os.path.basename(x).startswith("~$")][0]

W = {"高危": 1.0, "中危": 0.0085, "低危": 0.0015}
PR = {"高危": 0.0005, "中危": 0.005, "低危": 0.05}

# ---- 从 L4 读 ADR ----
wb = openpyxl.load_workbook(L4, data_only=True)
ws = wb["表1不良反应总表"]
ADR = defaultdict(list)
for r in ws.iter_rows(min_row=3, values_only=True):
    if r[0] and str(r[0]).strip() == "中药" and r[1]:
        g = str(r[6] or "")
        lvl = "禁用" if "禁用" in g else "高危" if "高危" in g else "中危" if "中危" in g else "低危"
        ADR[str(r[1]).strip()].append((str(r[2] or "").strip(), lvl))
wb.close()

def calc_R(herbs):
    R = 0.0
    hit = []
    for h in herbs:
        for adr, lvl in ADR.get(h, []):
            if lvl == "禁用":
                hit.append(h)
                continue
            R += W[lvl] * PR[lvl]
    return round(min(R, 1.0), 6), hit

Z9 = ["黄芪", "当归", "赤芍", "地龙", "川芎", "红花", "桃仁"]
r_z9, ban = calc_R(Z9)
print("Z9 R =", r_z9, " 1-R =", round(1 - r_z9, 6), " ban:", ban)

# ---- 方案数据 ----
# (ID, 名称, 疗效%, 文献数, 疗程天, 频率, 单次费用, 便利, R)
COMPLETE = [
 ("B131Z11", "耳穴压籽联合推拿", 97.14, 1, 40, "隔2日1次", 130, 0.6, 0.000620),
 ("B131Z2", "益气活血消腺方（汤药）", 96.67, 1, 56, "每日1剂", 60, 0.9, 0.001112),
 ("B131Z1", "化痰清腺汤（汤药）", 93.33, 1, 28, "每日1剂", 60, 0.9, 0.000822),
 ("B131Z3", "颃颡消肿方（汤药）", 93.33, 1, 84, "每日1剂", 60, 0.9, 0.002537),
 ("B131Z9", "补阳还五汤加减（汤药）", 95.00, 1, 56, "每日1剂", 60, 0.9, r_z9),
 ("B131Z10", "海派儿科推拿", 85.71, 1, 40, "隔2日1次", 100, 0.6, 0.000513),
]
INCOMPLETE = [
 ("B131Z4", "运脾化痰通窍方（指南B·汤药）", "疗效、时间", "疗程与有效率均未报；有效率可从指南/文献回溯", "检索指南原文与相关RCT"),
 ("B131Z5", "银翘散加减（指南B·汤药）", "疗效、时间", "同上", "检索相关RCT"),
 ("B131Z6", "补中益气汤合二陈汤（指南C·汤药）", "疗效、时间", "同上", "检索相关RCT"),
 ("B131Z7", "六味地黄丸合百合固金汤（指南D·汤药）", "疗效、时间", "同上", "检索相关RCT"),
 ("B131Z8", "桃红四物汤合导痰汤（指南D·汤药）", "疗效、时间", "同上", "检索相关RCT"),
 ("B131Z12", "腺样体切除术（对照·非中医疗法）", "风险", "手术风险不在中医ADR库口径内", "需另建手术并发症库，或标注「不适用」"),
]

wb = openpyxl.load_workbook(P)
for sn in ("表1方案数据", "表2五维加权", "表3待补维度"):
    if sn in wb.sheetnames:
        del wb[sn]

HDR_F = Font(bold=True, color="FFFFFF")
FILL = PatternFill("solid", fgColor="2E75B6")
OKF = PatternFill("solid", fgColor="C6EFCE")
WARN = PatternFill("solid", fgColor="FFEB9C")
MAXD = 84.0

# ---------- 表1 方案数据（全部，含缺） ----------
ws1 = wb.create_sheet("表1方案数据", 1)
ws1.append(["表1　方案数据（原始值）—— 腺样体肥大 B131（含数据不全方案，仅供登记）"])
ws1.cell(1, 1).font = Font(bold=True, size=12)
H1 = ["方案ID", "疾病", "方案名称", "疗效(%)", "疗效文献数", "疗程(天)", "常规频率",
      "单次费用", "痊愈费用(元)", "风险R（L4）", "安全判定层", "便利度", "五维齐全", "备注"]
ws1.append(H1)
r = 3
for pid, name, eff, refs, days, freq, cost, conv, risk in COMPLETE:
    total = cost * (days if "剂" in freq else days / 2)
    vals = [pid, "儿童腺样体肥大", name, eff, refs, days, freq, cost, round(total), risk,
            "见L4表3", conv, "齐全", ""]
    for i, v in enumerate(vals, 1):
        ws1.cell(r, i).value = v
    r += 1
for pid, name, miss, note, how in INCOMPLETE:
    vals = [pid, "儿童腺样体肥大", name, "缺", 0, "缺", "每日1剂" if "Z12" not in pid else "一次",
            60 if "Z12" not in pid else 15000, "缺", "缺", "未核对", 0.9 if "Z12" not in pid else 0.4,
            "不全", f"缺{miss}｜{note}"]
    for i, v in enumerate(vals, 1):
        ws1.cell(r, i).value = v
    r += 1
for c in range(1, len(H1) + 1):
    cell = ws1.cell(2, c)
    cell.font = HDR_F
    cell.fill = FILL
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
for rr in range(3, ws1.max_row + 1):
    for c in range(1, len(H1) + 1):
        ws1.cell(rr, c).alignment = Alignment(wrap_text=True, vertical="top")
    if str(ws1.cell(rr, 13).value) == "不全":
        ws1.cell(rr, 13).fill = WARN
    else:
        ws1.cell(rr, 13).fill = OKF
for i, w in enumerate([10, 16, 32, 9, 9, 9, 12, 10, 12, 12, 14, 8, 10, 44], 1):
    ws1.column_dimensions[get_column_letter(i)].width = w
ws1.freeze_panes = "A3"

# ---------- 表2 五维加权（只含齐全方案，排名） ----------
ws2 = wb.create_sheet("表2五维加权", 2)
ws2.append(["表2　五维归一化与加权总分（仅含五维齐全方案；缺任一维度者不入排名，见表3）"])
ws2.cell(1, 1).font = Font(bold=True, size=12)
H2 = ["方案ID", "疾病", "方案名称", "疗效", "时间", "金钱", "风险", "便利",
      "加权总分", "优势维度", "劣势维度", "病种内排名"]
ws2.append(H2)
r = 3
for pid, name, eff, refs, days, freq, cost, conv, risk in COMPLETE:
    total = cost * (days if "剂" in freq else days / 2)
    v_eff = eff / 100
    v_time = 1 - days / MAXD
    v_money = 1 / (1 + total / 1000)
    v_risk = 1 - risk
    v_conv = conv
    score = v_eff * 0.25 + v_time * 0.15 + v_money * 0.15 + v_risk * 0.35 + v_conv * 0.10
    vals = [pid, "儿童腺样体肥大", name, v_eff, v_time, v_money, v_risk, v_conv,
            round(score, 4), "", "", ""]
    for i, v in enumerate(vals, 1):
        ws2.cell(r, i).value = v
    for c in (4, 5, 6, 7):
        ws2.cell(r, c).number_format = "0.000"
    ws2.cell(r, 9).number_format = "0.0000"
    # 优势/劣势
    dims = {"疗效": v_eff, "时间": v_time, "金钱": v_money, "风险": v_risk, "便利": v_conv}
    ws2.cell(r, 10).value = max(dims, key=dims.get)
    ws2.cell(r, 11).value = min(dims, key=dims.get)
    r += 1
for c in range(1, len(H2) + 1):
    cell = ws2.cell(2, c)
    cell.font = HDR_F
    cell.fill = FILL
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
# 排名
rows = [(rr, ws2.cell(rr, 9).value) for rr in range(3, ws2.max_row + 1)]
rows.sort(key=lambda x: -x[1])
for rank, (rr, _) in enumerate(rows, 1):
    ws2.cell(rr, 12).value = rank
    if rank == 1:
        for c in range(1, len(H2) + 1):
            ws2.cell(rr, c).fill = OKF
for rr in range(3, ws2.max_row + 1):
    for c in range(1, len(H2) + 1):
        ws2.cell(rr, c).alignment = Alignment(wrap_text=True, vertical="top")
for i, w in enumerate([10, 16, 32, 8, 8, 8, 8, 7, 10, 10, 10, 9], 1):
    ws2.column_dimensions[get_column_letter(i)].width = w
ws2.freeze_panes = "A3"

# ---------- 表3 待补维度清单 ----------
ws3 = wb.create_sheet("表3待补维度", 3)
ws3.append(["表3　待补维度清单（缺任一维度即不参与排名，需工作人员补数据）"])
ws3.cell(1, 1).font = Font(bold=True, size=12)
H3 = ["方案ID", "方案名称", "缺失维度", "现状说明", "补数据途径", "责任", "状态"]
ws3.append(H3)
r = 3
for pid, name, miss, note, how in INCOMPLETE:
    for i, v in enumerate([pid, name, miss, note, how, "待指派", "⬜ 待补"], 1):
        ws3.cell(r, i).value = v
    r += 1
# 追加通用说明
ws3.cell(r + 1, 1).value = ("规则：五维（疗效/时间/金钱/风险/便利）缺任一维度 → 不进表2排名，只在此登记；"
                            "补齐后移入表1并重算表2。缺维度不得按 0 计、不得用中位数填补。")
ws3.cell(r + 1, 1).alignment = Alignment(wrap_text=True, vertical="top")
ws3.merge_cells(start_row=r + 1, start_column=1, end_row=r + 1, end_column=7)
ws3.cell(r + 1, 1).fill = WARN
for c in range(1, len(H3) + 1):
    cell = ws3.cell(2, c)
    cell.font = HDR_F
    cell.fill = FILL
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
for rr in range(3, ws3.max_row + 1):
    for c in range(1, len(H3) + 1):
        ws3.cell(rr, c).alignment = Alignment(wrap_text=True, vertical="top")
for i, w in enumerate([10, 32, 14, 40, 32, 10, 10], 1):
    ws3.column_dimensions[get_column_letter(i)].width = w
ws3.freeze_panes = "A3"

wb.save(P)
wb.close()
print(f"表2 参与排名 {len(COMPLETE)} 个；表3 待补 {len(INCOMPLETE)} 个")
