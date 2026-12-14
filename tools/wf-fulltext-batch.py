# -*- coding: utf-8 -*-
"""A1：批量下载全文 PDF 并抽取 疗程/例数/有效率"""
import json
import os
import re
import ssl
import sys
import time
import urllib.request
import urllib.error

import fitz  # pymupdf

TMP = r"C:\Users\admin\Documents\deepseek-harness\default-workspace\tmp"
ROOT = r"C:\Users\admin\Documents\WPSDrive\26731835\WPS云盘\中医量化系统数据库"
PDFDIR = os.path.join(ROOT, "多汗", "文献PDF")
os.makedirs(PDFDIR, exist_ok=True)

KEY = sys.argv[1]
LIMIT = int(sys.argv[2]) if len(sys.argv) > 2 else 30
LIST = os.path.join(TMP, "dh_need_fulltext.json")

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

items = json.load(open(LIST, encoding="utf-8"))
items = [x for x in items if x.get("has_ft")][:LIMIT]
print(f"待下载 {len(items)} 篇")

out = []
for i, it in enumerate(items, 1):
    did = it["id"]
    pdf = os.path.join(PDFDIR, f"{did}.pdf")
    if not (os.path.exists(pdf) and os.path.getsize(pdf) > 10000):
        url = f"https://api.wfdata.com/openwanfang/fulltextDownloadStream?docId=Periodical_{did}"
        req = urllib.request.Request(url, headers={"X-Ca-AppKey": KEY}, method="GET")
        try:
            with urllib.request.urlopen(req, timeout=180, context=ctx) as r:
                data = r.read()
                if data[:4] == b"%PDF":
                    open(pdf, "wb").write(data)
                else:
                    print(f"  [{i}] {did} 非PDF")
                    continue
        except urllib.error.HTTPError as e:
            print(f"  [{i}] {did} HTTP {e.code}")
            continue
        except Exception as e:
            print(f"  [{i}] {did} ERR {str(e)[:60]}")
            continue
        time.sleep(8)

    try:
        doc = fitz.open(pdf)
        text = "\n".join(page.get_text() for page in doc)
        doc.close()
    except Exception as e:
        print(f"  [{i}] {did} 解析失败 {str(e)[:50]}")
        continue

    flat = re.sub(r"\s+", "", text)
    m = re.search(r"疗程[为共]?(\d{1,2})(周|个月|月|天|日)", flat)
    if not m:
        m = re.search(r"(?:治疗|连续治疗|服用)[^。；]{0,12}?(\d{1,2})(周|个月|月|天|日)", flat)
    days = None
    if m:
        v, u = int(m.group(1)), m.group(2)
        days = v * 7 if u == "周" else (v * 30 if u in ("个月", "月") else v)

    ns = [int(x) for x in re.findall(r"(\d{2,4})例", flat)]
    rates = [float(x) for x in re.findall(r"总有效率[为约]?[:：]?(\d{1,3}(?:\.\d+)?)%", flat)]
    cure = [float(x) for x in re.findall(r"治愈率[为约]?[:：]?(\d{1,3}(?:\.\d+)?)%", flat)]

    out.append(dict(id=did, title=it["title"], year=it["year"], days=days,
                    n=max(ns) if ns else it["n"], rate=max(rates) if rates else it["rate"],
                    cure_rate=max(cure) if cure else None, chars=len(flat)))
    print(f"  [{i}] {did} 疗程={days} 有效率={out[-1]['rate']} 字数={len(flat)}")

json.dump(out, open(os.path.join(TMP, "dh_fulltext_result.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
ok = [x for x in out if x["days"]]
print(f"完成 {len(out)} 篇；抽到疗程 {len(ok)} 篇")
