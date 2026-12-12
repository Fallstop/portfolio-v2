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

![The stock display showing the slotted panel as the nozzle heats up to 220 degrees:full](./heating.webp)

![Our Ender-3 printing that panel, 18 percent of the way through:full](./printing.webp)

</HorizontalContainer>

The big number starts off as the temperature of whichever heater has furthest to go. That's the nozzle at 108°C on the left. On the right we're 18% of the way through the print.

## Getting that little blue picture onto the screen

The screen is a little computer in its own right. You can ask it to draw some text, fill a rectangle or even display a JPEG.

We wrote the interface in Python on the Orange Pi that runs Klipper. The screen's ribbon cable still plugs into the printer's mainboard, so we wrote a small bridge for its microcontroller to pass drawing commands one way and knob turns the other.

The catch was that a single thumbnail could take a second to send. That's a long time to wait for a menu to move when you've just turned the knob.

So we send the picture in little pieces, letting the knob jump the queue. Once the picture is in the screen's memory, drawing it again takes **13 bytes**.

We also wrote an emulator that reads the same bytes as the display. Here we are picking out a vase to print, followed by a screen we'd be quite happy never to see on the real thing.

<HorizontalContainer>

![Print a file selected on the home screen:full](./home.png)

![A preview of a twisted vase with the print time and amount of filament it needs:full](./file.png)

![The microcontroller’s own shutdown screen:full](./mcu-shutdown.png)

</HorizontalContainer>

The printer's microcontroller draws that last screen all by itself. Even if the Pi has fallen over, you can still walk up to the printer and see that it's shut down.
