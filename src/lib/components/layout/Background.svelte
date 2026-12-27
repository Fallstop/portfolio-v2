<script lang="ts">
  import { onMount, untrack } from "svelte";
  import { MediaQuery } from "svelte/reactivity";
  import { fly } from "svelte/transition";
  import { afterNavigate } from "$app/navigation";
  import { dev } from "$app/environment";
  import { page } from "$app/state";
  import { fluidSimFunctions, type FluidSimFunctions } from "$lib/components/layout/layoutDataStore";
  import Lazy from "$lib/components/utilities/Lazy.svelte";

  // Lives in the root layout rather than in each page, so the ink keeps flowing between them.
  // Project posts and error pages are plain
  const shown = $derived(!page.error && page.route.id !== "/(app)/projects/[projectID]");

  let mounted = $state(false);
  let fluidFPS = $state(1);
  let sim: FluidSimFunctions | null = $state(null);

  // Once started the sim is kept, and paused while hidden. Arriving on a post never loads it
  let started = $state(untrack(() => shown));
  $effect.pre(() => {
    if (shown) started = true;
  });

  // Skip the fluid sim entirely for prefers-reduced-motion. Only checked after mount,
  // since the server can't know it and reading it during hydration causes a mismatch
  const reducedMotionQuery = new MediaQuery("prefers-reduced-motion: reduce");
  const prefersReducedMotion = $derived(mounted && reducedMotionQuery.current);

  $effect(() => {
    fluidSimFunctions.set(shown ? sim : null);
  });

  // The ink fades over time, so top it up on the way to each page
  afterNavigate(({ type }) => {
    if (type !== "enter" && shown) sim?.splash(3);
  });

  onMount(() => {
    mounted = true;
  });
</script>

{#if shown}
  <img
    transition:fly={{ y: 100, duration: prefersReducedMotion ? 0 : 400 }}
    src="/assets/photos/OnlyBelowChinMasked.webp"
    class="headshot-photo"
    alt="Personal Headshot"
  />
{/if}
{#if started && !prefersReducedMotion}
  {#if dev && shown}
    <div class="fps-counter">
      {Math.round(fluidFPS).toString().padStart(3, "0")} FPS
    </div>
  {/if}
  <div class="gradient-fallback" class:hidden={!shown}></div>
  <Lazy this={() => import("$lib/components/fluidSim/FluidCanvas.svelte")}>
    {#snippet component({ Component: FluidCanvas })}
      <FluidCanvas
        bind:FPS={fluidFPS}
        HIDDEN={!shown}
        onloaded={(functions: FluidSimFunctions) => (sim = functions)}
        onunloaded={() => (sim = null)}
        INTERACTIVE={page.route.id === "/(app)"}
        SPLASH_ON_PRINT={page.route.id === "/(app)/resume"}
      />
    {/snippet}
  </Lazy>
{/if}

<style lang="scss">
  .headshot-photo {
    height: var(--headshot-height);
    position: fixed;
    right: calc(-1 * (100vw - 100%));
    bottom: 0;
    z-index: -2;
    user-select: none;
    margin: 0;

    // Single drop-shadow is ~66% less GPU work than triple
    filter: drop-shadow(0 0 4rem rgba(255, 255, 255, 0.95));

    @media print {
      height: $print-page-padding;
    }
  }
  .fps-counter {
    position: fixed;
    top: 0;
    right: 0;
    color: white;
    font-size: 2rem;
    padding: 0.5rem;
    background-color: rgba(0, 0, 0, 0.5);
    pointer-events: none;
    user-select: none;
    @include mono-font;
    @media screen and (max-width: $mobile-breakpoint) {
      font-size: 1rem;
      padding: 0.2rem;
    }
    @media print {
      display: none;
    }
  }

  .gradient-fallback {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100vh;
    z-index: -11;
    pointer-events: none;
    transition: opacity 0.2s ease-out;

    &.hidden {
      opacity: 0;
    }
    background: radial-gradient(
      ellipse at 30% 40%,
      rgba(174, 68, 90, 0.32) 0%,
      rgba(102, 37, 73, 0.22) 40%,
      rgba(69, 25, 82, 0.14) 70%,
      transparent 100%
    );

    @media print {
      display: none;
    }
  }
</style>
