<script lang="ts">
    import type { Snippet } from "svelte";
    import clip from "./u-turn.mp4";
    import poster from "./u-turn.webp";
    import practice from "./practice.mp4";
    import maze from "./practice.webp";

    let { children }: { children: Snippet } = $props();
</script>

<div class="turn">
    <div>{@render children()}</div>
    <figure>
        <video
            controls
            playsinline
            muted
            preload="none"
            src={clip}
            {poster}
            width="540"
            height="960"
            aria-label="HorseBot turns and drifts off the projected line beside the laptop"
        ></video>
        <figcaption>Saturday afternoon, twelve minutes after we committed “working u-turns!!”.</figcaption>
    </figure>
    <figure>
        <video
            controls
            playsinline
            muted
            preload="none"
            src={practice}
            poster={maze}
            width="720"
            height="1280"
            aria-label="HorseBot turning at junctions and following the line through the practice maze"
        ></video>
        <figcaption>Later that evening: HorseBot completing the full practice maze.</figcaption>
    </figure>
</div>

<style lang="scss">
    .turn {
        display: grid;
        grid-template-columns: 1fr repeat(2, 24%);
        align-items: start;
        gap: $space-sm;
        margin-bottom: $space-smd;
    }
    .turn > div { align-self: center; }
    figure { margin: 0; }
    video {
        display: block;
        width: 100%;
        height: auto;
        border-radius: $border-radius;
    }
    @media (max-width: 48rem) {
        .turn { grid-template-columns: 1fr 1fr; }
        .turn > div { grid-column: 1 / -1; }
        figure { width: min(100%, 16rem); margin-inline: auto; }
    }
</style>
