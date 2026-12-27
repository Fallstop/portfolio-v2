<script lang="ts">
  import { cubicOut } from "svelte/easing";
  import { prefersReducedMotion } from "svelte/motion";
  import { navigating } from "$app/state";
  import type { PageLayout } from "$lib/components/layout/layoutDataStore";

  interface Props {
    children?: import("svelte").Snippet;
    PAGE_LAYOUT: PageLayout;
  }

  let { children, PAGE_LAYOUT }: Props = $props();

  // Going to or from the landing page crossfades. Everywhere else pages swap instantly
  function crossfades() {
    return (
      !prefersReducedMotion.current &&
      (navigating.from?.url.pathname === "/" || navigating.to?.url.pathname === "/")
    );
  }

  function enter(_node: HTMLElement) {
    if (!crossfades()) return { duration: 0 };
    return {
      delay: 60,
      duration: 260,
      easing: cubicOut,
      css: (t: number, u: number) => `opacity: ${t}; transform: translateY(${u}rem)`,
    };
  }

  function leave(node: HTMLElement) {
    if (!crossfades()) return { duration: 0 };
    // Lifted out of the page, so the next one takes its place underneath straight away
    Object.assign(node.style, { position: "fixed", inset: `${-window.scrollY}px 0 auto`, pointerEvents: "none" });
    node.inert = true;
    return { duration: 160, easing: cubicOut, css: (t: number) => `opacity: ${t}` };
  }
</script>

<div
  class="landing-container"
  class:home={PAGE_LAYOUT === "home"}
  class:post={PAGE_LAYOUT === "post"}
  in:enter|global
  out:leave|global
>
  <!-- Pages swap without a view transition, because those swallow every click while they run.
    The name stays: without it Chrome sometimes paints the top of a post again 254px further down -->
  <div class="content-container" style="view-transition-name: page-content;">
    {@render children?.()}
  </div>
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
    @media print {
      display: block;
    }
  }
</style>
