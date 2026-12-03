#!/usr/bin/env python3
"""Build the 28-face family sheet (7 cols x 4 rows) — animated GIF + static PNG.

Sources: canonical GIFs in ~/workspace/xiaodou-emoji/collection-28/
Outputs: ~/workspace/xiaodou-emoji/expand/all-28-animated-v1.gif
          ~/workspace/xiaodou-emoji/expand/family-28-v1.png

Style follows the 20-face sheets (family-20-v18.png / all-20-animated-v3.gif):
dark background, title bar on top, one label strip under each row of faces.

Frame handling: the 5 original bin GIFs have non-20 frame counts
(neutral 22f, happy 29f, cool 22f, hi 19f, sleepy 20f); the other 23 are 20f.
Sheet frame i uses GIF frame (i % n_frames) per cell.
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser("~/workspace/xiaodou-emoji")
SRC = os.path.join(BASE, "collection-28")
OUT = os.path.join(BASE, "expand")

# (en name, Chinese label), grouped by feel, 7 per row.
ROWS = [
    [("neutral", "中性"), ("sleepy", "困"), ("cool", "酷"), ("happy", "开心"),
     ("hi", "问候"), ("funny", "搞笑"), ("laughing", "大笑")],
    [("listening", "聆听"), ("thinking", "思考"), ("speaking", "说话"),
     ("connecting", "连接中"), ("disconnected", "取消/断开"), ("bored", "无聊"),
     ("relaxed", "放松")],
    [("sad", "难过"), ("crying", "大哭"), ("angry", "生气"), ("shocked", "震惊"),
     ("surprised", "惊讶"), ("embarrassed", "尴尬"), ("confused", "困惑")],
    [("loving", "喜欢"), ("winking", "眨眼"), ("excited", "兴奋"), ("kissy", "飞吻"),
     ("delicious", "好吃"), ("confident", "自信"), ("silly", "傻")],
]

TITLE = "小墨表情包 · 全家福 28 个"

CELL = 200          # face cell is CELL x CELL
LABEL_H = 32        # label strip height under each row
TITLE_H = 52        # title bar height
COLS = 7
NROWS = 4
SHEET_FRAMES = 20   # output frames, 100 ms each
STATIC_FRAME = 5    # representative frame for the static PNG

W = COLS * CELL
H = TITLE_H + NROWS * (CELL + LABEL_H)

BG = (18, 18, 18)        # sheet background
STRIP = (38, 38, 38)     # label strip background
TITLE_BG = (24, 24, 24)  # title bar background
TEXT = (235, 235, 235)

FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


def load_frames(name):
    """Load all frames of one face GIF, resized to CELL x CELL (RGB)."""
    im = Image.open(os.path.join(SRC, name + ".gif"))
    frames = []
    for i in range(im.n_frames):
        im.seek(i)
        frames.append(im.convert("RGB").resize((CELL, CELL), Image.LANCZOS))
    return frames


def main():
    names = [n for row in ROWS for n, _ in row]
    assert len(names) == 28, len(names)
    assert len(set(names)) == 28, "duplicate names in layout"

    # Load every face once.
    faces = {}
    for name in names:
        faces[name] = load_frames(name)
        print(f"{name}: {len(faces[name])} frames")

    font_title = ImageFont.truetype(FONT_BOLD, 30)
    font_label = ImageFont.truetype(FONT_REG, 16)

    # Static base: title bar + label strips (faces pasted per frame).
    base = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(base)
    d.rectangle([0, 0, W, TITLE_H], fill=TITLE_BG)
    d.text((16, 10), TITLE, font=font_title, fill=TEXT)
    for r, row in enumerate(ROWS):
        y0 = TITLE_H + r * (CELL + LABEL_H) + CELL
        d.rectangle([0, y0, W, y0 + LABEL_H], fill=STRIP)
        for c, (name, zh) in enumerate(row):
            d.text((c * CELL + 10, y0 + 7), f"{name} · {zh}",
                   font=font_label, fill=TEXT)

    # Animated sheet: 20 frames, sheet frame i uses cell frame i % n.
    anim_frames = []
    for i in range(SHEET_FRAMES):
        sheet = base.copy()
        for r, row in enumerate(ROWS):
            for c, (name, _zh) in enumerate(row):
                cell_frames = faces[name]
                sheet.paste(cell_frames[i % len(cell_frames)],
                            (c * CELL, TITLE_H + r * (CELL + LABEL_H)))
        anim_frames.append(sheet)

    gif_path = os.path.join(OUT, "all-28-animated-v1.gif")
    anim_frames[0].save(gif_path, save_all=True,
                        append_images=anim_frames[1:],
                        duration=100, loop=0)
    print(f"wrote {gif_path} {W}x{H} {SHEET_FRAMES} frames")

    # Static PNG: representative frame per face.
    sheet = base.copy()
    for r, row in enumerate(ROWS):
        for c, (name, _zh) in enumerate(row):
            cell_frames = faces[name]
            sheet.paste(cell_frames[STATIC_FRAME % len(cell_frames)],
                        (c * CELL, TITLE_H + r * (CELL + LABEL_H)))
    png_path = os.path.join(OUT, "family-28-v1.png")
    sheet.save(png_path)
    print(f"wrote {png_path} {W}x{H}")


if __name__ == "__main__":
    main()
