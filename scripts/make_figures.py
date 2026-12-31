"""記事に入れる図（SVG）を作る。assets/figures/ に書き出す。

図はすべてこのスクリプトで線を引いて作ったもので、他人の画像は使っていない。
手元で作り直すときだけ実行する。公開の組み立て（build.py）では呼ばない。
文字はブラウザの明朝体で表示される（Hiragino Mincho / Yu Mincho / Noto Serif JP）。
"""
from __future__ import annotations

from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "figures"
INK = "#222"
MUTED = "#666"
LINE = "#ddd"
ACCENT = "#5b4636"
GOLD = "#b9a57a"
PAPER = "#fbfaf7"
FONT = "'Hiragino Mincho ProN','Yu Mincho','Noto Serif JP',serif"


def svg(w: int, h: int, body: str, title: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}">'
        f"<title>{title}</title>"
        f'<rect width="{w}" height="{h}" fill="{PAPER}"/>'
        f'<g font-family="{FONT}" fill="none" stroke="{INK}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        f"{body}</g></svg>\n"
    )


def text(x, y, s, size=15, color=INK, anchor="middle", weight="normal") -> str:
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" stroke="none" text-anchor="{anchor}" font-weight="{weight}">{s}</text>'


def panel(x, y, w, h, n=None, caption=None, sub=None) -> str:
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#fff" stroke="{LINE}" stroke-width="1.5"/>'
    if n is not None:
        out += f'<circle cx="{x+18}" cy="{y+18}" r="12" fill="{ACCENT}" stroke="none"/>'
        out += text(x + 18, y + 23, str(n), 14, "#fff")
    if caption:
        out += text(x + w / 2, y + h - (30 if sub else 14), caption, 15)
    if sub:
        out += text(x + w / 2, y + h - 12, sub, 12, MUTED)
    return out


def arrow(x1, y1, x2, y2, color=ACCENT) -> str:
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    l = 9
    p1 = (x2 - l * math.cos(a - 0.45), y2 - l * math.sin(a - 0.45))
    p2 = (x2 - l * math.cos(a + 0.45), y2 - l * math.sin(a + 0.45))
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}"/>'
            f'<polyline points="{p1[0]:.1f},{p1[1]:.1f} {x2},{y2} {p2[0]:.1f},{p2[1]:.1f}" stroke="{color}"/>')


def dashed(x1, y1, x2, y2) -> str:
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{ACCENT}" stroke-dasharray="5 4"/>'


# ---------- ポケットチーフ：TVフォールド ----------
def pocket_chief() -> str:
    W, H, pw, ph, gap = 760, 230, 136, 200, 12
    b = ""
    caps = [("広げて半分に", "長方形にする"), ("もう半分に", "四角にする"), ("左右を裏へ", "ポケット幅より細く"),
            ("下を折り上げる", "ポケットの深さに"), ("輪を上に挿す", "口から1cmほど")]
    for i, (c, s) in enumerate(caps):
        x = 10 + i * (pw + gap)
        b += panel(x, 15, pw, ph, i + 1, c, s)
        cx, cy = x + pw / 2, 15 + 90
        silk = f'fill="{GOLD}" fill-opacity="0.25"'
        if i == 0:
            b += f'<rect x="{cx-40}" y="{cy-40}" width="80" height="80" {silk}/>' + dashed(cx - 48, cy, cx + 48, cy)
            b += arrow(cx + 52, cy - 30, cx + 52, cy + 8)
        elif i == 1:
            b += f'<rect x="{cx-40}" y="{cy-20}" width="80" height="40" {silk}/>' + dashed(cx, cy - 28, cx, cy + 28)
            b += arrow(cx + 30, cy - 30, cx - 5, cy - 30)
        elif i == 2:
            b += f'<rect x="{cx-22}" y="{cy-22}" width="44" height="44" {silk}/>'
            b += dashed(cx - 12, cy - 30, cx - 12, cy + 30) + dashed(cx + 12, cy - 30, cx + 12, cy + 30)
            b += arrow(cx - 34, cy, cx - 16, cy) + arrow(cx + 34, cy, cx + 16, cy)
        elif i == 3:
            b += f'<rect x="{cx-12}" y="{cy-30}" width="24" height="60" {silk}/>' + dashed(cx - 20, cy + 12, cx + 20, cy + 12)
            b += arrow(cx + 28, cy + 26, cx + 28, cy + 2)
        else:
            # 上着の胸ポケット
            b += f'<path d="M{cx-45},{cy-50} L{cx+45},{cy-60} L{cx+45},{cy+45} L{cx-45},{cy+45} Z" stroke="{MUTED}"/>'
            b += f'<rect x="{cx-28}" y="{cy-12}" width="56" height="10" {silk}/>'
            b += f'<path d="M{cx-34},{cy-2} L{cx+34},{cy-6} L{cx+34},{cy+34} L{cx-34},{cy+34} Z" fill="#fff"/>'
            b += f'<line x1="{cx-34}" y1="{cy-2}" x2="{cx+34}" y2="{cy-6}" stroke="{INK}" stroke-width="3"/>'
    return svg(W, H, b, "TVフォールドの折り方。半分、さらに半分、左右を裏へ、下を折り上げ、輪を上にして挿す")


# ---------- スーツのハンガー：幅の合わせ方 ----------
def jacket(cx, top, drop=0) -> str:
    # 上着の上半分の輪郭（前から見た形）。drop で肩先の下がりを表す
    return (f'<path d="M{cx-16},{top} C{cx-30},{top+8} {cx-52},{top+14} {cx-68},{top+24+drop} '
            f'C{cx-76},{top+30+drop} {cx-80},{top+60} {cx-80},{top+120} M{cx+16},{top} '
            f'C{cx+30},{top+8} {cx+52},{top+14} {cx+68},{top+24+drop} C{cx+76},{top+30+drop} {cx+80},{top+60} {cx+80},{top+120} '
            f'M{cx-60},{top+40+drop} L{cx-60},{top+120} M{cx+60},{top+40+drop} L{cx+60},{top+120} '
            f'M{cx-16},{top} L{cx},{top+70} L{cx+16},{top}" stroke="{MUTED}"/>')


def hanger(cx, top, half) -> str:
    return (f'<path d="M{cx},{top-26} C{cx},{top-36} {cx+12},{top-36} {cx+12},{top-26}" stroke="{INK}"/>'
            f'<line x1="{cx}" y1="{top-26}" x2="{cx}" y2="{top-2}"/>'
            f'<path d="M{cx-half},{top+22} C{cx-half*0.6},{top+6} {cx-14},{top+2} {cx},{top} '
            f'C{cx+14},{top+2} {cx+half*0.6},{top+6} {cx+half},{top+22}" stroke="{ACCENT}" stroke-width="7"/>')


def suit_hanger() -> str:
    W, H, pw = 760, 250, 240
    b = ""
    cases = [("合っている", "肩の縫い目より1〜2cm内側", 58, 0, None),
             ("幅が広すぎる", "肩先が角のように出っ張る", 80, 0, "bump"),
             ("幅が狭すぎる", "肩先が垂れて下がる", 40, 10, None)]
    for i, (c, s, half, drop, mark) in enumerate(cases):
        x = 10 + i * (pw + 10)
        b += panel(x, 10, pw, H - 20, None, c, s)
        cx, top = x + pw / 2, 70
        b += jacket(cx, top, drop) + hanger(cx, top, half)
        b += f'<circle cx="{cx+68}" cy="{top+24+drop}" r="3" fill="{INK}" stroke="none"/>'
        if i == 0:
            b += text(cx + 88, top + 6, "肩の縫い目", 12, MUTED)
        if mark == "bump":
            b += f'<circle cx="{cx+80}" cy="{top+22}" r="13" stroke="#b33" stroke-width="2"/>'
        if i == 2:
            b += f'<circle cx="{cx+66}" cy="{top+36}" r="13" stroke="#b33" stroke-width="2"/>'
    return svg(W, H, b, "ハンガーの幅の合わせ方。合っている、広すぎる、狭すぎる")


# ---------- 洋服ブラシ：かける順番と毛の違い ----------
def clothes_brush() -> str:
    W, H = 760, 300
    b = panel(10, 10, 370, H - 20, None, "上から下へ、毛並みに沿って", "肩 → 襟 → 袖 → 身頃")
    cx, top = 195, 60
    b += jacket(cx, top) + f'<path d="M{cx-80},{top+120} L{cx-80},{top+180} M{cx+80},{top+120} L{cx+80},{top+180} M{cx-60},{top+120} L{cx-60},{top+175} M{cx+60},{top+120} L{cx+60},{top+175} M{cx-60},{top+175} L{cx+60},{top+175}" stroke="{MUTED}"/>'
    steps = [(cx - 45, top + 6, cx - 70, top + 28, "1"), (cx - 10, top + 20, cx - 4, top + 58, "2"),
             (cx + 92, top + 50, cx + 92, top + 150, "3"), (cx + 30, top + 95, cx + 30, top + 160, "4")]
    for x1, y1, x2, y2, n in steps:
        b += arrow(x1, y1, x2, y2)
        b += f'<circle cx="{x1}" cy="{y1-12}" r="10" fill="{ACCENT}" stroke="none"/>' + text(x1, y1 - 7, n, 12, "#fff")
    # 毛の違い
    b += panel(390, 10, 360, H - 20, None, "馬毛はしなやか、豚毛はコシがある", "細いウールは馬毛、目の詰まった生地は豚毛")
    for j, (label, x0, sw, bend, n) in enumerate([("馬毛", 430, 1, 10, 26), ("豚毛", 600, 2.4, 3, 14)]):
        b += f'<rect x="{x0}" y="70" width="110" height="34" rx="10" fill="{GOLD}" fill-opacity="0.35"/>'
        for k in range(n):
            xx = x0 + 6 + k * (98 / (n - 1))
            b += f'<path d="M{xx:.1f},104 q{bend/2:.1f},35 {bend:.1f},70" stroke-width="{sw}"/>'
        b += text(x0 + 55, 205, label, 16)
    return svg(W, H, b, "洋服ブラシのかけ方の順番と、馬毛と豚毛の違い")


# ---------- シューツリー：つま先とかかとの形 ----------
def tree(x, y, split: bool, full_heel: bool) -> str:
    # 上から見たシューツリー（左がつま先）
    toe = (f'<path d="M{x+70},{y} C{x+40},{y-2} {x},{y+4} {x},{y+28} C{x},{y+52} {x+40},{y+58} {x+70},{y+56} Z" '
           f'fill="{GOLD}" fill-opacity="0.35"/>')
    if split:
        toe += f'<line x1="{x+8}" y1="{y+28}" x2="{x+62}" y2="{y+28}" stroke="{PAPER}" stroke-width="5"/>'
    bar = f'<line x1="{x+70}" y1="{y+28}" x2="{x+130}" y2="{y+28}" stroke-width="4"/>'
    if full_heel:
        heel = f'<path d="M{x+130},{y+8} C{x+170},{y+6} {x+178},{y+20} {x+178},{y+28} C{x+178},{y+36} {x+170},{y+50} {x+130},{y+48} Z" fill="{GOLD}" fill-opacity="0.35"/>'
    else:
        heel = f'<circle cx="{x+142}" cy="{y+28}" r="12" fill="{GOLD}" fill-opacity="0.35"/>'
    return toe + bar + heel


def shoe_tree() -> str:
    W, H, pw = 760, 210, 370
    b = panel(10, 10, pw, H - 20, None, "つま先：二股（左）と一枚（右）", "二股は幅の違う靴にもなじむ")
    b += tree(20, 70, True, False) + tree(200, 70, False, False)
    b += panel(390, 10, pw, H - 20, None, "かかと：ノブ型（左）とフルヒール型（右）", "フルヒールはかかとの形まで保つ")
    b += tree(400, 70, False, False) + tree(575, 70, False, True)
    return svg(W, H, b, "シューツリーのつま先とかかとの形の違い")


# ---------- 靴クリーム：塗る手順 ----------
def shoe(x, y, s=1.0) -> str:
    return (f'<g transform="translate({x},{y}) scale({s})"><path d="M8,60 C4,44 22,38 48,36 L82,27 C88,24 94,22 120,22 '
            f'C130,22 132,32 132,60 Z" fill="#fff"/><line x1="6" y1="64" x2="134" y2="64" stroke-width="4"/>'
            f'<path d="M82,27 L72,42 M90,25 L80,41" stroke="{MUTED}" stroke-width="1.5"/></g>')


def shoe_cream() -> str:
    W, H, pw, ph = 760, 420, 240, 195
    caps = [("ひもを外し、ツリーを入れる", None), ("馬毛でほこりを払う", None), ("古いクリームを拭き取る", "リムーバーで"),
            ("クリームを薄く塗る", "片足に指先ほど"), ("豚毛ですり込む", "数分なじませてから"), ("布で軽く拭き上げる", None)]
    b = ""
    for i, (c, s) in enumerate(caps):
        x = 10 + (i % 3) * (pw + 10)
        y = 10 + (i // 3) * (ph + 10)
        b += panel(x, y, pw, ph, i + 1, c, s)
        sx, sy = x + 50, y + 55
        b += shoe(sx, sy)
        if i == 0:
            b += f'<path d="M{sx+20},{sy+48} C{sx+50},{sy+40} {sx+90},{sy+38} {sx+122},{sy+42}" stroke="{ACCENT}" stroke-dasharray="4 3"/>'
        elif i in (1, 4):
            bx, by = sx + 60, sy - 18
            b += f'<rect x="{bx}" y="{by-12}" width="54" height="14" rx="5" fill="{GOLD}" fill-opacity="0.5"/>'
            for k in range(8):
                b += f'<line x1="{bx+4+k*6.5}" y1="{by+2}" x2="{bx+4+k*6.5}" y2="{by+14}" stroke-width="{1 if i == 1 else 2}"/>'
            b += arrow(bx - 6, by + 22, bx - 30, by + 30)
        elif i in (2, 5):
            b += f'<path d="M{sx+70},{sy+10} q14,-16 30,-4 q-4,16 -22,18 z" fill="#fff" stroke="{MUTED}"/>'
            b += f'<path d="M{sx+40},{sy+26} q14,-8 28,-2" stroke="{ACCENT}"/>'
        elif i == 3:
            b += f'<ellipse cx="{sx+150}" cy="{sy+40}" rx="22" ry="8" fill="{GOLD}" fill-opacity="0.5"/>'
            b += f'<path d="M{sx+128},{sy+40} L{sx+128},{sy+56} Q{sx+150},{sy+64} {sx+172},{sy+56} L{sx+172},{sy+40}"/>'
            b += f'<path d="M{sx+30},{sy+40} q20,-10 40,-6 q20,4 36,-4" stroke="{GOLD}" stroke-width="5" stroke-opacity="0.8"/>'
    return svg(W, H, b, "靴クリームの塗り方の6つの手順")


# ---------- 靴磨きブラシ：馬毛・豚毛・塗布用の違いと順番 ----------
def brush_side(cx, top, w, hair_len, n, sw, bend, color=GOLD) -> str:
    x0 = cx - w / 2
    out = f'<rect x="{x0}" y="{top}" width="{w}" height="30" rx="10" fill="{color}" fill-opacity="0.4"/>'
    for k in range(n):
        xx = x0 + 6 + k * ((w - 12) / (n - 1))
        out += f'<path d="M{xx:.1f},{top+30} q{bend/2:.1f},{hair_len/2:.0f} {bend:.1f},{hair_len}" stroke-width="{sw}"/>'
    return out


def shoe_brush() -> str:
    W, H, pw = 760, 430, 240
    kinds = [("馬毛", "やわらかく、しなる", "ほこり払い・仕上げのつや", 150, 26, 1, 12, 55),
             ("豚毛", "かたく、コシがある", "クリームをすり込む", 150, 14, 2.6, 3, 40),
             ("塗布用（小さな豚毛）", "毛先が短く、細い", "クリームを塗る・コバの際", 70, 8, 2.4, 2, 30)]
    b = ""
    for i, (name, feel, use, w, n, sw, bend, hl) in enumerate(kinds):
        x = 10 + i * (pw + 10)
        b += panel(x, 10, pw, 230, None, use, feel)
        b += text(x + pw / 2, 46, name, 17, weight="bold")
        b += brush_side(x + pw / 2, 70, w, hl, n, sw, bend)
    # 下の段：使う順番
    b += panel(10, 250, W - 20, 170, None, "ふだんは馬毛だけ。クリームの日は、この順で使います", None)
    steps = ["馬毛でほこり", "塗布用で塗る", "豚毛ですり込む", "布で拭き上げ"]
    for j, s in enumerate(steps):
        cx = 105 + j * 183
        b += f'<circle cx="{cx}" cy="300" r="14" fill="{ACCENT}" stroke="none"/>' + text(cx, 305, str(j + 1), 14, "#fff")
        b += text(cx, 345, s, 16)
        if j < 3:
            b += arrow(cx + 40, 300, cx + 143, 300)
    return svg(W, H, b, "靴磨きの馬毛ブラシ・豚毛ブラシ・塗布用ブラシの違いと使う順番")


# ---------- ガーメントバッグ：たたむ位置と3つの型 ----------
def bag_outline(x, y, w, h) -> str:
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#fff" stroke="{INK}"/>'


def garment_bag() -> str:
    W, H, pw = 760, 520, 240
    b = ""
    # 上の段：入れ方
    b += panel(10, 10, pw, 250, 1, "ボタンを留めてハンガーへ", "肩幅の合うものに")
    cx, top = 10 + pw / 2, 90
    b += jacket(cx, top) + hanger(cx, top, 58)
    b += f'<circle cx="{cx}" cy="{top+92}" r="3.5" fill="{INK}" stroke="none"/>'
    b += panel(20 + pw, 10, pw, 250, 2, "パンツは折り目でバーへ", "すそをそろえて")
    cx2 = 20 + pw + pw / 2
    b += hanger(cx2, 80, 58) + f'<line x1="{cx2-50}" y1="125" x2="{cx2+50}" y2="125" stroke-width="3"/>'
    b += (f'<path d="M{cx2-30},125 L{cx2-34},205 L{cx2-10},205 L{cx2-4},125 M{cx2+4},125 L{cx2+10},205 L{cx2+34},205 L{cx2+30},125" '
          f'fill="{GOLD}" fill-opacity="0.3"/>')
    b += f'<path d="M{cx2-30},105 L{cx2-30},125 M{cx2+30},105 L{cx2+30},125" stroke="{MUTED}"/>'
    b += panel(30 + pw * 2, 10, pw, 250, 3, "折るのは上着の裾より下", "胸や肩では折らない")
    x3 = 30 + pw * 2
    cx3 = x3 + pw / 2
    b += jacket(cx3, 70) + hanger(cx3, 70, 58)
    b += dashed(x3 + 20, 202, x3 + pw - 20, 202)
    b += f'<line x1="{x3+30}" y1="110" x2="{x3+pw-30}" y2="110" stroke="#b33" stroke-dasharray="3 4"/>'
    b += f'<path d="M{x3+pw-40},100 l12,12 m0,-12 l-12,12" stroke="#b33"/>'
    # 下の段：3つの型
    kinds = [("手に持つ二つ折り", "通勤・日帰りの出張"),
             ("スーツケースに通す", "泊まりの出張・空港"),
             ("スーツケースの中へ", "荷物を1つにまとめたい")]
    for i, (c, sub) in enumerate(kinds):
        x = 10 + i * (pw + 10)
        b += panel(x, 270, pw, 240, None, c, sub)
        bx = x + pw / 2
        if i == 0:
            b += bag_outline(bx - 60, 320, 120, 95)
            b += f'<path d="M{bx-22},320 C{bx-22},296 {bx+22},296 {bx+22},320" stroke-width="3"/>'
            b += f'<line x1="{bx-60}" y1="367" x2="{bx+60}" y2="367" stroke="{LINE}"/>'
        elif i == 1:
            b += f'<rect x="{bx-45}" y="345" width="90" height="105" rx="8" fill="{GOLD}" fill-opacity="0.25"/>'
            b += f'<path d="M{bx-15},345 L{bx-15},322 L{bx+15},322 L{bx+15},345" stroke-width="3"/>'
            b += bag_outline(bx - 55, 312, 110, 80)
            b += f'<rect x="{bx-25}" y="352" width="50" height="22" rx="3" fill="none" stroke="{ACCENT}" stroke-dasharray="4 3"/>'
        else:
            b += f'<rect x="{bx-70}" y="330" width="140" height="100" rx="10" fill="{GOLD}" fill-opacity="0.25"/>'
            b += f'<line x1="{bx-70}" y1="380" x2="{bx+70}" y2="380" stroke="{MUTED}"/>'
            b += f'<rect x="{bx-55}" y="340" width="110" height="34" rx="5" fill="#fff" stroke="{ACCENT}"/>'
    return svg(W, H, b, "ガーメントバッグへの入れ方と、持ち運び方の3つの型")


def weave_grid(x, y, n, cell, up) -> str:
    """織りの拡大図。up(r, c) が True のマスはたて糸が上（濃い色）。"""
    out = ""
    for r in range(n):
        for c in range(n):
            fill = ACCENT if up(r, c) else "#efe9dc"
            out += (f'<rect x="{x+c*cell}" y="{y+r*cell}" width="{cell-2}" height="{cell-2}" rx="2" '
                    f'fill="{fill}" stroke="none"/>')
    return out


def shirt_fabric() -> str:
    W, H, pw = 760, 290, 240
    n, cell = 10, 17
    kinds = [
        ("ブロード", "平らでつやがある・薄い", lambda r, c: (r + c) % 2 == 0),
        ("オックスフォード", "粒が見える・厚くて丈夫", lambda r, c: ((c // 2) + r) % 2 == 0),
        ("ツイル（綾織）", "斜めの線・しわが目立ちにくい", lambda r, c: (c - r) % 3 != 0),
    ]
    b = ""
    for i, (cap, sub, up) in enumerate(kinds):
        x = 10 + i * (pw + 10)
        b += panel(x, 10, pw, H - 20, i + 1, cap, sub)
        gx = x + (pw - n * cell) / 2
        b += weave_grid(gx, 40, n, cell, up)
    return svg(W, H, b, "ブロード、オックスフォード、ツイルの織り方の違い")


def knot(cx, top, w_top, w_bot, h, collar) -> str:
    """結び目と衿。w_top は結び目の上の幅、collar は衿の開き（外へ広がる量）。"""
    out = (f'<path d="M{cx-14},{top-10} L{cx-14-collar},{top+38} L{cx-6},{top+48} Z" fill="#fff"/>'
           f'<path d="M{cx+14},{top-10} L{cx+14+collar},{top+38} L{cx+6},{top+48} Z" fill="#fff"/>')
    out += (f'<path d="M{cx-w_top/2},{top} L{cx+w_top/2},{top} L{cx+w_bot/2},{top+h} L{cx-w_bot/2},{top+h} Z" '
            f'fill="{ACCENT}"/>')
    out += (f'<path d="M{cx-w_bot/2},{top+h} L{cx-26},{top+h+110} L{cx},{top+h+128} L{cx+26},{top+h+110} L{cx+w_bot/2},{top+h} Z" '
            f'fill="{ACCENT}" fill-opacity="0.85"/>')
    out += f'<path d="M{cx},{top+h+6} L{cx},{top+h+30}" stroke="{PAPER}" stroke-width="2.5"/>'
    return out


def necktie() -> str:
    W, H, pw = 760, 330, 177
    kinds = [
        ("プレーンノット", "小さく縦長・どの衿にも", 24, 12, 38, 8),
        ("セミウィンザー", "中くらい・ワイドカラーに", 40, 15, 32, 20),
        ("ウィンザー", "大きな三角・広い衿に", 58, 18, 30, 32),
    ]
    b = ""
    for i, (cap, sub, wt, wb, h, col) in enumerate(kinds):
        x = 10 + i * (pw + 10)
        b += panel(x, 10, pw, H - 20, i + 1, cap, sub)
        b += knot(x + pw / 2, 70, wt, wb, h, col)
    x = 10 + 3 * (pw + 10)
    b += panel(x, 10, pw, H - 20, 4, "長さはベルトまで", "先がバックルにかかる")
    cx = x + pw / 2
    b += f'<path d="M{cx-12},60 L{cx+12},60 L{cx+30},200 L{cx},222 L{cx-30},200 Z" fill="{ACCENT}" fill-opacity="0.85"/>'
    b += f'<rect x="{cx-60}" y="208" width="120" height="16" rx="3" fill="{GOLD}" fill-opacity="0.5"/>'
    b += f'<rect x="{cx-12}" y="205" width="24" height="22" rx="3" fill="#fff" stroke="{INK}"/>'
    return svg(W, H, b, "ネクタイの結び方3つの大きさの違いと、ちょうどよい長さ")


FIGS = {
    "pocket-chief-tv-fold.svg": pocket_chief,
    "suit-hanger-width.svg": suit_hanger,
    "clothes-brush-order.svg": clothes_brush,
    "shoe-tree-shapes.svg": shoe_tree,
    "shoe-cream-steps.svg": shoe_cream,
    "shoe-brush-kinds.svg": shoe_brush,
    "garment-bag-fold.svg": garment_bag,
    "shirt-fabric-weave.svg": shirt_fabric,
    "necktie-knots.svg": necktie,
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in FIGS.items():
        (OUT / name).write_text(fn(), encoding="utf-8")
        print("書き出し:", name)
