# JMW Relay

Relay is the portfolio’s upright variable sans. The compact, rounded rectangles in the bowls keep long project names short. Diagonal cuts open the ends of the c and e, and the low tail on the g leaves space under the line. The navigation moves between Light, Medium and Black as the pointer and current page change.

The family covers 477 Unicode characters, including printable ASCII, Latin-1, Latin Extended-A, Māori macrons, combining marks, tabular figures, fractions, arrows and engineering symbols. The weight axis runs continuously from 300 to 900 with seven named styles. There is no italic axis.

## Files

| Output | Use |
| --- | --- |
| [JMWRelay.ttf](JMWRelay.ttf) | Install this variable font in design applications. It opens at Regular (400). |
| [JMWRelay.woff2](../../src/lib/assets/fonts/JMWRelay.woff2) | One self-hosted variable font covers every weight and character on the web. Use CSS `font-weight` to select a weight. |
| [JMWRelay-ExtraBold.ttf](../../src/lib/server/ogimage/assets/JMWRelay-ExtraBold.ttf) | Static 800 instance for the project image renderer. |

## Rebuild and test

The site uses the built files directly. Only font development needs Python and [uv](https://docs.astral.sh/uv/). Run these commands from the project root.

```sh
uv run --script design/relay/generate.py
uv run --script design/relay/check.py
pnpm build
uv run --script design/relay/check.py --site
```

The check runs OpenType Sanitizer and tests interpolation, kerning, figures and decomposed accents with HarfBuzz. The site check verifies heading and navigation coverage and resolves each preload to the exact web font in the Cloudflare output. Check any dynamically rendered routes separately in the running app.

## Drawing and delivery

[draw.py](draw.py) draws the base outlines in a 1,000-unit em and converts corresponding curves together to keep every master compatible. [latin.py](latin.py) builds accented letters and mark anchors, [symbols.py](symbols.py) adds symbols, and [kern.py](kern.py) groups related letters for pair spacing. No source fonts are required.

[generate.py](generate.py) builds the desktop font from Light, Regular and Black. The web file interpolates directly from Light to Black to eliminate a second set of variation deltas. It retains the complete character set and layout features. Its internal default is 300. CSS normal selects 400.

The app stylesheet and the SvelteKit preload hook refer to the same asset. Keep the hook path in sync if the file moves. Vite fingerprints the URL for long-lived caching. Locally available fallback faces use width and vertical metric adjustments to limit movement during a cold load.

## Delivery measurements

The development build used Work Sans 6.0.1 as the baseline for the timings below. The prior version on main used Work Sans 5.3.0, with a 50,316-byte Latin file. Relay reduces that download by 65.3%.

The first pass packed the variable outlines and metrics into one WOFF2. The second refined the outlines, made layout table packing deterministic, added the preload and adjusted fallback metrics.

| About page | Font bytes | Desktop response end | Mobile response end |
| --- | ---: | ---: | ---: |
| Work Sans Latin | 55,592 | 572 ms | 572 ms |
| Relay, first pass | 17,680 | 451 ms | 445 ms |
| Relay, second pass | 17,440 | 236 ms | 233 ms |

Response end measures navigation start to the last font byte. These are local Chromium medians with a cold cache, 4 Mbit/s download, 70 ms latency and reduced motion. The test served the built About page with compressed HTML, CSS and JavaScript and blocked media and external requests. It rotated the three builds over nine runs at 1440 px and seven at 390 px. The final build had zero median layout shift at both widths and transferred zero font bytes on a cached revisit. Live timings will vary.
