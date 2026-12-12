<script lang="ts">
    import { onMount } from "svelte";
    import poster from "./exploded.webp";
    import animation from "./layers.mp4";

    // The 97 Blender frames include both endpoints. The poster is the last frame.
    const last = 96;
    const fps = 24;
    let video: HTMLVideoElement;
    let frame = $state(last);
    let available = $state(false);
    let loading = $state(false);
    let playing = $state(false);
    let playback = 0;

    onMount(() => {
        available = Boolean(video.canPlayType("video/mp4"));
        return () => cancelAnimationFrame(playback);
    });

    // Keep at most one seek in flight, even when dragging faster than the decoder.
    function seek() {
        if (video.seeking || !video.readyState) return;
        if (Math.round(video.currentTime * fps) !== frame) {
            video.currentTime = frame / fps;
        }
    }

    function scrub(value: number) {
        cancelAnimationFrame(playback);
        playing = false;
        frame = value;
        if (!video.src) {
            loading = true;
            video.preload = "auto";
            video.src = animation;
        } else {
            seek();
        }
    }

    function toggle() {
        if (playing) return scrub(frame);
        if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
            scrub(frame > last / 2 ? 0 : last);
            return;
        }
        scrub(frame);
        playing = true;
        if (!loading) animate();
    }

    function ready() {
        loading = false;
        seek();
        if (playing) animate();
    }

    function animate() {
        const start = frame;
        const end = start > last / 2 ? 0 : last;
        let began: number;
        function step(now: number) {
            if (!playing) return;
            began ??= now;
            const t = Math.min(1, (now - began) / 3000);
            frame = Math.round(start + (end - start) * t * t * (3 - 2 * t));
            seek();
            if (t === 1) {
                playing = false;
                return;
            }
            playback = requestAnimationFrame(step);
        }

        playback = requestAnimationFrame(step);
    }
</script>

<figure>
    <div class="viewer">
        <video
            bind:this={video}
            {poster}
            muted
            playsinline
            preload="none"
            width="1104"
            height="920"
            aria-label="A Blender render of the chess pieces, acrylic, laser-cut grille and four circuit boards"
            onloadedmetadata={seek}
            onloadeddata={ready}
            onseeked={seek}
            onerror={() => { cancelAnimationFrame(playback); available = false; }}
        ></video>
        {#if available}
            <div class="controls">
                <button type="button" onclick={toggle} disabled={loading}>
                    {loading ? "Loading…" : playing ? "Pause" : frame > last / 2 ? "Assemble" : "Take apart"}
                </button>
                <input
                    type="range"
                    aria-label="Separate the layers of the chessboard"
                    aria-valuetext={frame === 0 ? "Assembled" : frame === last ? "Taken apart" : Math.round(frame * 100 / last) + "% apart"}
                    min="0"
                    max={last}
                    value={frame}
                    oninput={(event) => scrub(event.currentTarget.valueAsNumber)}
                />
            </div>
        {/if}
        <noscript><a href={animation}>Watch the board come apart</a></noscript>
    </div>
    <figcaption>Our board in Blender, right down to the copper tracks on the four PCBs.</figcaption>
</figure>

<style lang="scss">
    .viewer {
        background: #080e17;
        border-radius: $border-radius;
        overflow: hidden;
    }

    a {
        display: block;
        color: white;
        padding: 1rem;
    }

    video {
        display: block;
        width: 100%;
        height: auto;
    }

    .controls {
        display: flex;
        align-items: center;
        gap: 1rem;
        padding: .65rem 1rem;
        color: white;
    }

    input {
        min-width: 0;
        flex: 1;
        accent-color: #8bfad1;
        height: 2.75rem;
        cursor: ew-resize;
    }

    button {
        font: inherit;
        font-size: $font-size-sm;
        font-weight: $font-weight-semibold;
        color: inherit;
        background: #213044;
        border: 1px solid #50647a;
        border-radius: .375rem;
        min-height: 2.75rem;
        min-width: 6.75rem;
        cursor: pointer;

        &:hover { background: #344960; }
    }
</style>
