"""Optical corrections for headings and navigation, including accented forms."""

import unicodedata


def kerning(font):
    pairs = [
        ("VY", ".,", -42),
        ("VW", "A", -48),
        ("A", "VW", -48),
        ("A", "YT", -61),
        ("A", "vwyt", -19),
        ("F", "A", -39),
        ("P", "A", -44),
        ("FP", ".,", -60),
        ("F", "aoe", -22),
        ("T", "A", -63),
        ("T", "aecdgosq", -50),
        ("T", "u", -37),
        ("T", "mnprvwyxz", -26),
        ("T", ".,", -55),
        ("T", "-", -42),
        ("Y", "A", -64),
        ("Y", "aegcoqds", -44),
        ("Y", "umrn", -28),
        ("V", "aeogcdq", -29),
        ("V", "us", -15),
        ("W", "u", -7),
        ("L", "TY", -61),
        ("L", "VW", -44),
        ("L", "vwy", -31),
        ("R", "Y", -12),
        ("KX", "CGOQ", -17),
        ("K", "eoc", -15),
        ("r", ".,", -40),
        ("P", "eao", -13),
        ("r", "tvyw", 25),
        ("f", "ti", 14),
        ("f", ".,", -26),
        ("t", ".,", -16),
        ("t", "eoc", -13),
        ("yvw", ".,", -36),
        ("l", "t", 13),
        ("k", "eoc", -11),
        ("ra", "j", 10),
        ("J", "a", -9),
        ("ae", "vwxy", -6),
        ("c", "t", 7),
        ("VY", "-", -32),
        ("I", "'’", 16),
        ("A", "'’", -40),
        ("A", ".,", 42),
        ("KTVWXYf`", "TVWXY", 34),
        ("R", "AXx", 36),
        ("q()[]{}gjQ_|\\", "j", 79),
        (";,", "j", 20),
        ("vwx", "vwxy", 22),
        ("f", "*", 14),
        ("rf", "f", 19),
        ("xt", "t", 18),
        ("t", "f", 10),
        ("l", "s", 8),
        ("t", "wy", 11),
        ("L", "A", 24),
        ("E", "x", 18),
        ("I", "Y", 16),
        ("r", "eocgdaq", -6),
        ("r", "-", -15),
        ("M", "-", -8),
        ("-", "W", -37),
        ("W", "aegcoqds", -28),
        ("W", ".,", -69),
        ("T", "J", -44),
        ("M", "i", -9),
        ("F", "u", -12),
        ("W", "I", 11),
        ("r", "?", 10),
    ]
    groups = {}
    for code, glyph in sorted(font.getBestCmap().items()):
        char = chr(code)
        base = unicodedata.normalize("NFD", char)[0]
        groups.setdefault(base, []).append(glyph)

    def group(chars):
        return "[" + " ".join(dict.fromkeys(g for c in chars for g in groups[c])) + "]"

    return (
        "feature kern {\n"
        + "".join(f"  pos {group(left)} {group(right)} {amount};\n" for left, right, amount in pairs)
        + "} kern;\n"
    )
