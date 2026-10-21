<script lang="ts">
	// A toy model of HorseBot's straight-line control, using the real lookup table from
	// line_follow.c and the way drive.c feeds it into the encoder heading PD.
	// Units are mm, seconds and degrees. Positive lateral offset and heading are to the left.

	const SPEED_MMPS = 270;
	const LINE_HALF_WIDTH = 7.5; // the brief says "approx 15mm"
	const SENSOR_LATERAL = { oL: 10, iL: 3.33, iR: -3.33, oR: -10 };
	// drive.c settles where the encoder heading error cancels 2x the line correction,
	// and one count of left-right difference is 0.45 deg of heading
	const DEG_OFFSET_PER_DEGPS = 2 * 0.45;
	const HEADING_RESPONSE_PER_S = 12; // made up, but in the right ballpark for Kp = 1
	const MAX_TURN_DEGPS = 70; // the +-10 command unit clamp, roughly
	const SENSOR_LAG_MS = 70;
	const ENCODER_SAMPLE_MS = 50;
	const EDGE_RELEASE_SAMPLES = 6;

	// Same numbers as constants.h, with the sign flipped to "positive = turn left"
	const LINE_NEAR = 6;
	const LINE_FAR = 8;
	const LINE_SUPER_COOL = 15;
	const LINE_HORSE = 24;

	type Case = { name: string; constant: string };

	const CASES: Record<string, Case> = {
		"0110": { name: "Centred", constant: "// we chilling" },
		"1110": { name: "Slightly off", constant: "LINE_NEAR_DEGPS" },
		"0111": { name: "Slightly off", constant: "LINE_NEAR_DEGPS" },
		"1100": { name: "Off centre", constant: "LINE_FAR_DEGPS" },
		"0011": { name: "Off centre", constant: "LINE_FAR_DEGPS" },
		"1000": { name: "Outer only", constant: "LINE_SUPER_COOL_AND_FAR_AND_NONCHALANT" },
		"0001": { name: "Outer only", constant: "LINE_SUPER_COOL_AND_FAR_AND_NONCHALANT" },
		"1011": { name: "Outer only (ish)", constant: "LINE_SUPER_COOL_AND_FAR_AND_NONCHALANT" },
		"1101": { name: "Outer only (ish)", constant: "LINE_SUPER_COOL_AND_FAR_AND_NONCHALANT" },
		"1111": { name: "Cross-junction", constant: "// used to be lost" },
		"0101": { name: "Sensor failure??", constant: "// sensor failiure??" },
		"1010": { name: "Sensor failure??", constant: "// sensor failiure??" },
		"0100": { name: "Impossible", constant: "// impossible case" },
		"0010": { name: "Impossible", constant: "// impossible case" },
	};

	// --- Line follower, ported from line_follow.c ---
	let lastCorrection = 0;
	let lastSide = 0;

	function lineFollow(bits: string): { degps: number; lost: boolean; constant: string } {
		switch (bits) {
			case "0000":
				if (lastCorrection !== 0) {
					if (Math.abs(lastCorrection) === LINE_SUPER_COOL) {
						return { degps: Math.sign(lastCorrection) * LINE_HORSE, lost: true, constant: "LINE_HORSE_DEGPS" };
					}
					return { degps: lastCorrection, lost: true, constant: "last_correction" };
				}
				break;
			case "0001":
				lastCorrection = -LINE_SUPER_COOL;
				lastSide = -1;
				return { degps: -LINE_SUPER_COOL, lost: false, constant: CASES[bits].constant };
			case "1000":
				lastCorrection = LINE_SUPER_COOL;
				lastSide = 1;
				return { degps: LINE_SUPER_COOL, lost: false, constant: CASES[bits].constant };
			case "0010":
			case "0111":
				lastCorrection = 0;
				lastSide = -1;
				return { degps: -LINE_NEAR, lost: false, constant: CASES[bits].constant };
			case "0100":
			case "1110":
				lastCorrection = 0;
				lastSide = 1;
				return { degps: LINE_NEAR, lost: false, constant: CASES[bits].constant };
			case "0011":
				lastCorrection = 0;
				lastSide = -1;
				return { degps: -LINE_FAR, lost: false, constant: CASES[bits].constant };
			case "1100":
				lastCorrection = 0;
				lastSide = 1;
				return { degps: LINE_FAR, lost: false, constant: CASES[bits].constant };
			case "0110": {
				// a one-tick counter-steer if we came straight back from an outer sensor
				const straight = -lastCorrection;
				lastCorrection = 0;
				return { degps: straight, lost: false, constant: CASES[bits].constant };
			}
			case "1011":
				// leaves state alone so a prior 1000 still triggers the horse turn
				return { degps: LINE_SUPER_COOL, lost: false, constant: CASES[bits].constant };
			case "1101":
				return { degps: -LINE_SUPER_COOL, lost: false, constant: CASES[bits].constant };
			case "1001":
				lastCorrection = 0;
				break;
			default:
				// 0101, 1010, 1111
				lastCorrection = 0;
				return { degps: 0, lost: false, constant: CASES[bits].constant };
		}
		// turn back towards where the line was last seen
		return { degps: lastSide * LINE_FAR, lost: true, constant: "lastSide * LINE_FAR_DEGPS" };
	}

	// --- Robot state ---
	let x = 0;
	// start slightly off the line so there's something to watch
	let y = 6;
	let heading = 6;
	let headingRef = 0; // what the encoders think "straight" is
	let lagBuffer: string[] = [];
	let sinceSampleMs = 0;
	let edgeSamples = 0;
	let outerOnlyMs = 0;
	let trail: { x: number; y: number }[] = [];
	let trailCountdown = 0;

	// What the template reads, copied out once per frame
	let view = $state({
		x: 0,
		y: 0,
		heading: 0,
		headingRef: 0,
		bitsSeen: "0110",
		bitsUsed: "0110",
		degps: 0,
		lost: false,
		constant: "// we chilling",
		ridingEdge: false,
		trail: [] as { x: number; y: number }[],
	});
	let edgeRelease = $state(true);
	let running = $state(true);
	let message = $state("");
	let messageTimeout: ReturnType<typeof setTimeout> | undefined;

	function say(text: string) {
		message = text;
		clearTimeout(messageTimeout);
		messageTimeout = setTimeout(() => (message = ""), 3500);
	}

	function readSensors(): string {
		const rad = (heading * Math.PI) / 180;
		return (["oL", "iL", "iR", "oR"] as const)
			.map((key) => {
				// the line is straight along y = 0, so only the lateral position matters
				const sensorY = y + SENSOR_LATERAL[key] * Math.cos(rad);
				return Math.abs(sensorY) < LINE_HALF_WIDTH ? "1" : "0";
			})
			.join("");
	}

	function placeOnLine(newHeading = 0) {
		y = 0;
		heading = newHeading;
		headingRef = newHeading;
		lastCorrection = 0;
		lastSide = 0;
		edgeSamples = 0;
		outerOnlyMs = 0;
		lagBuffer = [];
	}

	function nudge() {
		const side = Math.random() < 0.5 ? -1 : 1;
		y += side * (5 + Math.random() * 3);
		heading += side * (4 + Math.random() * 4);
		say("Bumped. The encoders didn't see that, so it's up to the sensors.");
	}

	function sloppyTurn() {
		const side = Math.random() < 0.5 ? -1 : 1;
		placeOnLine(side * 12);
		say("Came out of a pivot 12° crooked. The encoders now think crooked is straight.");
	}

	function step(dtMs: number) {
		const dt = dtMs / 1000;
		const bitsSeen = readSensors();
		lagBuffer.push(bitsSeen);
		while (lagBuffer.length > SENSOR_LAG_MS) lagBuffer.shift();
		const bitsUsed = lagBuffer[0];

		const result = lineFollow(bitsUsed);

		sinceSampleMs += dtMs;
		if (sinceSampleMs >= ENCODER_SAMPLE_MS) {
			sinceSampleMs -= ENCODER_SAMPLE_MS;
			// drive.c: if exactly one outer sensor sees the line, the heading hold is
			// pulling against the line follower, and it stays that way for 300 ms,
			// re-zero the heading reference where the robot is now
			const outerSide = bitsUsed[0] !== bitsUsed[3];
			const headingPull = headingRef - heading;
			const opposes = result.degps !== 0 && Math.sign(headingPull) !== 0 && Math.sign(headingPull) !== Math.sign(result.degps);
			if (edgeRelease && outerSide && !result.lost && opposes) {
				if (++edgeSamples >= EDGE_RELEASE_SAMPLES) {
					headingRef = heading;
					edgeSamples = 0;
				}
			} else {
				edgeSamples = 0;
			}
		}

		const target = headingRef + DEG_OFFSET_PER_DEGPS * result.degps;
		const turn = Math.max(-MAX_TURN_DEGPS, Math.min(MAX_TURN_DEGPS, (target - heading) * HEADING_RESPONSE_PER_S));
		heading += turn * dt;

		const rad = (heading * Math.PI) / 180;
		x += SPEED_MMPS * Math.cos(rad) * dt;
		y += SPEED_MMPS * Math.sin(rad) * dt;

		const outerOnly = bitsUsed === "0001" || bitsUsed === "1000";
		outerOnlyMs = outerOnly || result.lost ? outerOnlyMs + dtMs : Math.max(0, outerOnlyMs - dtMs * 2);

		if (--trailCountdown <= 0) {
			trailCountdown = 20;
			trail.push({ x, y });
			if (trail.length > 400) trail.shift();
		}

		if (Math.abs(y) > 32) {
			say("Fully lost. Picking it up and putting it back on the line, as is tradition.");
			placeOnLine(0);
			trail = [];
		}

		view.bitsSeen = bitsSeen;
		view.bitsUsed = bitsUsed;
		view.degps = result.degps;
		view.lost = result.lost;
		view.constant = result.constant;
	}

	$effect(() => {
		if (!running) return;
		let frame: number;
		let last = performance.now();
		const loop = (now: number) => {
			// the real loop runs at 1 kHz, so step in 1 ms increments
			const elapsed = Math.min(now - last, 50);
			last = now;
			for (let i = 0; i < Math.round(elapsed); i++) step(1);
			view.x = x;
			view.y = y;
			view.heading = heading;
			view.headingRef = headingRef;
			view.ridingEdge = outerOnlyMs > 600;
			view.trail = trail.slice();
			frame = requestAnimationFrame(loop);
		};
		frame = requestAnimationFrame(loop);
		return () => cancelAnimationFrame(frame);
	});

	// --- Drawing ---
	let width = $state(700);
	const height = 220;
	const xScale = 0.5; // px per mm along the track
	const yScale = 3.4; // px per mm sideways, so sideways is exaggerated ~7x
	const robotScreenX = $derived(width * 0.72);

	function sx(worldX: number) {
		return robotScreenX + (worldX - view.x) * xScale;
	}
	function sy(worldY: number) {
		return height / 2 - worldY * yScale;
	}

	const trailPath = $derived(
		view.trail
			.filter((p) => sx(p.x) > -10)
			.map((p, i) => `${i === 0 ? "M" : "L"} ${sx(p.x).toFixed(1)} ${sy(p.y).toFixed(1)}`)
			.join(" "),
	);

	const sensorDots = $derived(
		(["oL", "iL", "iR", "oR"] as const).map((key, i) => {
			const rad = (view.heading * Math.PI) / 180;
			const lateral = SENSOR_LATERAL[key];
			return {
				key,
				cx: sx(view.x - lateral * Math.sin(rad)),
				cy: sy(view.y + lateral * Math.cos(rad)),
				on: view.bitsUsed[i] === "1",
			};
		}),
	);

	const headingTip = $derived.by(() => {
		const rad = (view.heading * Math.PI) / 180;
		return { x: sx(view.x + 60 * Math.cos(rad)), y: sy(view.y + 60 * Math.sin(rad)) };
	});
	const refTip = $derived.by(() => {
		const rad = (view.headingRef * Math.PI) / 180;
		return { x: sx(view.x + 60 * Math.cos(rad)), y: sy(view.y + 60 * Math.sin(rad)) };
	});

	const status = $derived(
		view.lost
			? "Lost: steering back towards where it last saw the line"
			: view.ridingEdge
				? "Riding the edge of the line"
				: view.bitsUsed === "0110"
					? "On the line"
					: "Correcting",
	);
	const direction = $derived(view.degps > 0 ? "left" : view.degps < 0 ? "right" : "straight");
</script>

<div class="container">
	<div class="header">
		<h3>Line follower, simulated</h3>
		<div class="controls">
			<button onclick={nudge}>Nudge it</button>
			<button onclick={sloppyTurn}>Sloppy turn</button>
			<label class="toggle">
				<input type="checkbox" bind:checked={edgeRelease} />
				Edge-release fix
			</label>
			<button onclick={() => (running = !running)}>{running ? "Pause" : "Play"}</button>
		</div>
	</div>

	<div class="floor" bind:clientWidth={width}>
		<svg {width} {height} viewBox="0 0 {width} {height}" role="img" aria-label="Top-down view of the robot's four line sensors following a projected line">
			<rect x="0" y={sy(LINE_HALF_WIDTH)} {width} height={LINE_HALF_WIDTH * 2 * yScale} class="line" />
			<path d={trailPath} class="trail" />
			<line x1={sx(view.x)} y1={sy(view.y)} x2={refTip.x} y2={refTip.y} class="ref-arrow" />
			<line x1={sx(view.x)} y1={sy(view.y)} x2={headingTip.x} y2={headingTip.y} class="heading-arrow" />
			<line x1={sensorDots[0].cx} y1={sensorDots[0].cy} x2={sensorDots[3].cx} y2={sensorDots[3].cy} class="sensor-bar" />
			{#each sensorDots as dot (dot.key)}
				<circle cx={dot.cx} cy={dot.cy} r="6" class="sensor" class:on={dot.on} />
			{/each}
			<text x="8" y={height - 8} class="axis-note">sideways ×7, so angles look steeper than they are</text>
		</svg>
		{#if message}
			<div class="message">{message}</div>
		{/if}
	</div>

	<div class="readout">
		<div class="bits">
			{#each ["oL", "iL", "iR", "oR"] as label, i (label)}
				<div class="bit" class:on={view.bitsUsed[i] === "1"}>
					<span class="bit-value">{view.bitsUsed[i]}</span>
					<span class="bit-label">{label}</span>
				</div>
			{/each}
		</div>
		<div class="numbers">
			<div class="row"><span class="label">Status</span><span class="value">{status}</span></div>
			<div class="row"><span class="label">Table says</span><span class="value mono">{view.constant}</span></div>
			<div class="row">
				<span class="label">Correction</span>
				<span class="value">{Math.abs(view.degps)}°/s {direction}</span>
			</div>
			<div class="row">
				<span class="label">Heading vs "straight"</span>
				<span class="value">{view.heading.toFixed(1)}° vs {view.headingRef.toFixed(1)}°</span>
			</div>
		</div>
	</div>

	<div class="explanation">
		<p>
			The four dots are the line sensors on the axle, read through the same 70&nbsp;ms of lag the real circuit had.
			Their pattern goes through the lookup table from <code>line_follow.c</code>, constant names and all. The table's
			answer doesn't steer the wheels directly: it shifts the heading that the encoder PD tries to hold (the
			<span class="ref-text">faint arrow</span> is what the encoders think "straight" is).
		</p>
		<p>
			Turn the fix off and hit <strong>Sloppy turn</strong>: the robot settles on the edge of the line, with the
			encoders pulling one way and the sensors the other, neither winning. Turn it back on and, after 300&nbsp;ms of
			that argument, the encoders give in and accept the current heading as straight.
		</p>
		<p class="fine-print">
			The lookup table, gains and lag come from the firmware and report. How fast the wheels respond is invented.
		</p>
	</div>
</div>

<style lang="scss">
	@use "../../../../variables.scss" as *;

	.container {
		margin: $space-md 0;
		padding: $space-sm;
		background: linear-gradient(135deg, rgba($primary-color, 0.03) 0%, rgba($secondary-color, 0.03) 100%);
		border: 1px solid rgba($primary-color, 0.15);
		border-radius: $border-radius;
	}

	.header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		flex-wrap: wrap;
		gap: $space-xs;
		margin-bottom: $space-sm;

		h3 {
			margin: 0;
			font-size: 1.1rem;
			color: $text-color;
		}
	}

	.controls {
		display: flex;
		gap: $space-xs;
		align-items: center;
		flex-wrap: wrap;

		button {
			background: transparent;
			border: 1px solid $mid-tone;
			color: $hint-color;
			padding: 0.4rem 0.8rem;
			cursor: pointer;
			border-radius: $border-radius;
			transition: all 0.2s ease;
			font-size: 0.85rem;

			&:hover {
				border-color: $primary-color;
				color: $primary-color;
			}
		}

		.toggle {
			display: flex;
			align-items: center;
			gap: 0.3rem;
			font-size: 0.85rem;
			color: $hint-color;
			cursor: pointer;
			padding: 0.4rem 0.6rem;

			input {
				accent-color: $accent-color;
			}
		}
	}

	.floor {
		position: relative;
		// roughly the colour of the lab floor under a projector
		background: #e8edf1;
		border: 1px solid rgba($primary-color, 0.2);
		border-radius: $border-radius;
		overflow: hidden;

		svg {
			display: block;
		}
	}

	.line {
		fill: #8a7466;
	}

	.trail {
		fill: none;
		stroke: $secondary-color;
		stroke-width: 2;
		opacity: 0.7;
	}

	.heading-arrow {
		stroke: $primary-color;
		stroke-width: 2.5;
		stroke-linecap: round;
	}

	.ref-arrow {
		stroke: $primary-color;
		stroke-width: 2;
		stroke-dasharray: 4 4;
		opacity: 0.35;
	}

	.sensor-bar {
		stroke: #1f6f43;
		stroke-width: 4;
		stroke-linecap: round;
	}

	.sensor {
		fill: #fff;
		stroke: #1f6f43;
		stroke-width: 2;

		&.on {
			fill: $accent-color;
		}
	}

	.axis-note {
		@include mono-font;
		font-size: 10px;
		fill: rgba(0, 0, 0, 0.4);
	}

	.message {
		position: absolute;
		top: $space-xs;
		left: $space-xs;
		right: $space-xs;
		padding: 0.35rem 0.6rem;
		background: rgba(255, 255, 255, 0.9);
		border-radius: $border-radius;
		font-size: 0.85rem;
		color: $text-color;
	}

	.readout {
		display: flex;
		flex-wrap: wrap;
		gap: $space-sm;
		margin-top: $space-sm;
		padding: $space-sm;
		background: rgba($primary-color, 0.05);
		border-radius: $border-radius;
	}

	.bits {
		display: flex;
		gap: 0.4rem;
		align-items: center;
	}

	.bit {
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		width: 2.6rem;
		height: 3.2rem;
		border: 1px solid $mid-tone;
		border-radius: $border-radius;
		background: white;
		transition: background $transition-fast;

		&.on {
			background: $accent-color;
			border-color: $accent-color;
		}

		.bit-value {
			@include mono-font;
			font-size: 1.2rem;
			font-weight: 600;
			color: $text-color;
		}

		.bit-label {
			font-size: 0.7rem;
			color: $hint-color;
		}

		&.on .bit-label {
			color: $text-color;
		}
	}

	.numbers {
		flex: 1;
		min-width: 15rem;
		display: flex;
		flex-direction: column;
		gap: 0.2rem;
		font-size: 0.85rem;

		.row {
			display: flex;
			justify-content: space-between;
			gap: $space-xs;
		}

		.label {
			color: $hint-color;
			white-space: nowrap;
		}

		.value {
			color: $text-color;
			text-align: right;
			overflow-wrap: anywhere;
		}

		.mono {
			@include mono-font;
			font-size: 0.75rem;
		}
	}

	.explanation {
		margin-top: $space-sm;
		font-size: 0.9rem;
		color: $hint-color;

		p {
			margin: 0.5rem 0;
		}

		.ref-text {
			color: $primary-color;
			opacity: 0.6;
		}

		.fine-print {
			font-size: 0.8rem;
			opacity: 0.8;
		}
	}
</style>
