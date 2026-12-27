<script lang="ts">
  import { fly } from "svelte/transition";
  import { onMount } from "svelte";
  import { MediaQuery } from "svelte/reactivity";

  import type {
    FluidSimFunctions,
    PageLayout,
  } from "$lib/components/layout/layoutDataStore";
  import { dev } from "$app/environment";

  import Lazy from "$lib/components/utilities/Lazy.svelte";
  import type { Writable } from "svelte/store";

  interface Props {
    children?: import("svelte").Snippet;
    FLUID_SIM_INTERACTIVE: boolean;
    SPLASH_BACKGROUND_ON_PRINT: boolean;
    PAGE_LAYOUT: PageLayout;
    PERSONAL_HEADSHOT: boolean;
    fluidSimFunctions: Writable<FluidSimFunctions | null>;
    ENABLE_FLUID_SIM: boolean;
  }

  let {
    children,
    FLUID_SIM_INTERACTIVE,
    SPLASH_BACKGROUND_ON_PRINT,
    PAGE_LAYOUT,
    PERSONAL_HEADSHOT,
    fluidSimFunctions,
    ENABLE_FLUID_SIM,
  }: Props = $props();

  let firstLoad = $state(false);

  let fluidFPS: number = $state(1);

  let fluidCanvas: any | null = $state();

  // Skip the fluid sim entirely for prefers-reduced-motion. Only checked after mount,
  // since the server can't know it and reading it during hydration causes a mismatch
  const reducedMotionQuery = new MediaQuery("prefers-reduced-motion: reduce");
  const prefersReducedMotion = $derived(firstLoad && reducedMotionQuery.current);

  function fluidCanvasLoaded(functions: FluidSimFunctions) {
    fluidSimFunctions.set(functions);
  }

  function fluidCanvasUnloaded(functions: FluidSimFunctions) {
    // During navigation the next page's canvas may already have registered itself
    fluidSimFunctions.update((current) => (current === functions ? null : current));
  }

  onMount(() => {
    firstLoad = true;
  });
</script>

<div
  class="landing-container"
  class:home={PAGE_LAYOUT === "home"}
  class:post={PAGE_LAYOUT === "post"}
>
  <!-- Pages swap without a view transition, because those swallow every click while they run.
    The name stays: without it Chrome sometimes paints the top of a post again 254px further down -->
  <div class="content-container" style="view-transition-name: page-content;">
    {@render children?.()}
  </div>
  {#if PERSONAL_HEADSHOT}
    <img
      in:fly={{ y: 100, duration: 500 }}
      src="/assets/photos/OnlyBelowChinMasked.webp"
      class="headshot-photo"
      alt="Personal Headshot"
    />
  {/if}
  {#if ENABLE_FLUID_SIM && !prefersReducedMotion}
    {#if dev}
      <div class="fps-counter">
        {Math.round(fluidFPS).toString().padStart(3, "0")} FPS
      </div>
    {/if}
    <div class="gradient-fallback"></div>
    <Lazy this={() => import("$lib/components/fluidSim/FluidCanvas.svelte")}>
      {#snippet component({ Component: FluidCanvas })}
        <FluidCanvas
          bind:this={fluidCanvas}
          bind:FPS={fluidFPS}
          onloaded={fluidCanvasLoaded}
          onunloaded={fluidCanvasUnloaded}
          INTERACTIVE={FLUID_SIM_INTERACTIVE}
          SPLASH_ON_PRINT={SPLASH_BACKGROUND_ON_PRINT}
        />
      {/snippet}
    </Lazy>
  {/if}
</div>

<style lang="scss">
  .landing-container {
    padding: 0 calc(5rem - (100vw - 100%)) 0 5rem;
    min-height: 100%;

    color: $text-color;
    position: relative;
    &.home {
      display: grid;
      grid-template-columns: 60% 40%;
    }
    &.post {
      max-width: $blog-size;
      margin: auto;
    }

    // Leaves a column free for the navigation, which is fixed to the right
    @media screen and (min-width: ($tablet-breakpoint + 1px)) {
      &:not(.home) {
        padding-right: 22rem;

        .content-container {
          padding-right: 0;
        }
      }
    }
    @media screen and (max-width: $tablet-breakpoint) {
      padding: 0;

      &.home {
        grid-template-columns: 1fr;
      }
    }

    @media print {
      padding: calc($print-page-padding/2) $print-page-padding;
    }

    // ::selection {
    //     background: $text-color; /* WebKit/Blink Browsers */
    //     color: $background-color;
    //     -webkit-text-fill-color: $background-color;
    // }
    // ::-moz-selection {
    //     background: #000; /* Gecko Browsers */
    // }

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
    .content-container {
      padding: 5rem 5rem 5rem 0;

      @media print {
        margin: 0;
        padding: 0;
      }
      @media screen and (max-width: $tablet-breakpoint) {
        padding: 5rem 1rem 1rem; // Clears the navigation bar
      }
    }
    // In portrait the landing page has its links at the bottom instead of a bar
    &.home .content-container {
      @media screen and (max-width: $tablet-breakpoint) and (orientation: portrait) {
        padding-top: 1rem;
      }
    }
    .fps-counter {
      position: absolute;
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

    @media print {
      display: block;
    }
  }
</style>
