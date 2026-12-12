<!-- Adapted from slide 10 of Statecharts, one tick at a time. -->
<figure>
    <svg viewBox="10 40 620 440" role="img" aria-label="Record a small chart with KIELER, replay it in the browser, reduce any disagreement to a test case, fix it and repeat.">
        <circle cx="320" cy="260" r="180" fill="none" stroke="#1769d6" stroke-width="2.5" stroke-dasharray="10 8" />
        <g fill="none" stroke="#1769d6" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">
            <path d="M436 133h12v-12" />
            <path d="M448 376v12h12" />
            <path d="M204 387h-12v12" />
            <path d="M193 144v-12h-12" />
        </g>
        <g transform="translate(320 80)">
            <rect x="-130" y="-32" width="260" height="64" rx="32" />
            <text y="-4">A small chart</text>
            <text class="detail" y="18">What should this do?</text>
        </g>
        <g transform="translate(500 260)">
            <rect class="reference" x="-120" y="-32" width="240" height="64" rx="32" />
            <text y="-4">KIELER runs it</text>
            <text class="detail" y="18">Record each tick</text>
        </g>
        <g transform="translate(320 440)">
            <rect x="-135" y="-32" width="270" height="64" rx="32" />
            <text y="-4">The Lab replays it</text>
            <text class="detail" y="18">Compare every value</text>
        </g>
        <g transform="translate(140 260)">
            <rect x="-120" y="-32" width="240" height="64" rx="32" />
            <text y="-4">Shrink, then fix</text>
            <text class="detail" y="18">Keep the test</text>
        </g>
        <text class="detail" x="320" y="254">Every</text>
        <text class="detail" x="320" y="277">change</text>
    </svg>
    <div class="counts">
        <div><strong>1,292</strong> charts recorded with KIELER</div>
        <div><strong>8,480</strong> random charts compared</div>
        <div><strong>3</strong> bugs found in KIELER itself</div>
    </div>
</figure>

<style>
    figure {
        display: grid;
        align-items: center;
        grid-template-columns: 1.3fr 1fr;
        gap: 2rem;
        color: #283246;
    }
    svg { display: block; width: 100%; }
    text { font: bold 21px system-ui, sans-serif; text-anchor: middle; fill: #111a2c; }
    .detail { font: 18px system-ui, sans-serif; fill: #536075; }
    rect { fill: #e9effa; stroke: #7d889b; stroke-width: 1.5; }
    .reference { stroke: #182030; stroke-width: 3; }
    .counts { display: grid; gap: 1rem; line-height: 1.3; }
    .counts strong { display: block; color: #7a1452; font-size: 2rem; }
    @media (max-width: 48rem) {
        figure { grid-template-columns: 100%; gap: 1rem; }
        svg { max-width: 28rem; margin-inline: auto; }
        .counts { margin-inline: auto; gap: .4rem; font-size: .9rem; }
        .counts div { display: flex; align-items: baseline; gap: .75rem; }
        .counts strong { flex: 0 0 4.5em; text-align: right; font-size: 1.15rem; }
    }
</style>
