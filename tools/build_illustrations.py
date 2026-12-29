#!/usr/bin/env python3
"""data/illustrations.json から、トップの「最新イラスト」の枠を作り直す。
使い方: サイトのルートで  python tools/build_illustrations.py
サムネイルは img/illust/ に置く(JSONの img に書いたファイル名)。無い場合は枠だけ表示される。"""
import html
import json
from pathlib import Path
from urllib.parse import quote

root = Path(__file__).resolve().parent.parent
data = json.loads((root / "data/illustrations.json").read_text(encoding="utf-8"))
esc = lambda s: html.escape(s, quote=True)

items = []
for w in data["works"][: data.get("max_on_top", 4)]:
    img = root / "img" / "illust" / w["img"]
    pic = (f'<img src="/img/illust/{quote(w["img"])}" width="600" height="600" alt="{esc(w["title"])}" loading="lazy">'
           if img.exists() else '<span class="ph">画像</span>')
    chara = f'<span class="c">{esc(w["char"])}</span>' if w.get("char") else ""
    items.append(f'<li><a href="{esc(w["url"])}" target="_blank" rel="noopener">{pic}<span class="t">{esc(w["title"])}</span>{chara}</a></li>')

section = f'''<section class="in" style="max-width:1100px;margin:0 auto;padding:64px 28px">
      <h2>最新イラスト</h2>
      <p class="lead">AIイラスト投稿サイト「Aipictors」で公開している作品です。</p>
      <ul class="illusts">
        {chr(10).join("        " + i for i in items).strip()}
      </ul>
      <p class="illust-more"><a class="btn" href="{esc(data["profile"])}" target="_blank" rel="noopener">Aipictorsで作品をもっと見る</a></p>
    </section>'''

page = root / "index.html"
src = page.read_text(encoding="utf-8")
a, b = "<!--ILLUST-START-->", "<!--ILLUST-END-->"
if a not in src:
    raise SystemExit("index.html に枠がありません。先に python add_aipictors.py を実行してください。")
head, rest = src.split(a)
_, tail = rest.split(b)
page.write_text(head + a + "\n    " + section + "\n    " + b + tail, encoding="utf-8")
print("index.html の「最新イラスト」を更新しました:", len(items), "枚")
