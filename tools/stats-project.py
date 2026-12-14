# -*- coding: utf-8 -*-
"""统计各分册各层数据量，供文档使用"""
import os
import warnings

warnings.filterwarnings("ignore")
import openpyxl

ROOT = r"C:\Users\admin\Documents\WPSDrive\26731835\WPS云盘\中医量化系统数据库"


def rows(path, sheet=None):
    if not os.path.exists(path):
        return None
    try:
        wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    except Exception:
        return None
    sn = sheet if (sheet and sheet in wb.sheetnames) else wb.sheetnames[-1]
    ws = wb[sn]
    n = 0
    for _ in ws.iter_rows(values_only=True):
        n += 1
    wb.close()
    return (sn, max(0, n - 2))


targets = {
    "母版-症状": (os.path.join(ROOT, "结构表", "L1四诊切片L3理论溯源表", "症状——证素量化系统.xlsx"), "表一常见症状证素关联"),
    "母版-中药": (os.path.join(ROOT, "结构表", "L1四诊切片L3理论溯源表", "中药功效（治法要素）及煎煮系数计算表.xlsx"), None),
    "母版-穴位": (os.path.join(ROOT, "结构表", "L1四诊切片L3理论溯源表", "穴位治法要素量化表.xlsx"), None),
    "母版-证素治法": (os.path.join(ROOT, "结构表", "L1四诊切片L3理论溯源表", "证素-治法要素的量化表20261023_原版_20261126-084044.xlsx"), None),
    "母版-L4": (os.path.join(ROOT, "结构表", "L4静态中医不良反应数据库.xlsx"), "表1不良反应总表"),
    "母版-L5": (os.path.join(ROOT, "结构表", "L5和L6科学循证群体基线", "L5静态疗效数据库.xlsx"), None),
    "母版-L6": (os.path.join(ROOT, "结构表", "L5和L6科学循证群体基线", "L6方案汇总表.xlsx"), None),
    "母版-费用": (os.path.join(ROOT, "结构表", "L5和L6科学循证群体基线", "静态费用表.xlsx"), None),
    "母版-疗程": (os.path.join(ROOT, "结构表", "L5和L6科学循证群体基线", "静态时间疗程数据库.xlsx"), None),
    "痛经-L5": (os.path.join(ROOT, "痛经", "L5和L6科学循证群体基线", "L5静态疗效数据库-痛经.xlsx"), "表二疗效证据数据"),
    "痛经-L6": (os.path.join(ROOT, "痛经", "L5和L6科学循证群体基线", "L6方案汇总表-痛经.xlsx"), "表1方案数据"),
    "痛经-L4": (os.path.join(ROOT, "痛经", "L4静态中医不良反应数据库-痛经.xlsx"), "表1不良反应总表"),
    "多汗-L5": (os.path.join(ROOT, "多汗", "L5和L6科学循证群体基线", "L5静态疗效数据库-多汗.xlsx"), "表二疗效证据数据"),
    "多汗-L6": (os.path.join(ROOT, "多汗", "L5和L6科学循证群体基线", "L6方案汇总表-多汗.xlsx"), "表1方案数据"),
    "腺样体-L4": (os.path.join(ROOT, "儿童腺样体肥大", "L4静态中医不良反应数据库-儿童腺样体肥大.xlsx"), "表1不良反应总表"),
    "腺样体-L5": (os.path.join(ROOT, "儿童腺样体肥大", "L5和L6科学循证群体基线", "L5静态疗效数据库-儿童腺样体肥大.xlsx"), None),
    "腺样体-L6": (os.path.join(ROOT, "儿童腺样体肥大", "L5和L6科学循证群体基线", "L6方案汇总表-儿童腺样体肥大.xlsx"), "表1方案数据"),
}

out = []
for k, (p, sn) in targets.items():
    r = rows(p, sn)
    out.append(f"{k}\t{r[0] if r else '缺'}\t{r[1] if r else '—'}")
print("\n".join(out))
open(r"C:\Users\admin\Documents\deepseek-harness\default-workspace\tmp\stats.txt", "w", encoding="utf-8").write("\n".join(out))
