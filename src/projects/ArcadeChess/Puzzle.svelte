<script lang="ts">
    import Piece from "./Piece.svelte";
    import { position, replies } from "./position";

    const names: Record<string, string> = { k: "king", q: "queen", n: "knight", b: "bishop", r: "rook", p: "pawn" };
    const squares = Array.from(position, (_, i) => "abcdefgh"[i % 8] + (8 - Math.floor(i / 8)));
    const cells: HTMLButtonElement[] = [];
    let cursor = $state(position.indexOf("R"));
    let from = $state("");
    let to = $state("");
    const result = $derived(replies[from + to]);

    function pieceAt(square: string) {
        if (to && square === from) return ".";
        return position[squares.indexOf(square === to ? from : square)];
    }

    function describe(piece: string) {
        if (piece === ".") return "empty";
        const side = piece === piece.toUpperCase() ? "White" : "Black";
        return side + " " + names[piece.toLowerCase()];
    }

    function reset() {
        if (from) cells[squares.indexOf(from)].focus({ preventScroll: true });
        from = "";
        to = "";
    }

    function reveal() {
        from = "g6";
        to = "h5";
    }

    function choose(square: string) {
        if (to) return;
        if (square === from) reset();
        else if (replies[from + square]) to = square;
        else if (/[A-Z]/.test(pieceAt(square))) from = square;
    }

    function navigate(event: KeyboardEvent, index: number) {
        if (event.key === "Escape") return reset();
        const moves: Record<string, number> = {
            ArrowLeft: index % 8 ? -1 : 0,
            ArrowRight: index % 8 === 7 ? 0 : 1,
            ArrowUp: -8,
            ArrowDown: 8
        };
        if (event.key in moves) {
            event.preventDefault();
            cells[index + moves[event.key]]?.focus();
        }
    }
</script>

<div class="puzzle">
    <div class="board" role="group" aria-label="White to move. Use arrow keys to move and Enter to choose a square. Escape resets.">
        {#each squares as square, i}
            {@const piece = pieceAt(square)}
            {@const legal = !to && !!replies[from + square]}
            <button
                type="button"
                bind:this={cells[i]}
                tabindex={i === cursor ? 0 : -1}
                onfocus={() => cursor = i}
                onkeydown={(event) => navigate(event, i)}
                onclick={() => choose(square)}
                aria-label={square + ", " + describe(piece) + (legal ? ", legal destination" : "")}
                aria-pressed={square === from && !to}
                aria-disabled={!!to || (!legal && !/[A-Z]/.test(piece))}
                class:dark={(i + Math.floor(i / 8)) % 2 === 1}
                class:selected={square === from || square === to}
                class:legal
                class:capture={legal && piece !== "."}
            >
                {#if piece !== "."}<Piece {piece}/>{/if}
                {#if i % 8 === 0}<span class="rank">{square[1]}</span>{/if}
                {#if i >= 56}<span class="file">{square[0]}</span>{/if}
            </button>
        {/each}
    </div>

    <div class="notes">
        <h3>White to move</h3>
        <div aria-live="polite" aria-atomic="true">
            {#if result}
                {@const [move, reply, mate] = result}
                {#if mate === 0}
                    <p><strong>{move} holds!</strong> After {reply}, Qg6+ sends the king back to h8. Repeat for a draw. If the knight blocks instead, Qxh6 is mate.</p>
                    <p>In the real game White gave check on h6 instead. The knight took the queen and Black went on to mate on move 33.</p>
                {:else if move === "Qh6+"}
                    <p><strong>{move} {reply}</strong><br/>That’s exactly what happened in the original game. Black gave mate eight moves later.</p>
                {:else if mate === 1}
                    <p><strong>{move} {reply}</strong><br/>Black gives checkmate immediately.</p>
                {:else}
                    <p><strong>{move} {reply}</strong><br/>Stockfish found a forced mate for Black in {mate} moves, counting that reply.</p>
                {/if}
            {:else if from}
                <p>{describe(pieceAt(from))} on {from}. Choose a highlighted square.</p>
            {:else}
                <p>Of 32 legal moves, 31 let Black force checkmate. Can you find the draw?</p>
            {/if}
        </div>
        <button class="action" type="button" onclick={to ? reset : reveal}>
            {to ? (result[2] === 0 ? "Reset board" : "Try again") : "Show solution"}
        </button>
        <noscript>
            <details>
                <summary>Show solution</summary>
                After 26. Qh5+ Kg7 27. Qg6+ Kh8, White can repeat the checks for a draw.
            </details>
        </noscript>
        <a href="https://lichess.org/game/PiJCYK2u#50">Original game on Lichess</a>
        <a href="https://lichess.org/game/export/PiJCYK2u?clocks=false&evals=false">Download the moves (PGN)</a>
    </div>
</div>

<style lang="scss">
    .puzzle {
        display: grid;
        grid-template-columns: 1.45fr 1fr;
        align-items: center;
        gap: clamp(1.25rem, 4vw, 2.5rem);
        margin: $space-smd 0;
    }

    .board {
        display: grid;
        grid-template-columns: repeat(8, 1fr);
        overflow: hidden;
        border-radius: $border-radius;
        container-type: inline-size;

        button {
            display: grid;
            position: relative;
            place-items: center;
            aspect-ratio: 1;
            padding: 0;
            border: 0;
            border-radius: 0;
            background: #e6e9ef;
            color: #4a5564;
            touch-action: manipulation;

            &.dark { background: #8198aa; color: #142739; }
            &.selected { background: #f7c37f; }
            &[aria-disabled="false"] { cursor: pointer; }
            &:focus-visible { outline: .2rem solid $primary-color; outline-offset: -.2rem; }
        }

        span {
            position: absolute;
            font: bold 2.5cqw/1 sans-serif;
        }
        .rank { top: 4%; left: 4%; }
        .file { bottom: 4%; right: 4%; }
        .legal::after {
            content: "";
            position: absolute;
            width: 28%;
            aspect-ratio: 1;
            background: #16334980;
            border-radius: 50%;
        }
        .capture::after {
            width: 85%;
            box-sizing: border-box;
            background: transparent;
            border: .9cqw solid #16334980;
        }
    }

    .notes {
        h3 { margin-top: 0; }
        a { display: block; font-size: $font-size-sm; }
        .action {
            background: $primary-color;
            border: 0;
            border-radius: .375rem;
            padding: .65rem 1rem;
            margin: $space-sm 0;
            min-height: 2.75rem;
            font: inherit;
            font-weight: $font-weight-semibold;
            color: white;
            cursor: pointer;

            &:hover { background: $tint-color; }
            @media (scripting: none) { display: none; }
        }
        details { margin: $space-sm 0; }
    }

    @media (max-width: 660px) {
        .puzzle { grid-template-columns: 1fr; }
        .notes { min-height: 12rem; }
    }
</style>
