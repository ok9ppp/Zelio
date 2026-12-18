# =====================================================================
# ⚠️ 已废止（2026-12-18）
# 旧口径：风险值 = Σ(风险系数 × 剂量因子 × 儿童系数)，系数 高危100 / 中危10 / 低危1。
# 现行唯一标准（VIHI）：R = Σ(w × p)，w = 1.0 / 0.0085 / 0.0015，p = CIOMS 中值 0.0005 / 0.005 / 0.05。
# 见 skills/SKILL-L4安全核对.md。本脚本仅留作设计史，请勿使用。
# =====================================================================
# -*- coding: utf-8 -*-
"""L4 方案风险值计算：风险值 = Σ(药 · 风险系数 × 剂量因子)，并按药味数归一
新增/重建：表3方案风险汇总（含风险值）、表4风险算法说明
"""
import warnings, glob, os
warnings.filterwarnings("ignore")
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
from collections import defaultdict

ROOT = r"C:\Users\admin\Documents\WPSDrive\26731835\WPS云盘\中医量化系统数据库"
DIS = os.path.join(ROOT, "儿童腺样体肥大")
HERB = [x for x in glob.glob(os.path.join(DIS, "L3理论溯源表", "*中药功效*")) if not os.path.basename(x).startswith("~$")][0]
L4 = [x for x in glob.glob(os.path.join(DIS, "L4*.xlsx")) if not os.path.basename(x).startswith("~$")][0]

# ---------- 数据 ----------
wb = openpyxl.load_workbook(HERB, data_only=True)
INFO = {}
for r in wb["中药基本信息"].iter_rows(min_row=3, values_only=True):
    if r[1]:
        tox = str(r[7] or "").strip()
        if tox not in ("无毒", "有小毒", "有毒", "大毒"):
            tox = "未标注"
        INFO[str(r[1]).strip()] = {"y": r[5], "tox": tox}
wb.close()

wb = openpyxl.load_workbook(L4, data_only=True)
ws = wb["表1不良反应总表"]
ADR = defaultdict(list)   # 药 -> [(ADR, 分级系数, 原因)]
for r in ws.iter_rows(min_row=3, values_only=True):
    if r[0] and str(r[0]).strip() == "中药" and r[1]:
        lv = str(r[6] or "")
        coef = 100 if "高危" in lv else 10 if "中危" in lv else 1
        ADR[str(r[1]).strip()].append((str(r[2] or "").strip(), coef, str(r[8] or "").strip()))
wb.close()

ALIAS = {"杏仁": "苦杏仁", "炙甘草": "甘草", "熟地": "熟地黄", "生地": "生地黄",
         "丹皮": "牡丹皮", "法半夏": "半夏", "制半夏": "半夏", "炒白术": "白术", "苏子": "紫苏子"}
TOXCOEF = {"大毒": 100, "有毒": 10, "有小毒": 3, "无毒": 0, "未标注": 0}

PLANS = {
 "B131Z1": ("化痰清腺汤（丁珍）", {"夏枯草":9,"白芷":9,"麻黄":9,"浙贝母":6,"柴胡":6,"黄芩":6,"陈皮":6,"苍术":6,"僵蚕":6,"蝉蜕":6,"川芎":6,"甘草":3}),
 "B131Z2": ("益气活血消腺方（袁斌）", {"黄芪":6,"太子参":6,"白术":10,"茯苓":6,"桃仁":6,"红花":3,"当归":10,"川芎":6,"虎杖":6,"刺猬皮":6,"积雪草":10,"皂角刺":3,"甘草":3}),
 "B131Z3": ("颃颡消肿方（林国彬）", {"桃仁":5,"红花":5,"生地黄":8,"当归":3,"川芎":3,"赤芍":3,"枳壳":2,"柴胡":2,"桔梗":3,"甘草":3,"辛夷":5,"白芷":5,"苍耳子":3,"玄参":2,"猫爪草":5,"黄芪":5}),
 "B131Z4": ("运脾化痰通窍方（指南B）", {"苍术":9,"薏苡仁":9,"辛夷":9,"黄芩":9,"石菖蒲":9,"夏枯草":9,"浙贝母":9,"牡蛎":9,"甘草":9}),
 "B131Z5": ("银翘散加减（指南B）", {"金银花":9,"连翘":9,"淡竹叶":9,"荆芥":9,"牛蒡子":9,"薄荷":9,"桔梗":9,"甘草":9,"芦根":9,"淡豆豉":9,"黄芩":9}),
 "B131Z6": ("补中益气汤合二陈汤（指南C）", {"黄芪":9,"党参":9,"柴胡":9,"升麻":9,"白术":9,"当归":9,"半夏":9,"陈皮":9,"茯苓":9,"玄参":9,"牡蛎":9,"浙贝母":9,"甘草":9}),
 "B131Z7": ("六味地黄丸合百合固金汤（指南D）", {"熟地黄":9,"山药":9,"山茱萸":9,"牡丹皮":9,"茯苓":9,"泽泻":9,"百合":9,"生地黄":9,"白芍":9,"桔梗":9,"玄参":9,"浙贝母":9,"当归":9,"麦冬":9,"甘草":9}),
 "B131Z8": ("桃红四物汤合导痰汤（指南D）", {"桃仁":9,"红花":9,"川芎":9,"当归":9,"赤芍":9,"半夏":9,"茯苓":9,"枳实":9,"陈皮":9,"天南星":9,"玄参":9,"牡蛎":9,"浙贝母":9,"甘草":9}),
}

CHILD_K = 1.2   # 儿童敏感系数（仅对有毒/有小毒药）

def drug_risk(nm, d):
    """返回 (风险系数, 剂量因子, 单项风险值, 说明)"""
    info = INFO.get(nm, {})
    y = info.get("y")
    tox = info.get("tox", "未标注")
    adrs = ADR.get(nm, [])
    coef_adr = max((a[1] for a in adrs), default=0)
    coef_tox = TOXCOEF.get(tox, 0)
    coef = max(coef_adr, coef_tox)
    if coef == 0:
        return 0, 0, 0.0, "无毒、无ADR"
    try:
        ratio = float(d) / float(y) if y else 1.0
    except Exception:
        ratio = 1.0
    over = ratio > 1.0
    f = min(1.0, ratio) * (1.3 if over else 1.0)
    k = CHILD_K if tox in ("有毒", "有小毒", "大毒") else 1.0
    val = coef * f * k
    desc = []
    if adrs:
        top = max(adrs, key=lambda a: a[1])
        desc.append(("高危" if top[1] == 100 else "中危" if top[1] == 10 else "低危") + ":" + top[0])
    if tox in ("有毒", "有小毒", "大毒"):
        desc.append(f"{tox}")
    if over:
        desc.append(f"超量{d}>{float(y):g}")
    return coef, round(f, 2), round(val, 1), "·".join(desc)

ROWS = []
for pid, (pname, fang) in PLANS.items():
    total = 0.0
    detail = []
    max_single = 0.0
    cnt = {"阻断": 0, "高": 0, "中": 0, "低": 0}
    for h, d in fang.items():
        nm = ALIAS.get(h, h)
        coef, f, val, desc = drug_risk(nm, d)
        total += val
        max_single = max(max_single, val)
        if val >= 60:
            cnt["高"] += 1
        elif val >= 10:
            cnt["中"] += 1
        elif val > 0:
            cnt["低"] += 1
        if coef:
            detail.append(f"{nm}{d}g〔{val:.1f}〕{desc}")
    n = len(fang)
    avg = total / n if n else 0
    # 等级
    if any("马兜铃" in x or "朱砂" in x or "雄黄" in x or "穿山甲" in x for x in fang):
        grade = "阻断"
    elif total >= 100:
        grade = "高"
    elif total >= 40:
        grade = "较高"
    elif total >= 15:
        grade = "中"
    else:
        grade = "低"
    ROWS.append([pid, pname, n, round(total, 1), round(avg, 2), round(max_single, 1),
                 cnt["高"], cnt["中"], cnt["低"], grade, "；".join(detail) or "—"])

ROWS.sort(key=lambda x: -x[3])

# ---------- 写回 ----------
wb = openpyxl.load_workbook(L4)
for sn in ("表3方案风险汇总", "表4风险算法说明"):
    if sn in wb.sheetnames:
        del wb[sn]

ws3 = wb.create_sheet("表3方案风险汇总")
ws3.append(["表3　方案风险汇总（风险值 = Σ 风险系数 × 剂量因子 × 儿童系数）——按风险值降序"])
ws3.cell(1, 1).font = Font(bold=True, size=12)
HDR = ["方案编号", "方案名称", "药味数", "风险值", "平均单味风险", "最高单药风险",
       "高风险药数", "中风险药数", "低风险药数", "风险等级", "计分明细"]
ws3.append(HDR)
for r in ROWS:
    ws3.append(r)
for c in range(1, len(HDR) + 1):
    cell = ws3.cell(2, c)
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="C00000")
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
F = {"阻断": PatternFill("solid", fgColor="FF9999"), "高": PatternFill("solid", fgColor="FFC7CE"),
     "较高": PatternFill("solid", fgColor="FFD9B3"), "中": PatternFill("solid", fgColor="FFEB9C"),
     "低": PatternFill("solid", fgColor="E2EFDA")}
for r in range(3, ws3.max_row + 1):
    for c in range(1, len(HDR) + 1):
        ws3.cell(r, c).alignment = Alignment(wrap_text=True, vertical="top")
    g = str(ws3.cell(r, 10).value or "")
    if g in F:
        ws3.cell(r, 10).fill = F[g]
for i, w in enumerate([10, 30, 8, 10, 12, 12, 10, 10, 10, 10, 80], 1):
    ws3.column_dimensions[get_column_letter(i)].width = w
ws3.freeze_panes = "A3"

ws4 = wb.create_sheet("表4风险算法说明")
ws4["A1"] = "表4　风险值算法说明"
ws4["A1"].font = Font(bold=True, size=12)
ROWS4 = [
 ["公式", "风险值 = Σ(每味药：风险系数 × 剂量因子 × 儿童系数)"],
 ["风险系数", "取该药所有 ADR 分级系数的最大值；无 ADR 记录时按毒性列折算：大毒100 / 有毒10 / 有小毒3 / 无毒0"],
 ["剂量因子", "f = min(1, 实际剂量 ÷ 常用最大量 y_max)；超量时 f × 1.3"],
 ["儿童系数", "有毒/有小毒/大毒药 × 1.2（儿童耐受低）；无毒药 × 1.0"],
 ["平均单味风险", "风险值 ÷ 药味数（用于跨方案比较药味多寡的影响）"],
 ["最高单药风险", "方案中风险贡献最大的单味药（定位主要风险源）"],
 ["风险等级", "阻断：含禁用药（马兜铃/朱砂/雄黄/穿山甲）；高 ≥100；较高 40~100；中 15~40；低 <15"],
 ["单药分档", "高风险药 ≥60；中风险药 10~60；低风险药 0~10"],
 ["与表1关系", "每条 ADR 的分级系数（高危100/中危10/低危1/极低危1）来自表1；概率列（D/E）待文献统计后补，本表不依赖概率"],
 ["局限", "①未计疗程（长期用药风险更高，如甘草>4周致低钾）②未计配伍减毒 ③概率未知，故为「相对风险值」而非绝对发生率"],
 ["用途", "同一病种内横向比较各方案的安全负荷；跨病种不可直接比较"],
]
ws4.append([])
for k, v in ROWS4:
    ws4.append([k, v])
ws4.column_dimensions["A"].width = 16
ws4.column_dimensions["B"].width = 105
for r in range(3, ws4.max_row + 1):
    ws4.cell(r, 1).font = Font(bold=True)
    for c in (1, 2):
        ws4.cell(r, c).alignment = Alignment(wrap_text=True, vertical="top")

wb.save(L4)
wb.close()
print("表3 重建", len(ROWS), "行；表4 算法说明写入")

