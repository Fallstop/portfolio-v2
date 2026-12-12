---
date: "2026-11-18"
title: "SCCharts Lab"
subtitle: "When exactly did the motor start?"
description: "Step through statecharts in VS Code or in your browser."
highlight: true
tags: ["Software", "TypeScript", "Svelte", "Java", "UoA"]
authors:
  - Jasper M-W
---

<script>
    import MarkdownLink from "$md/MarkdownLink.svelte";
    import Washer from "./Washer.svelte";
    import kieler from "./kieler-run.webp?responsive";
    import lab from "./vscode.webp?responsive";
</script>

In COMPSYS 303 we used SCCharts to describe things that react to inputs. Take a washing machine. You hit start, the drum fills and the motor kicks in.

Did it start on the tick the drum filled, or one tick later?

KIELER's VS Code extension told me `full` was `false, true, false, false` and `motor` was `true, true, false, false`. Newest first.

I got quite good at counting commas backwards.

<Washer {kieler} {lab} />

I forked the extension and gave each tick a column. You can flip inputs, step backwards and watch the active states light up. If you break your chart, you can save the exact sequence of inputs, edit the code and play it back.

## Checking the checker

The extension still uses Kiel University's compiler. Getting the examples in [my guide](https://sccharts.jmw.nz/) running in a browser turned into a TypeScript port of the compiler and simulator.

I directed coding agents to write most of SCCharts Lab. To check their work I ran small charts through KIELER and compared the browser against the recordings, tick by tick.

Whenever the two disagreed, I shrank the chart until I could see why. My favourite was the one [KIELER accepted twice and rejected eleven times](https://sccharts.jmw.nz/reference/about/#random-charts-compared-with-kieler). Same chart.

![The SCCharts Lab playground with code, a live statechart and the signal trace for two concurrent regions:full](./playground-run.webp)

<MarkdownLink href="https://sccharts.jmw.nz/playground/">Playground</MarkdownLink>
<MarkdownLink href="https://marketplace.visualstudio.com/items?itemName=qinnovate.sccharts-lab">VS Code extension</MarkdownLink>
<MarkdownLink href="https://github.com/Fallstop/sccharts-lab">Source</MarkdownLink>
