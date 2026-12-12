---
date: "2026-10-22"
title: "HorseBot™"
subtitle: "A line-following robot with all six sensors pointing up."
description: "Following a projected maze with six analogue circuits and two very noisy motors."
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
    import { FileText, Bluetooth } from "@lucide/svelte";
    import HorizontalContainer from "$md/HorizontalContainer.svelte";
    import MarkdownLink from "$md/MarkdownLink.svelte";
    import report from "./HorseBot.pdf?url";
    import SensorBoard from "./SensorBoard.svelte";
    import board from "./horsebot.webp?responsive";
    import Scope from "./Scope.svelte";
    import SensorCircuit from "./SensorCircuit.svelte";
    import MotorSweep from "./MotorSweep.svelte";
    import Turning from "./Turning.svelte";
</script>

<MarkdownLink href={report} icon={FileText}>Our report (PDF)</MarkdownLink>
<MarkdownLink href="https://bt-control.fallstop.workers.dev/" icon={Bluetooth}>Bluetooth control panel</MarkdownLink>

At 5.18 pm on Monday we gave HorseBot seven targets to visit. It stopped a junction early, announced it'd reached the first target and drove straight into a dead end.

We had that sorted by 5.40. At 5.41 we found it couldn't leave targets three and seven.

**Our COMPSYS 301 demo was at 5 pm on Tuesday.**

The demo maze had five targets to visit in order, by the shortest route. It was projected onto the lab floor.

Conveniently, as soon as you drive into the maze, it's projected onto the robot. We put four phototransistors over the axle to follow the 15 mm black line and two up front to spot junctions.

<SensorBoard {board} />

## Following the flicker

For fun, we decided to do all the line detection in analogue. Our microcontroller, a PSoC 5LP, would get one bit per sensor.

<HorizontalContainer>

![The camera catching the projector’s colour cycle across the maze:full](./projection.webp)

![The assembled sensor board with the Bluetooth module at the back:full](./soldering.webp)

</HorizontalContainer>

There was one small issue. **Black with the lab lights on (2.61 V) was brighter than white with them off (1.60 V).**

<Scope />

See those pairs of peaks? They repeat 120 times a second. With the lights on or off, white flickers a lot more than black.

Taine and Parmjot used a 4.7 Hz high-pass filter to get rid of the steady glow from the room lights. A peak detector bridged the gaps between flashes and a Schmitt trigger gave us our bit.

<SensorCircuit />

## Turning on the spot

With locked anti-phase PWM we could go from full reverse to full forwards by varying a single number, the percentage of each cycle we drove the motor forwards.

To tell a motor to **stop**, we applied full voltage forwards half the time and full voltage backwards the other half.

We tried 60% forwards. Both wheels were still stationary. At 65% the right wheel was doing 208 mm/s and the left one hadn't moved.

<MotorSweep />

We used those curves to work backwards from the speed we wanted. At 31.3 kHz the whine disappeared, but the wheel encoders disagreed four times as much as at 3.91 kHz. We settled on 3.91 kHz and disabled the drivers whenever we stopped for a bit of peace and quiet.

<Turning>

Three days out from the demo we could turn through 180° and end up beside the line.

To drive straight we kept the **difference** between the wheel encoder counts close to zero. During a pivot one wheel goes backwards, so we added a second controller to keep their **sum** at zero.

At 200°/s HorseBot could turn 10° between our 50 ms encoder samples. We started reading the counters directly every millisecond during a turn.

By Saturday evening we could get through a whole maze.

</Turning>

## Monday afternoon

Here's the test we sent over Bluetooth at 5.18. Ari's pathfinding code worked out the route in orange. We were aiming for the blue 1 and got as far as the red circle.

![The first leg of our test route, with the junction where we stopped circled in red:full](./bluetooth.webp)

We put the old braking calibration back and fixed a U-turn bug. One encoder tick the wrong way could wrap the angle left to turn from −180° to +180°. HorseBot took the change of sign to mean it had finished turning. We started adding up how far it had actually turned.

By 5.40 we could reach targets three and seven. Getting off them was another matter.

We'd started using the pivot controller to pull HorseBot back if it coasted past a stop. That let us land all four axle sensors squarely on the black line at a junction.

Four black readings gave us `1111`. A `break` in that case took us straight out of our steering logic and into the code that said we'd lost the line.

We were waiting for the sensor reading to change before moving. We had to move for the reading to change.

At 5.57 pm we changed `break` to `return 0` for zero steering correction. That night we made it through Parmjot's ten-target torture test three times.

On Tuesday HorseBot made it through the demo maze. We did have to stop once to plug a battery back in.
