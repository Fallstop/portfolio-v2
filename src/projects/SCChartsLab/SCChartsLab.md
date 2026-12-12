---
date: "2026-11-18"
title: "SCCharts Lab"
subtitle: "Statecharts, one tick at a time"
description: "How a COMPSYS 303 assignment led to a VS Code extension, a compiler and a talk at SYNCHRON 2026."
highlight: true
tags: ["Software", "TypeScript", "Svelte", "Java", "UoA"]
authors:
  - Jasper M-W
---

<script>
    import MarkdownLink from "$md/MarkdownLink.svelte";
    import Chart from "./Chart.svelte";
    import Washer from "./Washer.svelte";
    import Checks from "./Checks.svelte";
    import kieler from "./kieler-run.webp?responsive";
    import lab from "./vscode.webp?responsive";
</script>

<MarkdownLink href="https://sccharts.jmw.nz/">Guide</MarkdownLink>
<MarkdownLink href="https://sccharts.jmw.nz/playground/">Playground</MarkdownLink>
<MarkdownLink href="https://marketplace.visualstudio.com/items?itemName=qinnovate.sccharts-lab">VS Code extension</MarkdownLink>
<MarkdownLink href="https://github.com/Fallstop/sccharts-lab">Source</MarkdownLink>
<MarkdownLink href="https://sccharts-draft-final-v7.jmw.nz/#1.1">SYNCHRON 2026 slides</MarkdownLink>

## I was meant to be doing an assignment.

In September my COMPSYS 303 assignment at the University of Auckland was to program a set of traffic lights in SCCharts. By November I was demonstrating my own compiler to some of the people who designed the language.

An SCChart is a state diagram you can run. On each tick it reads its inputs, decides whether to change state and updates its outputs.

Take this little washing machine. Press Start on tick two and the drum fills up on tick three. Does the motor start then, or one tick later?

<Chart name="Washer" />

Tick three. In the third column `full` and `motor` go high together.

We used KIELER, the tools developed alongside SCCharts at Kiel University. Its VS Code extension gave me a comma-separated history for each variable, newest first. To answer that same question I had to count commas backwards.

So I forked the extension and gave each tick a column.

<Washer {kieler} {lab} />

I bundled KIELER's compiler and Java into the extension so there was only one thing to install. With switches for inputs and a rewind button I could fix a bug in my chart and replay the inputs that caused it.

## A tutorial you can run

I could run an SCChart. I was still learning how to write one. So I started on the guide I wished I'd had in week one.

It seemed silly to explain when the motor came on if you couldn't run the washing machine right there on the page. The catch was that KIELER's compiler needed Java.

I ported the compiler to TypeScript, one stage at a time. About 32,000 lines later, all 502 examples ran in the browser. That also gave me a playground for writing charts from scratch.

Friends were using it for assignments before I'd told them it existed. A few even preferred the playground's error messages to the ones in VS Code.

## Who marks the compiler?

Coding agents wrote most of SCCharts Lab under my direction. My assignments still had to compile with KIELER. How could I tell if the two compilers agreed?

I recorded KIELER running small charts and replayed the inputs in the browser. If a single value differed on a single tick, I had a test case.

<Checks />

That turned up three bugs in KIELER itself. My favourite result came from compiling [the same chart thirteen times](https://sccharts.jmw.nz/reference/about/#random-charts-compared-with-kieler). KIELER accepted it twice and rejected it eleven times.

## Good morning from Auckland

The team at Kiel found the guide and invited me to present at SYNCHRON 2026, the annual workshop on synchronous programming. At 9 pm on 18 November I got to wish a room full of people in Fréjus, France, a good morning.

By then I could embed a running chart in any web page, including my slides. Advancing slide eight put a coin in this turnstile and pushed it.

<Chart name="Turnstile" />

I did get back to the traffic lights. In one simulation a car had a second to clear the intersection. It was out in 0.6 seconds. The camera took its photo anyway.

The timer had started on the tick *before* the car arrived.
