# -*- coding: utf-8 -*-
"""建「数据收集检索日志」模板 + 给痛经/多汗各建一份；更新索引"""
import warnings, os
warnings.filterwarnings("ignore")
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter

ROOT = r"C:\Users\admin\Documents\WPSDrive\26731835\WPS云盘\中医量化系统数据库"
HDR = Font(bold=True, color="FFFFFF"); BLUE = PatternFill("solid", fgColor="2E75B6")
OK = PatternFill("solid", fgColor="E2EFDA")

COLS = ["序号", "病种", "目标层", "检索库", "检索式", "检索日期", "年份范围",
        "命中数", "初筛数", "纳入数", "排除主因", "操作人", "备注（是否放宽年代）"]
WIDTHS = [8, 10, 8, 12, 46, 12, 12, 8, 8, 8, 24, 10, 28]

def build(path, disease, samples):
    wb = openpyxl.Workbook()
    ws = wb.active; ws.title = "表0说明"
    rows = [
      ("表0　说明 —— 数据收集检索日志（%s）" % disease, ""),
      ("用途", "记录每次文献检索：检索库、检索式、日期、命中/初筛/纳入数，保证可复核、可重现。"),
      ("铁律", "近 10 年（2016–2026）优先；不足再放宽并注明；不绕验证码；只录原文数值。"),
      ("通道", "知网海外镜像 c61.oversea.cnki.net（有验证码，人工检索/导出）；PubMed E-utilities（API 可自动）。"),
      ("对应 Skill", "SKILL-文献检索与数据收集.md 第七节"),
    ]
    for i, (a, b) in enumerate(rows, 1):
        ws.cell(i, 1).value = a; ws.cell(i, 2).value = b
        ws.cell(i, 1).font = Font(bold=True) if i > 1 else Font(bold=True, size=12)
        for c in (1, 2):
            ws.cell(i, c).alignment = Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["A"].width = 18; ws.column_dimensions["B"].width = 100

    ws2 = wb.create_sheet("表1检索日志")
    for i, h in enumerate(COLS, 1):
        c = ws2.cell(1, i); c.value = h; c.font = HDR; c.fill = BLUE
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws2.column_dimensions["A"].width = WIDTHS[0]
    for i, w in enumerate(WIDTHS, 1):
        ws2.column_dimensions[get_column_letter(i)].width = w
    r = 2
    for s in samples:
        for i, v in enumerate(s, 1):
            c = ws2.cell(r, i); c.value = v
            c.alignment = Alignment(wrap_text=True, vertical="top")
        r += 1
    ws2.freeze_panes = "A2"
    wb.save(path)
    wb.close()
    print("已建", os.path.basename(path))

# 母版模板
build(os.path.join(ROOT, "结构表", "00-数据收集检索日志-模板.xlsx"), "通用模板", [
  ["L001", "（病种）", "L5", "知网", "SU=('病名' + '别名') AND SU=('方名') AND SU=('疗效' + '有效率' + '随机')", "2026-12-14", "2016–2026", "", "", "", "", "", "示例行"],
])

# 痛经（含已完成的检索：痛经100条）
build(os.path.join(ROOT, "痛经", "00-数据收集检索日志.xlsx"), "痛经", [
  ["L001", "痛经", "L5", "知网", "痛经 + 少腹逐瘀汤/温经汤/膈下逐瘀汤 + 疗效/有效率/随机", "2024-08-26", "2010–2024", 102, 102, 102, "", "", "来源：痛经100条.xlsx（102 组 / 44 篇）；年代跨 2010s—2020s"],
  ["L002", "痛经", "L5", "PubMed", "(dysmenorrhea) AND (traditional chinese medicine OR acupuncture) AND RCT", "", "2016–2026", 547, "", "", "", "", "2026-12-14 试检命中 547 条，待初筛"],
])

# 多汗
build(os.path.join(ROOT, "多汗", "00-数据收集检索日志.xlsx"), "多汗", [
  ["L001", "多汗", "L5", "知网", "（多汗 + 自汗 + 盗汗）AND（玉屏风散 + 牡蛎散 + 当归六黄汤 + 生脉散）AND（疗效 + 有效率）", "", "2016–2026", "", "", "", "", "", "待检索"],
])

# 索引更新
sk = os.path.join(ROOT, "skill", "SKILL-00-索引.md")
import io
t = io.open(sk, encoding="utf-8").read()
if "文献检索与数据收集" not in t:
    t = t.replace("| **数据表结构与工作流规范.md** | 6.3 KB | 表结构、命名、颜色、缺数据写法 | 现行 |",
                  "| **数据表结构与工作流规范.md** | 6.3 KB | 表结构、命名、颜色、缺数据写法 | 现行 |\n"
                  "| **SKILL-文献检索与数据收集.md** | 7.5 KB | **全层共用**：通道（知网/PubMed）、近10年优先、质量分级、检索式、纳入排除、检索日志 | 现行 |")
    t = t.replace("| **缺数据处理** | 缺项一律写「缺」",
                  "| **文献年代** | 近 10 年（2016–2026）优先；不足放宽并标注 | 文献检索 Skill §二 |\n| **缺数据处理** | 缺项一律写「缺」")
    io.open(sk, "w", encoding="utf-8", newline="\n").write(t)
    print("索引已加文献检索 Skill")
else:
    print("索引已有")
