<script lang="ts">
    import type { Snippet } from "svelte";
    import clip from "./u-turn.mp4";
    import poster from "./u-turn.webp";

    let { children }: { children: Snippet } = $props();
</script>

<div class="turn">
    <div>{@render children()}</div>
    <video
        controls
        playsinline
        muted
        preload="none"
        src={clip}
        {poster}
        width="540"
        height="960"
        aria-label="HorseBot drives along a projected line beside the laptop and turns on the spot"
    ></video>
</div>

<style lang="scss">
    .turn {
        display: grid;
        grid-template-columns: 1fr min(36%, 16rem);
        align-items: center;
        gap: $space-smd;
        margin-bottom: $space-smd;
    }
    video {
        display: block;
        width: 100%;
        height: auto;
        border-radius: $border-radius;
    }
    @media (max-width: $mobile-breakpoint) {
        .turn { grid-template-columns: 1fr; }
        video { width: min(78%, 18rem); margin-inline: auto; }
    }
</style>
