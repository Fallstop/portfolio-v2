<script lang="ts">
    import type { Snippet } from "svelte";
    import type { PageLayout } from "./layoutDataStore";
    import type { SEODataI } from "./SEO.svelte";
    import Seo from "./SEO.svelte";
    import MultiLayout from "./MultiLayout.svelte";

    export type PrimaryLayoutProps = {
        page_layout?: PageLayout;
        SEOData: SEODataI;
        children: Snippet;
    };

    let {
        page_layout = "page",
        SEOData,
        children,
    }: PrimaryLayoutProps = $props();
</script>

<Seo {SEOData} />
<MultiLayout PAGE_LAYOUT={page_layout} {children} />
