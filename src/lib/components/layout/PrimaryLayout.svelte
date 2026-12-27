<script lang="ts">
    import type { Snippet } from "svelte";
    import { type PageLayout, fluidSimFunctions } from "./layoutDataStore";
    import type { SEODataI } from "./SEO.svelte";
    import Seo from "./SEO.svelte";
    import MultiLayout from "./MultiLayout.svelte";

    export type PrimaryLayoutProps = {
        fluid_sim_background?: boolean;
        fluid_sim_interactive?: boolean;
        page_layout?: PageLayout;
        personal_headshot?: boolean;
        splash_on_print?: boolean;
        SEOData: SEODataI;
        children: Snippet;
    };

    let {
        fluid_sim_background = true,
        fluid_sim_interactive = false,
        page_layout = "page",
        personal_headshot = false,
        splash_on_print = false,
        SEOData,
        children,
    }: PrimaryLayoutProps = $props();
</script>

<Seo {SEOData} />
<MultiLayout
    FLUID_SIM_INTERACTIVE={fluid_sim_interactive}
    PAGE_LAYOUT={page_layout}
    PERSONAL_HEADSHOT={personal_headshot}
    SPLASH_BACKGROUND_ON_PRINT={splash_on_print}
    ENABLE_FLUID_SIM={fluid_sim_background}
    {fluidSimFunctions}
    {children}
/>
