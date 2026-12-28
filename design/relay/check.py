# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.69.1", "brotli==1.2.1", "uharfbuzz==0.57.0", "opentype-sanitizer==9.2.0"]
# ///
"""Validate the three Relay builds, optionally against prerendered pages."""

import argparse
import unicodedata
from html.parser import HTMLParser
from io import BytesIO

import ots
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from generate import CARDS, HERE, WEB

DESKTOP = HERE / "JMWRelay.ttf"
WEBFONT = WEB / "JMWRelay.woff2"
CARD = CARDS / "JMWRelay-ExtraBold.ttf"


def shape(font, text):
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer)
    assert all(g.codepoint for g in buffer.glyph_infos), f"Missing glyph in {text!r}"
    return [
        (g.codepoint, p.x_advance, p.x_offset, p.y_offset)
        for g, p in zip(buffer.glyph_infos, buffer.glyph_positions, strict=True)
    ]


def check_font(path, characters):
    ots.sanitize(str(path), check=True)
    font = TTFont(path)
    assert set(font.getBestCmap()) == characters, path
    if path == CARD:
        assert "fvar" not in font and font["OS/2"].usWeightClass == 800
        weights = [800]
    else:
        (axis,) = font["fvar"].axes
        assert (axis.axisTag, axis.minValue, axis.maxValue) == ("wght", 300, 900)
        assert [i.coordinates["wght"] for i in font["fvar"].instances] == list(range(300, 901, 100))
        weights = [300, 400, 537, 700, 800, 900]

    # HarfBuzz expects an uncompressed sfnt.
    data = BytesIO()
    font.flavor = None
    font.save(data)
    face = hb.Font(hb.Face(data.getvalue()))
    widths = set()
    for weight in weights:
        face.set_variations({"wght": weight})
        sample = "Kia ora, Tāmaki Makaurau. Māori · 47 kΩ · HorseBot™"
        assert shape(face, sample) == shape(face, unicodedata.normalize("NFD", sample))
        assert shape(face, "AV")[0][1] < shape(face, "A")[0][1]
        digits = {g[1] for g in shape(face, "0123456789")}
        assert len(digits) == 1
        widths.add(sum(g[1] for g in shape(face, sample)))
    assert len(widths) == len(weights), f"Weight axis does not interpolate in {path.name}"
    print(f"{path.name} passed at {len(weights)} weights")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.preloads = []
        self.text = ""
        self.collecting = False

    def handle_starttag(self, tag, attrs):
        if tag in ("nav", "h1", "h2", "h3", "h4", "h5", "h6"):
            self.collecting = True
        if tag == "link" and dict(attrs).get("as") == "font":
            self.preloads.append(dict(attrs))

    def handle_endtag(self, tag):
        if tag in ("nav", "h1", "h2", "h3", "h4", "h5", "h6"):
            self.collecting = False

    def handle_data(self, data):
        if self.collecting:
            self.text += data


def check_site(characters):
    root = HERE.parents[1] / ".svelte-kit/cloudflare"
    assert (root / "index.html").is_file(), "Run pnpm build before --site"
    (asset,) = (root / "_app/immutable/assets").glob("JMWRelay.*.woff2")
    assert asset.read_bytes() == WEBFONT.read_bytes(), "Stale web font in build"
    count = 0
    for path in root.rglob("*.html"):
        page = Page()
        page.feed(path.read_text(encoding="utf-8"))
        if not page.text.strip():
            assert not page.preloads, path
            continue
        missing = {c for c in page.text if not c.isspace() and ord(c) not in characters}
        assert not missing, (path, missing)
        assert len(page.preloads) == 1, path
        link = page.preloads[0]
        assert link["rel"] == "preload" and "crossorigin" in link, path
        assert (path.parent / link["href"]).resolve() == asset, path
        count += 1
    assert count > 0
    print(f"Checked heading and navigation coverage and asset preloads on {count} pages")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", action="store_true", help="also validate the Cloudflare build")
    args = parser.parse_args()
    characters = set(TTFont(DESKTOP).getBestCmap())
    assert set(range(32, 127)) | set(range(160, 384)) <= characters
    for path in (DESKTOP, WEBFONT, CARD):
        check_font(path, characters)
    if args.site:
        check_site(characters)
