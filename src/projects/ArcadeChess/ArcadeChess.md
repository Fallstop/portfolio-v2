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

At 9.32 pm on 11 June we came up with a game for our chessboard. By 9.50 we could play it in a browser.

The chessboard took a little longer.

The theme for the University of Auckland's 2026 ECSE Design Competition was **Arcade**. We wanted a physical chessboard we could keep writing games for.

That first game was [Precedent Chess](/projects/PrecedentChess). The idea was that when you picked up a knight, we'd light up every square someone had actually moved that knight to from that exact position. The prototype knew about three years of games on Lichess. It now knows about 486 million games.

So every square had to be able to sense a piece and light up independently. We put a magnet under each piece and a Hall effect sensor surrounded by four LEDs under each square.

<Assembly />

## A quarter of a chessboard

We got away with designing a quarter of the board. Taine laid out a square and Parmjot routed sixteen of them onto a two-layer PCB. We ordered four copies and rotated each one 90° further round. The short LED strips on adjoining PCBs meet to form a bar along each edge.

<Quadrant />

Each quadrant's ATmega328PB has 16 sensors to read and nowhere near 16 analogue inputs. Two eight-way multiplexers and a dual op-amp let us select, amplify and read a pair of signals at a time.

<figure>

![Arcade Chess schematics](./TeamTwo_ArcadeChess.pdf)

<figcaption>
    The 4×4 grid on <a href={schematic + "#page=2"} target="_blank">sheet 2</a> is one quadrant.
    Each green box is a copy of the circuit for a single square on <a href={schematic + "#page=3"} target="_blank">sheet 3</a>.
</figcaption>
</figure>

One ESP32 polls all four ATmegas, rotates their readings back the right way round and sends the result to our Rust server over Wi-Fi. We could unplug three quarters of the board and keep debugging the fourth in a browser.

<Signals />

Updating 80 LEDs meant [disabling interrupts](https://github.com/questionable-innovations/arcade-chess/blob/main/firmware-atmega/src/lighting.cpp#L74), so each ATmega went deaf for about 2.4 ms. Twenty-five times a second the ESP32 tells all four to update at once, then shuts up for 4 ms.

Each quadrant has a socket for adding modules to that same serial bus. Arushi prototyped a two-sided chess clock that could double as a game selector.

### Which piece did you take?

To a Hall sensor a queen looks much the same as a pawn. Fortunately our server knows where all the pieces started. It can [try every legal move](https://github.com/questionable-innovations/arcade-chess/blob/main/server/src/game/infer.rs) and see which one leaves the right squares occupied.

Suppose your queen can take either a pawn or a knight. Take the pawn. Now put everything back and take the knight instead. In both cases exactly one square has gone from occupied to empty. **The one your queen was on.**

We had to remember which squares went empty *during* the move. For a fraction of a second between lifting the pawn and putting the queen down, the pawn's square is empty too.

## KiwiJam

Having decided to hand-solder 320 LEDs, we were running a little behind schedule. KiwiJam, a weekend game jam, was our last-ditch attempt to get the board working for Monday's competition.

We roped [Ara](https://copperore.nz/sidequests) into soldering, found two LEDs on backwards and tracked down a faulty multiplexer.

![Playing chess at KiwiJam on Sunday afternoon:full](./prototype.webp)

By Sunday evening half the LEDs were working. On our **best** quarter. Precedent Chess was staying in the browser.

### Five moves each

Arushi had an idea for a game that only needed the lights around the edge. Start halfway through somebody else's game and use the lights to show Stockfish's evaluation. You get five moves each to shift it at least four tenths of a pawn your way. Any less and it's a draw.

We wanted even positions that were very easy to get wrong. Of the first 740 we found, 185 had nothing left but kings and pawns. At 1.31 am we set the [position miner](https://github.com/questionable-innovations/arcade-chess/tree/main/position-miner) going again.

<Positions />

## Monday

By morning we had a second game running in the browser. By lunchtime we could talk to two of the four PCBs. That evening we demonstrated the working squares alongside the web game.

<HorizontalContainer>

![The physical board and web game at the design competition on Monday:full](./competition.webp)

![Our poster for the ECSE Design Competition, with the four independent boards and the finished design:full](./poster.webp)

</HorizontalContainer>

The next day the organisers asked for a page of contact details so the judges could get in touch about internships. We made them a second poster, this time with the four of us on it.

At 11.32 pm on 8 August, twelve days after the competition, we finally had a fully working quarter of a chessboard.

![All sixteen squares of one quadrant working on the bench on 8 August:center:medium](./quadrant.webp)

Eighteen minutes for the game. 58 days for a quarter of the board.
