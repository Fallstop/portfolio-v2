<script lang="ts">
    import { traces } from "./scope";

    let lights = $state(true);
    const readings = $derived(lights ? traces.on : traces.off);
    const reference = $derived(average(lights ? traces.off.white : traces.on.black));

    function average(samples: number[]) {
        return samples.reduce((sum, v) => sum + v, 0) / samples.length / 100;
    }

    function points(samples: number[]) {
        return samples.map((v, i) => `${i + 0.5},${500 - v}`).join(" ");
    }
</script>

<figure>
    <div class="scope">
        <div class="toolbar">
            <button
                type="button"
                role="switch"
                aria-label="Lab lights"
                aria-checked={lights}
                onclick={() => lights = !lights}
            >
                Lab lights <span class="switch"></span> {lights ? "On" : "Off"}
            </button>
            <div class="legend" aria-live="polite" aria-atomic="true">
                <span class="white">White <b>{average(readings.white).toFixed(2)} V</b></span>
                <span class="black">Black line <b>{average(readings.black).toFixed(2)} V</b></span>
            </div>
        </div>
        <div class="plot" role="img" aria-label="Sensor voltage over 25 milliseconds. White flickers more than black. The dashed line marks the average for {lights ? 'white with the lights off' : 'black with the lights on'}, {reference.toFixed(2)} V.">
            <div class="volts">
                {#each [5, 4, 3, 2, 1, 0] as v}<span>{v} V</span>{/each}
            </div>
            <svg viewBox="0 0 250 500" preserveAspectRatio="none" aria-hidden="true">
                <path d="M0 {500 - reference * 100}h250" />
                <polyline class="white" points={points(readings.white)} />
                <polyline class="black" points={points(readings.black)} />
            </svg>
            <span class="reference" class:above={!lights}>
                {lights ? "White, lights off" : "Black line, lights on"} · {reference.toFixed(2)} V
            </span>
            <div class="time">
                {#each [0, 5, 10, 15, 20, 25] as ms}<span>{ms} ms</span>{/each}
            </div>
        </div>
    </div>
    <figcaption>25 ms of oscilloscope data across the phototransistor’s 47 kΩ load. The numbers are the average voltages with the lab lights {lights ? "on" : "off"}.</figcaption>
</figure>

<style lang="scss">
    .scope {
        color: white;
        background: #101929;
        padding: $space-sm clamp(.75rem, 3vw, 1.5rem);
        border-radius: $border-radius;
        font-size: $font-size-sm;
        font-variant-numeric: tabular-nums;
    }

    .toolbar, .legend, button {
        display: flex;
        align-items: center;
    }
    .toolbar {
        justify-content: space-between;
        flex-wrap: wrap;
        gap: .75rem;
    }
    button {
        gap: .625rem;
        background: #233149;
        color: inherit;
        font: inherit;
        font-weight: $font-weight-semibold;
        border-radius: .375rem;
        border: 1px solid #50647a;
        padding: 0 .875rem;
        min-height: 2.75rem;
        cursor: pointer;

        &:hover { background: #344960; }
        &:focus-visible { outline: 2px solid white; outline-offset: 3px; }
    }
    .switch {
        border-radius: 1rem;
        padding: .1875rem;
        width: 2.25rem;
        box-sizing: border-box;
        background: #65768c;

        &::before {
            content: "";
            display: block;
            background: white;
            width: .875rem;
            height: .875rem;
            border-radius: 50%;
        }
    }
    [aria-checked="true"] .switch {
        background: #8bfad1;
        &::before { margin-left: auto; background: #101929; }
    }

    .legend { gap: clamp(1rem, 3vw, 2rem); }
    .legend span { display: flex; gap: .375rem; flex-wrap: wrap; }
    .white { color: #fff; }
    .black { color: #ffb357; }

    .plot {
        position: relative;
        margin: 1.25rem 1rem 1.75rem 2rem;
        height: clamp(8rem, 19vw, 13rem);
        color: #acbdd3;
        font-size: $font-size-xs;
        line-height: 1;
    }
    svg {
        display: block;
        width: 100%;
        height: 100%;
        background-size: 20% 20%;
        background-image: linear-gradient(#344257 1px, transparent 1px),
            linear-gradient(90deg, #344257 1px, transparent 1px);
        box-shadow: 1px 1px #344257;
    }
    polyline {
        stroke: currentColor;
        fill: none;
        stroke-width: 2;
        stroke-linejoin: round;
        vector-effect: non-scaling-stroke;
    }
    path {
        stroke: #acbdd3;
        stroke-dasharray: 5 4;
        vector-effect: non-scaling-stroke;
    }
    .reference {
        position: absolute;
        right: .4rem;
        bottom: 13%;
        display: flex;
        align-items: center;
        gap: .4rem;
        color: #d8e1ed;
        &.above { bottom: auto; top: 10%; }
        &::before { content: ""; width: 1.6rem; border-top: 1px dashed #acbdd3; }
    }
    .volts, .time {
        position: absolute;
        display: flex;
        justify-content: space-between;
        white-space: nowrap;
    }
    .volts {
        inset: -.5em calc(100% + .5rem) -.5em auto;
        flex-direction: column;
    }
    .time {
        inset: calc(100% + .65rem) 0 auto;
        span { width: 0; display: flex; justify-content: center; }
    }

    @media (scripting: none), print {
        button { background: none; border: 0; padding: 0; }
        .switch { display: none; }
    }
</style>
