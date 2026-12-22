#!/usr/bin/env python3
"""下载 INDEX 中全部锚点图并压缩为 jpg（≤900px，便于 GitHub 存放与模型读取）。
用法：python3 scripts/fetch_images.py            # 下载缺失的
      python3 scripts/fetch_images.py --all      # 全部重下
依赖：requests、Pillow
"""
import os, sys, re
from io import BytesIO

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG_DIR = os.path.join(ROOT, "images")
INDEX = os.path.join(IMG_DIR, "INDEX.md")

def parse_index():
    items = []
    for line in open(INDEX, encoding="utf-8"):
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 5 and cells[3].startswith("http"):
            # | 编号 | 名称 | 类别 | URL | 本地文件 |
            items.append((cells[0], cells[1], cells[2], cells[3], cells[4]))
    return items

def main():
    import requests
    from PIL import Image
    force = "--all" in sys.argv
    ok = fail = skip = 0
    for code, name, cat, url, local in parse_index():
        if local in ("-", "") or local == "—":
            continue
        dst = os.path.join(IMG_DIR, local)
        if os.path.exists(dst) and not force:
            skip += 1
            continue
        try:
            r = requests.get(url, timeout=40)
            r.raise_for_status()
            im = Image.open(BytesIO(r.content)).convert("RGB")
            im.thumbnail((900, 900))
            im.save(dst, "JPEG", quality=80)
            ok += 1
            print("ok", local, im.size)
        except Exception as e:
            fail += 1
            print("FAIL", code, url, e)
    print(dict(ok=ok, skip=skip, fail=fail))

if __name__ == "__main__":
    main()
