# -*- coding: utf-8 -*-
"""L5 表二增加国际公认证据质量两列：OCEBM 2011 证据等级 + GRADE 证据确定性"""
import warnings, glob, os
warnings.filterwarnings("ignore")
import openpyxl
from openpyxl.styles import Font, Alignment
from openpyxl.utils import get_column_letter

ROOT = r"C:\Users\admin\Documents\WPSDrive\26731835\WPS云盘\中医量化系统数据库"
FILES = [
    ("母版", os.path.join(ROOT, r"结构表\L5和L6科学循证群体基线\L5静态疗效数据库.xlsx")),
    ("分册", [x for x in glob.glob(os.path.join(ROOT, "儿童腺样体肥大", "L5和L6科学循证群体基线", "L5*.xlsx"))
              if not os.path.basename(x).startswith("~$")][0]),
]

for tag, p in FILES:
    wb = openpyxl.load_workbook(p)
    ws = wb["表二疗效数据"]
    hdr = 2
    for r in range(1, 6):
        if any("总人数" in str(ws.cell(r, c).value or "") for c in range(1, ws.max_column + 1)):
            hdr = r
            break
    # 检查是否已有
    exist = any("OCEBM" in str(ws.cell(hdr, c).value or "") for c in range(1, ws.max_column + 1))
    if exist:
        print(f"{tag}: 已存在 OCEBM 列，跳过")
        wb.close()
        continue
    # 追加两列：第17、18列（第17列原为空列，直接用）
    ws.cell(hdr, 17).value = "证据等级（OCEBM 2011）"
    ws.cell(hdr, 18).value = "证据确定性（GRADE）"
    for c in (17, 18):
        cell = ws.cell(hdr, c)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    # 已有数据行的默认值：留空，由人工判定
    # 列宽
    ws.column_dimensions[get_column_letter(17)].width = 20
    ws.column_dimensions[get_column_letter(18)].width = 20
    wb.save(p)
    wb.close()
    print(f"{tag}: 表二新增第 17/18 列（OCEBM 等级、GRADE 确定性）")

# ---------- 表一加「六、证据质量分级（国际口径）」 ----------
SEC6 = [
    ["六、证据质量分级（国际口径，仅标注，不参与加权）", "", "", ""],
    ["项目", "国际方案", "分级与定义", "本表填法"],
    ["证据等级（研究设计）", "OCEBM 2011 Levels of Evidence（治疗/干预问题）",
     "1 = 系统评价/RCT；2 = 随机试验或具显著效应的观察性研究；3 = 非随机对照队列/随访研究；"
     "4 = 病例系列、病例对照、历史对照；5 = 机制推理/专家意见",
     "填 1–5，与「研究类型」列对应"],
    ["证据确定性（效应估计）", "GRADE（Grading of Recommendations Assessment, Development and Evaluation）",
     "高 = 进一步研究极不可能改变效应估计；中 = 可能产生重要影响；低 = 很可能产生重要影响；极低 = 任何效应估计都很不确定",
     "填 高/中/低/极低；降级因素：偏倚风险、不一致性、间接性、不精确性、发表偏倚"],
    ["报告规范（可选注释）", "CONSORT（RCT）／CONSORT-CHM（中药复方 RCT）／STROBE（观察性）／PRISMA（系统评价）",
     "用于判断该文献报告是否充分，不影响 OCEBM 等级", "在「文献来源」备注中注明"],
    ["使用边界", "仅作证据质量的标注与检索筛选", "不参与任何加权、排序、推荐；L5 只陈列证据", "—"],
]

for tag, p in FILES:
    wb = openpyxl.load_workbook(p)
    ws = wb["表一疗效标准"]
    exist = any("证据质量分级" in str(ws.cell(r, 1).value or "") for r in range(1, ws.max_row + 1))
    if exist:
        print(f"{tag}: 表一已有第六节，跳过")
        wb.close()
        continue
    start = ws.max_row + 2
    for i, row in enumerate(SEC6):
        for c, v in enumerate(row, 1):
            cell = ws.cell(start + i, c)
            cell.value = v
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.cell(start, 1).font = Font(bold=True, size=11)
    for c in (1, 2, 3, 4):
        ws.cell(start + 1, c).font = Font(bold=True)
    wb.save(p)
    wb.close()
    print(f"{tag}: 表一新增「六、证据质量分级」（第 {start} 行起）")
