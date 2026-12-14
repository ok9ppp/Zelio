# -*- coding: utf-8 -*-
"""按母版公式计算：中药 b = DC×3a·x/(y+x)；穴位 b = DC×3a·X/(1+X)
输出各一级治法的原始总分 Σb（不做归一化）
"""
import warnings, glob, os, io
warnings.filterwarnings("ignore")
import openpyxl
from collections import defaultdict

ROOT = r"C:\Users\admin\Documents\WPSDrive\26731835\WPS云盘\中医量化系统数据库"
DIS = os.path.join(ROOT, "儿童腺样体肥大")
HERB = [x for x in glob.glob(os.path.join(DIS, "L3理论溯源表", "*中药功效*")) if not os.path.basename(x).startswith("~$")][0]
ACU = [x for x in glob.glob(os.path.join(DIS, "L3理论溯源表", "*穴位量化表*")) if not os.path.basename(x).startswith("~$")][0]

# ---------- 中药数据 ----------
wb = openpyxl.load_workbook(HERB, data_only=True)
wsI = wb["中药基本信息"]
INFO = {}
for r in wsI.iter_rows(min_row=3, values_only=True):
    if r[1]:
        INFO[str(r[1]).strip()] = {"ymax": r[5], "method": str(r[6] or "").strip()}
wsE = wb["中药功效明细"]
EFF = defaultdict(list)   # herb -> [(l1, l2, a)]
for r in wsE.iter_rows(min_row=3, values_only=True):
    if r[1] and r[4] is not None:
        try:
            a = float(r[4])
        except Exception:
            continue
        EFF[str(r[1]).strip()].append((str(r[2] or "").strip(), str(r[3] or "").strip(), a))
# DC 表：herb × 一级 × 煎法 → DC
DC = {}
wsD = wb["一级功效DC"]
for r in wsD.iter_rows(min_row=3, values_only=True):
    if r[1] and r[2]:
        DC[(str(r[1]).strip(), str(r[2]).strip(), str(r[3] or "").strip())] = r[4]
wb.close()

# ---------- 穴位数据 ----------
wb = openpyxl.load_workbook(ACU, data_only=True)
wsA = wb["表2效用明细"]
AEFF = defaultdict(list)
for r in wsA.iter_rows(min_row=3, values_only=True):
    if r[0] and r[4] is not None:
        try:
            a = float(r[4])
        except Exception:
            continue
        AEFF[str(r[0]).strip()].append((str(r[2] or "").strip(), str(r[3] or "").strip(), a))
wsM = wb["表3手法DC量表"]
MDC = {}
for r in wsM.iter_rows(min_row=3, values_only=True):
    if r[0] and r[2]:
        try:
            MDC[(str(r[0]).strip(), str(r[2]).strip())] = float(r[3])
        except Exception:
            pass
wb.close()

def herb_b(herb, dose):
    """返回 {一级: b}"""
    out = {}
    info = INFO.get(herb, {})
    try:
        y = float(info.get("ymax") or 0)
    except Exception:
        y = 0
    method = info.get("method", "")
    if y <= 0:
        return {"__缺y__": 1}
    by_l1 = defaultdict(float)
    for l1, l2, a in EFF.get(herb, []):
        by_l1[l1] = max(by_l1[l1], a)      # 一级内二级取最大
    for l1, a in by_l1.items():
        dc = DC.get((herb, l1, method))
        if dc is None:
            dc = 1.0
        try:
            dc = float(dc)
        except Exception:
            dc = 1.0
        out[l1] = dc * 3 * a * dose / (y + dose)
    return out

def acu_b(acu, minutes, x_factor=None, method="平补平泻", std_min=20.0):
    """b = DC(手法,一级) × 3a × X/(1+X)；X 默认=时间比"""
    X = (minutes / std_min) if x_factor is None else x_factor
    out = {}
    by_l1 = defaultdict(float)
    for l1, l2, a in AEFF.get(acu, []):
        by_l1[l1] = max(by_l1[l1], a)
    for l1, a in by_l1.items():
        dc = MDC.get((method, l1), 1.0)
        out[l1] = dc * 3 * a * X / (1 + X)
    return out

# ---------- 测试方案 ----------
FANG = {"苍术": 9, "薏苡仁": 15, "辛夷": 6, "黄芩": 6, "石菖蒲": 6,
        "夏枯草": 9, "浙贝母": 9, "牡蛎": 15, "甘草": 3}
ACUS = {"迎香": 20, "足三里": 20, "肺俞": 20}

out = []
out.append("【一】中药逐味 b（按一级功效，二级取最大）")
tot_h = defaultdict(float)
for h, d in FANG.items():
    bs = herb_b(h, d)
    line = "；".join(f"{k}={v:.3f}" for k, v in sorted(bs.items(), key=lambda x: -x[1]))
    out.append(f"  {h}({d}g, y={INFO.get(h,{}).get('ymax')}): {line}")
    for k, v in bs.items():
        tot_h[k] += v

out.append("")
out.append("【二】穴位逐穴 b（手法=平补平泻，X=时间比=20/20=1）")
tot_a = defaultdict(float)
for a, m in ACUS.items():
    bs = acu_b(a, m)
    line = "；".join(f"{k}={v:.3f}" for k, v in sorted(bs.items(), key=lambda x: -x[1]))
    out.append(f"  {a}({m}min): {line}")
    for k, v in bs.items():
        tot_a[k] += v

out.append("")
out.append("【三】治法要素总分 Σb（中药 + 穴位）")
allk = set(tot_h) | set(tot_a)
rows = []
for k in allk:
    rows.append((k, tot_h.get(k, 0), tot_a.get(k, 0), tot_h.get(k, 0) + tot_a.get(k, 0)))
rows.sort(key=lambda x: -x[3])
out.append(f"{'一级治法':10s}{'中药Σb':>10s}{'穴位Σb':>10s}{'合计':>10s}")
for k, a, b, c in rows:
    out.append(f"{k:10s}{a:10.2f}{b:10.2f}{c:10.2f}")
out.append(f"{'总计':10s}{sum(tot_h.values()):10.2f}{sum(tot_a.values()):10.2f}{sum(tot_h.values())+sum(tot_a.values()):10.2f}")

# ---------- 证素侧原始分 ----------
CASE = [("鼾眠", "鼻窍气机不利", 3, 2), ("夜间张口呼吸", "鼻窍气机不利", 3, 2),
        ("持续性鼻塞", "鼻窍气机不利", 3, 2), ("睡眠不安", "鼻窍气机不利", 1, 2),
        ("流黏浊涕", "湿浊蒙窍", 2, 1), ("痰多", "湿浊蒙窍", 2, 1),
        ("纳差", "脾气虚", 2, 2)]
zs = defaultdict(float)
for sym, z, w, s in CASE:
    zs[z] += w * s

out.append("")
out.append("【四】证素侧原始分 Z = Σ(S×W)（未归一）")
for z, v in sorted(zs.items(), key=lambda x: -x[1]):
    out.append(f"  {z}: {v:.0f}")

io.open(r"C:\Users\admin\Documents\deepseek-harness\default-workspace\tmp\l3_calc_out.txt", "w", encoding="utf-8").write("\n".join(out))
print("ok")
