<script lang="ts">
    import MarkdownImage from "$lib/components/markdown/MarkdownImage.svelte";
    import type { ResponsiveImage } from "$lib/types";

    let { kieler, lab }: { kieler: ResponsiveImage; lab: ResponsiveImage } = $props();

    const site = "https://sccharts.jmw.nz";
    // Replay the screenshots' inputs (idle, start, full, idle). The guide's default tour fills a tick later.
    const example = "example=learn/hierarchy/washer";
    const run = "#run=N4IgbiBcCMA0IEMAuUAs8WQNqgM5IQCdMAzBAG1wFN4SBXc8qMymkJASwFsqBVAB2YVqAX1h4CxKEkJ0qYiUVLC29RtNnzxINU0gtRAXRFA";
    const modes = ["KIELER", "SCCharts Lab", "Run it"];
    let mode = $state(modes[1]);
    let frame: HTMLIFrameElement | undefined = $state();
    let height = $state(590);

    function resize(event: MessageEvent) {
        if (!frame || event.source !== frame.contentWindow || event.origin !== site) return;
        const message = event.data;
        if (message?.type !== "sccharts-lab" || message.version !== 1 || message.event !== "resize") return;
        if (Number.isFinite(message.height)) height = Math.max(320, Math.min(1200, message.height));
    }
</script>

<svelte:window onmessage={resize} />

<figure>
    <div role="group" aria-label="Washing machine simulation">
        {#each modes as name}
            <button type="button" aria-pressed={mode === name} onclick={() => mode = name}>{name}</button>
        {/each}
    </div>
    {#if mode === "Run it"}
        <iframe
            bind:this={frame}
            src="{site}/embed/?{example}&view=sim&height=auto{run}"
            title="Step through the washing machine in SCCharts Lab"
            {height}
        ></iframe>
        <figcaption>
            Step back to tick 2, then forwards to tick 3. Watch the motor as the drum fills.
            <a href="{site}/playground/?{example}{run}">Open in the playground</a>
        </figcaption>
    {:else}
        {@const original = mode === "KIELER"}
        <MarkdownImage
            src={original ? kieler : lab}
            alt={original
                ? "The KIELER simulation history lists four comma-separated values per variable in the bottom left:full:borderless"
                : "SCCharts Lab highlights Washing in red and shows the motor switching on in column three:full:borderless"}
        />
        <figcaption>
            {original
                ? "KIELER in VS Code. Look for the motor history at the bottom left."
                : "In column three, full and motor both go green. One tick later the motor is still on."}
            <noscript>
                <a href={kieler.full.src}>View the KIELER screenshot</a>
            </noscript>
        </figcaption>
    {/if}
</figure>

<style lang="scss">
    [role="group"] {
        display: flex;
        width: fit-content;
        max-width: 100%;
        padding: .25rem;
        margin: 0 auto 1rem;
        border-radius: .6rem;
        background: #f0eef2;

        @media (scripting: none), print { display: none; }
    }
    button {
        min-height: 2.75rem;
        border: none;
        padding: .375rem clamp(.5rem, 2vw, 1rem);
        color: $primary-color;
        background: transparent;
        font: inherit;
        font-weight: $font-weight-semibold;
        font-size: $font-size-sm;
        cursor: pointer;
        border-radius: .375rem;

        &[aria-pressed="true"] {
            background: $primary-color;
            color: white;
        }
        &:focus-visible {
            outline-offset: .125rem;
        }
    }
    iframe, figure :global(img) {
        display: block;
        box-sizing: border-box;
        width: 100%;
        border: 1px solid $mid-tone;
        border-radius: $border-radius;
    }
</style>
