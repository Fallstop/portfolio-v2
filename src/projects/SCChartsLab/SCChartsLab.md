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

## I was meant to be doing an assignment

In September, my COMPSYS 303 assignment at the University of Auckland was to program a traffic-light controller in SCCharts. Two months later, I was demonstrating my own SCCharts compiler and web tooling to some of the researchers who designed the language.

If you haven't come across them before, an SCChart is a synchronous statechart you can actually execute. Rather than reacting to asynchronous events whenever they arrive, the whole chart steps forward in discrete ticks: on each tick it reads its inputs, works out which transitions fire and updates its outputs deterministically.

Take this little washing machine as an example. If you press Start on tick 2 and the drum finishes filling on tick 3, does the motor switch on right away on tick 3, or does it wait until tick 4?

<Chart name="Washer" />

It starts immediately on tick 3: in the third column, `full` and `motor` go high together.

In class we used KIELER, the reference toolchain developed alongside SCCharts at Kiel University. KIELER is a serious research workbench, which isn't quite the same thing as a friendly tool when you're trying to get an assignment finished. It needed Java and a C compiler configured by hand, the language server fell over regularly, and its VS Code simulation sidebar printed each variable's history as a comma-separated list with the newest value first. Answering a simple question like "what happened on tick 3?" meant counting commas backwards.

So I set the assignment aside for a bit, forked the VS Code extension and gave every tick its own column.

<Washer {kieler} {lab} />

While I was in there, I added toggle switches for inputs and a rewind button so I could fix a bug in a chart and immediately replay the exact input sequence that triggered it. I also bundled KIELER's compiler and a Java runtime straight into the extension so installing everything was a single click.

## A guide you can actually run

Having nicer tooling helped, though I was still learning how to write SCCharts properly myself. That nudged me into building the interactive guide I wished I'd had in week one.

It felt silly trying to explain synchronous timing with static diagrams when readers should be able to step through a chart right there on the page. The catch was that KIELER's compiler needed Java and a backend. To run everything locally in a browser tab, I ported KIELER's compiler chain to TypeScript stage by stage: parsing, rewriting extended SCCharts down to core SCCharts in KIELER's order, building the dependency graph and static schedule, and evaluating each tick with C's arithmetic so the edge cases fall out of the same machinery.

About 32,000 lines of TypeScript later, all 502 examples in the guide ran directly in the browser with no server at all. That same engine let me build a browser playground for writing charts from scratch, complete with KIELER's own diagram layout and clearer error messages shown alongside KIELER's original wording. Before I'd even told anyone the site existed, classmates were already using it for their assignments, and a few said they preferred its diagnostics to the IDE's.

## Who marks the compiler?

Most of SCCharts Lab was written by coding agents under my direction and review. That raises an obvious question for something as exact as a synchronous language: my assignments still had to compile and run identically under real KIELER, so how could I trust that the browser compiler actually matched?

An agent saying "it works" is a claim, not proof. Instead, I treated KIELER recordings as ground truth. Before and after every change, small probe charts are run through real KIELER and replayed tick by tick in the TypeScript engine; if a single variable disagrees on a single tick, the chart is shrunk down to a minimal test case, fixed and kept in the suite forever.

<Checks />

Comparing that aggressively ended up surfacing three bugs in KIELER itself. My favourite came from compiling [the exact same chart thirteen times in a row](https://sccharts.jmw.nz/reference/about/#random-charts-compared-with-kieler): KIELER accepted it twice and rejected it eleven times.

## Good morning from Auckland

Somewhere along the way, the team at Kiel stumbled across the guide and invited me to present at SYNCHRON 2026, the annual workshop on synchronous programming. That meant sitting at my desk in Auckland at 9 pm on 18 November, wishing a lecture room in Fréjus, France a good morning.

By the time of the talk I had also published the compiler engine, diagram renderer, trace viewer and embed widget as npm packages, so any web page could host a live chart with a single script tag. Even my slide deck ran live charts: stepping forward on slide eight dropped a coin into this turnstile and pushed it through in real time.

<Chart name="Turnstile" />

I did eventually get back to those traffic lights, too. In one simulation a car was supposed to have a full second to clear the intersection; it made it out in 0.6 seconds, and the red-light camera took its photo anyway. Having a proper tick-by-tick trace made the culprit obvious immediately: the timer had started on the tick *before* the car even arrived.
