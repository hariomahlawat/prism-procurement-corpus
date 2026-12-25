"""Independent DFPDS table reader (reviewer's method; shares nothing with pr/tools).

Words   : poppler `pdftotext -bbox` coordinates.
Rulings : dark pixel runs in the poppler-rendered page image (not PDF vector objects).
Bands between horizontal rulings are cut into cells where a vertical ruling crosses the band.
Usage: python3 -I dfpds_independent.py PDF FIRST LAST OUT.json
"""
import html, io, json, re, subprocess, sys
import numpy as np
from PIL import Image

DPI = 150
K = DPI / 72


def words(pdf, p):
    x = subprocess.run(["pdftotext", "-bbox", "-f", str(p), "-l", str(p), pdf, "-"], capture_output=True, text=True).stdout
    return [(float(a) * K, float(b) * K, float(c) * K, float(d) * K, html.unescape(w)) for a, b, c, d, w in
            re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', x)]


def runs(v):
    """(start,end) of True runs."""
    d = np.diff(np.concatenate([[0], v.astype(np.int8), [0]]))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def merge(vals, gap=6):
    out = []
    for v in sorted(vals):
        if out and v - out[-1][-1] <= gap:
            out[-1].append(v)
        else:
            out.append([v])
    return [int(sum(g) / len(g)) for g in out]


def text(ws):
    ws = sorted(ws, key=lambda w: (w[1] + w[3]) / 2)
    lines = []
    for w in ws:
        c = (w[1] + w[3]) / 2
        if lines and c - lines[-1][0] < 11:
            lines[-1][1].append(w)
        else:
            lines.append([c, [w]])
    return " ".join(w[4] for _, l in lines for w in sorted(l))


def page(pdf, p):
    png = subprocess.run(["pdftoppm", "-r", str(DPI), "-f", str(p), "-l", str(p), "-gray", pdf], capture_output=True).stdout
    im = np.array(Image.open(io.BytesIO(png))) < 170
    ws = words(pdf, p)
    H, W = im.shape
    # horizontal rulings: any dark run longer than 0.09 of page width
    hl = []
    for y in range(H):
        for a, b in runs(im[y]):
            if b - a > W * 0.09:
                hl.append((y, a, b))
    ys = merge({y for y, a, b in hl})
    seg = {y: [(a, b) for yy, a, b in hl if abs(yy - y) <= 5] for y in ys}
    vx = merge([x for x in range(W) for a, b in runs(im[:, x]) if b - a > 28], 5)  # candidates (letters ~ <28px)
    vl = {x: [(a, b) for xx in range(max(0, x - 3), min(W, x + 4)) for a, b in runs(im[:, xx]) if b - a > 28] for x in vx}
    out = []
    for top, bot in zip(ys, ys[1:]):
        if bot - top < 12:
            continue
        cuts = [x for x in vx if any(a <= top + 6 and b >= bot - 6 for a, b in vl[x])]
        cells = []
        for l, r in zip(cuts, cuts[1:]):
            cw = [w for w in ws if l < (w[0] + w[2]) / 2 < r and top < (w[1] + w[3]) / 2 < bot]
            ruled = lambda y: any(a <= l + (r - l) * .3 and b >= r - (r - l) * .3 for a, b in seg[y])
            cells.append({"x": [l, r], "text": text(cw), "top_ruled": ruled(top), "bottom_ruled": ruled(bot)})
        if cells:
            out.append({"y": [top, bot], "cells": cells})
    # join bands where a cell has no ruling between it and the one above
    loose = [w for w in ws if not any(b["y"][0] < (w[1] + w[3]) / 2 < b["y"][1] and b["cells"][0]["x"][0] < (w[0] + w[2]) / 2 < b["cells"][-1]["x"][1] for b in out)]
    return {"pdf_page": p, "bands": out, "outside_text": text(loose)}


if __name__ == "__main__":
    pdf, a, b, o = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    res = [page(pdf, p) for p in range(a, b + 1)]
    json.dump(res, open(o, "w"), indent=1, ensure_ascii=False)
    print(len(res), "pages", sum(len(r["bands"]) for r in res), "bands")
