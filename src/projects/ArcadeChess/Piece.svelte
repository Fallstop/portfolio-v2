<script lang="ts">
    let { piece }: { piece: string } = $props();
    const type = $derived(piece.toLowerCase());
</script>

<svg viewBox="0 0 48 48" aria-hidden="true" class:white={piece === piece.toUpperCase()}>
    {#if type === "p"}
        <path d="M13 38v-3c5-1 7-6 7-11a8 8 0 1 1 8 0c0 5 2 10 7 11v3z"/>
        <path class="detail" d="M19 26h10"/>
    {:else if type === "n"}
        <path d="M13 37c1-6 7-8 10-15l-10 5-5-5 9-11 1-6 6 5c11 1 15 12 12 27z"/>
        <path class="detail" d="M14 18l3-2m6 6 2-4m0-4q9 5 7 16"/>
    {:else if type === "b"}
        <circle cx="24" cy="7" r="3"/>
        <path d="M13 37c1-5 7-5 7-10-10-5-1-15 4-18 5 3 14 13 4 18 0 5 6 5 7 10z"/>
        <path class="detail" d="m27 14-5 6m-3 8h10"/>
    {:else if type === "r"}
        <path d="M10 8h6v6h5V8h6v6h5V8h6v11l-6 4v8l4 6H12l4-6v-8l-6-4z"/>
        <path class="detail" d="M15 22h18M16 31h16"/>
    {:else if type === "q"}
        <path d="m9 16 8 6 1-12 6 10 6-10 1 12 8-6-6 14 2 7H13l2-7z"/>
        <circle cx="9" cy="15" r="2.4"/><circle cx="18" cy="10" r="2.4"/>
        <circle cx="30" cy="10" r="2.4"/><circle cx="39" cy="15" r="2.4"/>
        <path class="detail" d="M15 28h18M15 32h18"/>
    {:else}
        <path d="M24 4v12m-5-8h10" stroke-width="3.5"/>
        <path d="M13 37l2-8C4 15 15 11 24 17c9-6 20-2 9 12l2 8z"/>
        <path class="detail" d="M24 17v9m-9 3h18m-18 4h18"/>
    {/if}
    <path d="M12 36h24l2 5H10z"/>
</svg>

<style>
    svg {
        width: 94%;
        fill: #152237;
        stroke: #0b1527;
        stroke-width: 1.8;
        stroke-linejoin: round;
        stroke-linecap: round;
    }
    .detail { fill: none; stroke: #d3e5f9; }
    .white { fill: #fffdf2; }
    .white .detail { stroke: #0b1527; }
</style>
