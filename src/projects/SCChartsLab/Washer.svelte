<script lang="ts">
    import MarkdownImage from "$lib/components/markdown/MarkdownImage.svelte";
    import type { ResponsiveImage } from "$lib/types";

    let { kieler, lab }: { kieler: ResponsiveImage; lab: ResponsiveImage } = $props();
</script>

<figure>
    <div class="histories">
        <div class="original">
            <b>KIELER</b>
            <MarkdownImage
                src={kieler}
                sizes="1440px"
                alt="KIELER’s simulation sidebar lists full as false, true, false, false and motor as true, true, false, false. Newest first.:raw:borderless"
            />
        </div>
        <div class="fork">
            <b>SCCharts Lab</b>
            <MarkdownImage
                src={lab}
                sizes="1440px"
                alt="The same run in SCCharts Lab. In column three both full and motor turn green. In column four only motor is green.:raw:borderless"
            />
        </div>
    </div>
    <figcaption>The same four ticks in both VS Code extensions. Open either screenshot to see the whole window.</figcaption>
</figure>

<style>
    .histories {
        display: grid;
        grid-template-columns: 310fr 535fr;
        gap: 1.25rem;
    }
    b {
        display: block;
        margin-bottom: .45rem;
        color: #536075;
        font: 700 .95rem ui-monospace, monospace;
    }
    /* Show the simulation histories at the same scale. Keep the original
       screenshots in the lightbox, including the source and diagram. */
    .original { --width: 310; --left: 73; --top: 642; }
    .fork { --width: 535; --left: 563; --top: 763; }
    .histories :global(a) {
        display: block;
        position: relative;
        overflow: hidden;
        aspect-ratio: var(--width) / 240;
        outline: 1px solid #dce2ec;
        border-radius: .35rem;
    }
    .histories :global(a:focus-visible) { outline: 2px solid #1769d6; }
    .histories :global(img) {
        position: absolute;
        max-width: none;
        width: calc(1440 / var(--width) * 100%);
        left: calc(-100% * var(--left) / var(--width));
        top: calc(-100% * var(--top) / 240);
        height: auto;
    }
    @media (max-width: 48rem) {
        .histories { grid-template-columns: 100%; }
        .original, .fork { width: 100%; margin-inline: auto; }
        .original { max-width: 20rem; }
        .fork { max-width: 34rem; }
    }
</style>
