---
date: "2026-10-22"
title: "HorseBot™"
subtitle: "A maze-solving robot that sniffs projected lines, mostly stays on them, and occasionally lies about finishing a U-turn"
description: "COMPSYS 301: analogue sensors, a PSoC, a lot of integer maths and a Web Bluetooth control panel, all so a small robot can visit five points on a maze projected onto the floor."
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
  import LineFollowExplainer from "$md/LineFollowExplainer.svelte";
  import MarkdownLink from "$md/MarkdownLink.svelte";
</script>

![HorseBot on the projected maze:large](./OnTheMaze.jpg)

## The Brief

COMPSYS 301 gives every group the same robot: an aluminium chassis, two geared 12V motors with encoders, a motor driver board, and a Cypress PSoC 5LP dev kit. A ceiling projector draws a maze on the lab floor as a network of roughly 15mm lines. The rest is up to you.

By the end of semester the robot has to follow those lines, keep track of where it is, and drive the shortest route through five targets (the brief calls them "food particles") that you're only given on the day. Along the way there are benchmark tests, a sensor demo, two individual tests, a logbook and a report.

Our group was Taine, Parmjot, Ari and me. The robot is called HorseBot™. A horse made it onto the PCB silkscreen in August, then into the firmware (`MODE_HORSE`, `LINE_HORSE_DEGPS`, the odd comment addressed directly to the horse), and it never left.

## Seeing a Line That Isn't There

The line isn't paint on the floor. It's a gap in the light, and the light isn't steady.

![The projected maze, photographed with a phone:medium:center](./ProjectorRainbow.jpg)
> The phone's rolling shutter catches the projector cycling through its colours. The phototransistors see that flicker too.

We could pick phototransistors or photodiodes. We went with phototransistors: their built-in gain gives a usable voltage across a plain load resistor, and we only needed "line or not line", not a precise light reading. Parmjot recorded the output under the projector with a few different load resistors and ran it through MATLAB:

![Phototransistor output over the line and off it, 47k load:large:center](./ProjectorWaveform.png)

Off the line (red), the output swings hard with the projector's refresh. On the line (blue), it sits lower and mostly just wiggles. The FFT agrees: nearly all of the difference is in the 120Hz family of harmonics.

The first design averaged the signal with a 100Hz low-pass filter and compared it against a fixed 2.8V reference. That works right up until the room lighting changes. Ambient light shifts the whole signal up and down, so a fixed threshold would need recalibrating every time someone opened the blinds.

The second design, mostly Taine and Parmjot's work, ignores the DC level entirely and looks at how hard the light is flickering:

![The final signal-conditioning circuit, one per sensor:full:center:borderless](./diagrams/SensorCircuit.svg)

1. **High-pass at about 5Hz.** Ambient light is close enough to DC that it just disappears. The filter's resistor is really a voltage divider, which re-biases what's left to about 1.4V.
2. **Buffered peak detector.** It holds each flicker peak for about 68ms, long enough to bridge the gap to the next one.
3. **Schmitt trigger.** 200mV of hysteresis around a 1.8V reference, so the output doesn't chatter at the edge of a line.

The op-amp is a `TLC082`. It's cheap, and unlike the LM324 we compared it with, its output swings high enough to count as a logic high on the PSoC. That means the outputs go straight into digital pins, and the line-following code never needs an ADC.

The margins are a bit tight. At its lowest point, the off-line signal only clears the upper threshold by about 20mV, and it's the hysteresis that keeps the output from dropping. It worked, though.

![Two sensors on a breadboard, toggling LEDs over the line:medium:center](./BreadboardSensor.mp4)
> Week six: two sensors on a breadboard, each lighting an LED when it's over a line.

The lab has two projected fields, known as the green one and the red one. The green projector slowly faded over the semester until our sensors couldn't tell the line from the floor. Near the end it was replaced with one that was brighter than the red one, and our circuit didn't love being pointed straight into it. We were allowed to pick a projector for the demo, so we picked the one that worked and nobody had to resolder anything.

### Where the Sensors Go

There are six sensors. Two sit at the front corners of the board and only look for junctions, so the robot knows a turn is coming before its wheels get there. The other four sit in a row on the wheel axle, two inside the width of the line and two just outside it, and they do the line following.

![Sensor layout on the board, from the report:medium:center:borderless](./diagrams/SensorLayout.svg)

![Phototransistors on the finished board:medium:center](./Phototransistors.jpg)

## The PCB

The sensor board sits on top of the course's robot and carries all six sensor circuits, the PSoC and the Bluetooth module. Taine drew the schematic in Altium, Parmjot and I split the layout, and I assembled it over a long Friday night.

![Bare sensor board:medium:center](./BareBoard.jpg)

![](./build/)

The schematic review missed a few things. The motor `EN` pins weren't connected to the PSoC properly, so the motors never turned on. The motor *disable* pins were tied to ground, so they wouldn't have turned on anyway. And two of the peak-detector outputs went to PSoC pins that have a 1µF capacitor on the dev kit, which flattens a peak detector very effectively.

The fix was a scalpel and some wire.

![The final board, with the bodges outlined:large:center](./Bodges.png)
> In the report source, this photo's figure label is `fig.thispcbsucks`. The horse is in the bottom right.

## Making It Drive

Before the sensor board existed, the robot was a PSoC and a breadboard with an oscilloscope clipped to it. My first job was the firmware structure and getting the wheels under control.

![The robot in July, with breadboard and probes:medium:center](./BreadboardBot.jpg)

![Early motor testing:medium:center](./FirstDrive.mp4)
> Mid-August, before the robot could see any lines.

The control system ended up in three layers. Navigation decides what the robot should be doing (cruising, rolling up to a junction, pivoting) and asks for a forward speed and a turn rate. The drive layer turns that into motor commands. The motor layer hides the hardware.

![Control system signal flow:large:center:borderless](./diagrams/ControlSystem.svg)

### Motors

The motor drivers run in locked anti-phase PWM: 50% duty is stopped, more is forward, less is reverse. It wastes more power at standstill than sign-magnitude drive, but forward to reverse is one continuous line, and that made the robot far easier to reason about.

To pick a PWM frequency, I swept the whole command range at four frequencies while logging encoder counts from both wheels, with an early version of the straight-line controller trying to keep them matched. How far apart the wheels drifted was a decent measure of how controllable the motors were at each frequency.

![Wheel speed against PWM command at four PWM frequencies:large:center](./diagrams/PwmFrequency.svg)

The lowest frequency, 3.9kHz, gave the most consistent control. It also whines loudly enough that it got old fast. The fix was to switch the motor drivers off whenever the robot is stopped, in a commit titled "now we dont have to cover our ears".

The 3.9kHz sweep also gave us a linear feedforward model: a deadband offset plus about 0.14 command units per mm/s. Commands are slew-limited so that going from full forward to full reverse takes about a second, because the TAs had stories about robots blowing fuses at the previous year's demo.

### Staying on the Line

The four axle sensors give a 4-bit pattern, and a lookup table turns that pattern into a steering correction. Parmjot designed it, and the constant names are worth reading:

```c
#define LINE_NEAR_DEGPS -6
#define LINE_FAR_DEGPS -8
#define LINE_SUPER_COOL_AND_FAR_AND_NONCHALANT -15
#define LINE_HORSE_DEGPS -24
```

If the line disappears completely, the table remembers which side it was last seen on and steers back that way. If an *outer* sensor was the last to see it, it steers back harder, at horse speed.

That correction doesn't drive the wheels directly. Driving straight is handled by a PD controller on the difference in encoder counts since the last turn, and the line follower's output is added into that loop. The proportional term works on the *accumulated* count difference, so it behaves a lot like an integral of the speed mismatch, and that's where the robot gets its trim. Parmjot did write a proper PID module at one point (the commit is "finish pidslop"). It was never needed.

<LineFollowExplainer />

The catch is that the robot ends up with two opinions about what "straight" means. The encoders think straight is whichever way the robot was facing when it came out of the last turn. The sensors think straight is along the line. If a pivot finishes a few degrees crooked, the two loops fight, and the robot can end up running along the edge of the line with neither of them winning. Parmjot's fix was to let the encoders lose: if the robot has been riding one outer sensor for 300ms while the encoder term pulls away from the line, the current heading becomes the new straight. We also gave the line sensors more weight. Between those two changes it was good enough to navigate a maze, but next time I'd want to actually analyse the combined loop, instead of tuning it on the lab floor at 10pm.

### Turning

A turn is a short sequence. The junction sensors are 59mm ahead of the axle, so when one fires, the robot rolls forward 59mm to put its wheels over the junction, pivots 90°, rolls another 15mm so the line sensors can find the new line, and goes back to cruising. U-turns at dead ends skip the rolling.

![Junction turn sequence:medium:center:borderless](./diagrams/TurnSequence.svg)

Pivots slow down over the last 45° so they stop on the angle instead of coasting past it, but never below 60°/s, which is about the slowest pivot that reliably gets past the motor deadband.

![U-turns working, with the control app on the laptop:medium:center](./UTurnDay.mp4)
> 17 October, about ten minutes after the "working u-turns!!" commit.

Mostly working, anyway. Two late fixes made turning reliable. The first was Parmjot's, in the last week: a second PD loop on the *sum* of the encoder counts, which holds the centre of the robot in place while it pivots. Until then the robot would often shuffle sideways mid-pivot, especially on its first U-turn, and pivot itself straight off the line. A side effect we hadn't planned for: when the robot stops, the same loop drives it back to the exact spot the stop was requested, instead of letting it coast.

The second was mine, in a commit called "horse lies". A U-turn's target is exactly 180° away, the one angle where turning left and turning right are equally short. The pivot recalculated its remaining error from the wrapped heading every tick, so a single encoder tick in the wrong direction flipped the error's sign, and the robot decided the U-turn was done. The fix keeps a running error instead, along with this comment:

```c
// One tick backwards is not a completed U-turn, nice try horse.
```

### Knowing Where It Is

The PSoC 5LP has no floating-point unit, so odometry is all integers. Each encoder gives 228 counts per wheel revolution after quadrature decoding. That's 0.886mm of travel per count, and every count of difference between the wheels is 0.45° of heading.

Position is stored in Q16 millimetres, good for ±32m, which comfortably covers the lab. Heading uses binary angular measurement, where a full circle is 2<sup>16</sup>, so wrapping past 360° is just integer overflow doing its job. Sine and cosine come from a 257-entry lookup table. Heading is always recalculated from the total count difference since the last reset, rather than added up step by step, so rounding errors don't pile up.

Odometry updates every 50ms, which turned out to be up to 10° out of date in the middle of a pivot. Pivots read the encoder counters live instead.

## Finding the Path

Ari built the pathfinding. Breadth-first search and A\* both started in MATLAB, where they were easy to visualise and poke at, and were then ported to C. The maps are small grids of wall and not-wall cells, and both algorithms search backwards from the goal so the route can be traced forwards from the start.

![BFS working through a test maze in MATLAB:medium:center](./MatlabTraversal.png)

On the same test map, both found the same 31-cell path. A\* (with a Manhattan-distance heuristic, since the robot can't drive diagonally) explored 98 cells to BFS's 137, but its working arrays took about 11KiB against BFS's 2.5KiB. Both fit, and BFS was the pick on memory alone. Integration testing settled it anyway: a bug in the firmware's A\* heuristic sometimes stopped it from returning the shortest path, there wasn't time to fix it, and the robot ran BFS on the day.

The path then gets turned into instructions: work out the direction of each step, and record a `LEFT`, `RIGHT`, `UTURN` or `STRAIGHT` at every junction. The straights matter, or the robot turns at the first junction it sees. Joining paths for several targets introduced a classic off-by-one, where the end of one leg and the start of the next shared a cell and produced turns that didn't exist.

## Remote Control

The kit came with an HM-10 Bluetooth Low Energy module, which is basically a wireless serial port. It wasn't part of the brief, but it beat crouching on the floor next to a USB cable, so I built a small SvelteKit app that talks to it straight from the browser over Web Bluetooth.

![The HM-10 on the sensor board:medium:center](./HM10.jpg)

The link is a 9600 baud UART, so about 960 bytes a second, and the HM-10 only accepts writes in 20-byte chunks. Every message is newline-terminated text with a short prefix like `CF:` or `POS:`, so the same commands work from a serial terminal, and the PSoC mirrors all its output to both USB and Bluetooth. Position updates are capped at 5Hz so they don't hog the link. The full config (mode, speed, enable, logging) gets re-sent every second, not just when it changes, so a dropped message or a robot reset sorts itself out within a second. The app also reconnects aggressively, because resetting the robot is something you do constantly.

![The map panel, showing a planned route through seven targets:full](./MapPanel.png)

The map panel was the most useful part. With map uploading, which Taine and Ari built most of, the app sends the map, start and targets, the robot runs its own pathfinding, and sends back the moves it plans to make. The app draws that route over the map before you press go, so bugs in pathfinding or move translation show up on a screen instead of halfway through a run.

There's also a joystick for driving it around by hand, which the report describes as "for fun", and Taine made the app play a vine boom every time the robot reports reaching a target.

<MarkdownLink href="https://bt-control.fallstop.workers.dev/">bt-control.fallstop.workers.dev</MarkdownLink>

You'll need a Chromium-based browser, and a HorseBot, to get much out of it.

## Putting It Together

![Navigating a small practice maze:medium:center](./FirstMaze.mp4)
> Late September, the week of the benchmark tests.

Integration took most of the time, and most of the bugs were small and dumb. The pathfinding and navigation code had slightly different definitions of the same move enum. The planned move list wasn't always updated after a new map. The web app ran its own BFS to pick the robot's starting direction, and sometimes chose a different (equally short) path from the robot's BFS, so the robot set off the wrong way. And if the robot happened to stop with all four line sensors on a cross-junction, it read `1111`, which was supposed to mean "you've driven off the edge of the projection, stop", so it stopped. Forever. That one took luck to even see.

None of these were hard to fix once found. The trouble was that they stacked, so three small bugs at once looked like one big mysterious one.

![A full test run through a large maze:medium:center](./FullRun.mp4)
> A Saturday night test run, a few days before the final demo.

## Demo Day

On the day, the robot navigated the demonstration map on BFS, apart from a battery disconnecting partway through, which is not the kind of thing you can fix in firmware.

The web app had a mixed semester. Across the demos, a combination of operator error and bugs we hadn't found yet made it the cause of some slow and unconvincing moments. Then at the final demo, the target coordinates came in (y, x) order instead of the (x, y) we'd assumed, and fixing that in the web app took seconds, which beat recompiling with a marker watching. The lesson I took from that: the remote control was great for development, but we should also have had a boring, well-tested way to build a map and targets into the firmware, and practised with it.

## The Report

The brief asked for a report of "about 5 pages". Ours is ten, plus references and an appendix, written in Typst by four people over about three days. Most of the plots are generated straight from the logged data, and the final PDF was compiled at 11:58pm.

![HorseBot Report](./HorseBot-Report.pdf)

## Who Did What

Like most group projects, everyone did a bit of everything at 11pm, but roughly:

- **Taine**: analogue circuit design, the Altium schematic, sensor layout and the robot's state machine, pathfinding tooling, and map uploading.
- **Parmjot**: sensor circuit topologies and the projector measurements, half the PCB layout (and the horse), line following, the pivot hold, chasing integration bugs, and the report template.
- **Ari**: the pathfinding algorithms in MATLAB and C, translating paths into moves, junction handling, and the algorithm switch in the app.
- **Me**: firmware structure, motor control and odometry, half the PCB layout and all of the assembly, navigation testing, and the Bluetooth control app.

## What I'd Do Differently

Review the schematic like it's going to cost you a weekend, because it will. Three wrong connections cost us a scalpel, a pile of wire, and a lot of confused probing.

Have a boring fallback. The remote control made development much faster, and it was also involved in most of our worst demo moments. A pre-loaded map would have covered both.

Do the maths when two control loops share the same wheels. Encoder heading hold and line following each worked fine on their own. Together they argued, and we settled it with tuning and a 300ms rule rather than understanding.

And name your constants like Parmjot does. Nobody on this team will ever forget what `LINE_SUPER_COOL_AND_FAR_AND_NONCHALANT` does.
