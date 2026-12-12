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

For COMPSYS 301 at the University of Auckland, our team was given a standard lab robot (a PSoC 5LP microcontroller, two geared motors, wheel encoders and motor drivers) and tasked with navigating a maze through a sequence of target locations in order, taking the shortest route.

The twist is that the maze isn't taped to the floor; it's projected onto the lab from overhead. Conveniently, the moment you drive into the maze, the lines are projected straight onto the top of the robot itself. That let us mount all six of our phototransistors pointing straight up: four lined up over the wheel axle to track the 15 mm black line, and two at the front corners to spot upcoming junctions early.

<SensorBoard {board} />

## Following the flicker

Rather than sampling six analogue channels in firmware, we decided to do all the line detection in analogue hardware so the PSoC would simply receive one clean digital bit per sensor.

<HorizontalContainer>

![The camera catching the projector’s colour cycle across the maze:full](./projection.webp)

![The assembled sensor board with the Bluetooth module at the back:full](./soldering.webp)

</HorizontalContainer>

That ran straight into a frustrating lighting problem: **black with the lab lights on (2.61 V) was actually brighter than white with them off (1.60 V)**. Any fixed brightness threshold would break the second someone walked past a light switch or a cloud crossed the skylight.

<Scope />

The giveaway is in the oscilloscope trace above. Because of the projector's colour cycle, the signal isn't flat: it has pairs of peaks repeating 120 times a second, and whether the room lights are on or off, white flickers much harder than black.

Taine and Parmjot built a three-stage analogue circuit around that AC component instead of the DC brightness. A 4.7 Hz high-pass filter strips out the steady glow from the room lights, a buffered peak detector bridges the gaps between flashes, and a Schmitt trigger with 200 mV of hysteresis turns the envelope into a crisp digital output.

<SensorCircuit />

Once the breadboard circuit was working, we laid out six copies of it onto a custom surface-mount PCB alongside the PSoC headers and Bluetooth module. Populating the board took one long evening with a hot plate, solder paste and an oscilloscope (followed later by a few inevitable bodge wires and cut traces for missed motor-enable pins and onboard capacitors).

<HorizontalContainer>

![Before: the bare sensor PCB and neat strips of surface-mount parts at the start of the evening:full](./soldering-before.webp)

![After: four and a half hours later, with the board populated and the bench looking the part:full](./soldering-after.webp)

</HorizontalContainer>

## Taming two noisy motors

The robot's motor drivers use locked anti-phase PWM, which is convenient because a single duty-cycle number sweeps smoothly from full reverse through stop (50%) to full forwards. The downside is that telling a motor to **stop** means driving full voltage forwards for half of every cycle and full voltage backwards for the other half.

That created both a wide deadband and plenty of mismatch between the two sides. At 60% duty both wheels were still dead still, and by 65% the right wheel was already doing 208 mm/s while the left one hadn't budged. We swept both motors across their full range and used the measured curves as a feedforward model to work backwards from the wheel speeds we actually wanted.

<MotorSweep />

We also tested four PWM frequencies to see if we could silence the audible motor whine. Pushing up to 31.3 kHz made the robot completely quiet, but left the two wheel encoders disagreeing four times as much as they did at 3.91 kHz. In the end we kept 3.91 kHz for control accuracy and simply disabled the motor drivers whenever HorseBot stopped, giving everyone in the lab a bit of peace and quiet.

## Turning on the spot

<Turning>

Keeping HorseBot moving in a straight line meant running a PD controller that held the **difference** between the two wheel encoder counts close to zero. Pivoting on the spot is the opposite problem: one wheel spins forwards while the other reverses, so without a second controller keeping their **sum** close to zero, the robot drifted sideways off the line during 180° turns.

Three days before the demo we could pull off a clean U-turn and still end up parked beside the line. Part of the trouble was sampling lag: at 200°/s HorseBot rotates 10° between our regular 50 ms encoder updates, so during turns we switched to reading the hardware counters directly every millisecond.

With both fixes in place, HorseBot was navigating full practice mazes by Saturday evening.

</Turning>

## The Monday afternoon bug hunt

To save reflashing the PSoC every time we wanted to test a different map or target sequence, we built a WebBLE control panel that sent routes over Bluetooth and logged live telemetry. The afternoon before Tuesday's 5 pm demo, we sent over a seven-target test route: Ari's pathfinding laid out the orange path to target 1, and HorseBot stopped a junction early, happily announced it had arrived, and drove straight into a dead end.

![The first leg of our test route, with the junction where we stopped circled in red:full](./bluetooth.webp)

Two separate bugs turned out to be hiding in that run. First, we restored our earlier braking calibration and tracked down a nasty angle-wrapping bug on U-turns: a single encoder tick in the wrong direction could wrap the remaining turn angle from −180° to +180°, which HorseBot read as a sign change meaning the turn was finished. Switching to accumulating how far the robot had actually turned solved it.

That got us cleanly to targets three and seven, only to reveal a second bug: once HorseBot reached them, it refused to leave. We had started using the pivot controller to pull the robot back whenever it coasted past a stop, which worked so well that all four axle sensors landed dead-centre on the black line at a junction. Four black readings gave us `1111`, which hit a `break` in our steering switch statement and dropped straight into the code for having lost the line. HorseBot was waiting for its sensors to change before moving, and needed to move for its sensors to change.

Swapping that `break` for `return 0` (zero steering correction) unlocked it in about a minute. Later that night HorseBot sailed through Parmjot's ten-target torture test three times in a row, and on Tuesday afternoon it made it all the way through the demo maze, with only one brief pause to plug a loose battery back in.
