# -*- coding: utf-8 -*-
"""从已下载的康美 56 页里找痛经用药的价格"""
import warnings, io, re, glob, os
warnings.filterwarnings("ignore")

TMP = r"C:\Users\admin\Documents\deepseek-harness\default-workspace\tmp\kmzyw"
WANT = ["香附", "五灵脂", "延胡索", "元胡", "没药", "益母草", "艾叶", "乌药", "丹参",
        "当归", "川芎", "白芍", "赤芍", "干姜", "肉桂", "吴茱萸", "小茴香", "蒲黄",
        "桂枝", "茯苓", "白术", "泽泻", "桃仁", "红花", "甘草", "熟地黄", "地黄",
        "黄芪", "党参", "木香", "青皮", "莪术", "三棱", "乳香", "牛膝", "杜仲", "续断"]

rows = []
for f in sorted(glob.glob(os.path.join(TMP, "p*.html"))):
    html = io.open(f, encoding="utf-8", errors="ignore").read()
    for m in re.finditer(r'<tr[^>]*>(.*?)</tr>', html, re.S):
        tds = re.findall(r'<td[^>]*>(.*?)</td>', m.group(1), re.S)
        if len(tds) < 9:
            continue
        def clean(s):
            s = re.sub(r"<[^>]+>", "", s)
            return s.replace("&nbsp;", " ").strip()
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

out = [f"总行 {len(rows)}", ""]
found = {}
for w in WANT:
    cands = [r for r in rows if r[0] == w]
    if not cands:
        # 模糊
        cands = [r for r in rows if w in r[0] and len(r[0]) <= len(w) + 3]
    if not cands:
        out.append(f"{w}: 未找到")
        continue
    # 优先「统」规格
    tong = [r for r in cands if "统" in r[1]]
    pool = tong or cands
    best = None
    for r in pool:
        ps = [p for p in r[3] if p]
        if not ps:
            continue
        bz = r[3][0] if r[3][0] else sum(ps) / len(ps)
        best = (r[0], r[1], r[2], bz)
        break
    if best:
        found[w] = best
        out.append(f"{w}: {best[3]:.2f} 元/kg（{best[1]}/{best[2]}）")
io.open(r"C:\Users\admin\Documents\deepseek-harness\default-workspace\tmp\tj_prices.txt", "w", encoding="utf-8").write("\n".join(out))
print("命中", len(found), "/", len(WANT))
