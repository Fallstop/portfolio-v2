<script lang="ts">
    import sweep from "./motor-4khz.csv?raw";

    // The PSoC converts signed motor commands into 8-bit PWM compare values.
    const samples = sweep.trim().split("\n").slice(1).map(row => row.split(",").map(Number));
    const points = (wheel: 1 | 2) => samples
        .map(row => `${row[0] + 128},${-row[wheel]}`).join(" ");

    // Outside the deadband, from the motor response table in our report.
    const tests = [
        { khz: 3.91, difference: 0.28, whine: "Loud" },
        { khz: 7.81, difference: 0.49, whine: "Quiet" },
        { khz: 15.6, difference: 0.94, whine: "None" },
        { khz: 31.3, difference: 1.18, whine: "None" },
    ];
</script>

<figure>
    <div class="sweeps">
        <div>
            <strong>Wheel speed at 3.91 kHz</strong>
            <div class="legend">
                <span class="left">Left</span>
                <span class="right">Right</span>
                <span>mm/s</span>
            </div>
            <div class="plot" role="img" aria-label="Both wheels go from about 800 mm/s in reverse at 0% duty to 800 mm/s forwards at full duty. Both are stationary over a band around 50%.">
                <div class="speed">
                    {#each [800, 400, 0, -400, -800] as v}<span>{v}</span>{/each}
                </div>
                <svg viewBox="0 -800 256 1600" preserveAspectRatio="none" aria-hidden="true">
                    <path d="M0 0H256 M128 -800V800" />
                    <polyline class="left" points={points(1)} />
                    <polyline class="right" points={points(2)} />
                </svg>
                <div class="duty">
                    {#each [0, 25, 50, 75, 100] as duty}<span>{duty}%</span>{/each}
                </div>
            </div>
            <div class="axis">PWM duty cycle</div>
        </div>
        <div class="results">
            <strong>Mean absolute encoder difference</strong>
            <div class="labels">
                <span>PWM</span>
                <span>Counts per sample</span>
                <span>Whine</span>
            </div>
            {#each tests as { khz, difference, whine }}
                <div class="result">
                    <span>{khz} kHz</span>
                    <div class="measure">
                        <div><i style:width={`${100 * difference / 1.2}%`}></i></div>
                        {difference.toFixed(2)}
                    </div>
                    <span>{whine}</span>
                </div>
            {/each}
        </div>
    </div>
    <figcaption>The flat bit around 50% is the motor deadband. We also measured how closely the wheels stayed in step at four PWM frequencies. A smaller difference between the two encoder counts is better.</figcaption>
</figure>

<style lang="scss">
    .sweeps {
        background: #101929;
        color: white;
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(min(100%, 19rem), 1fr));
        gap: $space-md;
        border-radius: $border-radius;
        padding: $space-smd clamp(.875rem, 3vw, 1.5rem);
        font-size: $font-size-sm;
        font-variant-numeric: tabular-nums;
    }
    strong {
        display: block;
        font-size: $font-size-base;
        margin-bottom: $space-xs;
    }
    .legend, .labels, .axis, .plot {
        color: #c3cfe0;
        font-size: $font-size-xs;
    }
    .legend {
        display: flex;
        gap: $space-sm;
        span:last-child { margin-left: auto; }
    }
    .left { color: #8bfad1; }
    .right { color: #ffb357; }
    .legend .left::before, .legend .right::before {
        content: "";
        display: inline-block;
        width: 1.4rem;
        margin-right: .38rem;
        border-top: 2px solid;
        vertical-align: middle;
    }
    .legend .right::before { border-top-style: dashed; }
    .plot {
        position: relative;
        margin: 1.1rem 1.1rem 1.9rem 2.4rem;
        height: 10rem;
        line-height: 1;
    }
    svg {
        display: block;
        width: 100%;
        height: 100%;
        overflow: visible;
        background-image: linear-gradient(#344257 1px, transparent 1px),
            linear-gradient(90deg, #344257 1px, transparent 1px);
        background-size: 25% 25%;
        box-shadow: 1px 1px #344257;
    }
    path, polyline {
        fill: none;
        stroke: #778ba4;
        vector-effect: non-scaling-stroke;
    }
    polyline {
        stroke: currentColor;
        stroke-width: 2;
        stroke-linejoin: round;
        &.right { stroke-dasharray: 5 3; }
    }
    .speed, .duty {
        position: absolute;
        display: flex;
        justify-content: space-between;
    }
    .speed {
        flex-direction: column;
        inset: -.5em calc(100% + .5rem) -.5em auto;
        text-align: right;
    }
    .duty {
        inset: calc(100% + .55rem) 0 auto;
        span { width: 0; display: flex; justify-content: center; }
    }
    .axis { text-align: center; }
    .results {
        display: grid;
        grid-template-rows: auto auto repeat(4, minmax(2.7rem, 1fr));
    }
    .labels, .result {
        display: grid;
        grid-template-columns: 4.1rem 1fr 2.5rem;
        align-items: center;
        gap: .65rem;
        span:last-child { text-align: right; }
    }
    .labels { margin-bottom: $space-xs; }
    .result {
        border-top: 1px solid #344257;
        white-space: nowrap;
    }
    .measure {
        display: grid;
        grid-template-columns: 1fr 2.1rem;
        align-items: center;
        gap: .5rem;
        text-align: right;
        i { display: block; height: .6rem; background: #93a9c4; }
    }
    .labels + .result i { background: #8bfad1; }
</style>
