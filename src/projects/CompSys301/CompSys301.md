---
date: "2026-10-22"
title: "HorseBot™"
subtitle: "A line-following robot with all six sensors pointing up."
description: "Following the flicker of a projected maze in COMPSYS 301."
highlight: true
tags: ["Hardware", "Software", "C/C++", "TypeScript", "Svelte", "UoA"]
authors:
  - Jasper M-W
collaborators:
  - Jasper M-W
  - Taine Reader
  - Parmjot Singh
  - Ari Smith
---

<script>
    import HorizontalContainer from "$md/HorizontalContainer.svelte";
    import Scope from "./Scope.svelte";
    import Turning from "./Turning.svelte";
</script>

For COMPSYS 301 we had to get a robot to visit five targets in a maze projected onto the lab floor.

Conveniently, once you drive into the maze, it's projected onto the robot.

![Blender reconstruction of HorseBot with our sensor PCB on top of the two-wheel chassis:full](./horsebot.webp)

Picking a brightness threshold sounded easy until we tried the light switch. **Black with the lab lights on was brighter than white with them off.**

<Scope />

Turn the lab lights off and look at the white trace. See those pairs of peaks? The projector did that 120 times a second. Over a black line the peaks were tiny by comparison.

Taine and Parmjot designed a circuit to pick out that flicker. I helped lay out the PCB and soldered the lot.

<HorizontalContainer>

![The camera catching the projector’s colour cycle across the maze:full](./projection.webp)

![The assembled sensor board with the Bluetooth module at the back:full](./soldering.webp)

</HorizontalContainer>

## Nice try, horse

<Turning>

I wrote the motor control and odometry on the PSoC. One of my last commits before the demo was called `horse lies`.

Ask HorseBot to do a U-turn and occasionally it'd twitch, declare success and drive off.

I was calculating the shortest turn to the target. At 180° either direction works. One encoder count backwards and suddenly the shortest way round was the other way. My code saw the sign change and decided we'd overshot.

I gave the horse 180° to work off and subtracted the angle it actually turned each time. Going backwards just gave it more work to do.

</Turning>

My [Web Bluetooth control panel](https://bt-control.fallstop.workers.dev/) sent the maze to HorseBot and drew the route Ari's code sent back.

![The route returned by HorseBot drawn over a test maze in the Bluetooth control panel:full](./bluetooth.webp)

HorseBot made it through the demo maze. We did have to stop once to reconnect a battery.
