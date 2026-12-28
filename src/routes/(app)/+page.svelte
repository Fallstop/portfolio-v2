<script lang="ts">

    import PrimaryLayout from "$lib/components/layout/PrimaryLayout.svelte";

</script>
<svelte:head>
    <title>Jasper Miller-Waugh | Portfolio</title>
</svelte:head>
<PrimaryLayout
    page_layout="home"
    SEOData={{
		type: "mainpage",
        description: "I'm a Software Engineer at Watchful and a part-time Computer Systems Engineering student at the University of Auckland, with a passion for making.",
        slug: "",
        title: "Jasper M-W",
	}}
>
    <div class="name-title">
        <h1>Jasper<br />M-W</h1>
    </div>
</PrimaryLayout>

<style lang="scss">
    .name-title {
        container-type: inline-size;
        width: 110%;

        @media screen and (max-width: $tablet-breakpoint) {
            width: auto;
            padding: 2rem;

            @media (orientation: landscape) {
                padding-block: 0;
            }
        }
    }

    h1 {
        // At Black, “Jasper” spans just over 3.1 em.
        font-size: min(31.5cqi, 32svh);
        line-height: 0.96;
        text-box: trim-both cap alphabetic;
        white-space: nowrap;
        margin: 0 0 0 -0.06em;
        text-indent: 0.044em;
        color: $background-color;
        text-shadow: 0 0.015em 0.12em rgba($primary-color, 0.2),
                     0 0 0.6em rgba($secondary-color, 0.28);

        @media (prefers-reduced-motion: reduce), (prefers-contrast: more), print {
            color: $text-color;
            text-shadow: none;
        }
    }

    // In a short portrait viewport the menu sits directly below the name.
    @media (orientation: portrait) and (max-height: 40rem) {
        .name-title { padding: 0 0.5rem; }
        h1 { font-size: min(31.5cqi, 20svh); }
    }
</style>
