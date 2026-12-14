# -*- coding: utf-8 -*-
"""统一 L1 命名：对外「四诊切片」= 内部「症状收集与结构化」；L1/L3 共用症状数据库"""
import warnings, os, io
warnings.filterwarnings("ignore")
import openpyxl
from openpyxl.styles import Font, Alignment

ROOT = r"C:\Users\admin\Documents\WPSDrive\26731835\WPS云盘\中医量化系统数据库"
SK = os.path.join(ROOT, "skill")

# ---------- 1) Skill 改名 + 标题 ----------
old = os.path.join(SK, "SKILL-L1症状收集与结构化.md")
new = os.path.join(SK, "SKILL-L1四诊切片.md")
if os.path.exists(old):
    t = io.open(old, encoding="utf-8").read()
    t = t.replace("# SKILL：L1 症状收集与结构化",
                  "# SKILL：L1 四诊切片（内部工作名：症状收集与结构化）")
    add = """
---

## 〇、命名与共用数据库（先读）

| 项 | 名称 |
|---|---|
| **对外名称** | **四诊切片**（L1） |
| 内部工作名 | 症状收集与结构化 |
| 数据库 | `结构表\\L3理论溯源表\\症状——证素量化系统.xlsx` |

### L1 与 L3 共用同一个数据库（分工不同）

| 表 | 内容 | 谁用 |
|---|---|---|
| 表三 症状同义词 | 患者原话 → 标准症状名 | **L1**（归一） |
| 表二 S值表现 | 每个症状 S=3/2/1 的判定标准 | **L1**（定程度） |
| 表一 常见症状证素关联 | 症状 → 二级证素 → 一级证素 → 权重 W | **L3**（算 Z=ΣS×W） |
| 表四 证素同义词 | 别名 → 标准证素名 | **L3**（归一证素名） |

> **一句话**：L1 只做「原话→标准症状名 + S 值」，**不判证素**；证素映射（W 权重）归 L3。
> 两者读同一个 Excel，但**不越界使用对方的表**。
"""
    if "## 〇、命名与共用数据库" not in t:
        idx = t.find("\n---\n")
        t = t[:idx] + add + t[idx:] if idx > 0 else t + add
    io.open(new, "w", encoding="utf-8", newline="\n").write(t)
    os.remove(old)
    print("Skill 已改名：SKILL-L1四诊切片.md")

# ---------- 2) 索引 / 工作流 改称呼 ----------
for fn in ["SKILL-00-索引.md", "SKILL-单病种工作流L1-L6.md"]:
    p = os.path.join(SK, fn)
    if not os.path.exists(p):
        continue
    t = io.open(p, encoding="utf-8").read()
    t = t.replace("L1症状收集与结构化", "L1四诊切片")
    t = t.replace("| **L1** | 症状收集与结构化 |", "| **L1** | 四诊切片（症状收集与结构化） |")
    t = t.replace("### L1 症状收集与结构化", "### L1 四诊切片（症状收集与结构化）")
    io.open(p, "w", encoding="utf-8", newline="\n").write(t)
    print(f"{fn} 已改")

# ---------- 3) 母版症状表 表0 加共用说明 ----------
P = os.path.join(ROOT, "结构表", "L3理论溯源表", "症状——证素量化系统.xlsx")
wb = openpyxl.load_workbook(P)
ws = wb["表0说明"]
txt = " ".join(str(ws.cell(r, c).value or "") for r in range(1, ws.max_row + 1) for c in range(1, 3))
if "L1 与 L3 共用" not in txt:
    r = ws.max_row + 1
    rows = [
      ("层级归属", "本表由 L1 与 L3 共用：L1 用表三（症状同义词）+ 表二（S值）；L3 用表一（症状—证素关联）+ 表四（证素同义词）。"),
      ("L1 对外名称", "四诊切片（内部工作名：症状收集与结构化）——只做「原话→标准症状名 + S值」，不判证素。"),
      ("使用边界", "L1 不得用表一/表四判证素；L3 不得用表三做症状归一。"),
    ]
    for k, v in rows:
        ws.cell(r, 1).value = k
        ws.cell(r, 2).value = v
        ws.cell(r, 1).font = Font(bold=True)
        for c in (1, 2):
            ws.cell(r, c).alignment = Alignment(wrap_text=True, vertical="top")
        r += 1
    wb.save(P)
    print("母版症状表 表0 已加共用说明")
else:
    print("母版已有说明")
wb.close()

# ---------- 4) 分册文件夹改名 L1症状收集 → L1四诊切片 ----------
for dis in ["痛经", "多汗"]:
    d = os.path.join(ROOT, dis)
    src = os.path.join(d, "L1症状收集")
    dst = os.path.join(d, "L1四诊切片")
    if os.path.exists(src) and not os.path.exists(dst):
        os.rename(src, dst)
        print(f"{dis}: 文件夹已改名 L1四诊切片")
    # 表0 加一行
    x = os.path.join(dst, "01-症状结构化清单-" + dis + ".xlsx")
    if os.path.exists(x):
        wb = openpyxl.load_workbook(x)
        ws0 = wb["表0说明"]
        t = " ".join(str(ws0.cell(r, c).value or "") for r in range(1, ws0.max_row + 1) for c in range(1, 3))
        if "四诊切片" not in t:
            r = ws0.max_row + 1
            ws0.cell(r, 1).value = "层级名称"
            ws0.cell(r, 2).value = "L1 四诊切片（内部工作名：症状收集与结构化）；与本文件夹 L3 共用「症状——证素量化系统」数据库"
            ws0.cell(r, 1).font = Font(bold=True)
            for c in (1, 2):
                ws0.cell(r, c).alignment = Alignment(wrap_text=True, vertical="top")
            wb.save(x)
            print(f"{dis}: L1 表0 已加层级名称")
        wb.close()
