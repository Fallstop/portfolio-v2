"""Relay's punctuation, currency, raised figures and engineering notation."""

from math import hypot, sqrt

from fontTools.agl import UV2AGL
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables._g_l_y_f import UNSCALED_COMPONENT_OFFSET, flagOverlapSimple


def add_symbols(font):
    """Extend one static master. Composite matrices are constant across weights."""
    glyf = font["glyf"]
    widths = font["hmtx"]
    cmap = font.getBestCmap()
    pen = TTGlyphPen(glyf)
    f = (font["OS/2"].usWeightClass - 400) / 500
    cap = font["OS/2"].sCapHeight
    xheight = font["OS/2"].sxHeight
    stem = 78 + 92 * f
    bar = 69 + 68 * f

    def advance(c):
        return widths[cmap[ord(c)]][0]

    def encode(c, key):
        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[ord(c)] = key

    def finish(c, width):
        key = UV2AGL.get(ord(c), f"uni{ord(c):04X}")
        glyph = pen.glyph(componentFlags=UNSCALED_COMPONENT_OFFSET)
        if glyph.numberOfContours > 1:
            glyph.flags[0] |= flagOverlapSimple
        glyph.recalcBounds(glyf)
        glyf[key] = glyph
        widths[key] = (round(width), glyph.xMin)
        encode(c, key)

    def part(c, dx=0, dy=0, scale=1):
        pen.addComponent(cmap[ord(c)], (scale, 0, 0, scale, dx, dy))

    def path(*points, hole=False):
        # Endpoints are pairs, quadratic segments have one control + one endpoint.
        ends = [p[-2:] for p in points]
        ccw = sum(a * d - b * c for (a, b), (c, d) in zip(ends, ends[1:] + ends[:1])) > 0
        if ccw != hole:
            backwards = [ends[-1]]
            for i in range(len(points) - 1, 0, -1):
                backwards.append((*points[i][:-2], *ends[i - 1]))
            points = backwards
        pen.moveTo(points[0])
        for p in points[1:]:
            if len(p) == 4:
                pen.qCurveTo(p[:2], p[2:])
            else:
                pen.lineTo(p)
        pen.closePath()

    def box(x, y, w, h):
        path((x, y), (x, y + h), (x + w, y + h), (x + w, y))

    def stroke(x, y, u, v, thickness):
        k = thickness / (2 * hypot(u - x, v - y))
        a, b = k * (v - y), k * (x - u)
        path((x + a, y + b), (u + a, v + b), (u - a, v - b), (x - a, y - b))

    def round_box(x, y, w, h, r, hole=False):
        path(
            (x, y + r),
            (x, y + h - r),
            (x, y + h, x + r, y + h),
            (x + w - r, y + h),
            (x + w, y + h, x + w, y + h - r),
            (x + w, y + r),
            (x + w, y, x + w - r, y),
            (x + r, y),
            (x, y, x, y + r),
            hole=hole,
        )

    def square(x, y, d):
        round_box(x - d / 2, y - d / 2, d, d, d * 0.21)

    # Width-sensitive spaces and punctuation.
    for c, w in zip(
        "\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u202f",
        [500, 1000, 500, 1000, 333, 250, 167, advance("0"), advance("."), 167, 83, 167],
    ):
        finish(c, w)
    for c, base in [("\u00ad", "-"), ("‒", "–"), ("―", "—"), ("ʼ", "’"), ("∙", "·"), ("∕", "/")]:
        encode(c, cmap[ord(base)])
    for c, base in [("¡", "!"), ("¿", "?")]:
        part(base, advance(base), xheight, -1)
        finish(c, advance(base))
    for c, base in [("‚", "’"), ("„", "”")]:
        part(base, 0, 125 - cap + 24 * f)
        finish(c, advance(base))
    for count, c in enumerate("′″‴", 1):
        w = 64 + 51 * f
        for i in range(count):
            x = 39 + i * (w + 50)
            path((x, 470), (x + 49, cap), (x + 49 + w, cap), (x + w * 0.63, 470))
        finish(c, count * (w + 50) + 70)
    for c in "‹›":
        w, thick = 177 + 66 * f, bar * 1.03
        shape = [(w, 470), (w - thick, 470), (0, 276), (w - thick, 82), (w, 82), (thick, 276)]
        path(*((38 + (x if c == "‹" else w - x), y) for x, y in shape))
        finish(c, w + 76)
    for c, base in [("«", "‹"), ("»", "›")]:
        shift = advance(base) - 66
        part(base)
        part(base, shift)
        finish(c, advance(base) + shift)
    box(66, -94, bar, 321)
    box(66, 365, bar, 321)
    finish("¦", 132 + bar)
    for c in "¨¯´¸":
        d = 48 + 28 * f
        if c == "¨":
            for x in [90, 258]:
                square(x, xheight + 97 + d * 0.6, d * 1.35)
        elif c == "¯":
            box(45, xheight + 90, 258, d)
        elif c == "´":
            path(
                (139 - d * 0.74, xheight + 90),
                (239 - d * 0.74, xheight + 222),
                (239 + d * 0.74, xheight + 222),
                (139 + d * 0.74, xheight + 90),
            )
        else:
            path(
                (151, 10),
                (146, -74),
                (190, -76),
                (230, -76, 230, -102),
                (230, -132, 172, -132),
                (116, -132),
                (116, -180),
                (185, -180),
                (283, -180, 283, -99),
                (283, -41, 198, -35),
                (213, 10),
            )
        finish(c, 348)

    # A small T and M share the flat cap line of the project title.
    size = 0.387
    mx = 22 + size * advance("T") + 13
    part("T", 22, cap * (1 - size), size)
    part("M", mx, cap * (1 - size), size)
    finish("™", mx + size * advance("M") + 12)
    for base, c in [("a", "ª"), ("o", "º")]:
        part(base, 9, cap - 0.55 * xheight, 0.55)
        finish(c, 0.55 * advance(base) + 18)

    # Tabular superior and inferior figures for powers and chemical names.
    small = 0.515
    step = advance("0") * small + 12
    for index, c in enumerate("⁰¹²³⁴⁵⁶⁷⁸⁹"):
        part(str(index), 6, cap * (1 - small), small)
        finish(c, step)
        part(str(index), 6, -120, small)
        finish(chr(0x2080 + index), step)
    for base, high, low in zip("+−=()", "⁺⁻⁼⁽⁾", "₊₋₌₍₎"):
        for code, y in [(high, cap * (1 - small)), (low, -120)]:
            part(base, 6, y, small)
            finish(code, advance(base) * small + 12)
    frac_width = bar * 0.73
    path((-171, 0), (-171 + frac_width, 0), (171 + frac_width, cap), (171, cap))
    finish("⁄", frac_width)
    for c, top, bottom in [
        ("¼", "1", "4"),
        ("½", "1", "2"),
        ("¾", "3", "4"),
        ("⅓", "1", "3"),
        ("⅔", "2", "3"),
        ("⅛", "1", "8"),
        ("⅜", "3", "8"),
        ("⅝", "5", "8"),
        ("⅞", "7", "8"),
    ]:
        part(top, 8, cap * 0.525, 0.475)
        part("⁄", step)
        part(bottom, step + frac_width + 9, 0, 0.475)
        finish(c, 2 * step + frac_width)

    # Currency. The cent and euro borrow the corresponding Relay curves.
    def copy_outline(c, dx=0):
        glyf[cmap[ord(c)]].draw(TransformPen(pen, (1, 0, 0, 1, dx, 0)), glyf)

    copy_outline("c")
    cx = advance("c") * 0.51
    box(cx - 0.28 * bar, -103, 0.56 * bar, 131)
    box(cx - 0.28 * bar, xheight - 37, 0.56 * bar, 140)
    finish("¢", advance("c"))
    copy_outline("C", 70)
    for y in [269, 432]:
        box(24, y - bar * 0.26, advance("C") * 0.64, bar * 0.52)
    finish("€", advance("C") + 70)
    w = advance("0") + 42
    h = 0.93 * bar
    x = 106
    path(
        (37, 0),
        (37, h),
        (x, h),
        (x, 513),
        (x, 714, w * 0.592, 714),
        (w - 40, 714, w - 40, 520),
        (w - 40 - stem, 520),
        (w - 40 - stem, 714 - h, w * 0.592, 714 - h),
        (x + stem, 714 - h, x + stem, 518),
        (x + stem, h),
        (w - 24, h),
        (w - 24, 0),
    )
    box(31, 295, w * 0.62, h * 0.81)
    finish("£", w)
    w = advance("Y")
    x = w / 2
    path(
        (15, cap),
        (15 + 1.065 * stem, cap),
        (x, 354 + stem * 0.65),
        (w - 15 - 1.065 * stem, cap),
        (w - 15, cap),
        (x + stem * 0.5, 348),
        (x + stem * 0.5, 0),
        (x - stem * 0.5, 0),
        (x - stem * 0.5, 348),
    )
    for y in [110, 251]:
        box(68, y, w - 136, bar * 0.664)
    finish("¥", w)
    w = 538 + 67 * f
    r = w * 0.326
    x = w / 2
    h = 0.85 * bar
    for u in [-1, 1]:
        for v in [-1, 1]:
            stroke(x + u * 0.62 * r, 330 + v * 0.62 * r, x + u * 1.24 * r, 330 + v * 1.24 * r, h)
    round_box(x - r, 330 - r, 2 * r, 2 * r, r * 0.95)
    round_box(x - r + h, 330 - r + h, 2 * r - 2 * h, 2 * r - 2 * h, (r - h) * 0.95, True)
    finish("¤", w)

    # Paragraph marks.
    w = 565 + 87 * f
    x = w * 0.49
    path(
        (x + bar * 0.36, -103),
        (x + bar * 0.36, cap),
        (x, cap),
        (46, cap, 46, 492),
        (46, 281, x, 281),
        (x - bar * 0.4, 281),
        (x - bar * 0.4, -103),
    )
    box(w - 92 - bar * 0.74, -103, bar * 0.74, cap + 103)
    box(x, cap - bar * 0.77, w - x - 31, bar * 0.77)
    finish("¶", w)
    w = 416 + 99 * f
    h = 0.677 * bar
    # Rotational symmetry keeps the two curls of the section sign in balance.
    curl = [
        (w - 43, 647),
        (0.77 * w, 714, 0.5 * w, 714),
        (28, 714, 28, 566),
        (28, 502, 0.28 * w, 455),
        (16, 401, 16, 316),
        (16, 241, 0.30 * w, 191),
        (0.624 * w - 0.224 * h, 135),
        (w - 28 - h, 117, w - 28 - h, 54 + 0.53 * h),
        (w - 28 - h, -14 + h, w * 0.50, -14 + h),
        (0.31 * w, -14 + h, 43 + 0.43 * h, 54 + 0.77 * h),
    ]

    def half_turn(pt):
        return tuple((w if i % 2 == 0 else 700) - a for i, a in enumerate(pt))

    # Each uninterrupted contour runs from the outer terminal down the spine.
    path(*curl, *(half_turn(p) for p in curl))
    eye = [
        (17 + h, 340),
        (17 + h, 262 + 0.53 * h, 0.33 * w, 243 + 0.55 * h),
        (0.52 * w, 214 + 0.45 * h, 0.57 * w, 214 + 0.45 * h),
        (w - 17 - h, 270 + 0.80 * h, w - 17 - h, 360),
    ]
    path(*eye, *(half_turn(p) for p in eye[1:]), hole=True)
    finish("§", w)

    # Align operations with the family’s existing plus and minus signs.
    w = advance("+")
    x = w / 2
    h = 0.872 * bar
    box(59, 286, w - 118, h)
    box(w - 59 - h, 164, h, 123)
    finish("¬", w)
    box(59, 42, w - 118, h)
    box(59, 364 - h * 0.5, w - 118, h)
    box(x - h * 0.5, 166, h, 396)
    finish("±", w)
    box(59, 306 - h * 0.5, w - 118, h)
    for y in [121, 491]:
        square(x, y, h + 21)
    finish("÷", w)
    copy_outline("=")
    stroke(0.22 * w, 32, 0.78 * w, 581, h * 0.83)
    finish("≠", w)
    for c, base in [("≤", "<"), ("≥", ">")]:
        copy_outline(base)
        box(65, -99, w - 130, h * 0.86)
        finish(c, w)
    for y in (193, 391):
        path(
            (49, y),
            (149, y + 104, x, y + 52),
            (w - 144, y, w - 49, y + 96),
            (w - 49, y + 96 - h),
            (w - 144, y - h, x, y + 52 - h),
            (149, y + 104 - h, 49, y - h),
        )
    finish("≈", w)
    for y in [126, 306, 486]:
        box(59, y - h * 0.5, w - 118, h)
    finish("≡", w)
    # Extend the upright of the u below the baseline for the micro sign.
    copy_outline("u")
    u = glyf["u"]
    box(u.xMin, -197, stem, 452)
    finish("µ", advance("u"))
    encode("μ", cmap[ord("µ")])
    w = advance("O") + 78
    x = w / 2
    v = stem * 0.982
    h = bar * 0.884
    path(
        (38, 0),
        (38, h),
        (x - v * 0.72 - 50, h),
        (51, 181, 51, 408),
        (51, 714, x, 714),
        (w - 51, 714, w - 51, 408),
        (w - 51, 181, x + v * 0.72 + 50, h),
        (w - 38, h),
        (w - 38, 0),
        (x + 32, 0),
        (x + 32, h),
        (w - 51 - v, 224, w - 51 - v, 408),
        (w - 51 - v, 714 - h, x, 714 - h),
        (51 + v, 714 - h, 51 + v, 408),
        (51 + v, 224, x - 32, h),
        (x - 32, 0),
    )
    finish("Ω", w)
    encode("Ω", cmap[ord("Ω")])
    w = advance("A") + 32
    x = w / 2
    path((20, 0), (x - stem * 0.53, cap), (x + stem * 0.53, cap), (w - 20, 0))
    path((20 + stem * 1.22, h), (w - 20 - stem * 1.22, h), (x, cap - stem * 1.42), hole=True)
    finish("∆", w)
    encode("Δ", cmap[ord("∆")])
    w = advance("n") + 43
    box(27, xheight - h, w - 54, h)
    for l in [80, w - 80 - stem * 0.91]:
        box(l, 0, stem * 0.91, xheight)
    finish("π", w)
    w = advance("W")
    x = w / 2
    h = bar * 0.87
    path(
        (x, 369),
        (x * 1.25, 534, w - 208, 534),
        (w - 39, 534, w - 39, 318),
        (w - 39, 102, w - 208, 102),
        (x * 1.25, 102, x, 267),
        (x * 0.75, 102, 208, 102),
        (39, 102, 39, 318),
        (39, 534, 208, 534),
        (x * 0.75, 534, x, 369),
    )
    for sign in [-1, 1]:
        edge = w - 39 - h * 0.92
        eye = [
            (x + h * 0.76, 318),
            (x * 1.26, 534 - h, w - 208, 534 - h),
            (edge, 534 - h, edge, 318),
            (edge, 102 + h, w - 208, 102 + h),
            (x * 1.26, 102 + h, x + h * 0.76, 318),
        ]
        path(
            *(tuple(x + sign * (a - x) if i % 2 == 0 else a for i, a in enumerate(pt)) for pt in eye), hole=True
        )
    finish("∞", w)
    w = advance("V") + 65
    path(
        (22, 308),
        (163, 383),
        (0.438 * w, h * 1.18),
        (w - 31 - stem, 733),
        (w - 31, 733),
        (0.438 * w + stem * 0.54, 0),
        (0.438 * w - stem * 0.55, 0),
        (142, 294 - h * 0.52),
        (51, 310 - h),
    )
    finish("√", w)

    # Arrow shaft thickness tracks the horizontal arrows already in Relay.
    v = 53 + 22 * f
    w = 878
    head = [(41, 312), (282 - 0.75 * v, 530 + 0.75 * v), (282, 530), (41 + 1.94 * v, 312 + 0.5 * v)]
    left = [(x, 624 - y) for x, y in head[:0:-1]] + head
    path(*left, *((w - x, 624 - y) for x, y in left))
    finish("↔", w)
    # Rotations of the existing horizontal arrow, centred on its shaft.
    for c, dx, dy in [("↑", 0, 1), ("↓", 0, -1), ("↗", 1, 1), ("↖", -1, 1), ("↘", 1, -1), ("↙", -1, -1)]:
        scale = 1 / sqrt(dx * dx + dy * dy)
        a, b = dx * scale, dy * scale
        pen.addComponent(cmap[ord("→")], (a, b, -b, a, 380 - 388 * a + 312 * b, 352 - 388 * b - 312 * a))
        finish(c, 760)
