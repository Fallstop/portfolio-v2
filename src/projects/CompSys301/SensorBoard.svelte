<script lang="ts">
    import MarkdownImage from "$lib/components/markdown/MarkdownImage.svelte";
    import type { ResponsiveImage } from "$lib/types";

    let { board }: { board: ResponsiveImage } = $props();
</script>

<figure>
    <div class="robot">
        <MarkdownImage src={board} alt="HorseBot with two junction sensors at the front corners and four line sensors above the axle:full:borderless" />
        <!-- Projected from the six phototransistor positions in the Blender scene. -->
        <svg viewBox="0 0 1000 615" aria-hidden="true">
            <g class="junctions">
                <path d="M118 96V288L153 323H299L344 359H374L408 325 M118 154H248" />
                <circle cx="258" cy="154" r="10" />
                <circle cx="414" cy="318" r="10" />
                <text x="118" y="78">Junctions</text>
            </g>
            <g class="axle">
                <path d="M364 66V93L447 177 M447 177L507 158 M455 186L521 171 M464 195L535 183 M473 204L550 195 M447 177L473 204" />
                <circle cx="512" cy="155" r="6.5" />
                <circle cx="526" cy="167" r="6.5" />
                <circle cx="541" cy="180" r="6.5" />
                <circle cx="556" cy="192" r="6.5" />
                <text x="364" y="48">Line following</text>
            </g>
        </svg>
    </div>
    <figcaption>Our sensor PCB on a Blender reconstruction of the lab robot. The battery pack is at the front.</figcaption>
</figure>

<style lang="scss">
    .robot {
        position: relative;
        overflow: hidden;
        border-radius: $border-radius;
        :global(a), :global(img) { display: block; }
    }
    svg {
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        pointer-events: none;
        stroke: white;
        stroke-width: 2.4;
        stroke-linejoin: round;
        fill: none;
    }
    path, circle { filter: drop-shadow(0 1px 1px #101929); }
    text {
        font-size: 22px;
        font-weight: 700;
        text-anchor: middle;
        stroke: none;
        fill: #101929;
    }
    @media (max-width: 630px) {
        text { font-size: 34px; }
        svg { stroke-width: 3.5; }
    }
</style>
