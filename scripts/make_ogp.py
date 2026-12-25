"""OGP用の 1200×630 PNG と、サイトのアイコンを作る。

assets/emblem.jpg を使い、Noto Serif CJK JP で日本語を描く。
手元で作り直すときだけ実行する。公開の組み立て（build.py）では呼ばない。
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
EMBLEM = ASSETS / "emblem.jpg"
OGP_DIR = ASSETS / "ogp"

NAVY = (9, 19, 35)
GOLD = (198, 164, 104)
GOLD_DIM = (138, 116, 74)
IVORY = (244, 236, 220)
MUTED = (176, 162, 136)

FONT_REG = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
FONT_MED = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Medium.ttc"
FONT_LIGHT = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Light.ttc"

CARDS = [
    {
        "name": "default.png",
        "kicker": "テーラーの目線",
        "title_lines": ["とあるテーラーの独り言"],
        "subtitle": "メンズの服・靴・手入れ用品の選び方",
        "footer": "とあるテーラー",
        "title_size": 50,
    },
    {
        "name": "pocket-chief.png",
        "kicker": "小物",
        "title_lines": ["テーラーが教える、", "ポケットチーフの素材と挿し方"],
        "subtitle": "とあるテーラーの独り言",
        "footer": "メンズの服・靴・手入れ用品の選び方",
        "title_size": 40,
    },
    {
        "name": "shoe-tree.png",
        "kicker": "靴の手入れ",
        "title_lines": ["テーラーが教える、", "革靴が長持ちする", "シューツリーの選び方"],
        "subtitle": "とあるテーラーの独り言",
        "footer": "メンズの服・靴・手入れ用品の選び方",
        "title_size": 40,
    },
    {
        "name": "clothes-brush.png",
        "kicker": "服の手入れ",
        "title_lines": ["テーラーが教える、", "スーツ用洋服ブラシの", "選び方"],
        "subtitle": "とあるテーラーの独り言",
        "footer": "メンズの服・靴・手入れ用品の選び方",
        "title_size": 40,
    },
    {
        "name": "wooden-hanger.png",
        "kicker": "服の手入れ",
        "title_lines": ["テーラーが教える、", "スーツ用木製ハンガーの", "選び方"],
        "subtitle": "とあるテーラーの独り言",
        "footer": "メンズの服・靴・手入れ用品の選び方",
        "title_size": 40,
    },
]


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size=size, index=0)


def prepare_emblem() -> Image.Image:
    im = Image.open(EMBLEM).convert("RGB")
    crop = im.crop((250, 140, 790, 860))
    px = crop.load()
    w, h = crop.size
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if r < 40 and g < 50 and b < 70 and (r + g + b) < 120:
                px[x, y] = NAVY
    return crop


def draw_card(path: Path, *, kicker: str, title_lines: list[str], subtitle: str, footer: str, title_size: int) -> None:
    width, height = 1200, 630
    canvas = Image.new("RGB", (width, height), NAVY)
    draw = ImageDraw.Draw(canvas)

    inset = 28
    draw.rectangle([inset, inset, width - inset - 1, height - inset - 1], outline=GOLD_DIM, width=1)
    draw.rectangle([inset + 6, inset + 6, width - inset - 7, height - inset - 7], outline=(28, 40, 58), width=1)

    emblem = prepare_emblem()
    target_h = 500
    scale = target_h / emblem.size[1]
    ew, eh = int(emblem.size[0] * scale), int(emblem.size[1] * scale)
    emblem = emblem.resize((ew, eh), Image.Resampling.LANCZOS)
    ex = 58
    ey = (height - eh) // 2
    canvas.paste(emblem, (ex, ey))

    div_x = ex + ew + 18
    draw.line([(div_x, 92), (div_x, height - 92)], fill=GOLD, width=1)

    text_x = div_x + 42
    max_w = (width - 64) - text_x

    kicker_font = font(FONT_REG, 20)
    title_font = font(FONT_MED, title_size)
    sub_font = font(FONT_REG, 24)
    foot_font = font(FONT_LIGHT, 18)

    while title_size > 30:
        title_font = font(FONT_MED, title_size)
        if all(title_font.getlength(line) <= max_w for line in title_lines):
            break
        title_size -= 1
    overflow = [line for line in title_lines if title_font.getlength(line) > max_w]
    if overflow:
        raise SystemExit(f"{path.name}: 文字がはみ出します → {overflow}")

    kicker_h = 28
    title_line_h = int(title_size * 1.48)
    sub_h = 36
    gap1, gap2, gap3 = 20, 24, 30
    block_h = kicker_h + gap1 + title_line_h * len(title_lines) + gap2 + sub_h + gap3 + 22
    y = (height - block_h) // 2 + 2

    draw.text((text_x, y), kicker, font=kicker_font, fill=GOLD)
    y += kicker_h + 8
    draw.line([(text_x, y), (text_x + 72, y)], fill=GOLD, width=1)
    y += gap1 - 4

    for line in title_lines:
        draw.text((text_x, y), line, font=title_font, fill=IVORY)
        y += title_line_h
    y += gap2 - 10
    draw.text((text_x, y), subtitle, font=sub_font, fill=MUTED)
    y += sub_h + gap3 - 6
    draw.text((text_x, y), footer, font=foot_font, fill=GOLD_DIM)

    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path, "PNG", optimize=True)
    print(f"OGP: {path.relative_to(ROOT)} ({width}x{height})")


def make_icons() -> None:
    im = Image.open(EMBLEM).convert("RGB")
    # 図案のまわりだけを正方形に切り、小さいアイコンでも読めるようにする
    crop = im.crop((275, 160, 765, 835))
    px = crop.load()
    w, h = crop.size
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if r < 40 and g < 50 and b < 70 and (r + g + b) < 120:
                px[x, y] = NAVY
    side = max(w, h) + 24
    square = Image.new("RGB", (side, side), NAVY)
    square.paste(crop, ((side - w) // 2, (side - h) // 2))

    apple = square.resize((180, 180), Image.Resampling.LANCZOS)
    apple.save(ASSETS / "apple-touch-icon.png", "PNG", optimize=True)

    ico_sizes = [(16, 16), (32, 32), (48, 48)]
    square.save(ASSETS / "favicon.ico", format="ICO", sizes=ico_sizes)
    print("icon: assets/apple-touch-icon.png, assets/favicon.ico")


def main() -> int:
    if not EMBLEM.exists():
        raise SystemExit(f"エンブレムがありません: {EMBLEM}")
    for card in CARDS:
        draw_card(OGP_DIR / card["name"], **{k: v for k, v in card.items() if k != "name"})
    make_icons()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
