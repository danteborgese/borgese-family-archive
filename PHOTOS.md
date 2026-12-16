# Adding a photograph

The original file stays where you put it. The build writes a restored copy beside it and does not overwrite the original.

1. Put the scan in `assets/photos/` or `assets/records/`. Use a new file name. Do not replace a file that is already cited.
2. Add an entry to `data/images.json` with `id`, `file`, `alt`, `title`, `date`, `caption`, and `sourceId`. The caption should say what the picture is and which record it belongs to. Do not name a person in the picture unless a source already names them.
3. Face boxes, if any, go in `data/faces.json` under `photos`. Each box needs `imageId`, and each face needs `personId`, `name`, `x`, `y`, `w`, `h` as percentages of the picture. Add a box only when a source says that person is in that photograph. Do not guess.
4. Run the restoration script. It needs Python and Pillow built with WebP.

```
PYTHONPATH=/tmp/pywebp python3 tools/restore_photos.py
```

The script writes `name.restored.jpg` next to the original, a content-hashed thumbnail in `assets/thumbs/`, and sprite sheets in `assets/previews/`. Restoration is contrast, a gray-world color balance, and a light sharpen. Scratches stay. Faces are not redrawn. There is no upscale, because that invents pixels.

The gallery viewer can show Original, Restored, or both side by side.
