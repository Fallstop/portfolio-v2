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

Once we'd put Klipper on the Ender-3 V2 in our flat, we could check on a print from bed. The screen on the printer had gone blank though, so even standing right in front of it you had to get your phone out.

We wanted the screen and the knob back. A little preview of what we were printing would be nice too.

<HorizontalContainer>

![Our Ender-3 printing the slotted panel pictured on its screen:full](./printing.webp)

![The same panel on the original display as the nozzle heats up:full](./heating.webp)

</HorizontalContainer>

## Getting that little blue picture onto the screen

The screen is a little computer in its own right. You can ask it to draw some text, fill a rectangle or even display a JPEG. We wrote the interface in Python on the Orange Pi that runs Klipper. A small bridge on the printer's microcontroller passes the drawing commands along the original ribbon cable and sends knob turns back the other way.

The catch was that a single thumbnail could take a second to send. That's a long time to wait for a menu to move when you've just turned the knob.

So we send the picture in little pieces, letting the knob jump the queue. Once the picture is in the screen's memory, drawing it again takes **13 bytes**.

<HorizontalContainer>

![The nozzle is at 148 degrees on its way to 215:full](./02-heating.png)

![The vase is 47 percent printed:full](./03-printing.png)

![The microcontroller’s own shutdown screen:full](./mcu-shutdown.png)

</HorizontalContainer>

These are from an emulator we wrote to read the same bytes as the display. While the printer heats up, the big number tells you the temperature of whichever heater has furthest to go. Once the print starts it becomes the percentage printed.

The last screen is a bit special. The printer's microcontroller draws it all by itself. Even if the Pi has fallen over, you can still walk up to the printer and see that it's shut down.
