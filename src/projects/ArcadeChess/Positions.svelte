<script lang="ts">
    import Puzzle from "./Puzzle.svelte";

    // Grouping the shipped server/positions.json by holding_moves.
    const one = 2516;
    const two = 1649;
</script>

<figure>
    <ol>
        <li>
            <strong>36,996,010 games</strong>
            Stream the September 2019 <a href="https://database.lichess.org/#standard">Lichess archive</a>. Skip draws and games decided on time.
        </li>
        <li>
            <strong>10 to 15 pieces</strong>
            Look for two consecutive evaluations close to even, with a knight, bishop or rook still in play.
        </li>
        <li>
            <strong>4,165 positions</strong>
            Recheck with Stockfish. Keep at most one position per game, with only one or two good moves.
        </li>
    </ol>
    <div class="distribution" style:grid-template-columns={one + "fr " + two + "fr"}>
        <span>2,516 with one good move</span>
        <span>1,649 with two</span>
    </div>
    <figcaption>There were 87,592 legal moves in the final set. We counted a move as good if Stockfish put it within half a pawn of the best move.</figcaption>
</figure>

<details>
    <summary>Try one of the 4,165 positions. It's the one in the Blender render.</summary>
    <Puzzle />
</details>

<style lang="scss">
    figure { --blue: #173f87; }
    ol {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 2rem;
        margin: 0;
        padding: 0;
        list-style: none;
    }

    li {
        position: relative;
        line-height: 1.5;
        margin: 0;
        padding: 0;

        & + li::before {
            content: "→";
            position: absolute;
            left: -1.7rem;
            top: -.1rem;
            font-size: 1.3rem;
            color: var(--blue);
        }
    }

    strong {
        display: block;
        margin-bottom: .25rem;
        color: var(--blue);
        font-size: 1.1em;
    }

    .distribution {
        display: grid;
        gap: 2px;
        margin-top: 1rem;

        span {
            padding-top: .35rem;
            border-top: .8rem solid var(--blue);
            font-size: $font-size-sm;
            font-weight: $font-weight-semibold;
            font-variant-numeric: tabular-nums;

            &:last-child { border-color: #f0482c; text-align: right; }
        }
    }

    summary {
        color: $primary-color;
        cursor: pointer;
        font-weight: $font-weight-semibold;
        line-height: 1.5;
        padding: .55rem 0;
    }

    @media (max-width: 730px) {
        ol { grid-template-columns: 1fr; gap: .75rem; margin-left: 1.5rem; }
        li + li::before { content: "↓"; left: -1.35rem; }
    }
</style>
