# -*- coding: utf-8 -*-
"""读 痛经100条.xlsx 结构（路径从 tmp/tj_path.txt 读，避免中文路径硬编码）"""
import warnings, io, os
warnings.filterwarnings("ignore")
import openpyxl

p = io.open(r"C:\Users\admin\Documents\deepseek-harness\default-workspace\tmp\tj_path.txt", encoding="utf-8-sig").read().strip()
out = [f"路径长度: {len(p)}", f"存在: {os.path.exists(p)}"]
if os.path.exists(p):
    out.append(f"大小: {os.path.getsize(p)/1024:.1f} KB")
wb = openpyxl.load_workbook(p, data_only=True)
out.append(f"sheets: {wb.sheetnames}")
out.append("")
for sn in wb.sheetnames:
    ws = wb[sn]
    out.append(f"■ {sn}（{ws.max_row} 行 × {ws.max_column} 列）")
    for r in range(1, min(ws.max_row, 10) + 1):
        vals = [str(ws.cell(r, c).value or "")[:30] for c in range(1, min(ws.max_column, 12) + 1)]
        if any(vals):
            out.append(f"  [{r}] " + " | ".join(vals))
    out.append("")
wb.close()
io.open(r"C:\Users\admin\Documents\deepseek-harness\default-workspace\tmp\tj100.txt", "w", encoding="utf-8").write("\n".join(out))
print("done")
