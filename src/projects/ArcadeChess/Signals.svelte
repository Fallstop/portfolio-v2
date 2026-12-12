<script lang="ts">
    import voltages from "./voltages.webp";
</script>

<figure>
    <div class="signal">
        <a href={voltages} data-lightbox-single data-pswp-width="662" data-pswp-height="674">
            <img src={voltages} width="662" height="674" loading="lazy" alt="Six of the sixteen Hall sensors in the web debugger read more than a volt below their midpoint." />
        </a>
        <div class="path">
            <div class="nodes" aria-label="Four independent ATmega328PB controllers">
                {#each [0, 1, 2, 3] as i}
                    <div class:reading={i === 0}>AVR {i}</div>
                {/each}
                <svg viewBox="0 0 400 22" preserveAspectRatio="none" aria-hidden="true">
                    <path d="M50 0V12H350V0 M150 0V12 M250 0V12 M200 12V22" />
                </svg>
            </div>
            <span>Shared UART · 38,400 baud</span>
            <strong>ESP32</strong>
            <span>WebSocket over Wi-Fi</span>
            <strong>Rust game server</strong>
            <div class="outputs">
                <svg viewBox="0 0 400 22" preserveAspectRatio="none" aria-hidden="true">
                    <path d="M100 22V10H300V22 M200 10V0" />
                </svg>
                <div>Web interface</div>
                <div>Stockfish engine</div>
            </div>
        </div>
    </div>
    <figcaption>Live readings from the first quadrant (AVR 0). Each number is the voltage on a square relative to its midpoint. Blue and green tell us which way up the magnets are.</figcaption>
</figure>

<style lang="scss">
    .signal {
        display: grid;
        grid-template-columns: minmax(12rem, 19rem) minmax(18rem, 26rem);
        align-items: center;
        justify-content: center;
        gap: clamp(1.5rem, 4vw, 4rem);
    }

    img { width: 100%; height: auto; display: block; border-radius: .375rem; }

    .path {
        --ink: #163e85;
        display: flex;
        flex-direction: column;
        align-items: center;
        color: var(--ink);
        line-height: 1.35;
        font-family: ui-monospace, monospace;
        font-size: clamp(.79rem, 1.5vw, .92rem);
    }

    .nodes, .outputs {
        width: 100%;
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        text-align: center;
    }

    .outputs { grid-template-columns: 1fr 1fr; }
    svg {
        grid-column: 1 / -1;
        width: 100%;
        height: 1.3rem;
        stroke: currentColor;
        fill: none;
        stroke-width: 1.5;
    }

    .nodes > div, .outputs > div, strong {
        padding: .45rem .2rem;
        margin: 0 .15rem;
        border: 1.5px solid var(--ink);
        border-radius: .25rem;
        font-weight: 600;
    }

    strong { min-width: 54%; text-align: center; }
    .nodes .reading { background: var(--ink); color: white; }
    span {
        color: $hint-color;
        display: grid;
        justify-items: center;
        font-size: .94em;

        &::before, &::after {
            content: "";
            background: var(--ink);
            width: 1.5px;
            height: .9rem;
            margin: .18rem 0 0;
        }
        &::before { margin: 0 0 .18rem; }
        &:nth-child(2)::before { height: 0; }
    }

    @media (max-width: 610px) {
        .signal { grid-template-columns: 1fr; gap: 1.25rem; }
        a { width: min(80%, 16rem); justify-self: center; }
    }
</style>
