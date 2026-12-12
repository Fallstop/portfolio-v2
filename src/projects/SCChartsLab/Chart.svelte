<script lang="ts">
    import { onMount } from "svelte";
    import washer from "./washer.svg";
    import washerTrace from "./washer-trace.svg";
    import turnstile from "./turnstile.svg";
    import turnstileTrace from "./turnstile-trace.svg";
    import washerSource from "./Washer.sctx?raw";
    import turnstileSource from "./Turnstile.sctx?raw";

    // The two runs are the four ticks in the VS Code screenshots and the
    // Turnstile program from slide 8. The SVGs are the deck's renderer at the last tick.
    const site = "https://sccharts.jmw.nz";
    const runs = {
        Washer: {
            source: washerSource,
            inputs: [
                { start: false, full: false, timeUp: false },
                { start: true },
                { start: false, full: true },
                { full: false }
            ],
            diagram: washer,
            trace: washerTrace,
            alt: "The drum starts filling on tick two. On tick three the drum is full and the motor starts. It stays on through tick four.",
            notes: [
                "The washing machine is idle.",
                "Someone presses Start. The drum starts filling.",
                "The drum is full. The motor starts on this very tick.",
                "The full signal has gone low again. The motor is still running."
            ]
        },
        Turnstile: {
            source: turnstileSource,
            inputs: [{ coin: false, push: false }, { coin: true }, { coin: false, push: true }],
            diagram: turnstile,
            trace: turnstileTrace,
            alt: "A coin unlocks the turnstile on tick two. A push locks it again on tick three and adds one to the count.",
            notes: [
                "The turnstile is locked.",
                "A coin goes in. The turnstile unlocks.",
                "One person has passed through. The turnstile locks again."
            ]
        }
    };

    let { name }: { name: keyof typeof runs } = $props();
    const run = $derived(runs[name]);
    let frame: HTMLIFrameElement | undefined = $state();
    let mounted = $state(false);
    let selected = $state(0);
    let manual = $state(false);
    const tick = $derived(selected || run.notes.length);

    onMount(() => { mounted = true; });

    function send(command: string, fields: Record<string, unknown> = {}) {
        frame?.contentWindow?.postMessage({ type: "sccharts-lab", version: 1, command, ...fields }, site);
    }

    function receive(event: MessageEvent) {
        if (!frame || event.origin !== site || event.source !== frame.contentWindow) return;
        const message = event.data;
        if (message?.type !== "sccharts-lab" || message.version !== 1) return;
        // A failed or mismatched embed leaves the complete recorded example in place.
        if (message.event === "error" || (message.event === "ready" && message.compiled?.chart !== name)) {
            selected = 0;
            return;
        }
        if (message.event === "ready") {
            // Populate the history without the shared-link tour covering the diagram.
            for (const inputs of run.inputs) send("step", { inputs });
        } else if (message.event === "tick" && message.ticks === run.inputs.length) {
            selected = !message.error && run.notes[message.tick - 1] ? message.tick : 0;
        }
    }

    function seek(tick: number) {
        send("rewind", { tick });
    }

    // Play the run once as it comes into view. Selecting a tick takes over immediately.
    const live = $derived(selected > 0);
    $effect(() => {
        if (!frame || !live || manual || !window.IntersectionObserver || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
        let timers: number[] = [];
        const observer = new IntersectionObserver(([entry]) => {
            if (!entry.isIntersecting) return;
            observer.disconnect();
            timers = run.notes.map((_, i) => window.setTimeout(() => seek(i + 1), 950 * i));
        }, { threshold: 0.5 });
        observer.observe(frame);
        return () => {
            observer.disconnect();
            timers.forEach(id => clearTimeout(id));
        };
    });
</script>

<svelte:window onmessage={receive} />

<figure>
    <div class="diagram" class:tall={name === "Washer"}>
        <img src={run.diagram} aria-hidden={live} alt="{name} statechart at tick {run.notes.length}" />
        {#if mounted}
            <iframe
                bind:this={frame}
                class:live
                inert={!live}
                src="{site}/embed/?view=diagram&controls=0&source=parent"
                onload={() => send("setSource", { source: run.source })}
                title="{name} running in SCCharts Lab"
                loading="lazy"
            ></iframe>
        {/if}
    </div>
    <div class="history">
        <div class="ticks" role="group" aria-label="Show {name} at a particular tick">
            <span>Tick</span>
            {#each run.notes as note, i}
                <button
                    type="button"
                    disabled={!live}
                    aria-pressed={tick === i + 1}
                    aria-label="Tick {i + 1}. {note}"
                    onclick={() => { manual = true; seek(i + 1); }}
                >{i + 1}</button>
            {/each}
        </div>
        <div class="trace">
            <img src={run.trace} alt={run.alt} width="362" height="186" />
            <i style:--columns={run.notes.length} style:--index={tick - 1}></i>
        </div>
        <div class="note" aria-live={manual ? "polite" : "off"}><b>Tick {tick}</b> {run.notes[tick - 1]}</div>
    </div>
</figure>

<style>
    figure {
        display: grid;
        grid-template-columns: 1fr 1fr;
        align-items: center;
        gap: clamp(1rem, 3vw, 2.5rem);
        color: #111a2c;
        font-size: 1rem;
    }
    .diagram {
        position: relative;
        height: 22rem;
    }
    .diagram.tall { height: 31rem; }
    .diagram img, iframe {
        position: absolute;
        inset: 0;
        object-fit: contain;
        height: 100%;
        width: 100%;
        margin: 0;
        border: 0;
    }
    iframe { opacity: 0; }
    iframe.live { opacity: 1; background: white; }
    .history { min-width: 0; }
    .ticks {
        display: flex;
        align-items: center;
        font: 700 1rem ui-monospace, monospace;
        margin-bottom: .375rem;
    }
    /* The deck's timing diagram has a 96-unit label and 264 units of signal. */
    .ticks span {
        box-sizing: border-box;
        width: calc(96 / 362 * 100%);
        padding-right: 3.3%;
        text-align: right;
    }
    button {
        flex: 1;
        font: inherit;
        min-height: 2.75rem;
        cursor: pointer;
        color: #7a1452;
        background: #f1f4fa;
        border: none;
        border-inline: 2px solid white;
        border-radius: .5rem;
    }
    button:disabled { cursor: default; background: white; }
    button[aria-pressed="false"]:enabled:hover { background: #f5e6ef; }
    button[aria-pressed="true"] { background: #7a1452; color: white; }
    .trace { position: relative; }
    .trace img { display: block; width: 100%; height: auto; }
    .trace i {
        position: absolute;
        inset: 0 auto 0 calc(96 / 362 * 100%);
        width: calc(264 / 362 * 100% / var(--columns));
        transform: translateX(calc(var(--index) * 100%));
        background: rgb(23 105 214 / 9%);
    }
    .note { min-height: 3lh; margin-top: 1rem; line-height: 1.45; }
    .note b { margin-right: .4em; color: #7a1452; }
    @media (max-width: 48rem) {
        figure { grid-template-columns: 100%; max-width: 28rem; margin-inline: auto; }
        .diagram { height: min(22rem, 83vw); }
        .diagram.tall { height: min(31rem, 125vw); }
    }
    @media print { iframe { display: none; } }
</style>
