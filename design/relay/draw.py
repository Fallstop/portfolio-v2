"""Relay – original compact sign lettering for Jasper M-W.
The underlying drawing is in a 1000-unit em. Build all weights together with generate.py.
"""

from collections import OrderedDict
from math import hypot

from fontTools.agl import UV2AGL
from fontTools.cu2qu import curves_to_quadratic
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPointPen
from fontTools.ttLib.tables._g_l_y_f import flagOverlapSimple


def name(c):
    if c == ".notdef":
        return c
    return UV2AGL.get(ord(c), f"uni{ord(c):04X}")


labels = {
    300: "Light",
    400: "Regular",
    500: "Medium",
    600: "SemiBold",
    700: "Bold",
    800: "ExtraBold",
    900: "Black",
}


def draw(weight, cubics):
    f = (weight - 400) / 500
    T = 78 + 92 * f
    H = 704
    X = 518 + 16 * f
    Y = 727
    t = T * 0.89 - 11 * f
    U = H + 10
    D = -10
    B = X + 10
    L = 69 - 14 * f
    R = 45 - 5 * f
    shapes = []
    glyphs = OrderedDict()
    metrics = {}
    cm = {}

    def path(*p, hole=False):
        q = [(*p[0], 1)]
        for cmd in p[1:]:
            if len(cmd) == 2:
                q.append((*cmd, 1))
            elif len(cmd) == 4:
                x, y, a, b = cmd
                q.extend([(x, y, 0), (a, b, 1)])
            elif len(cmd) == 6:
                # All masters get the same number of points, with implicit
                # on-curve midpoints between consecutive quadratic controls.
                a, b, c, d, e, g = cmd
                points = cubics([q[-1][:2], (a, b), (c, d), (e, g)])
                q.extend((x, y, 0) for x, y in points[1:-1])
                q.append((e, g, 1))
        area = sum(a * d - b * c for (a, b, _), (c, d, _) in zip(q, q[1:] + q[:1]))
        if (area > 0) != hole:
            q.reverse()
        shapes.append(q)

    def box(l, b, r, u):
        path((l, b), (l, u), (r, u), (r, b))

    def diag(l, b, r, u, w):
        # Flat-cut diagonal with horizontal width w.
        path((l - w / 2, b), (l + w / 2, b), (r + w / 2, u), (r - w / 2, u))

    def slash(l, b, r, u, w):
        dx, dy = r - l, u - b
        v = w / 2 / hypot(dx, dy)
        dx *= v
        dy *= v
        path((l - dy, b + dx), (l + dy, b - dx), (r + dy, u - dx), (r - dy, u + dx))

    def rr(l, b, r, u, rx, ry=None, hole=False):
        if ry is None:
            ry = rx
        path(
            (l, b + ry),
            (l, u - ry),
            (l, u, l + rx, u),
            (r - rx, u),
            (r, u, r, u - ry),
            (r, b + ry),
            (r, b, r - rx, b),
            (l + rx, b),
            (l, b, l, b + ry),
            hole=hole,
        )

    def dot(x, y, w):
        rr(x - w / 2, y - w / 2, x + w / 2, y + w / 2, 0.21 * w)

    def end(s, w, left=R, right=None):
        if right is None:
            right = left
        pen = TTGlyphPointPen(None)
        for q in shapes:
            pen.beginPath()
            for x, y, on in q:
                pen.addPoint((round(x + left), round(y)), segmentType="line" if on else None)
            pen.endPath()
        g = pen.glyph()
        if g.numberOfContours > 0:
            g.flags[0] |= flagOverlapSimple
        gn = name(s)
        glyphs[gn] = g
        metrics[gn] = (round(left + w + right), min((x for x, y in g.coordinates), default=0))
        if s != ".notdef":
            cm[ord(s)] = gn
        shapes.clear()

    def mirror(w=None, h=None, start=0):
        for i in range(start, len(shapes)):
            q = [(x if w is None else w - x, y if h is None else h - y, z) for x, y, z in shapes[i]]
            if (w is None) != (h is None):
                q.reverse()
            shapes[i] = q

    def ring(w, b, u, v, h, rx, ry):
        rr(0, b, w, u, rx, ry)
        rr(
            v,
            b + h,
            w - v,
            u - h,
            min(rx - v * 0.77, (w - 2 * v) / 2),
            min(ry - h * 0.84, (u - b - 2 * h) / 2),
            True,
        )

    ring(462, 0, H, 40, 40, 80, 80)
    end(".notdef", 462, 50)
    end(" ", 230 + 20 * f, 0)
    end("\xa0", 230 + 20 * f, 0)
    w = 407 + 114 * f
    ring(w, D, B, T, t, 0.468 * w, 201 + 29 * f)
    end("o", w)

    # Open sides end in a short diagonal instead of a vertical chop.
    def C(w, u, b, v, h, bar=False):
        z = (u + b) / 2
        r = (u - b) * 0.38
        top = u - (u - b) * 0.32
        bot = b + (u - b) * 0.32
        x = w * 0.50
        cut = 0.18 * h
        if not bar:
            path(
                (w, top + cut),
                (w, u - 0.10 * (u - b), 0.808 * w, u, x, u),
                (0.17 * w, u, 0, u - r * 0.29, 0, u - r),
                (0, b + r),
                (0, b + r * 0.29, 0.17 * w, b, x, b),
                (0.808 * w, b, w, b + 0.10 * (u - b), w, bot - cut),
                (w - v, bot + cut * 0.45),
                (w - v, b + h + (bot - b - h) * 0.34, 0.658 * w, b + h, x, b + h),
                (v + 0.26 * (x - v), b + h, v, b + h + 0.26 * (r - h), v, b + r),
                (v, u - r),
                (v, u - h - 0.26 * (r - h), v + 0.26 * (x - v), u - h, x, u - h),
                (0.658 * w, u - h, w - v, u - h - (u - h - top) * 0.34, w - v, top - cut * 0.45),
            )
        else:
            path(
                (w, top + cut),
                (w, u - 0.10 * (u - b), 0.808 * w, u, x, u),
                (0.17 * w, u, 0, u - r * 0.29, 0, u - r),
                (0, b + r),
                (0, b + r * 0.29, 0.17 * w, b, x, b),
                (0.83 * w, b, w, b + r * 0.29, w, b + r),
                (w, z + h * 0.37),
                (x, z + h * 0.37),
                (x, z - h * 0.53),
                (w - v, z - h * 0.53),
                (w - v, b + r),
                (w - v, b + h + 0.26 * (r - h), x + 0.74 * (x - v), b + h, x, b + h),
                (v + 0.26 * (x - v), b + h, v, b + h + 0.26 * (r - h), v, b + r),
                (v, u - r),
                (v, u - h - 0.26 * (r - h), v + 0.26 * (x - v), u - h, x, u - h),
                (0.658 * w, u - h, w - v, u - h - (u - h - top) * 0.34, w - v, top - cut * 0.45),
            )

    w = 383 + 116 * f
    C(w, B, D, T, t)
    end("c", w, R, 33)
    # e with a slight vertical step at the bar and an angled terminal.
    w = 403 + 121 * f
    x = w * 0.5
    a = 180 + 12 * f
    m = 0.497 * X - 0.43 * t
    n = m + 0.89 * t
    h = t * 0.89
    path(
        (w, m),
        (w, B - a),
        (w, B - 0.28 * a, 0.82 * w, B, x, B),
        (0.18 * w, B, 0, B - 0.28 * a, 0, B - a),
        (0, D + a),
        (0, D + 0.28 * a, 0.18 * w, D, 0.51 * w, D),
        (0.77 * w, D, 0.916 * w, 26, w, 99 + 23 * f),
        (w - 0.73 * T, 126 + 33 * f),
        (0.713 * w, D + h + 18, 0.665 * w, D + h, x, D + h),
        (T + 0.25 * (x - T), D + h, T, D + h + 0.26 * (a - h), T, D + a),
        (T, m),
    )
    path(
        (T, n),
        (T, B - a),
        (T, B - h - 0.29 * (a - h), T + 0.25 * (x - T), B - h, x, B - h),
        (w - T - 0.25 * (x - T), B - h, w - T, B - h - 0.29 * (a - h), w - T, B - a),
        (w - T, n),
        hole=True,
    )
    end("e", w, R, 39 - 7 * f)
    # a with overlapping top and bottom bowls.
    w = 382 + 127 * f
    x = w * 0.51
    v = T * 0.955
    h = t * 0.923
    m = 281 + 22 * f
    z = w - v
    path(
        (w, 0),
        (w, B - 171 - 24 * f),
        (w, B - 46, 0.856 * w, B, x, B),
        (0.239 * w, B, 0.103 * w, B - 37, 23, B - 94 - 15 * f),
        (23 + 0.76 * T, B - 138 - 31 * f),
        (0.319 * w, B - h - 15, 0.395 * w, B - h, x, B - h),
        (z - 0.25 * (z - x), B - h, z, B - h + (0.26 * (h - 164 - 24 * f)), z, B - 164 - 24 * f),
        (z, m),
        (0.425 * w, m),
        (0.128 * w, m, 0, m - 53, 0, 0.49 * m),
        (0, 40, 0.131 * w, D, 0.4 * w, D),
        (0.63 * w - 15 * f, D, z - 16, 19, z + 8, 62 + 11 * f),
        (z + 17 + 5 * f, 0),
    )
    path(
        (z, m - h * 0.9),
        (0.472 * w, m - h * 0.9),
        (
            0.472 * w - 0.24 * (0.472 * w - v),
            m - h * 0.9,
            v,
            m - h * 0.9 - 0.24 * (m * 0.51 - h * 0.9),
            v,
            m * 0.49,
        ),
        (v, D + h + 0.24 * (m * 0.49 - h - D), 0.46 * w - 0.25 * (0.46 * w - v), D + h, 0.46 * w, D + h),
        (0.699 * w, D + h, z, D + h + 35, z, 0.5 * m + 5),
        hole=True,
    )
    end("a", w, R, 58 - 17 * f)

    def shoulder(w, l, top):
        z = l + T
        path(
            (l, 0),
            (l, top if l == 0 else top - 128),
            (z - (0 if top > X else 15), top if l == 0 else top - 91),
            (z, X - 59),
            (z + 27, X - 14, z + 67, B, l + w * 0.60, B),
            (l + w * 0.868, B, l + w, B - 54, l + w, B - 170 - 29 * f),
            (l + w, 0),
            (l + w - T, 0),
            (l + w - T, B - 184 - 38 * f),
            (
                l + w - T,
                B - t - 0.283 * (184 + 38 * f - t),
                l + w * 0.49 + 0.35 * (w * 0.51 - T),
                B - t,
                l + w * 0.49,
                B - t,
            ),
            (z + 0.30 * (w * 0.49 - T), B - t, z, B - t - 0.354 * (196 + 38 * f - t), z, B - 196 - 38 * f),
            (z, 0),
        )

    w = 382 + 128 * f
    for ch, top in [("n", X), ("h", Y), ("u", X)]:
        shoulder(w, 0, top)
        if ch == "u":
            mirror(w, X)
        end(ch, w, L, L - 8)
    w = 357 + 118 * f
    shoulder(w, 0, X)
    shoulder(w, w - T, X)
    end("m", 2 * w - T, L, L - 8)
    # Ascenders use a tapered join.
    w = 399 + 119 * f
    x = w * 0.581
    a = 184 + 30 * f

    def bowl(asc=Y, ds=0):
        path(
            (0, ds),
            (0, asc),
            (T - (14 if asc == X else 0), asc),
            (T, X - 56),
            (T + 26, B - 21, x - 55, B, x, B),
            (w - 0.136 * w, B, w, B - 55, w, B - a),
            (w, D + a),
            (w, D + 55, w - 0.136 * w, D, x, D),
            (x - 55, D, T + 26, D + 21, T, 55),
            (T - (14 if ds == 0 else 0), ds),
        )
        i = w * 0.504
        path(
            (T, D + a + 5),
            (T, B - a - 5),
            (T, B - t - 0.27 * (a + 5 - t), i - 0.36 * (i - T), B - t, i, B - t),
            (i + 0.715 * (w - T - i), B - t, w - T, B - t - 0.267 * (a + 5 - t), w - T, B - a - 5),
            (w - T, D + a + 5),
            (w - T, D + t + 0.267 * (a + 5 - t), i + 0.715 * (w - T - i), D + t, i, D + t),
            (i - 0.36 * (i - T), D + t, T, D + t + 0.27 * (a + 5 - t), T, D + a + 5),
            hole=True,
        )

    for ch in "bdpq":
        bowl(X if ch in "pq" else Y, -197 if ch in "pq" else 0)
        if ch in "dq":
            mirror(w)
        end(ch, w, L if ch in "bp" else R, R if ch in "bp" else L)
    # Low, open g with a broad horizontal tail.
    i = 0.49 * w
    h = t * 0.96
    v = T
    a = 178 + 14 * f
    k = 31 + 15 * f
    path(
        (w, X),
        (w, -22),
        (w, -156, 0.844 * w, -207, 0.462 * w, -207),
        (0.252 * w, -207, 0.114 * w, -180, 14, -145),
        (14 + 0.42 * T, -145 + 0.764 * h),
        (0.234 * w, -198 + h, 0.349 * w, -207 + h, 0.467 * w, -207 + h),
        (w - v - 0.28 * (w - v - 0.467 * w), -207 + h, w - v, -207 + h + 0.28 * (179 - h), w - v, -28),
        (w - v, k + 58),
        (w - v - 24, k + 18, w * 0.562, k, w * 0.417, k),
        (w * 0.136, k, 0, k + 53, 0, k + a),
        (0, B - a),
        (0, B - 53, w * 0.136, B, w * 0.417, B),
        (w * 0.562, B, w - v - 24, B - 18, w - v, X - 56),
        (w - v + 14, X),
    )
    path(
        (v, k + a),
        (v, B - a),
        (v, B - h - 0.26 * (a - h), i - 0.3 * (i - v), B - h, i, B - h),
        (i + 0.72 * (w - v - i), B - h, w - v, B - h - 0.26 * (a - h), w - v, B - a),
        (w - v, k + a),
        (w - v, k + h + 0.26 * (a - h), i + 0.72 * (w - v - i), k + h, i, k + h),
        (i - 0.3 * (i - v), k + h, v, k + h + 0.26 * (a - h), v, k + a),
        hole=True,
    )
    end("g", w, R, L)
    w = 251 + 68 * f
    path(
        (0, 0),
        (0, X),
        (T - 15, X),
        (T, X - 79),
        (T + 22, X - 19, w - 64, B, w, B),
        (w, B - T - 8),
        (w - 12, B - T - 8),
        (T + 45, B - T - 8, T, B - T - 64, T, 307 - 35 * f),
        (T, 0),
    )
    end("r", w, L, 25)
    w = T + 10
    for ch in "ij":
        if ch == "i":
            box(5, 0, T + 5, X)
        else:
            path(
                (5, X),
                (T + 5, X),
                (T + 5, -63),
                (T + 5, -201, -85, -201),
                (-93, -201),
                (-93, -201 + t),
                (-77, -201 + t),
                (5, -201 + t, 5, -50),
            )
        dot(w / 2, 667 + 13 * f, w)
        end(ch, w, L - 3, L - 3)
    w = T + 88 + 8 * f
    path(
        (0, Y),
        (T, Y),
        (T, 142 + 35 * f),
        (T, t, T + 68, t),
        (w, t),
        (w, 0),
        (w - 42, 0),
        (0, 0, 0, 143 + 32 * f),
    )
    end("l", w, L, 21)
    w = T + 172 + 19 * f
    path(
        (0, X),
        (55, X),
        (55, 650),
        (55 + T, 671),
        (55 + T, X),
        (w - 3, X),
        (w - 3, X - t),
        (55 + T, X - t),
        (55 + T, t + 65),
        (55 + T, t, w - 49, t),
        (w, t),
        (w, 0),
        (w - 66, 0),
        (55, 0, 55, 148 + 36 * f),
        (55, X - t),
        (0, X - t),
    )
    end("t", w, 18, 31)
    w = T + 178 + 11 * f
    path(
        (55, 0),
        (55, X - t),
        (0, X - t),
        (0, X),
        (55, X),
        (55, 576 - 31 * f),
        (55, 737, w - 61, 737),
        (w, 737),
        (w, 737 - t),
        (w - 36, 737 - t),
        (55 + T, 737 - t, 55 + T, 566 - 31 * f),
        (55 + T, X),
        (w - 15, X),
        (w - 15, X - t),
        (55 + T, X - t),
        (55 + T, 0),
    )
    end("f", w, 18, 10)
    w = 406 + 155 * f

    def kay(w, cap, h, v):
        k = cap * 0.266
        path(
            (0, 0),
            (0, h),
            (v, h),
            (v, k + v * 1.158),
            (w - 1.273 * v, cap),
            (w, cap),
            (v + 0.341 * (w - v), k + 0.341 * (cap - k)),
            (w, 0),
            (w - v * 1.19, 0),
            (v + 0.119 * (w - v), k + 0.119 * (cap - k)),
            (v, k),
            (v, 0),
        )

    kay(w, X, Y, T)
    end("k", w, L, 24)

    # V-shaped strokes preserve flat ends at every weight.
    def vee(w, u, v, base=0, tail=False):
        z = w * 0.5
        e = base + u
        q = base + v * 1.48
        if tail:
            path(
                (0, e),
                (v, e),
                (z + 5, q - 16),
                (w - 0.97 * v, e),
                (w, e),
                (z + 0.255 * v, -46),
                (z - 0.1 * v, -154, z - 0.48 * v, -201, 73, -201),
                (29, -201),
                (29, -201 + t),
                (58, -201 + t),
                (z - 0.66 * v, -201 + t, z - 0.55 * v, -92, z - 0.394 * v, -43),
                (z - 0.27 * v, 0),
                (z - 0.4 * v, 0),
            )
        else:
            path((0, e), (v, e), (z, q), (w - v, e), (w, e), (z + 0.584 * v, base), (z - 0.584 * v, base))

    w = 425 + 167 * f
    vee(w, X, T * 1.075)
    end("v", w, 16)
    vee(w, X, T * 1.075, tail=True)
    end("y", w, 16)

    def doublevee(w, h, v, m):
        x = w * 0.262
        path(
            (0, h),
            (v, h),
            (x, 1.55 * v),
            (w * 0.50 - 0.515 * v, m),
            (w * 0.50 + 0.515 * v, m),
            (w - x, 1.55 * v),
            (w - v, h),
            (w, h),
            (w - x + 0.598 * v, 0),
            (w - x - 0.60 * v, 0),
            (w * 0.5, m - 1.59 * v),
            (x + 0.60 * v, 0),
            (x - 0.598 * v, 0),
        )

    w = 624 + 227 * f
    doublevee(w, X, T * 0.978, X)
    end("w", w, 16)

    def cross(w, h, v):
        diag(v * 0.5, 0, w - v * 0.5, h, v)
        diag(w - v * 0.5, 0, v * 0.5, h, v)

    w = 406 + 151 * f
    cross(w, X, T * 1.147)
    end("x", w, 18)

    def zee(w, h, v):
        path(
            (0, h),
            (w, h),
            (w, h - v),
            (v * 1.31, v),
            (w, v),
            (w, 0),
            (0, 0),
            (0, v),
            (w - v * 1.31, h - v),
            (0, h - v),
        )

    w = 356 + 118 * f
    zee(w, X, t)
    end("z", w, 35)

    def ess(w, b, u, v, h):
        z = (u - b) * 0.5 + b
        r = (u - b) * 0.292
        l = 0.052 * w
        # Smooth diagonal spine tangent to upright bowls.
        m = 0.485 * h
        inner = l + v + 31 + 0.050 * w - 25 * f
        u1 = u - r
        b1 = b + r
        path(
            (w * 0.969, u - 0.109 * (u - b)),
            (0.86 * w, u - 0.031 * (u - b), w * 0.706, u, w * 0.513, u),
            (0.199 * w, u, l, u - 0.335 * r, l, u1),
            (
                l,
                u1 - 0.64 * (u1 - z + m),
                l + 0.110 * w,
                z - m + 0.111 * r,
                w * 0.349 - 0.039 * w * f,
                z - m + 0.09 * r,
            ),
            (w - inner, z - m - 0.05 * r),
            (w - v - 0.055 * w, z - m - 0.114 * r, w - v, b1 + 0.54 * (z - m - b1), w - v, b1),
            (w - v, b + h + 0.26 * (r - h), 0.734 * w, b + h, 0.464 * w, b + h),
            (0.30 * w, b + h, 0.173 * w, b + h + 0.104 * r, 0.112 * w - v * 0.12, b + h + 0.301 * r),
            (0, b + 0.126 * (u - b)),
            (0.133 * w, b + 0.040 * (u - b), 0.269 * w, b, 0.469 * w, b),
            (0.817 * w, b, w, b + 0.336 * r, w, b1),
            (
                w,
                b1 + 0.64 * (z + m - b1),
                w - 0.120 * w,
                z + m - 0.105 * r,
                w * 0.661 + 0.039 * w * f,
                z + m - 0.09 * r,
            ),
            (inner, z + m + 0.05 * r),
            (l + v + 0.051 * w, z + m + 0.114 * r, l + v, u1 - 0.54 * (u1 - z - m), l + v, u1),
            (l + v, u - h - 0.261 * (r - h), 0.31 * w, u - h, 0.511 * w, u - h),
            (0.66 * w, u - h, 0.795 * w, u - h - 0.128 * r, 0.87 * w + v * 0.04, u - h - 0.264 * r),
        )

    w = 372 + 120 * f
    ess(w, D, B, T * 0.94, t * 0.918)
    end("s", w, 33 - 5 * f)
    T *= 1.041
    t *= 1.057
    L += 6
    R += 6
    w = 485 + 131 * f
    ring(w, D, U, T, t, w * 0.463, 234 + 31 * f)
    end("O", w)
    ring(w, D, U, T, t, w * 0.463, 234 + 31 * f)
    slash(0.55 * w, 178, 0.933 * w, -83, t)
    end("Q", w)
    w = 464 + 138 * f
    C(w, U, D, T, t)
    end("C", w, R, 38)
    w = 490 + 142 * f
    C(w, U, D, T, t, bar=True)
    end("G", w, R)
    w = 456 + 139 * f
    ess(w, D, U, T * 0.97, t)
    end("S", w, 38)
    # D.
    w = 470 + 143 * f
    a = 222 + 36 * f
    x = w * 0.485
    path((0, 0), (0, H), (x, H), (w, H, w, H - a), (w, a), (w, 0, x, 0))
    path((T, t), (T, H - t), (x, H - t), (w - T, H - t, w - T, H - a), (w - T, a), (w - T, t, x, t), hole=True)
    end("D", w, L, R)
    w = 451 + 136 * f
    for ch in "PR":
        b = 277 - 31 * f
        a = 192 + 21 * f
        x = w * 0.526
        path((0, 0), (0, H), (x, H), (w, H, w, H - a), (w, b + a), (w, b, x, b), (T, b), (T, 0))
        path(
            (T, b + t),
            (T, H - t),
            (x - 6, H - t),
            (w - T, H - t, w - T, H - a),
            (w - T, b + a),
            (w - T, b + t, x - 6, b + t),
            hole=True,
        )
        if ch == "R":
            diag(w - 0.456 * T, 0, x - 4, b + 16, T * 1.16)
        end(ch, w, L, 21 if ch == "R" else 39)
    w = 451 + 140 * f
    a = 159 + 3 * f
    m = 367 + 4 * f
    x = 0.525 * w
    v = t * 0.93
    y = m + v * 0.52
    b = y - v
    path(
        (0, 0),
        (0, H),
        (x, H),
        (w - 18, H, w - 18, H - a),
        (w - 18, H - a - 18),
        (w - 18, m + 39, w - 0.26 * w, m + 6),
        (w, m - 24, w, a + 23),
        (w, a),
        (w, 0, x + 12, 0),
    )
    path(
        (T, y),
        (T, H - t),
        (x - 7, H - t),
        (w - T - 16, H - t, w - T - 16, H - a),
        (w - T - 16, y, x - 7, y),
        hole=True,
    )
    path((T, t), (T, b), (x + 1, b), (w - T, b, w - T, a + 39), (w - T, a), (w - T, t, x + 1, t), hole=True)
    end("B", w, L, R)
    w = 417 + 95 * f
    for ch in "EFL":
        box(0, 0, T, H)
        if ch != "L":
            box(T * 0.7, H - t, w, H)
            box(T * 0.7, 361 - t * 0.5, w - 43, 361 + t * 0.5)
        if ch != "F":
            box(T * 0.7, 0, w, t)
        end(ch, w, L, 27)
    w = 466 + 156 * f
    box(0, 0, T, H)
    box(w - T, 0, w, H)
    box(T * 0.7, 359 - t * 0.5, w - 0.7 * T, 359 + t * 0.5)
    end("H", w, L)
    w = T + 96 + 31 * f
    box((w - T) / 2, 0, (w + T) / 2, H)
    box(0, 0, w, t * 0.8)
    box(0, H - 0.8 * t, w, H)
    end("I", w, 46 - 12 * f)
    w = 377 + 100 * f
    a = 208 + 28 * f
    path(
        (w, H),
        (w, a),
        (w, D, w * 0.432, D),
        (0.184 * w, D, 0.068 * w, 44, 0, 115),
        (T * 0.817, 115 + t * 0.64),
        (0.282 * w, D + t + 25, 0.318 * w, D + t, 0.451 * w, D + t),
        (w - T, D + t, w - T, a),
        (w - T, H),
    )
    end("J", w, 17, L)
    w = 480 + 170 * f
    kay(w, H, H, T)
    end("K", w, L, 13)
    w = 494 + 166 * f
    v = T * 0.96
    path(
        (0, 0),
        (0, H),
        (T * 1.08, H),
        (w - v, 1.896 * T),
        (w - v, H),
        (w, H),
        (w, 0),
        (w - 1.078 * T, 0),
        (v, H - 1.896 * T),
        (v, 0),
    )
    end("N", w, L)
    w = 605 + 237 * f
    v = T * 0.93
    path(
        (0, 0),
        (0, H),
        (T * 1.13, H),
        (w * 0.5, 218 + 0.78 * T),
        (w - 1.13 * T, H),
        (w, H),
        (w, 0),
        (w - v, 0),
        (w - v, H - 1.79 * T),
        (w * 0.5 + 0.415 * T, 126 + 21 * f),
        (w * 0.5 - 0.415 * T, 126 + 21 * f),
        (v, H - 1.79 * T),
        (v, 0),
    )
    end("M", w, L)
    w = 473 + 139 * f
    x = w * 0.5
    a = 229 + 30 * f
    path(
        (0, H),
        (0, a),
        (0, 59, x * 0.30, D, x, D),
        (w - x * 0.30, D, w, 59, w, a),
        (w, H),
        (w - T, H),
        (w - T, a),
        (w - T, D + t + 0.283 * (a - t), x + 0.72 * (x - T), D + t, x, D + t),
        (x - 0.72 * (x - T), D + t, T, D + t + 0.283 * (a - t), T, a),
        (T, H),
    )
    end("U", w, L - 9)
    w = 535 + 164 * f
    x = w * 0.5
    v = T * 1.079
    path((0, 0), (x - 0.593 * T, H), (x + 0.593 * T, H), (w, 0), (w - v, 0), (x, H - 1.37 * T), (v, 0))
    p = 145 - 28 * f
    box(0.21 * w, p, 0.79 * w, p + 0.978 * t)
    end("A", w, 14)
    vee(w, H, T * 1.088)
    end("V", w, 12)
    w = 755 + 237 * f
    doublevee(w, H, T * 1.02, H)
    end("W", w, 16)
    w = 504 + 169 * f
    cross(w, H, T * 1.149)
    end("X", w, 15)
    x = w * 0.5
    v = T * 1.133
    path(
        (0, H),
        (v, H),
        (x, 259 + 0.85 * T),
        (w - v, H),
        (w, H),
        (x + T * 0.5, 282 - 25 * f),
        (x + T * 0.5, 0),
        (x - T * 0.5, 0),
        (x - T * 0.5, 282 - 25 * f),
    )
    end("Y", w, 9)
    w = 480 + 108 * f
    box(0, H - t, w, H)
    box((w - T) / 2, 0, (w + T) / 2, H)
    end("T", w, 15)
    w = 446 + 117 * f
    zee(w, H, t)
    end("Z", w, 38)
    # Tabular numerals.
    w = 415 + 101 * f
    r = 58 - 13 * f
    v = T * 0.959
    h = t * 0.956
    x = w * 0.5
    ring(w, D, U, v, h, w * 0.49, 204 + 24 * f)
    dot(x, 352, 49 + 16 * f)
    end("0", w, r)
    left = x - 0.318 * v
    path(
        (left, 0),
        (left, H - 1.17 * v),
        (left - 139 + 29 * f, H - 1.17 * v - 81),
        (left - 139 + 29 * f, H - 1.17 * v - 81 + h * 1.13),
        (left, H),
        (left + v, H),
        (left + v, 0),
    )
    box(58, 0, w - 20, h)
    end("1", w, r)
    path(
        (0, 0),
        (0, h),
        (w * 0.677, 394),
        (w - v, 445, w - v, 483, w - v, 524 - 11 * f),
        (w - v, U - h - 33, w - v - 25, U - h, x, U - h),
        (v + 29, U - h, v, U - h - 32, v, 506),
        (0, 522),
        (0, U - 64, 0.17 * w, U, x, U),
        (w * 0.846, U, w, U - 61, w, 527 - 15 * f),
        (w, 437, w - 30, 392, 0.805 * w, 344 - 16 * f),
        (v * 1.302, h),
        (w, h),
        (w, 0),
    )
    end("2", w, r)
    m = 369
    path(
        (11, H),
        (w - 12, H),
        (w - 12, H - h),
        (0.591 * w, m + h * 0.44),
        (w - 0.114 * w, m + h * 0.41, w, 325, w, 220),
        (w, 184),
        (w, 54, 0.832 * w, D, 0.479 * w, D),
        (0.179 * w, D, 33, 34, 0, 124),
        (0.86 * v, 124 + 0.53 * h),
        (0.27 * w, D + h + 37, 0.337 * w, D + h, x, D + h),
        (w - v, D + h, w - v, 190),
        (w - v, 218),
        (w - v, m - h * 0.498, 0.55 * w, m - h * 0.498),
        (0.306 * w, m - h * 0.498),
        (0.306 * w, m + 0.23 * h),
        (w - 1.448 * v, H - h),
        (11, H - h),
    )
    end("3", w, r)
    l = w - v - 51
    box(l, 0, w - 51, 431)
    path(
        (-20, 148),
        (-20, 148 + h),
        (0.504 * w, H),
        (0.504 * w + 1.058 * v, H),
        (-20 + 1.117 * v, 148 + h),
        (w + 19, 148 + h),
        (w + 19, 148),
    )
    end("4", w, r)
    path(
        (24, H),
        (w - 6, H),
        (w - 6, H - h),
        (19 + v, H - h),
        (v + 8, 405),
        (0.39 * w, 439, 0.482 * w, 457, 0.606 * w, 457),
        (0.859 * w, 457, w, 389, w, 266),
        (w, 196),
        (w, 57, 0.83 * w, D, 0.46 * w, D),
        (0.196 * w, D, 31, 33, 0, 123),
        (0.839 * v, 123 + h * 0.493),
        (0.259 * w, D + h + 29, 0.334 * w, D + h, 0.493 * w, D + h),
        (w - v, D + h, w - v, 197),
        (w - v, 259),
        (w - v, 457 - h, 0.539 * w, 457 - h),
        (0.426 * w, 457 - h, 0.323 * w, 433 - h, v, 400 - h),
        (11, 399 - h + 9),
    )
    end("5", w, r)
    for ch in "69":
        path(
            (w - 17, 653),
            (0.804 * w, U - 0.027 * H, 0.67 * w, U, x, U),
            (0.162 * w, U, 0, U - 69, 0, 483),
            (0, 191),
            (0, 50, 0.171 * w, D, x, D),
            (0.83 * w, D, w, 54, w, 197),
            (w, 250),
            (w, 386, 0.838 * w, 449, 0.566 * w, 449),
            (0.417 * w, 449, v + 29, 421, v, 383),
            (v, 474),
            (v, U - h - 38, 0.297 * w, U - h, 0.528 * w, U - h),
            (0.674 * w, U - h, 0.736 * w, U - h - 12, w - 17 - 0.489 * v, 653 - 0.86 * h),
        )
        rr(v, D + h, w - v, 449 - h, x - v, 129 - 0.405 * h, True)
        if ch == "9":
            mirror(w, H)
        end(ch, w, r)
    path(
        (-7, H),
        (w + 6, H),
        (w + 6, H - h),
        (w * 0.42 + 0.288 * v, 0),
        (w * 0.42 - 0.81 * v, 0),
        (w + 6 - 1.061 * v, H - h),
        (-7, H - h),
    )
    end("7", w, r)
    m = 368
    c = 0.211 * w
    path(
        (c, m),
        (0.086 * w, m + 26, 16, m + 70, 16, U - 174),
        (16, U - 58, 0.197 * w, U, x, U),
        (0.803 * w, U, w - 16, U - 58, w - 16, U - 174),
        (w - 16, m + 70, w - 0.086 * w, m + 26, w - c, m),
        (w - 0.074 * w, m - 22, w, m - 72, w, 188),
        (w, 50, 0.825 * w, D, x, D),
        (0.175 * w, D, 0, 50, 0, 188),
        (0, m - 72, 0.074 * w, m - 22, c, m),
    )
    rr(v + 13, m + 0.439 * h, w - v - 13, U - h, x - v - 13, 111 - 0.35 * h, True)
    rr(v, D + h, w - v, m - 0.449 * h, x - v, 111 - 0.35 * h, True)
    end("8", w, r)
    # Signs and punctuation.
    u = T * 0.834 + 32
    for ch in ".,:;":
        if ch in ":;":
            dot(u * 0.5, X - u * 0.52, u)
        if ch in ",;":
            path((0, u), (u, u), (u, 1), (0.403 * u, -103), (-0.166 * u, -103), (0.287 * u, 1), (0, 1))
        else:
            dot(u * 0.5, u * 0.5, u)
        end(ch, u, 56 - 10 * f)
    for ch in "'\"‘’“”`":
        q = T * 0.765 + 15
        count = 2 if ch in '"“”' else 1
        for k in range(count):
            a = k * (q + 41)
            if ch in "'\"":
                path((a, H), (a + q, H), (a + q * 0.88, H - 201), (a + q * 0.12, H - 201))
            else:
                path(
                    (a, H),
                    (a + q, H),
                    (a + q, H - 101),
                    (a + q * 0.34, H - 219),
                    (a - q * 0.21, H - 219),
                    (a + q * 0.28, H - 101),
                    (a, H - 101),
                )
        if ch in "‘“`":
            mirror((q + 41) * count - 41, H * 2 - 219)
        end(ch, (q + 41) * count - 41, 46 - 9 * f)
    for ch, w in [
        ("-", 275 + 42 * f),
        ("‑", 275 + 42 * f),
        ("‐", 275 + 42 * f),
        ("–", 480),
        ("—", 877),
        ("−", 424),
        ("_", 456),
    ]:
        box(0, 306 - 0.47 * t, w, 306 + 0.47 * t) if ch != "_" else box(0, -126, w, -126 + t * 0.82)
        end(ch, w, 54 if ch != "_" else 16)
    for ch in "·•":
        w = u if ch == "·" else u + 72
        rr(0, 291 - 0.5 * w, w, 291 + 0.5 * w, w * (0.23 if ch == "·" else 0.49))
        end(ch, w, 79)
    for k in range(3):
        dot(u * 0.5 + (u + 86) * k, u * 0.5, u)
    end("…", 3 * u + 172, 51)
    dot(u * 0.5, u * 0.5, u)
    path((0, H), (u, H), (0.868 * u, u + 75), (0.132 * u, u + 75))
    end("!", u, 56)
    w = 381 + 116 * f
    x = w * 0.5
    v = T * 0.93
    h = t * 0.963
    path(
        (0, 525),
        (0, U, x, U),
        (w, U, w, 532),
        (w, 437 + 22 * f, w - 45, 385 + 22 * f, w * 0.704, 353 + 22 * f),
        (x + 0.50 * v, 303 + 30 * f, x + 0.50 * v, 272 + 37 * f, x + 0.50 * v, u + 65),
        (x - 0.50 * v, u + 65),
        (x - 0.50 * v, 295 + 39 * f, x - 0.50 * v, 347 + 36 * f, 0.474 * w, 389 + 23 * f),
        (w - v, 471, w - v, 483, w - v, 530),
        (w - v, U - h, x, U - h),
        (v, U - h, v, 502),
    )
    dot(x, u * 0.5, u)
    end("?", w, 30, 45)
    w = 416 + 43 * f
    q = w * 0.5
    for ch in "+=":
        if ch == "+":
            box(q - 0.5 * h, 306 - q, q + 0.5 * h, 306 + q)
            box(0, 306 - 0.5 * h, w, 306 + 0.5 * h)
        else:
            for d in [-91, 91]:
                box(0, 306 + d - 0.435 * h, w, 306 + d + 0.435 * h)
        end(ch, w, 59)
    for ch in "<>":
        path(
            (w, 550),
            (0, 306 + 0.486 * h),
            (0, 306 - 0.486 * h),
            (w, 62),
            (w, 62 + 1.147 * h),
            (1.276 * h, 306),
            (w, 550 - 1.147 * h),
        )
        if ch == ">":
            mirror(w)
        end(ch, w, 65)
    for ch in "×*":
        if ch == "×":
            slash(49, 147, w - 49, 465, h)
            slash(49, 465, w - 49, 147, h)
            end(ch, w, 35)
        else:
            v = t * 0.73
            box(141 - v / 2, 395, 141 + v / 2, 717)
            slash(5, 477, 277, 635, v)
            slash(5, 635, 277, 477, v)
            end(ch, 282, 50)
    w = 291 + 63 * f
    v = t * 0.94
    for ch in "/\\":
        diag(v * 0.5, -124, w - v * 0.5, 742, v)
        if ch != "/":
            mirror(w)
        end(ch, w, 26)
    box(0, -131, t * 0.91, 742)
    end("|", t * 0.91, 79)
    w = 297 + 30 * f
    for ch in "^~":
        if ch == "^":
            path(
                (0, 401),
                (0.50 * w - t * 0.418, H),
                (0.5 * w + t * 0.418, H),
                (w, 401),
                (w - t * 0.968, 401),
                (0.5 * w, H - t * 1.14),
                (0.968 * t, 401),
            )
            end(ch, w, 48)
        else:
            path(
                (0, 356),
                (76, 432, 144, 414, 218, 377),
                (294, 339, 350, 336, 407, 406),
                (407, 406 - t),
                (350, 336 - t, 294, 339 - t, 218, 377 - t),
                (144, 414 - t, 76, 432 - t, 0, 356 - t),
            )
            end(ch, 407, 64)
    for ch in "()[]{}":
        v = t * 0.93
        w = 208 + 59 * f
        if ch in "()":
            path(
                (w, 775),
                (v, 600, v, 327),
                (v, 51, w, -135),
                (w - v * 1.22, -135),
                (0, -19, 0, 119, 0, 327),
                (0, 519, 0, 664, w - v * 1.22, 775),
            )
        elif ch in "[]":
            path(
                (w, 775),
                (0, 775),
                (0, -135),
                (w, -135),
                (w, -135 + v),
                (v, -135 + v),
                (v, 775 - v),
                (w, 775 - v),
            )
        else:
            w += 39
            path(
                (w, 775),
                (55, 775, 55, 625),
                (55, 402),
                (55, 351, -14, 351),
                (-14, 351 - v),
                (55, 351 - v, 55, 290 - v),
                (55, 16),
                (55, -135, w, -135),
                (w, -135 + v),
                (55 + v, -135 + v, 55 + v, 16 + v),
                (55 + v, 279 - v),
                (55 + v, 316 - v * 0.5, 45 + v * 0.5, 351 - v * 0.5),
                (55 + v, 371, 55 + v, 417),
                (55 + v, 625 - v),
                (55 + v, 775 - v, w, 775 - v),
            )
        if ch in ")]}":
            mirror(w)
        end(ch, w, 49)
    w = 493 + 100 * f
    v = 0.813 * t
    for k in [0, w * 0.421]:
        d = k + v * 0.5 + 48
        diag(d, 0, d + 93, H, v)
    for k in [157, 427]:
        box(0, k, w, k + v)
    end("#", w, 33)
    w = 660 + 107 * f
    v = t * 0.717
    h = 263 + 31 * f
    r = 110 + 28 * f
    for i in [0, 1]:
        a = i * (w - 2 * r)
        b = (1 - i) * (U - h) + D * i
        rr(a, b, a + 2 * r, b + h, 0.964 * r, 0.419 * h)
        rr(a + v, b + v, a + 2 * r - v, b + h - v, 0.94 * (r - v), 0.401 * (h - 2 * v), True)
    diag(117, 0, w - 117, H, v * 1.18)
    end("%", w, 37)
    w = 460 + 130 * f
    ess(w, D, U, T * 0.94, t * 0.941)
    box(w * 0.5 - t * 0.29, -98, w * 0.5 + t * 0.29, 798)
    end("$", w, 41)
    # Ampersand. Separate counters avoid a tangled path at the two joins.
    w = 511 + 133 * f
    v = 0.92 * T
    h = t * 0.95
    foot = w - 1.248 * v
    low = 376 + 44 * f
    waist = 113 + 23 * f
    neck = 231 + 92 * f
    path(
        (w, 0),
        (foot, 0),
        (low, 53 - 25 * f),
        (low - 42, 8, 0.56 * w, D, 0.41 * w, D),
        (0.148 * w, D, 0, 51, 0, 187),
        (0, 277, 0.098 * w, 333, waist, 381),
        (0.125 * w, 443, 0.071 * w, 499, 0.071 * w, 561),
        (0.071 * w, 662, 0.206 * w, U, 0.422 * w, U),
        (0.644 * w, U, 0.762 * w, 660, 0.762 * w, 565),
        (0.762 * w, 471, 0.621 * w, 418 + 16 * f, neck, 359 + 16 * f),
        (371 + 94 * f, 178 + 33 * f),
        (0.774 * w - 8, 214 + 18 * f, 0.774 * w, 269, 0.774 * w, 323),
        (0.774 * w + v * 0.873, 323),
        (0.774 * w + v * 0.873, 235, 443 + 162 * f, 169, 422 + 132 * f, 114 - 7 * f),
    )
    path(
        (178 + 83 * f, 428 + 21 * f),
        (273 + 66 * f, 488, 0.762 * w - v, 504, 0.762 * w - v, 562),
        (0.762 * w - v, U - 0.9 * h, 0.421 * w, U - 0.9 * h),
        (0.071 * w + v, U - 0.9 * h, 0.071 * w + v, 558),
        (0.071 * w + v, 516, 134 + 81 * f, 487, 178 + 83 * f, 428 + 21 * f),
        hole=True,
    )
    path(
        (164 + 38 * f, 318 - 19 * f),
        (v + 23, 274, v, 243, v, 190),
        (v, D + h + 38, 0.297 * w, D + h, 0.421 * w, D + h),
        (278 + 34 * f, D + h, 307 + 20 * f, 82 + 53 * f, 331 + 18 * f, 108 + 47 * f),
        hole=True,
    )
    end("&", w, 40)
    w = 751 + 144 * f
    v = 0.729 * t
    x = w * 0.5
    path(
        (0.685 * w, -51),
        (0.60 * w, -80, 0.542 * w, -92, x, -92),
        (0.182 * w, -92, 0, 18, 0, 316),
        (0, 612, 0.167 * w, U, x, U),
        (0.825 * w, U, w, 632, w, 354),
        (w, 151, 0.929 * w, 81, 0.774 * w, 81),
        (0.667 * w, 81, 0.611 * w, 106, 0.611 * w, 184),
        (0.611 * w, 516),
        (0.611 * w + v, 516),
        (0.611 * w + v, 204),
        (0.611 * w + v, 81 + v, 0.79 * w, 81 + v),
        (w - v, 81 + v, w - v, 345),
        (w - v, 567, w - v - 64, U - v, x, U - v),
        (v + 53, U - v, v, 556, v, 307),
        (v, 43, v + 79, -92 + v, x, -92 + v),
        (0.551 * w, -92 + v, 0.614 * w, -79 + v, 0.685 * w, -46 + v),
    )
    rr(0.232 * w, 81, 0.611 * w + v, 526, 0.151 * w, 157)
    rr(0.232 * w + v, 81 + v, 0.611 * w, 526 - v, 0.15 * w - v * 0.73, 157 - v * 0.82, True)
    end("@", w, 42)
    # Additional marks.
    for ch in "©®":
        r = 356 if ch == "©" else 190
        v = t * 0.439 if ch == "©" else 27 + 0.121 * t
        rr(0, H - 2 * r, 2 * r, H, r, r)
        rr(v, H - 2 * r + v, 2 * r - v, H - v, r - v, r - v, True)
        g = glyphs["C" if ch == "©" else "R"]
        start = 0
        sc = r / 646
        mid = 0.5 * (min(x for x, y in g.coordinates) + max(x for x, y in g.coordinates))
        for pt in g.endPtsOfContours:
            shapes.append(
                [
                    (r + (x - mid) * sc, H - r + (y - 352) * sc, g.flags[j] & 1)
                    for j, (x, y) in enumerate(g.coordinates[start : pt + 1], start)
                ]
            )
            start = pt + 1
        end(ch, r * 2, 42)
    r = 124 + 36 * f
    v = 53 + 22 * f
    rr(0, H - 2 * r, 2 * r, H, r, r)
    rr(v, H - 2 * r + v, 2 * r - v, H - v, r - v, r - v, True)
    end("°", r * 2, 42)
    for ch in "→←":
        w = 642
        path(
            (0, 312 + v * 0.5),
            (w - 1.94 * v, 312 + v * 0.5),
            (w - 251, 530),
            (w - 251 + 0.75 * v, 530 + 0.75 * v),
            (w + 16, 312),
            (w - 251 + 0.75 * v, 94 - 0.75 * v),
            (w - 251, 94),
            (w - 1.94 * v, 312 - v * 0.5),
            (0, 312 - v * 0.5),
        )
        if ch == "←":
            mirror(w)
        end(ch, w, 59)
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cm)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=955, descent=-245)
    fb.setupNameTable(
        {
            "familyName": "JMW Relay",
            "styleName": labels[weight],
            "uniqueFontIdentifier": "JMW Relay " + str(weight) + " 1.000",
            "fullName": "JMW Relay " + labels[weight],
            "psName": "JMWRelay-" + labels[weight],
            "version": "Version 1.000",
        }
    )
    fb.setupOS2(
        version=4,
        achVendID="JMW ",
        fsType=0,
        sTypoAscender=955,
        sTypoDescender=-245,
        usWinAscent=990,
        usWinDescent=260,
        sCapHeight=H,
        sxHeight=round(X),
        usWeightClass=weight,
        fsSelection=192 if weight == 400 else 128,
    )
    fb.font["head"].fontRevision = 1.0
    fb.setupPost()
    fb.setupMaxp()
    return fb.font


def masters():
    """Convert corresponding curves together, preserving the interpolation topology."""
    weights = [300, 400, 900]
    records = []
    for weight in weights:
        curves = []

        def record(points, curves=curves):
            curves.append(points)
            return points

        draw(weight, record)
        records.append(curves)
    compatible = [curves_to_quadratic(curves, [0.65] * len(weights)) for curves in zip(*records, strict=True)]
    for weight, curves in zip(weights, zip(*compatible), strict=True):
        stream = iter(curves)
        yield weight, draw(weight, lambda _, stream=stream: next(stream))
