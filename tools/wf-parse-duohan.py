# -*- coding: utf-8 -*-
"""解析万方检索结果：抽 例数/有效率/疗程/方名，写入多汗 L5 候选表"""
import json
import os
import re
import warnings

warnings.filterwarnings("ignore")
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter

TMP = r"C:\Users\admin\Documents\deepseek-harness\default-workspace\tmp"
SRC = os.path.join(TMP, "wf_duohan_500.json")
ROOT = r"C:\Users\admin\Documents\WPSDrive\26731835\WPS云盘\中医量化系统数据库"
L5P = os.path.join(ROOT, "多汗", "L5和L6科学循证群体基线", "L5静态疗效数据库-多汗.xlsx")

HDR = Font(bold=True, color="FFFFFF")
BLUE = PatternFill("solid", fgColor="2E75B6")
OK = PatternFill("solid", fgColor="E2EFDA")
NEW = PatternFill("solid", fgColor="FFF2CC")


def s1(x):
    if isinstance(x, list):
        return x[0] if x else ""
    return x or ""


def find_all(pat, text):
    return [float(m) for m in re.findall(pat, text)]


data = json.load(open(SRC, encoding="utf-8"))
docs = data["documents"]

rows = []
for d in docs:
    p = d.get("Periodical") or {}
    title = s1(p.get("Title"))
    authors = "、".join((p.get("Creator") or [])[:3])
    journal = s1(p.get("PeriodicalTitle"))
    year = p.get("PublishYear") or ""
    abstract = " ".join(p.get("Abstract") or [])
    kw = "、".join(p.get("Keywords") or [])
    doi = p.get("DOI") or ""
    core = "、".join(p.get("CorePeriodical") or [])
    n_page = p.get("PageNo") or ""

    # 例数：取“XX例”里最大的数（常为总样本）
    ns = find_all(r"(\d{1,5})\s*例", abstract + title)
    n_total = max(ns) if ns else None

    # 有效率
    rates = find_all(r"总有效率[^0-9]{0,6}(\d{1,3}(?:\.\d+)?)\s*%", abstract)
    if not rates:
        rates = find_all(r"有效率[^0-9]{0,6}(\d{1,3}(?:\.\d+)?)\s*%", abstract)
    rate = max(rates) if rates else None

    # 疗程
    courses = re.findall(r"(?:治疗|疗程|连续)[^。，]{0,10}?(\d{1,2})\s*(周|个月|月|天|日)", abstract)
    course = f"{courses[0][0]}{courses[0][1]}" if courses else ""

    # 方名：标题里带“汤/散/丸/饮/方/颗粒/胶囊”的词
    fang = re.findall(r"([\u4e00-\u9fa5]{2,8}(?:汤|散|丸|饮|颗粒|胶囊|口服液|膏))", title)
    plan = fang[0] if fang else ""

    # 是否中医干预：标题含 中医/中药/汤/灸/针/贴
    is_tcm = any(k in (title + kw) for k in ["中医", "中药", "汤", "散", "丸", "灸", "针", "贴", "方"])

    rows.append(dict(title=title, authors=authors, journal=journal, year=year,
                     abstract=abstract, kw=kw, doi=doi, core=core, pages=n_page,
                     n_total=n_total, rate=rate, course=course, plan=plan, is_tcm=is_tcm))

rows = [r for r in rows if "汗" in r["title"]]
usable = [r for r in rows if r["n_total"] and r["rate"]]
tcm_all = [r for r in rows if r["is_tcm"]]
print(f"总 {len(rows)}；中医相关 {len(tcm_all)}；同时有例数+有效率 {len(usable)}")

wb = openpyxl.load_workbook(L5P)
sn = "表三万方检索候选"
if sn in wb.sheetnames:
    del wb[sn]
ws = wb.create_sheet(sn)
ws.append(["表三　万方检索候选（多汗·中医，2016–2026；字段自动抽取，须逐篇核对原文）"])
ws.cell(1, 1).font = Font(bold=True, size=12)
H = ["序号", "题名", "作者", "期刊", "年", "核心库", "例数", "有效率(%)", "疗程", "方名",
     "关键词", "DOI", "摘要", "中医相关", "数据完整", "状态"]
for i, h in enumerate(H, 1):
    c = ws.cell(2, i)
    c.value = h
    c.font = HDR
    c.fill = BLUE
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

r = 3
for i, x in enumerate(rows, 1):
    full = "是" if (x["n_total"] and x["rate"]) else "否"
    vals = [i, x["title"], x["authors"], x["journal"], x["year"], x["core"],
            x["n_total"] or "缺", x["rate"] if x["rate"] is not None else "缺",
            x["course"] or "缺", x["plan"] or "缺", x["kw"], x["doi"],
            x["abstract"][:400], "是" if x["is_tcm"] else "否", full, "待核"]
    for j, v in enumerate(vals, 1):
        c = ws.cell(r, j)
        c.value = v
        c.fill = OK if full == "是" else NEW
        c.alignment = Alignment(wrap_text=True, vertical="top")
    r += 1

for i, w in enumerate([6, 44, 16, 20, 7, 12, 7, 9, 8, 14, 24, 30, 60, 8, 8, 8], 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.freeze_panes = "B3"

r += 1
ws.cell(r, 1).value = "统计"
ws.cell(r, 2).value = (f"检索命中 {data['numFound']} 条；本表取前 {len(rows)} 条；"
                       f"中医相关 {len(tcm_all)}；例数+有效率齐全 {len(usable)}；"
                       f"来源：万方开放平台 2026-12-14")
ws.cell(r, 1).font = Font(bold=True)

wb.save(L5P)
wb.close()
print("已写入", L5P)

# 预览
lines = ["■ 有完整数据的候选（前 15）"]
for x in usable[:15]:
    lines.append(f"{x['year']} | {x['plan'] or '-'} | n={x['n_total']} | 有效率{x['rate']}% | {x['title'][:40]}")
open(os.path.join(TMP, "wf_parse_out.txt"), "w", encoding="utf-8").write("\n".join(lines))
print("ok")
