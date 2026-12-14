#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""万方批量检索并保存（分页）"""
import json
import ssl
import sys
import time
import urllib.request
import urllib.error

URL = "https://api.wfdata.com/openwanfang/getQuery"
KEY = sys.argv[1]
QUERY = sys.argv[2]
MAXN = int(sys.argv[3]) if len(sys.argv) > 3 else 100
OUT = sys.argv[4] if len(sys.argv) > 4 else "wf_out.json"
PAGE = 50

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

all_docs = []
start = 0
num_found = None
while len(all_docs) < MAXN:
    body = {
        "collections": ["OpenPeriodicalChi"],
        "query": QUERY,
        "sort": {"sort_name": "OfflineScore"},
        "rows": min(PAGE, MAXN - len(all_docs)),
        "start": start,
    }
    req = urllib.request.Request(
        URL, data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "X-Ca-AppKey": KEY}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
            data = json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode("utf-8", "replace")[:300])
        break
    if num_found is None:
        num_found = int(str(data.get("numFound") or 0))
    docs = data.get("documents") or []
    if not docs:
        break
    all_docs.extend(docs)
    start += len(docs)
    print(f"  已取 {len(all_docs)}/{num_found}", file=sys.stderr)
    if num_found and start >= num_found:
        break
    time.sleep(0.3)

json.dump({"query": QUERY, "numFound": num_found, "documents": all_docs},
          open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
print(f"numFound={num_found} 保存={len(all_docs)} → {OUT}")
