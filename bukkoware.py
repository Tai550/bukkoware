#!/usr/bin/env python3
"""bukkoware — 洗練されたぶっ壊れデザイン

SNS向け画像の「通常のデザインルールから逸脱したレイアウト」を
再現する生成器。決まりの正本は DESIGN.md。

使い方:
    python3 bukkoware.py config.json output.png

依存: Pillow (pip install pillow)
フォント: 環境変数 BUKKOWARE_FONT_BOLD / BUKKOWARE_FONT_REGULAR で指定できる。
未指定なら Noto Sans CJK など代表的なゴシック体を自動で探す。
"""
import json
import os
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
COLORS = {
    "white": (248, 248, 245),
    "gray": (220, 224, 232),
    "red": (255, 45, 85),
    "yellow": (255, 201, 6),
    "navy": (10, 24, 56),
}

BOLD_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
    "C:\\Windows\\Fonts\\YuGothB.ttc",
]
REGULAR_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
    "C:\\Windows\\Fonts\\YuGothR.ttc",
]


def find_font(env_name, candidates, fc_family):
    env = os.environ.get(env_name)
    if env and os.path.exists(env):
        return env
    for path in candidates:
        if os.path.exists(path):
            return path
    try:
        out = subprocess.run(
            ["fc-match", "-f", "%{file}", fc_family],
            capture_output=True, text=True, timeout=10,
        )
        if out.returncode == 0 and os.path.exists(out.stdout):
            return out.stdout
    except Exception:
        pass
    raise SystemExit(
        f"フォントが見つかりません。{env_name} 環境変数にゴシック体のパスを指定してください。"
    )


BOLD = find_font("BUKKOWARE_FONT_BOLD", BOLD_CANDIDATES, "Noto Sans CJK JP:style=Bold")
REGULAR = find_font("BUKKOWARE_FONT_REGULAR", REGULAR_CANDIDATES, "Noto Sans CJK JP")


def resolve_color(color):
    """色名 / '#RRGGBB' / [r, g, b] のどれでもRGBタプルに直す。"""
    if isinstance(color, (list, tuple)):
        return tuple(int(c) for c in color)
    if isinstance(color, str) and color.startswith("#") and len(color) == 7:
        return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
    return COLORS[color]


def load_bg(path, w, h):
    base = Image.open(path).convert("RGB")
    scale = max(w / base.size[0], h / base.size[1])
    base = base.resize((int(base.size[0] * scale) + 1, int(base.size[1] * scale) + 1), Image.LANCZOS)
    left = (base.size[0] - w) // 2
    top = (base.size[1] - h) // 2
    return base.crop((left, top, left + w, top + h)).convert("RGBA")


def layer_text(text, size, color, bold=True, alpha=255, shadow=True):
    f = ImageFont.truetype(BOLD if bold else REGULAR, size)
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    w = int(d0.textlength(text, font=f))
    layer = Image.new("RGBA", (w + 60, size + 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if shadow:
        d.text((28, 8), text, font=f, fill=(0, 0, 0, 170))
    d.text((25, 5), text, font=f, fill=resolve_color(color) + (alpha,))
    return layer


def place(img, layer, x, y, angle=0):
    if angle:
        layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(layer, (x, y))


def render(cfg, out):
    w, h = cfg.get("size", [W, H])
    img = load_bg(cfg["bg"], w, h)

    ghost = cfg.get("ghost", "")
    if ghost:
        gf = ImageFont.truetype(BOLD, 900)
        layer = Image.new("RGBA", (1100, 1100), (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((100, 80), ghost, font=gf, fill=resolve_color(cfg.get("ghost_color", "white")) + (42,))
        place(img, layer, cfg.get("ghost_x", 60), cfg.get("ghost_y", 430))

    badge = cfg.get("badge_lines", [])
    if badge:
        layer = Image.new("RGBA", (340, 340), (0, 0, 0, 0))
        bd = ImageDraw.Draw(layer)
        bd.ellipse([10, 10, 330, 330], fill=resolve_color(cfg.get("badge_color", "red")) + (255,))
        f = ImageFont.truetype(BOLD, 62)
        for i, line in enumerate(badge):
            bd.text((62, 108 + i * 70), line, font=f, fill=resolve_color(cfg.get("badge_text_color", "yellow")) + (255,))
        place(img, layer, 30, 40, angle=-18)

    for fr in cfg.get("fragments", []):
        place(img, layer_text(fr["text"], fr["size"], fr.get("color", "white")),
              fr["x"], fr["y"], fr.get("angle", 0))

    v = cfg.get("vertical")
    if v:
        size = v.get("size", 132)
        f = ImageFont.truetype(BOLD, size)
        step = int(size * 1.11)
        col = Image.new("RGBA", (size + 50, step * len(v["text"]) + 40), (0, 0, 0, 0))
        cd = ImageDraw.Draw(col)
        for i, ch in enumerate(v["text"]):
            cd.text((23, 10 + i * step + 3), ch, font=f, fill=(0, 0, 0, 170))
            cd.text((20, 10 + i * step), ch, font=f, fill=resolve_color(v.get("color", "red")) + (255,))
        place(img, col, v["x"], v["y"], v.get("angle", 0))

    e = cfg.get("edge_text")
    if e:
        size = e.get("size", 42)
        f = ImageFont.truetype(REGULAR, size)
        d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        w = int(d0.textlength(e["text"], font=f))
        layer = Image.new("RGBA", (w + 30, size + 22), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        d.text((3, 3), e["text"], font=f, fill=(0, 0, 0, 170))
        d.text((0, 0), e["text"], font=f, fill=resolve_color(e.get("color", "gray")) + (255,))
        place(img, layer, e["x"], e["y"], angle=-90)

    for ln in cfg.get("lines", []):
        place(img, layer_text(ln["text"], ln["size"], ln.get("color", "gray"), bold=ln.get("bold", False)),
              ln["x"], ln["y"], ln.get("angle", 0))

    img.convert("RGB").save(out)
    print("saved", out)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: python3 bukkoware.py config.json output.png")
    with open(sys.argv[1], encoding="utf-8") as fh:
        config = json.load(fh)
    render(config, sys.argv[2])
