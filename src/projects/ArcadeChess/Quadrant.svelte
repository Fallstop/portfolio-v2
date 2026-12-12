<script lang="ts">
    import { onMount, tick } from "svelte";
    import { Box, ZoomIn, ZoomOut, X } from "@lucide/svelte";
    import MarkdownImage from "$lib/components/markdown/MarkdownImage.svelte";
    import sensors from "./sensors.webp?responsive=gallery";
    import cpu from "./cpu.webp?responsive=gallery";
    import type { inspect, View } from "./quadrant";

    const captions: Record<View, string> = {
        Front: "Sixteen squares, four LEDs per square and another sixteen LEDs along the two outside edges.",
        Back: "The tracks from the sixteen sensors converge on the two multiplexers either side of the ATmega.",
        Square: "The little black component between the four LEDs is an SS49E Hall effect sensor.",
        Multiplexers: "B1 and B2, above and below the microcontroller, each select one of eight sensors.",
        Amplifier: "U3 amplifies the two readings around a midpoint of 2.5 V. Flip a magnet over and the voltage swings the other way.",
        ATmega: "U4 reads the sensors and runs the lights on this quadrant. The silver can on the left is its 16 MHz crystal.",
        ESP32: "We fitted this Wi-Fi module to just one of the four boards. It talks to all four ATmegas over the same serial bus."
    };
    const views = Object.keys(captions) as View[];
    let canvas: HTMLCanvasElement;
    let active = $state<View>("Front");
    let viewer = $state.raw<Awaited<ReturnType<typeof inspect>>>();
    let mounted = $state(false);
    let loading = $state(false);
    let failed = $state(false);
    let showParts = $state(true);

    onMount(() => {
        mounted = true;
        return () => {
            mounted = false;
            viewer?.dispose();
        };
    });

    function toggleParts() {
        showParts = !showParts;
        viewer?.setPartsVisible(showParts);
    }

    async function toggle() {
        if (viewer) {
            viewer.dispose();
            viewer = undefined;
            showParts = true;
            return;
        }
        loading = true;
        try {
            const { inspect } = await import("./quadrant");
            if (!mounted) return;
            const result = await inspect(canvas, view => active = view);
            if (!mounted) return result.dispose();
            viewer = result;
            await tick();
            canvas.focus({ preventScroll: true });
        } catch {
            failed = true;
        } finally {
            loading = false;
        }
    }
</script>

<figure>
    <div class="faces" hidden={!!viewer}>
        <MarkdownImage
            src={sensors} sizes="(min-width: 930px) 432px, 48vw"
            alt="The playing side of a quadrant. Four LEDs surround each Hall sensor, with two more rows of LEDs along the edges.:full:borderless"
        />
        <MarkdownImage
            src={cpu} sizes="(min-width: 930px) 432px, 48vw"
            alt="Tracks on the underside lead to the multiplexers and ATmega in the middle. The ESP32 is in the top right.:full:borderless"
        />
    </div>
    <canvas
        bind:this={canvas}
        hidden={!viewer}
        tabindex="0"
        aria-label="3D chessboard quadrant. Drag or use arrow keys to rotate, plus and minus to zoom, Home to reset."
    ></canvas>
    {#if mounted}
        <div class="tools">
            {#if failed}
                <span role="status">3D is unavailable. Open either image to zoom in.</span>
            {:else}
                <button type="button" class="toggle" onclick={toggle} disabled={loading} aria-expanded={!!viewer}>
                    {#if viewer}
                        <X size={18} /> Close 3D
                    {:else}
                        <Box size={18} /> {loading ? "Loading PCB…" : "Inspect PCB in 3D"}
                    {/if}
                </button>
                {#if viewer}
                    {#each views as view}
                        <button type="button" aria-pressed={active === view} onclick={() => viewer?.lookAt(view)}>{view}</button>
                    {/each}
                    <div class="inspection">
                        <button type="button" onclick={toggleParts}>{showParts ? "Hide parts" : "Show parts"}</button>
                        <button type="button" aria-label="Zoom out" onclick={() => viewer?.zoom(1.35)}><ZoomOut size={18} /></button>
                        <button type="button" aria-label="Zoom in" onclick={() => viewer?.zoom(1 / 1.35)}><ZoomIn size={18} /></button>
                    </div>
                {/if}
            {/if}
        </div>
    {/if}
    <figcaption>
        {#if viewer}
            <span aria-live="polite">{captions[active]}</span>
            Drag or use the arrow keys to rotate. Right-drag or use two fingers to pan.
        {:else}
            The two sides of the same 200 mm board. Only one of the four gets the ESP32, the silver module at the top right.
        {/if}
    </figcaption>
</figure>

<style lang="scss">
    .faces {
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 1rem;
        &:not([hidden]) { display: grid; }
        :global(img) { display: block; cursor: zoom-in; }
    }

    canvas:not([hidden]) {
        display: block;
        width: 100%;
        height: clamp(15rem, 57vw, 33rem);
        max-height: 64svh;
        cursor: grab;
        &:active { cursor: grabbing; }
    }

    .tools, .inspection {
        display: flex;
        gap: .35rem;
        align-items: center;
        justify-content: center;
    }

    .tools {
        flex-wrap: wrap;
        margin-top: .875rem;
    }

    .inspection button:first-child { min-width: 6rem; }

    figcaption span {
        display: block;
        color: $text-color;
    }

    button {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: .5rem;
        cursor: pointer;
        min-width: 2.75rem;
        min-height: 2.75rem;
        padding: .4rem .7rem;
        border-radius: .375rem;
        font: inherit;
        font-size: $font-size-sm;
        color: $primary-color;
        border: 1px solid $mid-tone;
        background: white;

        &.toggle { border-color: currentColor; font-weight: $font-weight-semibold; }
        &:hover { background: #f7f1f8; }
        &[aria-pressed="true"] { background: $primary-color; border-color: $primary-color; color: white; }
    }

    @media (max-width: 520px) {
        .faces { gap: .5rem; }
    }

    @media print {
        canvas, .tools { display: none !important; }
        .faces[hidden] { display: grid; }
    }
</style>
