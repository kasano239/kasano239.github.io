#!/usr/bin/env python3
"""data/ages.json から ages/index.html の一覧部分を作り直す。
使い方: サイトのルートで  python tools/build_ages.py
画像は img/ages/ にアップロード時のファイル名のまま置く。"""
import json, html
from pathlib import Path
from urllib.parse import quote

root = Path(__file__).resolve().parent.parent
data = json.loads((root / "data/ages.json").read_text(encoding="utf-8"))
esc = lambda t: html.escape(t, quote=True)

parts = []
for i, g in enumerate(data):
    cls = "deep" if i % 2 == 0 else "alt"
    sub = f"<small>{esc(g['sub'])}</small>" if g["sub"] else ""
    items = []
    for m in g["members"]:
        src = "/img/ages/" + quote(m["img"])
        alt = f"{m['role']} {m['name']}"
        li = (f'<li><img src="{src}" width="1024" height="1024" alt="{esc(alt)}" loading="lazy">'
              f'<h3>{esc(m["role"])}</h3><p class="nm">{esc(m["name"])}</p>')
        if m["age"]:  li += f'<p class="age">{esc(m["age"])}</p>'
        if m["note"]: li += f'<p class="note">{esc(m["note"])}</p>'
        items.append(li + "</li>")
    parts.append(f'<section class="band {cls}"><div class="in"><h2 class="cat">{esc(g["group"])}{sub}</h2>'
                 f'<ul class="cgrid is-chibi">' + "".join(items) + "</ul></div></section>")

page = root / "ages/index.html"
src = page.read_text(encoding="utf-8")
a, b = "<!--AGES-START-->", "<!--AGES-END-->"
head, rest = src.split(a)
_, tail = rest.split(b)
page.write_text(head + a + "\n" + "\n".join(parts) + "\n" + b + tail, encoding="utf-8")
print("ages/index.html を更新しました:", sum(len(g["members"]) for g in data), "人")
