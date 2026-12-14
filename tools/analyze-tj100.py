# -*- coding: utf-8 -*-
"""分析 痛经100条 全表：列名、病症分布、方案类型分布、样本完整性"""
import warnings, io, os
warnings.filterwarnings("ignore")
import openpyxl
from collections import Counter

p = io.open(r"C:\Users\admin\Documents\deepseek-harness\default-workspace\tmp\tj_path.txt", encoding="utf-8-sig").read().strip()
wb = openpyxl.load_workbook(p, data_only=True)
ws = wb["Sheet1"]
out = []
hdr = [str(ws.cell(1, c).value or "") for c in range(1, ws.max_column + 1)]
out.append("■ 列名（16 列）")
for i, h in enumerate(hdr, 1):
    out.append(f"  {i}. {h}")
out.append("")

rows = []
for r in range(2, ws.max_row + 1):
    vals = [ws.cell(r, c).value for c in range(1, ws.max_column + 1)]
    if vals[0] is None and not vals[1]:
        continue
    rows.append(vals)
out.append(f"■ 数据行数: {len(rows)}")

# 病症
dis = Counter(str(x[3] or "").strip()[:24] for x in rows)
out.append("")
out.append("■ 病症/证型分布")
for k, v in dis.most_common(20):
    out.append(f"  {v:3d}  {k}")

# 方案名称
plan = Counter(str(x[5] or "").strip()[:24] for x in rows)
out.append("")
out.append("■ 方案类型分布")
for k, v in plan.most_common(25):
    out.append(f"  {v:3d}  {k}")

# 人数/有效/治愈 完整性
ok_n = sum(1 for x in rows if str(x[9] or "").strip() not in ("", "None"))
ok_eff = sum(1 for x in rows if str(x[10] or "").strip() not in ("", "None"))
ok_cure = sum(1 for x in rows if str(x[11] or "").strip() not in ("", "None"))
out.append("")
out.append(f"■ 字段完整性：总人数 {ok_n}/{len(rows)}；有效人数 {ok_eff}/{len(rows)}；治愈人数 {ok_cure}/{len(rows)}")

# 疗程列（第9列）
out.append("")
out.append("■ 疗程字段样例（前 5 条）")
for x in rows[:5]:
    out.append("  " + str(x[8] or "")[:60].replace("\n", " "))

# 13-16 列样例
out.append("")
out.append("■ 第 13–16 列样例（前 3 条）")
for x in rows[:3]:
    out.append("  " + " | ".join(str(v or "")[:24] for v in x[12:16]))

wb.close()
io.open(r"C:\Users\admin\Documents\deepseek-harness\default-workspace\tmp\tj100_an.txt", "w", encoding="utf-8").write("\n".join(out))
print("done", len(rows))
