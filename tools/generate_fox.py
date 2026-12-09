"""
Рисует 8 лиц лисы (app/src/main/res/drawable-nodpi/fox_1.png ... fox_8.png)
и общую картинку docs/fox_states.png.

Запуск:  pip install pillow && python tools/generate_fox.py
Чем выше номер, тем хуже лисе (и тем бледнее её шерсть).
"""
import math
import os
import random
from PIL import Image, ImageDraw

S = 1024          # рисуем в большом размере...
OUT = 512         # ...и уменьшаем: получается гладкое сглаживание

ORANGE = (240, 128, 48)
WHITE = (255, 247, 238)
DARK = (70, 42, 32)
INNER_EAR = (96, 56, 46)
NOSE = (38, 28, 30)
MOUTH = (120, 35, 45)
TONGUE = (240, 120, 130)
TEAR = (130, 195, 250)
TEAR_EDGE = (70, 140, 210)
SWEAT = (140, 205, 255)
BLUSH = (255, 120, 130, 120)
STAR = (255, 214, 64)
GRAY = (150, 142, 145)

HEAD = [(170, 110), (400, 305), (512, 285), (624, 305), (854, 110),
        (930, 520), (700, 860), (512, 935), (324, 860), (94, 520)]

# Чем хуже настроение, тем бледнее лиса
FADE = [0.00, 0.00, 0.08, 0.16, 0.26, 0.36, 0.46, 0.55]


def mix(c, g, t):
    return tuple(int(c[i] * (1 - t) + g[i] * t) for i in range(3))


def star(d, cx, cy, r, color):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.32
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=color)


def drop(d, cx, cy, r, fill, edge):
    d.polygon([(cx, cy - 2.4 * r), (cx - 0.95 * r, cy - 0.2 * r),
               (cx + 0.95 * r, cy - 0.2 * r)], fill=fill)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    d.line([(cx, cy - 2.4 * r), (cx - 0.95 * r, cy - 0.2 * r)], fill=edge, width=5)
    d.line([(cx, cy - 2.4 * r), (cx + 0.95 * r, cy - 0.2 * r)], fill=edge, width=5)
    d.arc([cx - r, cy - r, cx + r, cy + r], 0, 180, fill=edge, width=5)


def eye_round(d, ex, ey, big=45, shine=True):
    d.ellipse([ex - big, ey - big - 4, ex + big, ey + big + 4], fill=DARK)
    if shine:
        d.ellipse([ex - 20, ey - 32, ex + 6, ey - 6], fill=(255, 255, 255))
        d.ellipse([ex + 10, ey + 10, ex + 26, ey + 26], fill=(255, 255, 255))


def lid(d, ex, ey, cover, orange):
    """Веко: закрашиваем верх глаза цветом шерсти и рисуем линию века."""
    y = ey - 52 + int(104 * cover)
    d.rectangle([ex - 60, ey - 66, ex + 60, y], fill=orange)
    d.line([(ex - 58, y), (ex + 58, y)], fill=DARK, width=13)


def draw_fox_full(mood):
    t = FADE[mood]
    orange = mix(ORANGE, GRAY, t)
    white = mix(WHITE, (225, 222, 225), t)

    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # --- голова ---
    d.polygon(HEAD, fill=orange)

    # белая "мордочка" через маску головы
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).polygon(HEAD, fill=255)
    muzzle = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(muzzle).polygon(
        [(0, 535), (330, 625), (512, 705), (694, 625), (1024, 535),
         (1024, 1024), (0, 1024)], fill=white)
    img.paste(muzzle, (0, 0), Image.composite(muzzle.split()[3], Image.new("L", (S, S), 0), mask))
    d = ImageDraw.Draw(img)

    # внутренние части ушей
    d.polygon([(195, 205), (330, 300), (160, 420)], fill=INNER_EAR)
    d.polygon([(S - 195, 205), (S - 330, 300), (S - 160, 420)], fill=INNER_EAR)

    # контур
    d.line(HEAD + [HEAD[0]], fill=DARK, width=18, joint="curve")

    # --- нос ---
    nose = [(462, 672), (562, 672), (512, 732)]
    d.polygon(nose, fill=NOSE)
    d.line(nose + [nose[0]], fill=NOSE, width=16, joint="curve")
    d.ellipse([488, 678, 510, 690], fill=(120, 110, 115))

    ex_l, ex_r, ey = 350, S - 350, 470

    # --- щёчки у счастливой лисы ---
    if mood <= 1:
        blush = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        b = ImageDraw.Draw(blush)
        b.ellipse([205, 560, 325, 630], fill=BLUSH)
        b.ellipse([S - 325, 560, S - 205, 630], fill=BLUSH)
        img = Image.alpha_composite(img, blush)
        d = ImageDraw.Draw(img)

    # --- глаза, брови, рот, детали по настроениям ---
    if mood == 0:   # Отличное: глаза-дуги, большая улыбка, искры
        for ex in (ex_l, ex_r):
            d.arc([ex - 62, ey - 52, ex + 62, ey + 72], 200, 340, fill=DARK, width=24)
        d.pieslice([416, 688, 608, 868], 0, 180, fill=MOUTH)
        d.pieslice([466, 778, 558, 868], 0, 180, fill=TONGUE)
        d.arc([416, 688, 608, 868], 0, 180, fill=DARK, width=16)
        d.line([(512, 732), (512, 765)], fill=NOSE, width=12)
        star(d, 950, 170, 52, STAR)
        star(d, 90, 880, 44, STAR)
        star(d, 985, 330, 28, STAR)

    elif mood == 1:  # Хорошее: круглые глаза, улыбка "ω"
        for ex in (ex_l, ex_r):
            eye_round(d, ex, ey)
        d.line([(512, 732), (512, 765)], fill=NOSE, width=12)
        d.arc([436, 722, 514, 818], 10, 170, fill=DARK, width=19)
        d.arc([510, 722, 588, 818], 10, 170, fill=DARK, width=19)

    elif mood == 2:  # Немного устала: веки приспущены, слабая улыбка
        for ex in (ex_l, ex_r):
            eye_round(d, ex, ey, shine=False)
            lid(d, ex, ey, 0.38, orange)
            d.arc([ex - 44, ey + 48, ex + 44, ey + 104], 20, 160, fill=mix(orange, DARK, 0.35), width=7)
        d.line([(512, 732), (512, 765)], fill=NOSE, width=12)
        d.arc([456, 736, 514, 800], 20, 160, fill=DARK, width=16)
        d.arc([510, 736, 568, 800], 20, 160, fill=DARK, width=16)

    elif mood == 3:  # Устала: глаза-щёлочки, ровный рот
        for ex in (ex_l, ex_r):
            eye_round(d, ex, ey, shine=False)
            lid(d, ex, ey, 0.62, orange)
            d.arc([ex - 44, ey + 48, ex + 44, ey + 106], 20, 160, fill=mix(orange, DARK, 0.45), width=8)
        d.line([(512, 732), (512, 765)], fill=NOSE, width=12)
        d.line([(458, 780), (566, 780)], fill=DARK, width=18)

    elif mood == 4:  # Утомлена: грустные брови, волнистый рот, капля пота
        for ex in (ex_l, ex_r):
            eye_round(d, ex, ey, shine=False)
            lid(d, ex, ey, 0.30, orange)
            d.arc([ex - 44, ey + 48, ex + 44, ey + 106], 20, 160, fill=(150, 90, 110), width=9)
        d.line([(285, 410), (395, 372)], fill=DARK, width=15)
        d.line([(S - 285, 410), (S - 395, 372)], fill=DARK, width=15)
        d.line([(512, 732), (512, 765)], fill=NOSE, width=12)
        d.arc([452, 770, 514, 836], 200, 340, fill=DARK, width=16)
        d.arc([510, 770, 572, 836], 200, 340, fill=DARK, width=16)
        drop(d, 840, 360, 22, SWEAT, TEAR_EDGE)

    elif mood == 5:  # Очень устала: мешки под глазами, хмурый рот, пот
        for ex in (ex_l, ex_r):
            eye_round(d, ex, ey, shine=False)
            lid(d, ex, ey, 0.55, orange)
            d.arc([ex - 50, ey + 48, ex + 50, ey + 112], 20, 160, fill=(120, 70, 110), width=12)
        d.line([(275, 420), (400, 366)], fill=DARK, width=16)
        d.line([(S - 275, 420), (S - 400, 366)], fill=DARK, width=16)
        d.line([(512, 732), (512, 765)], fill=NOSE, width=12)
        d.arc([424, 780, 600, 900], 200, 340, fill=DARK, width=19)
        drop(d, 860, 340, 26, SWEAT, TEAR_EDGE)
        drop(d, 170, 360, 20, SWEAT, TEAR_EDGE)

    elif mood == 6:  # Плохо: зевает, глаза > <
        for ex, sign in ((ex_l, 1), (ex_r, -1)):
            pts = [(ex - 50 * sign, ey - 48), (ex + 36 * sign, ey), (ex - 50 * sign, ey + 48)]
            d.line(pts, fill=DARK, width=24, joint="curve")
            d.arc([ex - 56, ey + 62, ex + 56, ey + 130], 20, 160, fill=(120, 70, 110), width=13)
        d.line([(275, 400), (400, 360)], fill=DARK, width=15)
        d.line([(S - 275, 400), (S - 400, 360)], fill=DARK, width=15)
        d.line([(512, 732), (512, 755)], fill=NOSE, width=12)
        d.ellipse([436, 740, 588, 900], fill=MOUTH)
        d.pieslice([462, 830, 562, 910], 180, 360, fill=TONGUE)
        d.ellipse([436, 740, 588, 900], outline=DARK, width=16)
        drop(d, 870, 350, 24, SWEAT, TEAR_EDGE)

    else:            # Ужасное: плачет
        for ex in (ex_l, ex_r):
            d.ellipse([ex - 50, ey - 50, ex + 50, ey + 54], fill=DARK)
            d.ellipse([ex - 24, ey - 36, ex + 8, ey - 4], fill=(255, 255, 255))
            d.ellipse([ex + 10, ey + 12, ex + 28, ey + 30], fill=(255, 255, 255))
            sg = -1 if ex < S / 2 else 1
            line = [(ex + 4 * sg, ey + 54), (ex + 18 * sg, ey + 150), (ex + 40 * sg, ey + 250)]
            d.line(line, fill=TEAR_EDGE, width=38, joint="curve")
            d.line(line, fill=TEAR, width=24, joint="curve")
            d.ellipse([ex + 40 * sg - 22, ey + 242, ex + 40 * sg + 22, ey + 286], fill=TEAR, outline=TEAR_EDGE, width=5)
        d.line([(265, 425), (405, 358)], fill=DARK, width=17)
        d.line([(S - 265, 425), (S - 405, 358)], fill=DARK, width=17)
        d.line([(512, 732), (512, 765)], fill=NOSE, width=12)
        d.pieslice([412, 775, 612, 915], 180, 360, fill=MOUTH)
        d.chord([412, 775, 612, 915], 180, 360, outline=DARK, width=16)
        d.pieslice([464, 845, 560, 915], 180, 360, fill=TONGUE)
        d.chord([412, 775, 612, 915], 180, 360, outline=DARK, width=16)

    return img


def draw_fox(mood):
    return draw_fox_full(mood).resize((OUT, OUT), Image.LANCZOS)


# ---------------------------------------------------------------------------
# Сцены для виджета: широкая карточка 1000x530, лиса справа.
# Левая половина свободна: текст рисует сам виджет.
# ---------------------------------------------------------------------------
SW, SH = 1000, 530
K = 2  # рисуем вдвое крупнее и уменьшаем: сглаживание

SCENES = [
    dict(top=(62, 160, 236), bottom=(176, 228, 255), cloud=(255, 255, 255), rain=0, sun=True, cracks=False),
    dict(top=(84, 172, 232), bottom=(188, 228, 248), cloud=(255, 255, 255), rain=0, sun=True, cracks=False),
    dict(top=(122, 156, 184), bottom=(190, 206, 220), cloud=(240, 244, 248), rain=0, sun=False, cracks=False),
    dict(top=(110, 138, 166), bottom=(168, 184, 200), cloud=(214, 220, 228), rain=0, sun=False, cracks=False),
    dict(top=(88, 98, 132), bottom=(124, 128, 160), cloud=(176, 180, 200), rain=0, sun=False, cracks=False),
    dict(top=(62, 72, 104), bottom=(98, 104, 136), cloud=(132, 138, 164), rain=14, sun=False, cracks=False),
    dict(top=(44, 58, 94), bottom=(78, 94, 130), cloud=(104, 114, 146), rain=60, sun=False, cracks=False),
    dict(top=(26, 34, 62), bottom=(58, 70, 104), cloud=(84, 94, 126), rain=110, sun=False, cracks=True),
]


def vgradient(w, h, top, bottom):
    img = Image.new("RGB", (w, h))
    px = ImageDraw.Draw(img)
    for y in range(h):
        t = y / (h - 1)
        px.line([(0, y), (w, y)], fill=tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3)))
    return img


def cloud(d, cx, cy, size, color):
    shade = mix(color, (60, 70, 100), 0.18)
    parts = [(-0.55, 0.10, 0.42), (-0.15, -0.12, 0.55), (0.30, -0.02, 0.48), (0.62, 0.14, 0.36)]
    for dx, dy, r in parts:
        x, y, rr = cx + dx * size, cy + dy * size, r * size
        d.ellipse([x - rr, y - rr + 0.10 * size, x + rr, y + rr + 0.10 * size], fill=shade)
    for dx, dy, r in parts:
        x, y, rr = cx + dx * size, cy + dy * size, r * size
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=color)
    d.rectangle([cx - 0.95 * size, cy + 0.14 * size, cx + 1.0 * size, cy + 0.52 * size], fill=color)


def sun(d, cx, cy, r):
    for i in range(12):
        a = math.pi / 6 * i
        d.line([(cx + math.cos(a) * r * 1.35, cy + math.sin(a) * r * 1.35),
                (cx + math.cos(a) * r * 1.75, cy + math.sin(a) * r * 1.75)],
               fill=(255, 205, 60), width=int(r * 0.12))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 214, 72))


def crack_lines(layer, cx, cy, rng):
    """Трещины как на разбитом стекле: лучи из точки удара и кольцевые трещины."""
    w, h = layer.size
    dark = (14, 18, 34, 235)
    light = (255, 255, 255, 120)
    d = ImageDraw.Draw(layer)
    n = 11
    rays = []
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.18, 0.18)
        pts = [(cx, cy)]
        x, y = cx, cy
        length = 0
        while 0 <= x <= w and 0 <= y <= h and length < 1.6 * w:
            step = rng.uniform(0.045, 0.085) * w
            a += rng.uniform(-0.22, 0.22)
            x += math.cos(a) * step
            y += math.sin(a) * step
            length += step
            pts.append((x, y))
        rays.append(pts)
    main = list(rays)
    for pts in main:
        if len(pts) > 4 and rng.random() < 0.7:
            k = rng.randint(2, len(pts) - 2)
            bx, by = pts[k]
            ba = math.atan2(pts[k][1] - pts[k - 1][1], pts[k][0] - pts[k - 1][0])
            ba += rng.choice((-1, 1)) * rng.uniform(0.7, 1.1)
            bp = [(bx, by)]
            for _ in range(rng.randint(2, 4)):
                bx += math.cos(ba) * rng.uniform(0.04, 0.07) * w
                by += math.sin(ba) * rng.uniform(0.04, 0.07) * w
                ba += rng.uniform(-0.25, 0.25)
                bp.append((bx, by))
            rays.append(bp)
    for pts in rays:
        d.line([(x + 3, y + 3) for x, y in pts], fill=light, width=3, joint="curve")
        d.line(pts, fill=dark, width=6, joint="curve")
    for ring in (0.18, 0.34, 0.55):
        ring_pts = []
        for pts in main:
            idx = max(1, min(len(pts) - 1, int(ring * len(pts) * 2.2)))
            ring_pts.append(pts[idx])
        for i in range(n):
            if rng.random() < 0.75:
                p1, p2 = ring_pts[i], ring_pts[(i + 1) % n]
                d.line([p1, p2], fill=dark, width=4)
                d.line([(p1[0] + 2, p1[1] + 2), (p2[0] + 2, p2[1] + 2)], fill=light, width=2)


def draw_scene(mood):
    cfg = SCENES[mood]
    W, H = SW * K, SH * K
    rng = random.Random(100 + mood)

    img = vgradient(W, H, cfg["top"], cfg["bottom"]).convert("RGBA")
    d = ImageDraw.Draw(img)

    # солнце и облака справа сверху; левая верхняя часть остаётся под текст
    if cfg["sun"]:
        sun(d, int(0.91 * W), int(0.20 * H), int(0.075 * H))
    if mood == 0:
        for (x, y, r) in ((0.60, 0.14, 26), (0.97, 0.55, 18), (0.47, 0.82, 20)):
            star(d, x * W, y * H, r * K, (255, 226, 96))
    if mood <= 1:
        cloud(d, int(0.76 * W), int(0.17 * H), int(0.08 * W), cfg["cloud"])
    elif mood <= 4:
        cloud(d, int(0.82 * W), int(0.15 * H), int(0.10 * W), cfg["cloud"])
        cloud(d, int(0.50 * W), int(0.88 * H), int(0.07 * W), mix(cfg["cloud"], cfg["bottom"], 0.25))
    else:
        cloud(d, int(0.80 * W), int(0.13 * H), int(0.12 * W), cfg["cloud"])
        cloud(d, int(0.96 * W), int(0.30 * H), int(0.08 * W), mix(cfg["cloud"], cfg["top"], 0.3))
        cloud(d, int(0.46 * W), int(0.14 * H), int(0.08 * W), mix(cfg["cloud"], cfg["top"], 0.25))

    # дождь: чуть наклонные чёрточки разной длины и прозрачности
    if cfg["rain"]:
        rain = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        r = ImageDraw.Draw(rain)
        for _ in range(cfg["rain"]):
            x = rng.uniform(0, W)
            y = rng.uniform(0.12 * H, H)
            ln = rng.uniform(0.05, 0.11) * H
            r.line([(x, y), (x - ln * 0.18, y + ln)],
                   fill=(196, 220, 255, rng.randint(70, 170)), width=rng.choice((3, 4, 5)))
        img = Image.alpha_composite(img, rain)

    # лиса справа, подбородок почти у нижнего края
    side = int(0.866 * H)
    fox = draw_fox_full(mood).resize((side, side), Image.LANCZOS)
    chin = int(935 / 1024 * side)
    img.alpha_composite(fox, (int(0.735 * W) - side // 2, int(0.985 * H) - chin))

    if cfg["cracks"]:
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        crack_lines(layer, int(0.60 * W), int(0.34 * H), rng)
        img = Image.alpha_composite(img, layer)

    return img.convert("RGB").resize((SW, SH), Image.LANCZOS)


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    res = os.path.join(root, "app", "src", "main", "res", "drawable-nodpi")
    docs = os.path.join(root, "docs")
    os.makedirs(res, exist_ok=True)
    os.makedirs(docs, exist_ok=True)

    faces = []
    for i in range(8):
        im = draw_fox(i)
        im.save(os.path.join(res, f"fox_{i + 1}.png"), optimize=True)
        faces.append(im)

    scenes = []
    for i in range(8):
        sc = draw_scene(i)
        sc.save(os.path.join(res, f"scene_{i + 1}.png"), optimize=True)
        scenes.append(sc)
    cols, tw, th = 2, 500, 265
    wsheet = Image.new("RGB", (cols * (tw + 12) + 12, 4 * (th + 12) + 12), (30, 30, 34))
    for i, sc in enumerate(scenes):
        wsheet.paste(sc.resize((tw, th), Image.LANCZOS), (12 + (i % cols) * (tw + 12), 12 + (i // cols) * (th + 12)))
    wsheet.save(os.path.join(docs, "widget_states.png"), optimize=True)

    sheet = Image.new("RGBA", (4 * 300, 2 * 300), (255, 255, 255, 255))
    for i, im in enumerate(faces):
        small = im.resize((280, 280), Image.LANCZOS)
        sheet.alpha_composite(small, ((i % 4) * 300 + 10, (i // 4) * 300 + 10))
    sheet.convert("RGB").save(os.path.join(docs, "fox_states.png"), optimize=True)
    print("Готово: 8 лис в", res)


if __name__ == "__main__":
    main()
