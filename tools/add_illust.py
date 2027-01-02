#!/usr/bin/env python3
"""新しい作品を1件足して、トップと「イラスト」ページを作り直す(毎回これだけ)。
使い方: asgard-site フォルダで  python add_illust.py
必要なもの: pip install pillow"""
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Pillow が必要です。  pip install pillow  を実行してから、もう一度実行してください。")

root = Path(__file__).resolve().parent
jpath = root / "data" / "illustrations.json"
data = json.loads(jpath.read_text(encoding="utf-8"))

url = input("Aipictorsの作品ページのURL: ").strip()
m = re.search(r"/posts/(\d+)", url)
if not m:
    sys.exit("https://www.aipictors.com/posts/数字 の形のURLを入れてください。")
pid = m.group(1)
if any(w["img"] == f"{pid}.webp" for w in data["works"]):
    sys.exit("その作品は、すでに登録されています。")
title = input("タイトル: ").strip()
char = input("キャラ名(なければ、そのままEnter): ").strip()
day = input(f"日付(Enterで今日 {date.today()}): ").strip() or str(date.today())
hide = input("小説にまだ出ていない新キャラが映っている?(y/N): ").strip().lower() == "y"
src = input("画像ファイル(ここにドラッグ&ドロップ): ").strip().strip('"')

work = {"title": title, "url": f"https://www.aipictors.com/posts/{pid}", "img": f"{pid}.webp", "date": day}
if char:
    work["char"] = char
if hide:
    work["hide"] = True          # サイトには出さない。画像も保存しない。
else:
    dst = root / "img" / "illust" / f"{pid}.webp"
    dst.parent.mkdir(parents=True, exist_ok=True)
    im = ImageOps.fit(Image.open(src).convert("RGB"), (600, 600), centering=(0.5, 0.3))
    im.save(dst, "WEBP", quality=82)
    print("画像を保存:", dst.relative_to(root))

data["works"].insert(0, work)
jpath.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
subprocess.run([sys.executable, str(root / "tools" / "build_illustrations.py")], check=True)
print("\n次は GitHub Desktop で Commit と Push をしてください。")
