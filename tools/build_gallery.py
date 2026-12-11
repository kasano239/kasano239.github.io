#!/usr/bin/env python3
"""data/gallery.json から gallery/index.html の一覧部分を作り直す。
使い方: サイトのルートで  python tools/build_gallery.py
画像は img/gallery/ にアップロード時のファイル名のまま置く。"""
import json, html
from pathlib import Path
from urllib.parse import quote

root = Path(__file__).resolve().parent.parent
data = json.loads((root / "data/gallery.json").read_text(encoding="utf-8"))
esc = lambda t: html.escape(t, quote=True)

parts = []
for g in data:
    paras = "".join(f"<p>{esc(p).replace(chr(10), '<br>')}</p>" for p in g["text"].split("\n\n"))
    parts.append(
        f'<section class="chapter"><h2 class="chap">{esc(g["title"])}</h2><div class="row">'
        f'<img src="/img/gallery/{quote(g["img"])}" width="{g["w"]}" height="{g["h"]}" alt="{esc(g["alt"])}" loading="lazy">'
        f'<div class="txt">{paras}</div></div></section>')

page = root / "gallery/index.html"
src = page.read_text(encoding="utf-8")
a, b = "<!--GALLERY-START-->", "<!--GALLERY-END-->"
head, rest = src.split(a)
_, tail = rest.split(b)
page.write_text(head + a + "\n" + "\n".join(parts) + "\n" + b + tail, encoding="utf-8")
print("gallery/index.html を更新しました:", len(data), "章")
