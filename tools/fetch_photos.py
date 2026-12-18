"""シートの「写真URL」列から、まだ無いお店の写真を img/shops/店名.jpg に保存する。

GitHub Actions（.github/workflows/photos.yml）から1時間ごとに動く。
写真URLはInstagramの一時的なアドレスなので、数日たつと取れなくなる（その場合は飛ばす）。
"""
import csv
import io
import pathlib
import sys
import urllib.request

from PIL import Image

SHEET = "1BuvFJEEckd-mUxdCv2iIG-QbE6MRiJ8QwX0pcA-bjrU"
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET}/gviz/tq?tqx=out:csv&headers=1&sheet=%E3%81%8A%E5%BA%97"
OUT = pathlib.Path(__file__).resolve().parent.parent / "img" / "shops"
WIDTH = 720


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main() -> int:
    rows = list(csv.DictReader(io.StringIO(get(CSV_URL).decode("utf-8"))))
    saved = 0
    for row in rows:
        name = (row.get("店名") or "").strip()
        url = (row.get("写真URL") or "").strip()
        if not name or not url.startswith("http"):
            continue
        path = OUT / (name.replace("/", "／") + ".jpg")
        if path.exists():
            continue
        try:
            im = Image.open(io.BytesIO(get(url))).convert("RGB")
        except Exception as e:  # 期限切れなど
            print(f"取れなかった：{name}（{e}）")
            continue
        if im.width > WIDTH:
            im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
        im.save(path, quality=85, optimize=True, progressive=True)
        print(f"保存：{path.name} {im.size}")
        saved += 1
    print(f"新しく保存した写真：{saved}枚")
    return 0


if __name__ == "__main__":
    sys.exit(main())
