<script lang="ts">
    import { Check, Mail } from "@lucide/svelte";
    import Linkedin from "$lib/components/ExtraIcons/Linkedin.svelte";
    import Github from "$lib/components/ExtraIcons/Github.svelte";
    import { liveCardEffect } from "$lib/effects/liveCardEffect";

    const email = "contact@jmw.nz";
    let copied = $state(false);
    let timeout: ReturnType<typeof setTimeout>;

    async function copyEmail() {
        await navigator.clipboard.writeText(email);
        copied = true;
        clearTimeout(timeout);
        timeout = setTimeout(() => (copied = false), 2000);
    }
</script>

<div class="socials">
    <a href="https://www.linkedin.com/in/jasper-mw/" target="_blank" rel="noopener noreferrer" aria-label="LinkedIn" title="LinkedIn" use:liveCardEffect>
        <Linkedin size="1.25rem" strokeWidth="1.75" />
    </a>
    <a href="https://github.com/fallstop/" target="_blank" rel="noopener noreferrer" aria-label="GitHub" title="GitHub" use:liveCardEffect>
        <Github size="1.25rem" strokeWidth="1.75" />
    </a>
    <button type="button" class:copied onclick={copyEmail} aria-label="Copy email address" title="Copy email address" use:liveCardEffect>
        {#if copied}<Check size="1.25rem" strokeWidth="2" />{:else}<Mail size="1.25rem" strokeWidth="1.75" />{/if}
    </button>
    <span class="status" role="status">{copied ? "Email copied" : ""}</span>
</div>

<style lang="scss">
    .socials {
        display: flex;
        position: relative;
    }
    a, button {
        display: grid;
        place-items: center;
        width: 2.75rem;
        height: 2.75rem;
        padding: 0;
        border: 0;
        border-radius: $border-radius;
        background: none;
        color: $text-color;
        cursor: pointer;
        transition: background-color $transition-fast, color $transition-fast;

        &:hover { background-color: rgba($primary-color, 0.1); color: $primary-color; }
        &:focus-visible { outline: 3px solid $secondary-color; outline-offset: -3px; }
    }
    button.copied { background-color: $positive-color; color: $background-color; }
    .status {
        position: absolute;
        width: 1px;
        height: 1px;
        overflow: hidden;
        clip-path: inset(50%);
    }
</style>
