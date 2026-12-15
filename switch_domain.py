#!/usr/bin/env python3
"""独自ドメイン(asgardchronicle.com)をやめて、無料の github.io のアドレスに切り替えるときに、
1回だけ実行する。ドメインを手放す直前まで、実行しないでください。
使い方: asgard-site フォルダに置いて  python switch_domain.py

やること
 ・実行すると、新しいアドレスを聞かれます(Cloudflareの *.pages.dev でも github.io でも可)
 ・全ページ、sitemap.xml、robots.txt、tools の中の https://asgardchronicle.com を新しいアドレスに置き換える
 ・CNAME ファイルを消す(独自ドメインの設定をやめる)
 ・今後 prepare_deploy.py を実行しても、CNAME が作られないようにする"""
import re
import sys
from pathlib import Path

OLD = "https://asgardchronicle.com"
SKIP = {"images", "_old_download", ".git", "img"}

root = Path(__file__).resolve().parent
NEW = input("新しいアドレス(例: https://asgardchronicle.pages.dev または https://kasano239.github.io): ").strip().rstrip("/")
if not NEW.startswith("https://"):
    sys.exit("https:// から始まるアドレスを入れてください。")
print(f"{OLD}  →  {NEW}  に切り替えます。")
print("実行すると、asgardchronicle.com での公開をやめる準備になります。")
if input("続けますか?(y/N): ").strip().lower() != "y":
    sys.exit("中止しました。")

changed = 0
for p in root.rglob("*"):
    if not p.is_file() or set(p.relative_to(root).parts) & SKIP:
        continue
    if p.suffix not in {".html", ".py", ".xml", ".txt", ".json"} or p.name == "switch_domain.py":
        continue
    text = p.read_text(encoding="utf-8")
    new = text.replace(OLD, NEW)
    if p.name == "prepare_deploy.py":
        new = new.replace('DOMAIN = "asgardchronicle.com"', f'DOMAIN = "{NEW.split("//")[1]}"')
        new = re.sub(r'write_once\("CNAME".*\)\n', "", new)   # CNAME は作らない
    if new != text:
        p.write_text(new, encoding="utf-8")
        changed += 1

cname = root / "CNAME"
if cname.exists():
    cname.unlink()
    print("CNAME を削除しました。")
print(f"{changed} 個のファイルを書き換えました。")
print("次は GitHub Desktop で Commit と Push をして、Settings → Pages の Custom domain を Remove してください。")
