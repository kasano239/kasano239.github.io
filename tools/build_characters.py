#!/usr/bin/env python3
"""data/characters.json から characters/index.html の一覧部分を作り直す。
使い方: サイトのルートで  python tools/build_characters.py
画像は img/chars/ にアップロード時のファイル名のまま置く。"""
import json, html
from pathlib import Path
from urllib.parse import quote

root = Path(__file__).resolve().parent.parent
data = json.loads((root / "data/characters.json").read_text(encoding="utf-8"))

def esc(t): return html.escape(t, quote=True)

parts = []
for i, cat in enumerate(data):
    cls = "deep" if i % 2 == 0 else "alt"
    items = []
    for m in cat["members"]:
        src = "/img/chars/" + quote(m["img"])
        text = esc(m["text"]).replace("\n", "<br>")
        items.append(
            f'<li><img src="{src}" width="1024" height="1024" alt="{esc(m["name"])}" loading="lazy">'
            f'<h3>{esc(m["name"])}</h3><p>{text}</p></li>')
    parts.append(
        f'<section class="band {cls}"><div class="in"><h2 class="cat">{esc(cat["category"])}</h2>'
        f'<ul class="cgrid">' + "".join(items) + "</ul></div></section>")

page = root / "characters/index.html"
src = page.read_text(encoding="utf-8")
a, b = "<!--CHARS-START-->", "<!--CHARS-END-->"
head, rest = src.split(a)
_, tail = rest.split(b)
page.write_text(head + a + "\n" + "\n".join(parts) + "\n" + b + tail, encoding="utf-8")
print("characters/index.html を更新しました:", sum(len(c["members"]) for c in data), "人")
