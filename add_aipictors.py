#!/usr/bin/env python3
"""AipictorsへのリンクをHPに足す(1回だけ実行。2回目以降は何もしない)。
使い方: asgard-site フォルダに置いて  python add_aipictors.py
やること
 ・全ページのフッターに「Aipictors」のリンクを足す
 ・トップのリンク欄と、「このサイトについて」の外部リンクに足す
 ・トップに「最新イラスト」の枠(中身は tools/build_illustrations.py が作る)を足す
 ・css/style.css に、その枠の見た目を足す"""
from pathlib import Path

URL = "https://www.aipictors.com/users/kasano9555451"
KY = "https://kyarapu.com/profile/68442c545cb15fdd1ce9b103"
SKIP = {"images", "_old_download", "img", ".git", "node_modules", "data", "tools"}
root = Path(__file__).resolve().parent

CSS = """
/* 最新イラスト(トップ) */
.illusts{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:20px;margin:0 0 28px;padding:0;list-style:none}
.illusts a{display:block;color:var(--ink);text-decoration:none}
.illusts img,.illusts .ph{width:100%;aspect-ratio:1/1;object-fit:cover;background:var(--indigo-deep);border:1px solid #2c3870;display:flex;align-items:center;justify-content:center;color:var(--ink-dim);font-size:14px}
.illusts a:hover img,.illusts a:hover .ph{border-color:var(--brass)}
.illusts .t{display:block;margin-top:10px;font-family:var(--serif);color:#fff;line-height:1.5}
.illusts .c{display:block;font-size:13px;color:var(--ink-dim)}
.illust-more{text-align:center;margin:0}
"""

changed = 0
for p in sorted(root.rglob("index.html")):
    if set(p.relative_to(root).parts) & SKIP:
        continue
    t = o = p.read_text(encoding="utf-8")
    rel = p.relative_to(root).as_posix()

    # フッター(全ページ)
    old = f'<li><a href="{KY}">キャラぷ</a></li>'
    if old in t and f'>Aipictors</a></li>' not in t:
        t = t.replace(old, old + f'\n    <li><a href="{URL}">Aipictors</a></li>')

    # トップ
    if rel == "index.html":
        old = f'<li><a href="{KY}">キャラぷで会いに行く</a></li>'
        if old in t and "Aipictorsで作品を見る" not in t:
            t = t.replace(old, old + f'\n        <li><a href="{URL}">Aipictorsで作品を見る</a></li>')
        if "<!--ILLUST-START-->" not in t and '<ul class="linkrow">' in t:
            i = t.rfind('<div class="top-band', 0, t.index('<ul class="linkrow">'))
            block = ('<div class="top-band deep">\n    <!--ILLUST-START-->\n    <!--ILLUST-END-->\n  </div>\n\n  ')
            t = t[:i] + block + t[i:]

    # このサイトについて
    if rel == "about/index.html" and "Aipictors" not in t.split("<footer")[0]:
        t = t.replace("キャラクターの詳細はキャラぷでも公開中です。</p>",
                      "キャラクターの詳細はキャラぷでも公開中です。<br>AIイラストはAipictorsでも公開しています。</p>")
        ky = f'<p class="ext-url"><a href="{KY}">{KY}</a></p>'
        t = t.replace(ky, ky + f'\n<p>Aipictors</p>\n<p class="ext-url"><a href="{URL}">{URL}</a></p>')

    if t != o:
        p.write_text(t, encoding="utf-8")
        changed += 1
        print("更新:", rel)

css = root / "css" / "style.css"
if css.exists() and ".illusts" not in css.read_text(encoding="utf-8"):
    with css.open("a", encoding="utf-8") as f:
        f.write(CSS)
    print("更新: css/style.css")

print(f"\n{changed} ページを更新しました。次は python tools/build_illustrations.py を実行してください。")
