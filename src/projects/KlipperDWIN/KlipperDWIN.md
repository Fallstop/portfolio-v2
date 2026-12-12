---
date: "2026-11-22"
title: "Klipper DWIN"
subtitle: "Putting the knob on my Ender-3 back to work."
description: "A custom UI for the stock Ender-3 V2 screen and knob."
tags: ["Hardware", "Software", "Python", "C/C++", "3D Printing"]
authors:
  - Jasper M-W
---

<script>
    import HorizontalContainer from "$md/HorizontalContainer.svelte";
    import MarkdownLink from "$md/MarkdownLink.svelte";
</script>

After moving my Ender-3 to Klipper I could control it from anywhere in the house. Standing right in front of it was a bit awkward.

<HorizontalContainer>

![The stock DWIN screen showing the nozzle heating to 220 degrees:full](./heating.webp)

![The printer making the slotted panel pictured on its screen:full](./printing.webp)

</HorizontalContainer>

I wrote a little Python UI and a bridge through the printer's microcontroller so I could use the original V2 DWIN screen, knob and ribbon cable.

My favourite bit is the big number. While you're waiting for the printer to heat up, it's the temperature of whichever heater has furthest to go. Once the print starts, it's the percentage done.

<HorizontalContainer>

![The nozzle is at 148 degrees on its way to 215:full](./02-heating.png)

![The vase is 47 percent printed:full](./03-printing.png)

![The microcontroller’s own shutdown screen:full](./mcu-shutdown.png)

</HorizontalContainer>

These came from an emulator that reads the same bytes as the screen. The vase goes over the wire once as a JPEG. Drawing it again costs 13 bytes.

The microcontroller can draw that last screen by itself, even if the host has crashed.

<MarkdownLink href="https://github.com/Fallstop/klipper-dwin">Code and installation</MarkdownLink>
