#!/usr/bin/env python3
"""data/illustrations.json から、次の3つを作り直す。
 1. トップの「最新イラスト」の枠(新しい順に最大 max_on_top 枚)
 2. 「イラスト」ページ /illust/ (全作品)
 3. メニューの「イラスト」と、sitemap.xml の /illust/
使い方: サイトのルートで  python tools/build_illustrations.py
"hide": true を付けた作品は、サイトに出ません(小説にまだ出ていないキャラが映っているとき用)。
サムネイルは img/illust/ に、JSONの img のファイル名で置く。無ければ枠だけ表示される。"""
import html
import json
import re
from pathlib import Path
from urllib.parse import quote

root = Path(__file__).resolve().parent.parent
data = json.loads((root / "data/illustrations.json").read_text(encoding="utf-8"))
esc = lambda s: html.escape(s, quote=True)
works = [w for w in data["works"] if not w.get("hide")]
profile = data["profile"]

about = (root / "about/index.html").read_text(encoding="utf-8")
m = re.search(r'<link rel="canonical" href="(https://[^"]+?)/about/">', about)
base = m.group(1) if m else ""


def card(w):
    file = root / "img" / "illust" / w["img"]
    if file.exists():
        pic = f'<img src="/img/illust/{quote(w["img"])}" width="600" height="600" alt="{esc(w["title"])}" loading="lazy">'
    else:
        pic = '<span class="ph">画像</span>'
    sub = " ・ ".join(x for x in (w.get("char", ""), w.get("date", "")) if x)
    sub_html = f'<span class="c">{esc(sub)}</span>' if sub else ""
    return (f'<li><a href="{esc(w["url"])}" target="_blank" rel="noopener">{pic}'
            f'<span class="t">{esc(w["title"])}</span>{sub_html}</a></li>')


def ul(items):
    return '<ul class="illusts">\n        ' + "\n        ".join(card(w) for w in items) + "\n      </ul>"


# 1) トップの帯
band = f'''<section class="in" style="max-width:1100px;margin:0 auto;padding:64px 28px">
      <h2>最新イラスト</h2>
      <p class="lead">AIイラスト投稿サイト「Aipictors」で公開している作品です。</p>
      {ul(works[: data.get("max_on_top", 4)])}
      <div class="btns" style="justify-content:center">
        <a class="btn primary" href="/illust/">イラストをすべて見る</a>
        <a class="btn" href="{esc(profile)}" target="_blank" rel="noopener">Aipictorsで見る</a>
      </div>
    </section>'''
top = root / "index.html"
src = top.read_text(encoding="utf-8")
a, b = "<!--ILLUST-START-->", "<!--ILLUST-END-->"
if a not in src:
    raise SystemExit("index.html に枠がありません。先に python add_aipictors.py を実行してください。")
head, rest = src.split(a)
_, tail = rest.split(b)
top.write_text(head + a + "\n    " + band + "\n    " + b + tail, encoding="utf-8")

# 2) 「イラスト」ページ
tpl = about
pre = tpl.split('<div class="page-head')[0]
foot = re.search(r"<footer.*?</footer>", tpl, re.S).group(0)
desc = "Aipictorsで公開しているAIイラストの一覧です。アースガルズ・クロニクルのキャラクターたち。"
pre = re.sub(r"<title>.*?</title>", "<title>イラスト - アースガルズ・クロニクル</title>", pre)
pre = re.sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="{desc}">', pre)
pre = re.sub(r'<meta property="og:title" content=".*?">', '<meta property="og:title" content="イラスト - アースガルズ・クロニクル">', pre)
pre = re.sub(r'<meta property="og:description" content=".*?">', f'<meta property="og:description" content="{desc}">', pre)
pre = re.sub(r'<link rel="canonical" href=".*?">', f'<link rel="canonical" href="{base}/illust/">', pre)
pre = re.sub(r'<meta property="og:url" content=".*?">', f'<meta property="og:url" content="{base}/illust/">', pre)
nav_items = [("/girl/", "アースガルズ・ガール"), ("/select/", "アースガルズ・セレクト"), ("/illust/", "イラスト"), ("/about/", "このサイトについて")]
nav = '<ul class="site-nav">\n' + "".join(
    f'        <li><a href="{u}"' + (' aria-current="page"' if u == "/illust/" else "") + f">{t}</a></li>\n"
    for u, t in nav_items) + "      </ul>"
pre = re.sub(r'<ul class="site-nav">.*?</ul>', nav, pre, flags=re.S)
body = f'''<div class="page-head center"><h1>イラスト</h1><p>Aipictorsで公開しているAIイラストです。作品をクリックすると、Aipictorsの作品ページが開きます。</p></div>
<main>
<section class="band deep"><div class="in">
      {ul(works)}
      <p class="illust-more"><a class="btn primary" href="{esc(profile)}" target="_blank" rel="noopener">Aipictorsで作品をもっと見る</a></p>
</div></section>
</main>
'''
out = root / "illust"
out.mkdir(exist_ok=True)
(out / "index.html").write_text(pre + body + "\n" + foot + "\n\n</body>\n</html>\n", encoding="utf-8")

# 3) メニューとサイトマップ
for rel in ("index.html", "about/index.html", "privacy-policy/index.html"):
    p = root / rel
    if not p.exists():
        continue
    t = p.read_text(encoding="utf-8")
    nv = re.search(r'<ul class="site-nav">.*?</ul>', t, re.S)
    if nv and "/illust/" not in nv.group(0):
        new = re.sub(r'(\s*)<li><a href="/about/"', r'\1<li><a href="/illust/">イラスト</a></li>\1<li><a href="/about/"', nv.group(0), count=1)
        p.write_text(t.replace(nv.group(0), new), encoding="utf-8")
sm = root / "sitemap.xml"
if sm.exists() and base:
    t = sm.read_text(encoding="utf-8")
    if "/illust/" not in t:
        sm.write_text(t.replace("</urlset>", f"  <url><loc>{base}/illust/</loc></url>\n</urlset>"), encoding="utf-8")

print(f"作りました: トップの帯 {min(len(works), data.get('max_on_top', 4))} 枚 / イラストページ {len(works)} 枚")
