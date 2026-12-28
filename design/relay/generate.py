# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.69.1", "brotli==1.2.1"]
# ///
"""Build the desktop, web and social card fonts from the same drawings."""

from pathlib import Path

from draw import labels, masters
from fontTools import subset
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.otlLib.builder import buildStatTable
from fontTools.ttLib.tables.otBase import USE_HARFBUZZ_REPACKER
from fontTools.ttLib.woff2 import WOFF2FlavorData
from fontTools.varLib import build
from fontTools.varLib.instancer import instantiateVariableFont
from kern import kerning
from latin import add_latin, mark_features
from symbols import add_symbols

HERE = Path(__file__).resolve().parent
LIB = HERE.parents[1] / "src/lib"
WEB = LIB / "assets/fonts"
CARDS = LIB / "server/ogimage/assets"


def variable_font(default=400):
    design = DesignSpaceDocument()
    design.addAxisDescriptor(name="Weight", tag="wght", minimum=300, default=default, maximum=900)
    for weight, master in masters():
        if weight == 400 and default != 400:
            continue
        add_latin(master)
        add_symbols(master)
        features = "languagesystem DFLT dflt; languagesystem latn dflt;\n"
        features += kerning(master) + mark_features(master)
        addOpenTypeFeaturesFromString(master, features)
        master["OS/2"].recalcUnicodeRanges(master)
        master["OS/2"].recalcCodePageRanges(master)
        master["OS/2"].recalcAvgCharWidth(master)
        source = design.addSourceDescriptor(
            name=labels[weight], familyName="JMW Relay", styleName=labels[weight], location={"Weight": weight}
        )
        source.font = master
    values = []
    for weight, style in labels.items():
        design.addInstanceDescriptor(
            location={"Weight": weight},
            familyName="JMW Relay",
            styleName=style,
            postScriptFontName="JMWRelay-" + style,
        )
        values.append(
            dict(name=style, value=weight, **({"flags": 2, "linkedValue": 700} if weight == 400 else {}))
        )
    font = build(design)[0]
    buildStatTable(font, [{"tag": "wght", "name": "Weight", "values": values}])
    font.recalcTimestamp = False
    font["head"].created = font["head"].modified = 3881260800
    return font


def save(font, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Keep table order and file hashes stable even when uharfbuzz is installed.
    font.cfg[USE_HARFBUZZ_REPACKER] = False
    font.flavor = "woff2" if destination.suffix == ".woff2" else None
    font.save(destination)
    print(f"{destination.name}: {len(font.getBestCmap())} characters, {destination.stat().st_size:,} bytes")


def main():
    font = variable_font()
    save(font, HERE / "JMWRelay.ttf")
    card = instantiateVariableFont(font, {"wght": 800}, updateFontNames=True)
    save(card, CARDS / "JMWRelay-ExtraBold.ttf")
    # Use the light end as the web base. One set of deltas then spans
    # the whole axis. The desktop font still opens at Regular in editors.
    web = variable_font(default=300)
    options = subset.Options()
    options.layout_features = ["*"]
    pack = subset.Subsetter(options)
    pack.populate(unicodes=web.getBestCmap())
    pack.subset(web)
    web.flavorData = WOFF2FlavorData(transformedTables=["glyf", "loca", "hmtx"])
    save(web, WEB / "JMWRelay.woff2")


if __name__ == "__main__":
    main()
