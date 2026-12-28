"""Latin letters and accent construction for Relay's variable masters.

Combining marks share their shapes with composite letters. Accent coordinates
are in the 1000-unit em, relative to each mark's point of attachment.
"""

import unicodedata as ud

from fontTools.agl import UV2AGL
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib.tables._g_l_y_f import (
    OVERLAP_COMPOUND,
    UNSCALED_COMPONENT_OFFSET,
    flagOverlapSimple,
)


def _name(char):
    if len(char) > 1:
        return char
    return UV2AGL.get(ord(char), f"uni{ord(char):04X}")


_TOP = "\u0300\u0301\u0302\u0303\u0304\u0306\u0307\u0308\u030a\u030b\u030c"
_BELOW = "\u0326\u0327\u0328"
_EXTRA = "ǍǎǏǐǑǒǓǔǦǧǨǩǪǫǰǴǵǸǹȘșȚțḂḃḊḋḞḟṀṁṖṗṠṡṪṫẀẁẂẃẄẅẊẋẎẏỳỲ"
_LETTERS = "".join(chr(i) for i in range(0xC0, 0x180) if chr(i).isalpha()) + _EXTRA


def _anchor(font, base, location):
    """Optical centers of the main strokes, excluding overhangs."""
    glyf = font["glyf"]
    g = glyf[base]
    advance = font["hmtx"][base][0]
    x = (g.xMin + g.xMax) / 2
    if base in "ij" or base in ("dotlessi", "uni0237"):
        x = advance / 2
    if location == "top":
        if base in "lbkh":
            x = g.xMin + (glyf["dotlessi"].xMax - glyf["dotlessi"].xMin) / 2
        if base == "J":
            x = g.xMax - (glyf["dotlessi"].xMax - glyf["dotlessi"].xMin) / 2
        if base == "r":
            x -= 30
        y = 769 if base.isupper() else font["OS/2"].sxHeight + 73
        if base in "bdhfkl":
            y = 788
        elif base == "t":
            y = 736
        return round(x), y
    if location == "ogonek":
        if base in "AaIiu":
            x = g.xMax - (19 if base == "i" else 32)
        elif base in "Ee":
            x = g.xMax - (112 if base == "e" else 65)
        else:
            x += 73
        return round(x), 31 if base in "eUuO" else 9
    if base == "t":
        x -= 33
    return round(x), min(0, g.yMin)


def mark_features(font):
    """OpenType positioning for decomposed marks lacking a precomposed form."""
    classes = {"top": _TOP, "bottom": "\u0326\u0327", "ogonek": "\u0328"}
    lines = [
        f"markClass [{' '.join(map(_name, chars))}] <anchor 0 0> @MC_{kind};" for kind, chars in classes.items()
    ]
    lines.append("feature mark {")
    for base in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzıȷ":
        name = _name(base)
        lines.append(f"pos base {name}")
        for kind in classes:
            x, y = _anchor(font, name, kind)
            lines.append(f"<anchor {x} {y}> mark @MC_{kind}")
        lines.append(";")
    lines.append("} mark;")
    return "\n".join(lines) + "\n"


def add_latin(font):
    """Add the extended character set before merging masters or compiling layout."""
    glyf, metrics = font["glyf"], font["hmtx"]
    cmaps = [table.cmap for table in font["cmap"].tables if table.isUnicode()]
    f = (font["OS/2"].usWeightClass - 400) / 500
    T = 78 + 92 * f
    t = T * 0.89 - 11 * f
    X = font["OS/2"].sxHeight
    H = font["OS/2"].sCapHeight
    side = 69 - 14 * f
    pen = TTGlyphPen(glyf)

    def end(c, width, bearing=0):
        g = pen.glyph(componentFlags=UNSCALED_COMPONENT_OFFSET)
        if g.isComposite() and len(g.components) > 1:
            g.components[0].flags |= OVERLAP_COMPOUND
        if bearing:
            g.coordinates.translate((round(bearing), 0))
        if g.numberOfContours > 1:
            g.flags[0] |= flagOverlapSimple
        g.recalcBounds(glyf)
        key = _name(c)
        glyf[key] = g
        metrics[key] = (round(width), g.xMin)
        if len(c) == 1:
            for cmap in cmaps:
                cmap[ord(c)] = key

    def use(base, dx=0, dy=0, sx=1, sy=1):
        pen.addComponent(_name(base), (sx, 0, 0, sy, round(dx), round(dy)))

    def width(c):
        return metrics[_name(c)][0]

    def path(*points, hole=False):
        # Each point is a node or a quadratic control point and endpoint.
        pts = [points[0]]
        for point in points[1:]:
            pts.append(point[-2:])
        area = sum(x * v - y * u for (x, y), (u, v) in zip(pts, pts[1:] + pts[:1]))
        if (area > 0) != hole:
            # Reverse segments while retaining the matching control point.
            points = [pts[-1]] + [cmd[:-2] + start for cmd, start in reversed(list(zip(points[1:], pts)))]
        pen.moveTo(points[0])
        for p in points[1:]:
            if len(p) == 2:
                pen.lineTo(p)
            else:
                pen.qCurveTo(p[:2], p[2:])
        pen.closePath()

    def box(l, b, r, u):
        path((l, b), (l, u), (r, u), (r, b))

    def round_box(x, y, r, corner, hole=False):
        d = r - corner
        path(
            (x - r, y - d),
            (x - r, y + d),
            (x - r, y + r, x - d, y + r),
            (x + d, y + r),
            (x + r, y + r, x + r, y + d),
            (x + r, y - d),
            (x + r, y - r, x + d, y - r),
            (x - d, y - r),
            (x - r, y - r, x - r, y - d),
            hole=hole,
        )

    # Dotless variants retain the original stems, widths and j descender.
    for source, dest in [("i", "ı"), ("j", "ȷ")]:
        g = glyf[source]
        points = list(g.coordinates[: g.endPtsOfContours[0] + 1])
        pen.moveTo(points[0])
        for i in range(1, len(points)):
            if g.flags[i] & 1:
                if g.flags[i - 1] & 1:
                    pen.lineTo(points[i])
                else:
                    pen.qCurveTo(points[i - 1], points[i])
        pen.closePath()
        end(dest, width(source))

    # A flat-ended accent echoes the cut in the lower-case t.
    weight = 53 + 39 * f
    for char, sign in [("\u0301", 1), ("\u0300", -1)]:
        path(
            (-sign * 83, 0),
            (sign * (-83 + weight * 1.24), 0),
            (sign * (40 + weight * 1.33), 133),
            (sign * 28, 133),
        )
        end(char, 0)
    box(-129 - 18 * f, 9, 129 + 18 * f, 9 + weight)
    end("\u0304", 0)
    for char, xs in [("\u0307", [0]), ("\u0308", [-86, 86])]:
        radius = 43 + 20 * f if len(xs) == 1 else 38 + 16 * f
        for x in xs:
            round_box(x, radius + 3, radius, 16)
        end(char, 0)
    for char, top in [("\u0302", True), ("\u030c", False)]:
        peak = 133 if top else 0
        foot = 0 if top else 133
        inner = (peak - 1.11 * weight) if top else 1.11 * weight
        path(
            (-167, foot),
            (-weight * 0.59, peak),
            (weight * 0.59, peak),
            (167, foot),
            (165 - weight * 1.15, foot),
            (0, inner),
            (-165 + weight * 1.15, foot),
        )
        end(char, 0)
    radius = 87 + 8 * f
    rim = 41 + 20 * f
    for r, hole in [(radius, False), (radius - rim, True)]:
        round_box(0, radius - 18, r, r * 0.91, hole)
    end("\u030a", 0)
    path(
        (-154, 128),
        (-154, -3, 0, -3),
        (154, -3, 154, 128),
        (154 - weight, 128),
        (154 - weight, weight - 3, 0, weight - 3),
        (-154 + weight, weight - 3, -154 + weight, 128),
    )
    end("\u0306", 0)
    path(
        (-165, 22),
        (-122, 120, -54, 120),
        (2, 120, 49, 86),
        (98, 54, 125, 121),
        (168, 88),
        (136, -1, 65, -1),
        (14, -1, -34, 31),
        (-86, 65, -117, -4),
    )
    end("\u0303", 0)
    for x in [-100, 40]:
        path((x - 42, 0), (x + weight - 42, 0), (x + weight + 48, 134), (x + 28, 134))
    end("\u030b", 0)

    # Separate comma accents for Baltic and Romanian spelling. The Latvian
    # small g carries a reversed comma above its descending form.
    wide = 82 + 36 * f
    path(
        (-wide * 0.35, -38),
        (wide * 0.65, -38),
        (wide * 0.65, -104),
        (0, -194),
        (-wide * 0.6, -194),
        (-wide * 0.01, -112),
        (-wide * 0.35, -112),
    )
    end("\u0326", 0)
    path(
        (-26, 16),
        (51, 16),
        (22, -43),
        (107, -41, 107, -106),
        (107, -189, -2, -189),
        (-68, -189, -105, -166),
        (-87, -118),
        (-62, -134, -15, -134),
        (36, -134, 36, -109),
        (36, -82, -11, -82),
        (-50, -82),
    )
    end("\u0327", 0)
    path(
        (-52, 7),
        (28, 7),
        (-39, -42, -39, -86),
        (-39, -122, -4, -122),
        (22, -122, 48, -105),
        (60, -166),
        (27, -190, -26, -190),
        (-112 - 26 * f, -190, -112 - 26 * f, -112),
        (-112 - 26 * f, -52, -52, 7),
    )
    end("\u0328", 0)
    path((0, 0), (weight * 0.72, 0), (weight + 28, 175), (4, 175))
    end("caron.side", 0)
    comma_below = "ĢĶķĻļŅņŖŗȘșȚț"
    for c in _LETTERS:
        decomp = ud.normalize("NFD", c)
        if len(decomp) != 2:
            continue
        base, mark = decomp
        if base in "ij" and mark not in _BELOW:
            base = "ı" if base == "i" else "ȷ"
        if c in comma_below:
            mark = "\u0326"
        use(base)
        advance = width(base)
        if c in "ďľĽť":
            stem = glyf[base].xMin + T if c != "ď" else glyf[base].xMax
            pos = stem + 53 if c != "ť" else width("t") - 64
            use("caron.side", pos, 562)
            advance = max(advance, pos + weight + 53)
        elif c == "ģ":
            use("\u0326", advance / 2, X + 36, -1, -1)
        else:
            kind = "ogonek" if mark == "\u0328" else ("bottom" if mark in _BELOW else "top")
            x, y = _anchor(font, _name(base), kind)
            # The narrow letters need shorter accents so consecutive macrons
            # remain separate, even at the site's tightest tracking.
            scale = 1
            if base in "ıȷI" and mark in _TOP:
                if mark in "\u0300\u0301":
                    scale = 0.76 if base == "I" else 0.66
                    x -= 14 if mark == "\u0301" else -14
                elif mark != "\u0307":
                    scale = 0.68 if base == "I" else 0.56
                    if mark in "\u0302\u0303\u0306\u030c":
                        scale -= 0.08
            use(mark, x, y, scale)
        end(c, advance)

    for c, left, right in [("Ĳ", "I", "J"), ("ĳ", "i", "j"), ("ŉ", "’", "n"), ("Ŀ", "L", "·"), ("ŀ", "l", "·")]:
        overlap = {"Ŀ": 188, "ŀ": 35, "ŉ": 25}.get(c, 0)
        use(left)
        use(right, width(left) - overlap)
        end(c, max(width(left), width(left) + width(right) - overlap))

    # Mid-stroke bars and slash forms.
    for c, base in [
        ("Ð", "D"),
        ("đ", "d"),
        ("Ħ", "H"),
        ("ħ", "h"),
        ("Ŧ", "T"),
        ("ŧ", "t"),
        ("Ł", "L"),
        ("ł", "l"),
        ("Ø", "O"),
        ("ø", "o"),
    ]:
        g = glyf[base]
        adv = width(base)
        v = weight * 1.03
        advance = adv
        shift = 0
        if c in "Øø":
            cap = H if c == "Ø" else X
            edge = 20
            path((edge, -42), (edge + v, -42), (adv - edge, cap + 42), (adv - edge - v, cap + 42))
        elif c in "Łł":
            x = g.xMin + T * 0.5
            shift = 58
            advance += shift + (53 if c == "ł" else 0)
            path(
                (x - T / 2 - 89, 221),
                (x + T / 2 + 113, 379),
                (x + T / 2 + 113, 379 + v),
                (x - T / 2 - 89, 221 + v),
            )
        else:
            if c == "Ð":
                shift = 58
                advance += shift
                l, r, y = g.xMin - 91, g.xMin + T + 112, 351
            elif c in "đħ":
                x = g.xMax - T / 2 if c == "đ" else g.xMin + T / 2
                l, r, y = x - T / 2 - 91, x + T / 2 + 89, 629
                v *= 0.82
                advance += 68
                if c == "ħ":
                    shift = 68
            elif c == "Ħ":
                l, r, y = g.xMin - 55, g.xMax + 55, 554
                v *= 0.83
                shift = 35
                advance += 70
            elif c == "Ŧ":
                l, r, y = 65, adv - 65, 324
            else:
                l, r, y = 26, adv - 65, 257
                v *= 0.85
            box(l, y - v / 2, r, y + v / 2)
        mark = "crossbar." + _name(c)
        end(mark, 0)
        use(base, shift)
        use(mark, shift)
        end(c, advance)

    for cmap in cmaps:
        cmap[ord("Đ")] = _name("Ð")

    # Joined pairs share a single stem. For oe and ae the overlap is
    # intentionally partial so the top and bottom joins taper into a waist.
    for c, base in [("æ", "a"), ("œ", "o")]:
        join = glyf[base].xMax - glyf["e"].xMin - 0.92 * T
        use(base)
        use("e", join)
        end(c, join + width("e"))
    for c in "ÆŒ":
        x = 343 + 93 * f
        v = T * 1.041
        h = t * 1.057
        if c == "Æ":
            path((14, 0), (14 + 1.13 * v, 0), (x + v * 0.5, H), (x - 0.77 * v, H))
            box(x * 0.37, 145 - 28 * f, x + 15, 145 - 28 * f + h)
        else:
            x += 37
            path(
                (x + 13, H),
                (240, H),
                (47, H, 47, H - 221),
                (47, 221),
                (47, 0, 240, 0),
                (x + 13, 0),
                (x + 13, h),
                (240, h),
                (47 + v, h, 47 + v, 221),
                (47 + v, H - 221),
                (47 + v, H - h, 240, H - h),
                (x + 13, H - h),
            )
        mark = "join." + _name(c)
        end(mark, 0)
        use(mark)
        offset = x - glyf["E"].xMin
        use("E", offset)
        end(c, offset + width("E"))

    # Thorn and eng add an ascender, descender or hook to the ordinary stems.
    for c, base in [("þ", "b"), ("ŋ", "n"), ("Ŋ", "N")]:
        g = glyf[base]
        v = T if base != "N" else T * 1.041
        if c == "þ":
            x = g.xMin
            box(x, -197, x + v, 105)
        else:
            x = g.xMax
            path(
                (x, 45),
                (x, -34),
                (x, -207, x - v - 63, -207),
                (x - v - 87, -207),
                (x - v - 87, -207 + t),
                (x - v - 55, -207 + t),
                (x - v, -207 + t, x - v, -36),
                (x - v, 45),
            )
        mark = "stem." + _name(c)
        end(mark, 0)
        use(base)
        use(mark)
        end(c, width(base))

    v = T * 1.041
    h = t * 1.057
    w = 454 + 140 * f
    middle = w * 0.51
    box(0, 0, v, H)
    path(
        (v - 8, 153),
        (middle, 153),
        (w, 153, w, 351),
        (w, 556, middle, 556),
        (v - 8, 556),
        (v - 8, 556 - h),
        (middle, 556 - h),
        (w - v, 556 - h, w - v, 351),
        (w - v, 153 + h, middle, 153 + h),
        (v - 8, 153 + h),
    )
    end("Þ", side + 6 + w + 42, side + 6)

    # Insular eth. The cross-stroke rides above a slightly lower o.
    w = 409 + 109 * f
    x = w * 0.5
    v = T
    z = 490
    y = 239
    path(
        (0, y),
        (0, z, 0.43 * w, z),
        (0.62 * w, z, w - 0.82 * v, z - 70),
        (0.60 * w, 605, 59, 701),
        (105, 770),
        (w, 609, w, y),
        (w, -10, x, -10),
        (0, -10, 0, y),
    )
    path(
        (v, y),
        (v, z - t, x, z - t),
        (w - v, z - t, w - v, y),
        (w - v, -10 + t, x, -10 + t),
        (v, -10 + t, v, y),
        hole=True,
    )
    path((w * 0.25, 549), (w * 0.25, 549 + 0.85 * weight), (w * 0.76, 745), (w * 0.76, 745 - 0.85 * weight))
    end("ð", w + 88, 44)

    # Lowercase sharp s has a curved spine and a flat terminal at the baseline.
    # Its capital has a sharp diagonal cut at the transition between bowls.
    for c in "ßẞ":
        small = c == "ß"
        h = 737 if small else H
        w = (439 if small else 506) + 145 * f
        v = T * (1 if small else 1.041)
        b = t * 0.94
        x = (w - 21) * 0.51
        y = 420
        terminal = v + 48
        outer = [(w - 29, 532), (w - 29, 474, w - 145, y)] if small else [(w - 29, 530), (0.65 * w, y)]
        inner = (
            [(terminal - 8, y + 18, terminal + 44, y + 51), (w - 29 - v, 525, w - 29 - v, 558)]
            if small
            else [(terminal - 8, y + 8), (w - 29 - v, h - 167)]
        )
        path(
            (0, 0),
            (0, h - 190),
            (0, h, x, h),
            (w - 29, h, w - 29, h - 153),
            *outer,
            (w, 376, w, 219),
            (w, 183),
            (w, -6, w - 201, -6),
            (terminal + 27, -6),
            (terminal, -6 + b),
            (w - 208, b - 6),
            (w - v, b - 6, w - v, 169),
            (w - v, 203),
            (w - v, y - b, w - v - 81, y - b),
            (terminal - 8, y - b),
            *inner,
            (w - 29 - v, h - b, x, h - b),
            (v, h - b, v, h - 186),
            (v, 0),
        )
        end(c, w + side + 41, side)

    # Kra and long s.
    w = 406 + 155 * f
    v = T
    k = 0.266 * X
    path(
        (0, 0),
        (0, X),
        (v, X),
        (v, k + v * 1.158),
        (w - 1.273 * v, X),
        (w, X),
        (v + 0.341 * (w - v), k + 0.341 * (X - k)),
        (w, 0),
        (w - v * 1.19, 0),
        (v + 0.119 * (w - v), k + 0.119 * (X - k)),
        (v, k),
        (v, 0),
    )
    end("ĸ", w + side + 24, side)
    w = T + 178
    path(
        (73, 0),
        (73, 575 - 33 * f),
        (73, 737, w - 46, 737),
        (w + 18, 737),
        (w + 18, 737 - t),
        (w - 19, 737 - t),
        (73 + T, 737 - t, 73 + T, 566 - 32 * f),
        (73 + T, 0),
    )
    box(18, X - t, 88, X)
    end("ſ", w + 30)
    font.setGlyphOrder(list(glyf.keys()))
