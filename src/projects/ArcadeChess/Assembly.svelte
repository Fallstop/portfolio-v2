<script lang="ts">
    import { onMount } from "svelte";
    import { Layers, Layers2, Pause } from "@lucide/svelte";
    import poster from "./exploded.webp";
    import animation from "./layers.mp4";

    const fps = 24;
    const last = 96;
    const width = 1104;
    const height = 920;

    let video: HTMLVideoElement;
    let canvas: HTMLCanvasElement;
    let context: CanvasRenderingContext2D | null;
    let available = $state(false);
    let loading = $state(false);
    let painted = $state(false);
    let frame = $state(last);
    let playing = $state(false);
    let playback = 0;

    onMount(() => {
        available = !!video.canPlayType('video/mp4; codecs="avc1.640028"');
        return () => cancelAnimationFrame(playback);
    });

    function fallback() {
        cancelAnimationFrame(playback);
        available = painted = playing = false;
    }

    // H.264 has no alpha channel. The lower half of each frame carries its
    // matte, so the colour and transparency stay in sync even on a fast seek.
    function paint() {
        if (video.seeking || video.readyState < 2) return;
        context ??= canvas.getContext("2d", { willReadFrequently: true });
        if (!context) return fallback();
        context.drawImage(video, 0, 0);
        const image = context.getImageData(0, 0, width, height * 2);
        const pixels = image.data;
        const stride = width * height * 4;
        for (let i = 0; i < stride; i += 4) {
            const alpha = pixels[stride + i];
            pixels[i + 3] = alpha < 8 ? 0 : alpha > 247 ? 255 : alpha;
        }
        context.putImageData(image, 0, 0, 0, 0, width, height);
        painted = true;
        seek();
    }

    // Keep one seek in flight. The completion handler picks up the latest
    // slider position if the reader moves faster than the decoder.
    function seek() {
        if (video.seeking || !video.readyState) return;
        if (Math.round(video.currentTime * fps) !== frame) video.currentTime = frame / fps;
    }

    function scrub(value: number) {
        cancelAnimationFrame(playback);
        playing = false;
        frame = value;
        if (!video.src) {
            loading = true;
            video.src = animation;
        } else {
            seek();
        }
    }

    function toggle() {
        if (playing) return scrub(frame);
        if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
            return scrub(frame > last / 2 ? 0 : last);
        }
        scrub(frame);
        playing = true;
        if (!loading) animate();
    }

    function ready() {
        loading = false;
        paint();
        if (playing) animate();
    }

    function animate() {
        const start = frame;
        const end = start > last / 2 ? 0 : last;
        let began: number;
        function step(now: number) {
            if (!playing) return;
            began ??= now;
            const t = Math.min(1, (now - began) / 3400);
            frame = Math.round(start + (end - start) * t * t * (3 - 2 * t));
            seek();
            if (t === 1) playing = false;
            else playback = requestAnimationFrame(step);
        }
        playback = requestAnimationFrame(step);
    }
</script>

<figure>
    <div class="board">
        <img
            src={poster}
            {width}
            {height}
            alt="The chess pieces, acrylic, open wooden grid, four circuit boards and base, separated vertically."
            class:painted
        />
        <canvas bind:this={canvas} {width} height={height * 2} hidden={!painted} aria-hidden="true"></canvas>
        <video
            bind:this={video}
            hidden muted playsinline
            preload="auto"
            aria-hidden="true"
            onloadedmetadata={seek}
            onloadeddata={ready}
            onseeked={paint}
            onerror={fallback}
        ></video>
    </div>
    {#if available}
        <div class="controls">
            <button type="button" onclick={toggle} disabled={loading}>
                {#if loading}
                    Loading…
                {:else if playing}
                    <Pause size={18} /> Pause
                {:else if frame > last / 2}
                    <Layers2 size={18} /> Assemble
                {:else}
                    <Layers size={18} /> Take apart
                {/if}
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
    <figcaption>Our design in Blender. The laser-cut grid leaves room for the light from each set of four LEDs to spread out before it reaches the diffuser.</figcaption>
</figure>

<style lang="scss">
    .board, .controls {
        max-width: 47rem;
        margin-inline: auto;
    }

    .board {
        position: relative;
        overflow: hidden;

        img, canvas { width: 100%; height: auto; }
        img { display: block; }
        .painted { visibility: hidden; }
        canvas { position: absolute; inset: 0; }
    }

    .controls {
        display: flex;
        align-items: center;
        gap: 1rem;
    }

    input {
        min-width: 0;
        flex: 1;
        accent-color: $primary-color;
        height: 2.75rem;
        cursor: ew-resize;
    }

    button {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: .45rem;
        min-width: 7.75rem;
        min-height: 2.75rem;
        padding: .4rem;
        border: 1px solid $primary-color;
        border-radius: .375rem;
        background: transparent;
        font: inherit;
        font-size: $font-size-sm;
        font-weight: $font-weight-semibold;
        color: $primary-color;
        cursor: pointer;

        &:hover { background: #f7f1f8; }
    }

    @media print {
        .controls { display: none; }
    }
</style>
