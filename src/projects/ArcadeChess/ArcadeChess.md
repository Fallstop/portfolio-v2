---
date: "2026-07-27"
title: "Arcade Chess"
subtitle: "A modular chessboard for the ECSE Design Competition."
description: "A modular chessboard with 64 Hall sensors and 320 hand-soldered LEDs."
highlight: true
tags: ["Hardware", "Software", "Rust", "C/C++", "Svelte", "TypeScript", "Chess", "UoA"]
authors:
  - Jasper M-W
collaborators:
  - Jasper M-W
  - Taine Reader
  - Parmjot Singh
  - Arushi Gupta
---

<script>
    import { FileText, Image } from "@lucide/svelte";
    import Assembly from "./Assembly.svelte";
    import Quadrant from "./Quadrant.svelte";
    import Signals from "./Signals.svelte";
    import Positions from "./Positions.svelte";
    import HorizontalContainer from "$md/HorizontalContainer.svelte";
    import MarkdownLink from "$md/MarkdownLink.svelte";
    import schematic from "./TeamTwo_ArcadeChess.pdf?url";
    import poster from "./poster.webp";
</script>

<MarkdownLink href="https://github.com/questionable-innovations/arcade-chess">GitHub</MarkdownLink>
<MarkdownLink href={schematic} icon={FileText}>Schematics (PDF)</MarkdownLink>
<MarkdownLink href={poster} icon={Image}>Competition poster</MarkdownLink>
<MarkdownLink href="/projects/PrecedentChess" openInNewTab={false}>Precedent Chess</MarkdownLink>
<MarkdownLink href="https://fallstop.itch.io/entangled-chess">KiwiJam entry</MarkdownLink>

For the University of Auckland's 2026 ECSE Design Competition, the theme was **Arcade**. Rather than building a single-purpose chess appliance, we wanted a physical, illuminated chessboard we could keep writing new games and variants for.

The software side moved suspiciously fast. One evening in June we dreamed up our first game, [Precedent Chess](/projects/PrecedentChess): pick up a piece and the board lights up every square anyone has ever moved it to from that exact position in a real game. Eighteen minutes after pitching the idea in Discord, we had a playable browser prototype loaded with three years of Lichess games (it has since grown to roughly 486 million).

Building a physical chessboard that could actually play it took a little longer.

To support arbitrary chess variants, every square had to sense pieces and light up independently. We put magnets in the base of the pieces and placed a Hall-effect sensor surrounded by four RGB LEDs under each square. A laser-cut wooden grid sits between the PCBs and the acrylic top, isolating each square's light and giving the LEDs enough room to diffuse evenly before hitting the surface.

<Assembly />

## A quarter of a chessboard

Designing a single PCB big enough for 64 squares would have been expensive and awkward to work with, so we cheated and designed a quarter of a chessboard instead. Taine laid out a single smart square and Parmjot routed sixteen of them onto a two-layer 200 mm board. We ordered four identical copies and rotated each one 90° around the centre; the short LED strips along each PCB's outer edges line up to form continuous light bars around the outside of the board.

<Quadrant />

Each quadrant is managed by an ATmega328PB, which gave us an immediate pin problem: sixteen analogue Hall sensors to read, and nowhere near sixteen ADC inputs. Two eight-way analogue multiplexers and a dual op-amp solved that, letting the microcontroller select, amplify and sample pairs of squares in turn.

<figure>

![Arcade Chess schematics](./TeamTwo_ArcadeChess.pdf)

<figcaption>
    The 4×4 grid on <a href={schematic + "#page=2"} target="_blank">sheet 2</a> is one quadrant.
    Each green box is an instance of the single-square circuit on <a href={schematic + "#page=3"} target="_blank">sheet 3</a>.
</figcaption>
</figure>

Only one of the four boards gets an ESP32 populated. It acts as the bus master, polling all four ATmegas over a shared serial link, rotating each quadrant's readings back into standard board coordinates and streaming the live state over Wi-Fi to our Rust server. That modular split turned out to be a lifesaver during bring-up: we could unplug three quarters of the board and keep debugging a single quadrant live in the browser.

<Signals />

Driving 80 addressable LEDs per quadrant came with a classic AVR timing catch. Pushing out the WS2812 data stream meant [disabling interrupts](https://github.com/questionable-innovations/arcade-chess/blob/main/firmware-atmega/src/lighting.cpp#L74), leaving each ATmega completely deaf to serial traffic for about 2.4 ms. To stop packets colliding with LED refreshes, the ESP32 schedules the whole bus: twenty-five times a second it tells all four quadrants to update their lights at once, then stays quiet for 4 ms while they finish.

Each quadrant also breaks that same serial bus out to an expansion socket for plug-in modules. Arushi prototyped a two-sided chess clock that could double as a game selector.

### Figuring out what you just captured

To a Hall sensor, a queen looks much the same as a pawn. Fortunately the server tracks where every piece started, so when a move happens it can [try every legal move](https://github.com/questionable-innovations/arcade-chess/blob/main/server/src/game/infer.rs) and see which one matches the squares that are currently occupied.

The snag is captures. Imagine your queen can take either a pawn or a knight. If you capture the pawn, the only square that changes from occupied to empty between the start and end of the move is the square your queen left behind. If you capture the knight instead, the final occupancy looks identical: again, only the queen's starting square is now empty.

To tell those moves apart, we had to pay attention to what went empty *mid-move*. For a fraction of a second between lifting the captured piece off the board and setting your queen down in its place, the target square drops empty too, giving the server the extra clue it needs.

## KiwiJam and a change of plans

Choosing to hand-solder 320 surface-mount LEDs left us running a bit behind schedule. The weekend before Monday's competition happened to be KiwiJam, so we entered the game jam as a last-ditch sprint to get the board finished and playable. We roped [Ara](https://copperore.nz/sidequests) in to help solder, hunted down two LEDs soldered on backwards and tracked down a faulty multiplexer.

![Playing chess at KiwiJam on Sunday afternoon:full](./prototype.webp)

By Sunday evening, even our **best** quadrant only had half its square LEDs working. Precedent Chess was clearly staying in the browser for now.

### Five moves each

Rather than showing up without a game that matched the hardware we actually had, Arushi came up with a variant that only needed the LED bars around the edge of the board. You start partway through somebody else's real chess game, with the edge lights acting as a live Stockfish evaluation bar. Each player gets five moves to push the evaluation at least four tenths of a pawn in their favour; anything less and the round ends in a draw.

For that to feel tense, we needed starting positions that were dead level on paper yet dangerously easy to blunder. Finding them wasn't as simple as filtering for an equal score: of the first 740 candidates our [position miner](https://github.com/questionable-innovations/arcade-chess/tree/main/position-miner) pulled out, 185 were bare king-and-pawn endgames. Late on Sunday night we tightened the filters to require knights, bishops or rooks still on the board and set the miner running again.

<Positions />

## Competition day (and twelve days later)

By Monday morning we had our five-move game running in the browser as our KiwiJam entry, and by lunchtime we could talk to two of the four PCBs. That evening we demonstrated the working hardware alongside the web game for the judges.

<HorizontalContainer>

![The physical board and web game at the design competition on Monday:full](./competition.webp)

![Our poster for the ECSE Design Competition, with the four independent boards and the finished design:full](./poster.webp)

</HorizontalContainer>

The presentation went down well enough that the organisers emailed the next day asking for a one-page sheet of contact details so the judges could reach out about internships. We turned that into a second poster, this time with the four of us on it.

We kept poking at the hardware after the competition wrapped, and twelve days later, late on 8 August, all sixteen squares on a single quadrant finally lit up and sensed together on the bench.

![All sixteen squares of one quadrant working on the bench on 8 August:center:medium](./quadrant.webp)

Eighteen minutes for the first game; fifty-eight days for a quarter of the board.
