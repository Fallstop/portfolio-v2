---
date: "2026-11-22"
title: "Klipper DWIN"
subtitle: "Getting the screen on our Ender-3 working again."
description: "A Klipper interface for the original screen and knob on our Ender-3 V2."
tags: ["Hardware", "Software", "Python", "C/C++", "3D Printing"]
authors:
  - Jasper M-W
---

<script>
    import HorizontalContainer from "$md/HorizontalContainer.svelte";
    import MarkdownLink from "$md/MarkdownLink.svelte";
</script>

<MarkdownLink href="https://github.com/Fallstop/klipper-dwin">Code and installation</MarkdownLink>
<MarkdownLink href="https://github.com/Fallstop/klipper-dwin/blob/main/screenshots/sheet.png">All the screens</MarkdownLink>

Putting Klipper on the Ender-3 V2 in our flat was a great upgrade: once it was hooked up to our Orange Pi with Mainsail, we could send prints straight from a slicer and check progress from bed. The catch is that mainline Klipper leaves the printer's stock screen completely blank. Even when you were standing right in front of the printer to preheat, jog an axis or see how much time was left, you still had to pull your phone out.

We wanted the original screen and rotary knob back without tearing the printer apart to rewire it, and having G-code thumbnails on the display so you can see what's actually printing would be a nice bonus too.

<HorizontalContainer>

![The stock display showing the slotted panel as the nozzle heats up to 220 degrees:full](./heating.webp)

![Our Ender-3 printing that panel, 18 percent of the way through:full](./printing.webp)

</HorizontalContainer>

While the printer is warming up, the headline figure tracks whichever heater has furthest to go (on the left, that's the nozzle climbing through 108°C toward 220°C). Once the print begins, it switches over to overall progress, showing 18% on the right alongside live temperatures, layer count and remaining time.

## Keeping the stock ribbon cable

Mainline Klipper doesn't support the Ender-3 V2's DWIN T5UIC1 display out of the box because it works completely differently from the simple character or pixel-buffer LCDs Klipper normally drives. The DWIN panel is a small computer in its own right: you talk to it over a 115,200-baud serial link using framed drawing commands to place text, fill rectangles or render JPEGs.

Most existing workarounds ask you to unplug the screen from the printer and rewire it straight to a Pi's UART and GPIO pins. Instead, we left the original 10-pin ribbon cable plugged into the Creality mainboard and split the stack into three thin layers, following the architecture Klipper's maintainers have asked for:

- **A tiny C bridge on the STM32 mainboard** (~1.7 KB of flash) that ferries raw bytes between USB and the panel's UART, using a credit system over a 512-byte ring buffer so the host can never overrun the slower display link.
- **A minimal Klipper extra (`dwin_bridge`)** that reads the rotary encoder and exposes the display bridge on Klipper's API socket, rate-limiting traffic during a print so screen updates never compete with step data.
- **A standalone Python service (`dwinui`)** running on the Orange Pi that subscribes to Klipper and Moonraker, tracks keyed widgets and only sends diffs for whatever actually changed.

## Getting thumbnails onto the screen without stalling the knob

Sending a full G-code thumbnail as a baseline JPEG over a 115,200-baud serial link takes roughly a second of wire time. That doesn't sound like much until you're spinning the knob through a list of files and the menu freezes for a full second on every item.

To keep navigation feeling instant, `dwinui` streams thumbnails into the panel's 32 KiB of volatile SRAM in small chunks that yield immediately whenever a knob turn arrives. Once an image is sitting in the screen's memory, redrawing it takes a single **13-byte** command.

## Emulating the screen (and surviving crashes)

Tweaking layouts against a real printer gets old quickly, so we also built a byte-level emulator that decodes the exact packet stream the display receives and renders it straight to PNGs. Below you can see the home menu, a preview screen for a twisted vase with its estimated print time and filament usage, and one screen we'd happily never see on the real thing.

<HorizontalContainer>

![Print a file selected on the home screen:full](./home.png)

![A preview of a twisted vase with the print time and amount of filament it needs:full](./file.png)

![The microcontroller’s own shutdown screen:full](./mcu-shutdown.png)

</HorizontalContainer>

That last screen isn't drawn by the Orange Pi at all. We generate the boot and shutdown frames from Python into a C header baked straight into the printer's firmware, so even if the host crashes or drops off the network, you can still walk up to the Ender-3 and immediately see that it has shut down.
