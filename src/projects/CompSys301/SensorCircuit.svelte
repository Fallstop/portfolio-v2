<script lang="ts">
    // Approximate voltages measured at each stage of the breadboard circuit.
    const stages = [
        { name: "High-pass filter and bias", white: "1.4 ± 0.7", line: "1.4 ± 0.3" },
        { name: "Buffered peak detector", white: "2.0 ± 0.1", line: "1.6 ± 0.1" },
        { name: "Schmitt trigger", white: "4.1", line: "0.2" },
    ];
</script>

<figure>
    <div class="circuit">
        {#each stages as stage, i}
            <div class="stage">
                <strong>{stage.name}</strong>
                <svg viewBox="0 0 250 158" aria-hidden="true">
                    {#if i === 0}
                        <!-- Phototransistor, load resistor, coupling capacitor and bias divider. -->
                        <path d="M36 22h20 M46 22v10L28 43 M28 36v27 M28 55l18 12v36
                            M46 131v12 m-10 0h20 m-17 4h14 m-11 4h8" />
                        <path class="solid" d="M46 67l-10 -2 4 -6Z" />
                        <path d="M2 27l15 10 -3 -7 M17 37l-8 0 M2 41l15 10 -3 -7 M17 51h-8" />
                        <rect x="41" y="103" width="10" height="28" />
                        <path d="M46 80h54 M100 68v24 M108 68v24 M108 80h136 m-6 -6 6 6 -6 6
                            M156 22h20 M166 22v10 M166 60v43 M166 131v12 m-10 0h20 m-17 4h14 m-11 4h8" />
                        <rect x="161" y="32" width="10" height="28" />
                        <rect x="161" y="103" width="10" height="28" />
                        <circle cx="46" cy="80" r="3" />
                        <circle cx="166" cy="80" r="3" />
                        <text x="46" y="15">5 V</text>
                        <text x="166" y="15">5 V</text>
                        <text x="86" y="122">47 kΩ</text>
                        <text x="104" y="58">1 µF</text>
                        <text x="210" y="51">120 kΩ</text>
                        <text x="206" y="122">47 kΩ</text>
                    {:else if i === 1}
                        <!-- The diode sits inside the first op-amp's feedback loop. -->
                        <path d="M3 80H50 M50 31v68l60 -34Z M110 65h15 M125 56v18l15 -9Z M140 56v18
                            M140 65h90v15h14 m-6 -6 6 6 -6 6 M50 50H31V25h47 M116 25h40v69
                            M156 122v21 m-10 0h20 m-17 4h14 m-11 4h8 M207 65v39 m-12 0h24
                            M195 112h24 M207 112v31 m-10 0h20 m-17 4h14 m-11 4h8" />
                        <rect x="78" y="20" width="38" height="10" />
                        <rect x="151" y="94" width="10" height="28" />
                        <circle cx="156" cy="65" r="3" />
                        <circle cx="207" cy="65" r="3" />
                        <text x="62" y="55">−</text>
                        <text x="62" y="85">+</text>
                        <text x="97" y="14">10 kΩ</text>
                        <text x="116" y="113">68 kΩ</text>
                        <text x="227" y="130">1 µF</text>
                    {:else}
                        <!-- Positive feedback sets the two switching thresholds. -->
                        <path d="M3 80h22 M61 80h63 M124 31v68l60 -34Z M124 50H92V28 m-10 0h20
                            M184 65h59 m-6 -6 6 6 -6 6 M82 80v51h36 M160 131h49V65" />
                        <rect x="25" y="75" width="36" height="10" />
                        <rect x="118" y="126" width="42" height="10" />
                        <circle cx="82" cy="80" r="3" />
                        <circle cx="209" cy="65" r="3" />
                        <text x="136" y="55">−</text>
                        <text x="136" y="85">+</text>
                        <text x="92" y="20">1.8 V</text>
                        <text x="43" y="64">10 kΩ</text>
                        <text x="139" y="118">195 kΩ</text>
                    {/if}
                </svg>
                <div class="readings">
                    <div><span>White</span> {stage.white} V</div>
                    <div><span>Black line</span> {stage.line} V</div>
                </div>
            </div>
        {/each}
    </div>
    <figcaption>One of the six sensor circuits, with our breadboard measurements at the output of each stage.</figcaption>
</figure>

<style lang="scss">
    figure { container-type: inline-size; }
    .circuit {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: $space-sm;
        padding: $space-sm;
        background: #101929;
        border-radius: $border-radius;
        color: #fff;
        text-align: center;
        font-size: $font-size-sm;
    }
    svg {
        width: min(100%, 17rem);
        display: block;
        margin: .75rem auto;
        fill: none;
        stroke: #c3cfe0;
        stroke-width: 1.8;
        stroke-linejoin: round;
        stroke-linecap: round;
    }
    text, circle, .solid { fill: currentColor; stroke: none; }
    text { font-size: 15px; text-anchor: middle; }
    .readings {
        font-variant-numeric: tabular-nums;
        max-width: 14rem;
        margin-inline: auto;
        div {
            display: flex;
            justify-content: space-between;
            gap: .5rem;
            padding-block: .2rem;
            border-top: 1px solid #344257;
            &:last-child { color: #ffb357; }
        }
    }
    @container (max-width: 42rem) {
        .circuit { grid-template-columns: 1fr; }
        .stage + .stage { border-top: 1px solid #50647a; padding-top: $space-sm; }
    }
    @container (min-width: 27rem) and (max-width: 42rem) {
        .stage {
            display: grid;
            grid-template-columns: 1.2fr 1fr;
            align-items: center;
            gap: $space-xs $space-sm;
        }
        svg { grid-column: 1; grid-row: 1 / 3; margin-block: 0; }
        strong { align-self: end; }
        .readings { width: 100%; align-self: start; }
    }
</style>
