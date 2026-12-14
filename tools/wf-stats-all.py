# -*- coding: utf-8 -*-
"""A：全量 5067 条统计（有效数据/疗程覆盖率）"""
import json
import os
import re

TMP = r"C:\Users\admin\Documents\deepseek-harness\default-workspace\tmp"
data = json.load(open(os.path.join(TMP, "wf_duohan_all.json"), encoding="utf-8"))
docs = data["documents"]


def s1(x):
    return x[0] if isinstance(x, list) and x else (x or "")


def days_of(txt):
    m = re.search(r"(\d{1,2})\s*周", txt)
    if m:
        return int(m.group(1)) * 7
    m = re.search(r"(\d{1,2})\s*个月", txt)
    if m:
        return int(m.group(1)) * 30
    m = re.search(r"(\d{1,3})\s*天", txt)
    if m:
        return int(m.group(1))
    return None


recs = []
for d in docs:
    p = d.get("Periodical") or {}
    title = s1(p.get("Title"))
    if "汗" not in title:
        continue
    ab = " ".join(p.get("Abstract") or [])
    ns = [float(x) for x in re.findall(r"(\d{1,5})\s*例", ab + title)]
    rates = [float(x) for x in re.findall(r"总有效率[^0-9]{0,6}(\d{1,3}(?:\.\d+)?)\s*%", ab)]
    if not rates:
        rates = [float(x) for x in re.findall(r"有效率[^0-9]{0,6}(\d{1,3}(?:\.\d+)?)\s*%", ab)]
    recs.append(dict(title=title, n=int(max(ns)) if ns else None,
                     rate=max(rates) if rates else None, days=days_of(ab),
                     year=p.get("PublishYear")))

both = [x for x in recs if x["n"] and x["rate"]]
print(f"抓取 {len(docs)}")
print(f"标题含汗 {len(recs)}")
print(f"例数+有效率 {len(both)}")
print(f"其中带疗程 {sum(1 for x in both if x['days'])}")
from collections import Counter
c = Counter(x["year"] for x in both)
print("年份分布:", dict(sorted(c.items())))
rates = sorted((x["rate"] for x in both), reverse=True)
if rates:
    print(f"有效率区间 {rates[-1]}–{rates[0]}，中位 {rates[len(rates)//2]}")
ns = sorted(x["n"] for x in both)
if ns:
    print(f"样本区间 {ns[0]}–{ns[-1]}，中位 {ns[len(ns)//2]}")
