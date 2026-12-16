#!/usr/bin/env python3
"""Contrast and color only. Scratches stay. Originals are not overwritten.

Writes name.restored.jpg beside each photo, hashed thumbnails, and
WebP sprite sheets of 16 previews. See PHOTOS.md.
"""

import hashlib
import json
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = [ROOT / "assets" / "photos", ROOT / "assets" / "records"]
THUMBS = ROOT / "assets" / "thumbs"
SHEETS = ROOT / "assets" / "previews"
CELL = 96
COLS = 4


def average(channel):
    hist = channel.histogram()
    total = sum(hist) or 1
    return sum(index * count for index, count in enumerate(hist)) / total


def gray_world(image):
    red, green, blue = image.split()
    averages = [average(red), average(green), average(blue)]
    target = sum(averages) / 3

    def scale(channel, level):
        factor = target / level if level else 1
        return channel.point(lambda value, f=factor: max(0, min(255, int(value * f))))

    return Image.merge("RGB", (scale(red, averages[0]), scale(green, averages[1]), scale(blue, averages[2])))


def restore(image):
    picture = image.convert("RGB")
    picture = gray_world(picture)
    picture = ImageOps.autocontrast(picture, cutoff=0.6)
    return picture.filter(ImageFilter.UnsharpMask(radius=1.2, percent=70, threshold=4))


def photos():
    found = []
    for folder in FOLDERS:
        for path in sorted(folder.rglob("*")):
            if path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
                continue
            if ".restored." in path.name or path.name.startswith("."):
                continue
            found.append(path)
    return found


def main():
    THUMBS.mkdir(parents=True, exist_ok=True)
    SHEETS.mkdir(parents=True, exist_ok=True)
    items = {}
    thumbs = []
    for path in photos():
        original = Image.open(path)
        restored_path = path.with_name(path.stem + ".restored.jpg")
        restore(original).save(restored_path, "JPEG", quality=85, optimize=True)
        digest = hashlib.sha1(path.read_bytes()).hexdigest()[:12]
        thumb_path = THUMBS / f"{digest}.webp"
        preview = original.convert("RGB")
        preview.thumbnail((CELL, CELL))
        canvas = Image.new("RGB", (CELL, CELL), (251, 249, 246))
        canvas.paste(preview, ((CELL - preview.width) // 2, (CELL - preview.height) // 2))
        canvas.save(thumb_path, "WEBP", quality=60)
        rel_original = path.relative_to(ROOT).as_posix()
        thumbs.append((rel_original, thumb_path, digest, restored_path.relative_to(ROOT).as_posix()))

    for sheet_index in range(0, len(thumbs), 16):
        batch = thumbs[sheet_index:sheet_index + 16]
        rows = (len(batch) + COLS - 1) // COLS
        sheet = Image.new("RGB", (COLS * CELL, rows * CELL), (251, 249, 246))
        for offset, (rel, thumb_path, _digest, _restored) in enumerate(batch):
            tile = Image.open(thumb_path)
            sheet.paste(tile, ((offset % COLS) * CELL, (offset // COLS) * CELL))
        sheet_name = f"sheet-{sheet_index // 16:02d}.webp"
        sheet.save(SHEETS / sheet_name, "WEBP", quality=55)
        for offset, (rel, thumb_path, _digest, restored) in enumerate(batch):
            items[rel] = {
                "thumb": thumb_path.relative_to(ROOT).as_posix(),
                "restored": restored,
                "sprite": f"assets/previews/{sheet_name}",
                "sheet": sheet_index // 16,
                "index": offset,
                "cols": COLS,
                "cell": CELL,
            }
    (SHEETS / "manifest.json").write_text(json.dumps({"items": items}, indent=2) + "\n")
    print(f"restored {len(thumbs)} photos into {SHEETS / 'manifest.json'}")


if __name__ == "__main__":
    main()
