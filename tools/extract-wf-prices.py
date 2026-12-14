# -*- coding: utf-8 -*-
"""从康美已下载页面提取多汗用药价格 → wf_prices.json"""
import warnings, io, re, glob, os, json
warnings.filterwarnings("ignore")

TMP = r"C:\Users\admin\Documents\deepseek-harness\default-workspace\tmp\kmzyw"
WANT = ["黄芪", "白术", "防风", "人参", "麦冬", "五味子", "桂枝", "白芍", "甘草",
        "生姜", "大枣", "龙骨", "牡蛎", "陈皮", "半夏", "茯苓", "当归", "地黄",
        "熟地黄", "黄芩", "黄连", "黄柏", "麻黄根", "浮小麦", "山茱萸", "附子",
        "干姜", "肉桂", "麻黄", "党参", "山药", "酸枣仁", "柏子仁", "牡丹皮", "泽泻"]

rows = []
for f in sorted(glob.glob(os.path.join(TMP, "p*.html"))):
    html = io.open(f, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r"<tr[^>]*>(.*?)</tr>", html, re.S):
        tds = re.findall(r"<td[^>]*>(.*?)</td>", m.group(1), re.S)
        if len(tds) < 9:
            continue
        def clean(s):
            return re.sub(r"<[^>]+>", "", s).replace("&nbsp;", " ").strip()
        name = clean(tds[0])
        if not name or name == "品名":
            continue
        prices = []
        for t in tds[3:9]:
            try:
                prices.append(float(clean(t)))
            except Exception:
                prices.append(None)
        rows.append((name, clean(tds[1]), clean(tds[2]), prices))

out = {}
for w in WANT:
    cands = [r for r in rows if r[0] == w] or [r for r in rows if w in r[0] and len(r[0]) <= len(w) + 3]
    if not cands:
        continue
    tong = [r for r in cands if "统" in r[1]] or cands
    for r in tong:
        if r[3][0]:
            out[w] = {"price": r[3][0], "spec": r[1], "origin": r[2]}
            break

json.dump(out, open(os.path.join(r"C:\Users\admin\Documents\deepseek-harness\default-workspace\tmp", "wf_prices.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("命中", len(out), "味：", "、".join(out.keys()))
missing = [w for w in WANT if w not in out]
print("缺：", "、".join(missing))
