---
date: "2026-07-27"
title: "Arcade Chess"
subtitle: "Five moves each. Stockfish gets the last word."
description: "Skip the opening and play five moves of somebody else’s game."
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
    import Assembly from "./Assembly.svelte";
    import Puzzle from "./Puzzle.svelte";
    import HorizontalContainer from "$md/HorizontalContainer.svelte";
    import MarkdownLink from "$md/MarkdownLink.svelte";
</script>

At 5.39 pm on Sunday, half the LEDs worked. On our **best** quarter of the chessboard.

We were at KiwiJam, with 320 LEDs to get working by Monday's engineering design competition at uni.

![Two people playing on the partly lit chessboard at KiwiJam:full](./prototype.webp)

We wanted to squeeze a game of chess into a couple of minutes. The board lights up a position from somebody else's game on Lichess. Set up the pieces and play five moves each. The LEDs around the edge are a Stockfish evaluation bar. Pull it far enough your way and you win. If it barely moves, you draw.

I searched [a month's worth of games](https://database.lichess.org/) for positions Stockfish reckoned were dead even. I got an awful lot of kings and pawns. At 1.31 am I tried again with 10 to 15 pieces and ended up with 4,165 positions. Here's one.

<Puzzle />

## Which piece did you take?

There's a magnet under each piece and a Hall sensor under each square. Try taking the pawn on d6 with the white queen. Now take the knight on g4 instead. Look at which squares are occupied before and after either capture. In both cases only one square changes. **g6 is empty.**

<Assembly />

I wrote the firmware and the Rust server that works out what you played. The trick was to remember which squares went empty *during* the move. For a split second between lifting the black piece and putting the queen down, the destination is empty too.

<HorizontalContainer>

![Testing the LEDs on three bare boards at KiwiJam:full](./testing.webp)

![Laser-cut layers stacked around the USB port:full](./plywood.webp)

![Blue and green LEDs shining through the acrylic:full](./lit.webp)

</HorizontalContainer>

[Ara helped us solder at the jam](https://copperore.nz/sidequests). By lunchtime on Monday we could talk to two of the four boards. I stand by the description on [our KiwiJam entry](https://fallstop.itch.io/entangled-chess).

> A fancy light show, at best.

At 11.32 pm on 8 August, I finally had one whole quarter working.

<MarkdownLink href="https://github.com/questionable-innovations/arcade-chess">Arcade Chess on GitHub</MarkdownLink>
