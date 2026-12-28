<script lang="ts">
    import { prefersReducedMotion } from "svelte/motion";
    import { navigating, page } from "$app/state";
    import { liveCardEffect } from "$lib/effects/liveCardEffect";
    import SocialLinks from "./SocialLinks.svelte";

    const links = [
        { href: "/", title: "Home" },
        { href: "/projects", title: "Projects" },
        { href: "/about", title: "About" },
        { href: "/resume", title: "Resume" },
        { href: "/contact", title: "Contact" },
    ];

    // The layout waits for the page itself, so the two change together
    const onHome = $derived(page.url.pathname === "/");

    // Follows the page being loaded, so the nav responds to a click straight away
    const path = $derived(navigating.to?.url.pathname ?? page.url.pathname);

    // A project post counts as being in Projects
    function isActive(href: string) {
        return path === href || (href !== "/" && path.startsWith(href + "/"));
    }

    function ariaCurrent(href: string) {
        if (page.url.pathname === href) return "page";
        return isActive(href) ? "true" : undefined;
    }

    // The landing page's links glide to and from their place in the smaller nav.
    // Measured around the DOM update, and played as transforms so they stay clickable
    let nav: HTMLElement;
    let before: Map<Element, Box> | undefined;
    let wasHome: boolean | undefined;

    type Box = { left: number; middle: number; size: number };

    function measure(): Map<Element, Box> {
        const boxes = new Map<Element, Box>();
        for (const item of nav.querySelectorAll<HTMLElement>("li, .social-links")) {
            const rect = item.getBoundingClientRect();
            if (rect.width === 0) continue;
            // Includes any glide still in progress, so changing direction midway doesn't jump
            const scale = rect.height / item.offsetHeight;
            const fontSize = parseFloat(getComputedStyle(item.querySelector("a") ?? item).fontSize);
            boxes.set(item, {
                left: rect.left,
                middle: rect.top + rect.height / 2,
                size: (item.tagName === "LI" ? fontSize : 1) * scale,
            });
        }
        return boxes;
    }

    $effect.pre(() => {
        const changed = wasHome !== undefined && wasHome !== onHome;
        wasHome = onHome;
        if (!changed || !nav || prefersReducedMotion.current) return;

        before = measure();
    });

    $effect(() => {
        void onHome;
        if (!before) return;
        const from = before;
        before = undefined;

        for (const animation of nav.getAnimations({ subtree: true })) {
            if (animation.id === "glide") animation.cancel();
        }

        const options: KeyframeAnimationOptions = {
            id: "glide",
            duration: 380,
            easing: "cubic-bezier(0.22, 1, 0.36, 1)",
            fill: "backwards",
        };
        const boxes = [...measure()];
        for (const [i, [item, to]] of boxes.entries()) {
            const start = from.get(item);
            const keyframe = start
                ? {
                      transformOrigin: "left center",
                      transform: `translate(${start.left - to.left}px, ${start.middle - to.middle}px) scale(${start.size / to.size})`,
                  }
                : { opacity: 0 };
            item.animate([keyframe, start ? { transformOrigin: "left center", transform: "none" } : {}], {
                ...options,
                // Led by whichever end is moving away first, so the words don't bunch up on the way
                delay: 25 * (onHome ? boxes.length - 1 - i : i),
            });
        }
        // Fades the bar in. Not out, as by then the nav is the size of the landing page's list
        if (!onHome) nav.animate([{ backgroundColor: "transparent", boxShadow: "none" }, {}], options);
    });
</script>

<nav bind:this={nav} class:home={onHome} aria-label="Main">
    <ul>
        {#each links as { href, title }}
            <li class:home-link={href === "/"}>
                <a {href} class:active={isActive(href)} aria-current={ariaCurrent(href)} data-title={title} use:liveCardEffect={{ movementScaler: 300 }}>
                    <span>{title}</span>
                </a>
            </li>
        {/each}
    </ul>
    <div class="social-links"><SocialLinks /></div>
</nav>

<style lang="scss">
    // A bar along the top, for screens without room for a side column
    @mixin top-bar {
        inset: 0 0 auto;
        width: auto;
        padding: 0 1rem;
        background: rgba($background-color, 0.94);
        box-shadow: 0 0 1rem rgba($primary-color, 0.12);
        display: flex;
        justify-content: space-between;
        align-items: center;

        ul { display: flex; gap: 1.5rem; }
        a { font-size: 1.25rem; line-height: 3.25rem; }
        .home-link { display: flex; }
        .social-links { margin: 0; }

        @media screen and (max-width: $mobile-breakpoint) {
            ul { flex: 1; gap: 0; justify-content: space-between; }
            a { font-size: clamp(0.85rem, 4vw, 1rem); line-height: 3rem; }
            .social-links { display: none; }
        }
    }

    // Keeps in-page links from scrolling their target under the bar
    :global(html) {
        @media screen and (max-width: $tablet-breakpoint) { scroll-padding-top: 4rem; }
    }

    nav {
        position: fixed;
        z-index: 10;
        right: $layout-content-margin;
        top: 4.5rem;
        width: 13rem;

        @media print { display: none; }
    }
    ul { list-style: none; margin: 0; padding: 0; }
    li { display: flex; margin: 0; }
    a {
        // The heavy ghost reserves the widest state, so a link changing weight never moves its neighbours
        display: inline-grid;
        color: $text-color;
        text-decoration: none;
        @include heading-font;
        font-size: 2.25rem;
        line-height: 1.3;
        letter-spacing: $letter-spacing-tight;
        user-select: none;

        &::after {
            content: attr(data-title) / "";
            visibility: hidden;
            font-weight: 900;
            grid-area: 1 / 1;
        }
        span {
            grid-area: 1 / 1;
            font-weight: 300;
            transition: font-weight 0.18s ease-out;

            @media (prefers-reduced-motion: reduce) { transition: none; }
        }
        &:hover span { font-weight: 500; }
        &.active span, &:active span { font-weight: 900; }
        &:focus-visible { outline: 3px solid $secondary-color; outline-offset: 2px; border-radius: 2px; }
    }
    .social-links { margin: 0.75rem 0 0 -0.75rem; }

    // Landing page: set large, like the name they sit beside
    .home {
        width: auto;
        a { font-size: clamp(3rem, 5vw, 5.5rem); line-height: 1.1; }
        .home-link { display: none; }
    }

    @media screen and (max-width: $tablet-breakpoint) {
        nav:not(.home) { @include top-bar; }

        .home {
            @media (orientation: portrait) {
                inset: auto auto 2rem 2rem;
            }
            // Too short to fit the links under the name
            @media (orientation: landscape) {
                @include top-bar;
            }
        }
    }
    @media screen and (max-width: $mobile-breakpoint) and (orientation: portrait) {
        .home {
            inset: auto auto 1.25rem 1.5rem;
            a { font-size: min(3.25rem, 7.5svh); }
        }
    }
</style>
