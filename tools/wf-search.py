#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""万方开放平台检索：POST /openwanfang/getQuery"""
import json
import ssl
import sys
import urllib.request
import urllib.error

URL = "https://api.wfdata.com/openwanfang/getQuery"
KEY = sys.argv[1]
QUERY = sys.argv[2] if len(sys.argv) > 2 else "多汗"
ROWS = int(sys.argv[3]) if len(sys.argv) > 3 else 5
OUT = sys.argv[4] if len(sys.argv) > 4 else ""

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

body = {
    "collections": ["OpenPeriodicalChi"],
    "query": QUERY,
    "sort": {"sort_name": "OfflineScore"},
    "rows": ROWS,
    "start": 0,
}
req = urllib.request.Request(
    URL,
    data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
    headers={"Content-Type": "application/json", "X-Ca-AppKey": KEY},
    method="POST",
)
try:
    with urllib.request.urlopen(req, timeout=40, context=ctx) as r:
        raw = r.read().decode("utf-8", "replace")
        print("HTTP", r.status)
except urllib.error.HTTPError as e:
    print("HTTP", e.code)
    print(e.read().decode("utf-8", "replace")[:600])
    sys.exit(1)

data = json.loads(raw)
if OUT:
    open(OUT, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=1))

print("numFound =", data.get("numFound"))
docs = data.get("documents") or data.get("docs") or []
print("docs =", len(docs))
if docs:
    print("字段:", list(docs[0].keys()))
    for d in docs[:3]:
        t = d.get("Title") or d.get("title") or ""
        y = d.get("PublishYear") or d.get("Year") or ""
        j = d.get("PeriodicalTitle") or d.get("SourceTitle") or ""
        print(f"  · [{y}] {t} | {j}")
