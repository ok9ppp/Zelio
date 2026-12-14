#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""万方全文下载：GET /openwanfang/fulltextDownloadStream?docId=Periodical_xxx"""
import os
import ssl
import sys
import urllib.request
import urllib.error

KEY = sys.argv[1]
DOCID = sys.argv[2]
OUT = sys.argv[3]

url = f"https://api.wfdata.com/openwanfang/fulltextDownloadStream?docId=Periodical_{DOCID}"
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

req = urllib.request.Request(url, headers={"X-Ca-AppKey": KEY}, method="GET")
try:
    with urllib.request.urlopen(req, timeout=120, context=ctx) as r:
        data = r.read()
        ctype = r.headers.get("Content-Type", "")
        print("HTTP", r.status, ctype, len(data), "bytes")
        if data[:4] == b"%PDF":
            open(OUT, "wb").write(data)
            print("已保存 PDF →", OUT)
        else:
            print("非 PDF 内容：", data[:300].decode("utf-8", "replace"))
except urllib.error.HTTPError as e:
    print("HTTP", e.code)
    print(e.read().decode("utf-8", "replace")[:500])
