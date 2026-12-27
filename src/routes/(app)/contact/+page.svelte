<script lang="ts">
    import { onMount } from "svelte";

    import LiveCard from "$lib/components/utilities/LiveCard.svelte";
    import PrimaryLayout from "$lib/components/layout/PrimaryLayout.svelte";
    import CopyAction from "$lib/components/utilities/CopyAction.svelte";
    import { Send, CircleCheck, TriangleAlert, Mail, Copy, Check } from "@lucide/svelte";
    import { fade, fly } from "svelte/transition";
    import { computeProof, b64urlToBytes } from "$lib/foldProof";

    const messageMaxLength = 1024;
    const contactEmail = "contact@jmw.nz";

    // This page is static, so it stays up when the server doesn't (the Functions quota runs
    // out, for one). Sending needs the server, so the form only stays if it issues a token.
    let porToken = $state("");
    let unavailable = $state(false);

    async function connect() {
        try {
            const response = await fetch("/api/contact", { signal: AbortSignal.timeout(8000) });
            if (response.ok) porToken = (await response.json()).porToken ?? "";
        } catch {
            // Offline, timed out, or not our server answering
        }
        unavailable = !porToken;
    }

    // --- Proof-of-Render: passive bot signals, zero user-facing friction ---
    let mountTime = 0;
    let firstInteractionTime = 0;
    let pasteDetected = false;

    onMount(() => {
        mountTime = Date.now();
        connect();
    });

    function noteInteraction() {
        if (!firstInteractionTime) firstInteractionTime = Date.now();
    }
    function notePaste() {
        pasteDetected = true;
        noteInteraction();
    }

    // Fold the server token together with a hash of the exact body, proving this
    // submission came from a real browser that ran our code. Any failure here is
    // swallowed so a JS hiccup can only ever cost a soft flag, never the message.
    async function computeRenderProof(formData: FormData): Promise<string> {
        const por = String(formData.get("por") ?? "");
        const dot = por.indexOf(".");
        if (dot <= 0) return "";
        const payloadB64 = por.slice(0, dot);
        const payload = JSON.parse(new TextDecoder().decode(b64urlToBytes(payloadB64)));
        return await computeProof({
            payloadB64,
            name: String(formData.get("name") ?? ""),
            email: String(formData.get("email") ?? ""),
            message: String(formData.get("message") ?? ""),
            r: payload.r,
        });
    }

    let nameInput: string | undefined = $state();
    let emailInput: string | undefined = $state();
    let messageInput: string | undefined = $state();

    let nameChanged = $state(false);
    let emailChanged = $state(false);
    let messageChanged = $state(false);

    let formState: 'idle' | 'submitting' | 'success' | 'error' = $state('idle');
    let errorMessage: string = $state('');

    $effect.pre(() => {
        nameChanged = !!nameInput && nameChanged;
    });
    $effect.pre(() => {
        emailChanged = !!emailInput && emailChanged;
    });
    $effect.pre(() => {
        messageChanged = !!messageInput && messageChanged;
    });

    let nameInputValid =
        $derived(nameInput &&
        nameInput.length > 0 &&
        nameInput.length < messageMaxLength);
    let emailInputValid =
        $derived(emailInput?.split("")?.filter((x) => x == "@")?.length == 1);
    let messageInputValid =
        $derived(messageInput &&
        messageInput.length >= 3 &&
        messageInput.length <= messageMaxLength);

    let formValid =
        $derived(nameInput &&
        emailInput &&
        messageInput &&
        emailInputValid &&
        messageInputValid);

    function resetForm() {
        nameInput = undefined;
        emailInput = undefined;
        messageInput = undefined;
        nameChanged = false;
        emailChanged = false;
        messageChanged = false;
        formState = 'idle';
        errorMessage = '';
    }

    async function submit(event: SubmitEvent & { currentTarget: HTMLFormElement }) {
        event.preventDefault();
        const formData = new FormData(event.currentTarget);
        formState = 'submitting';

        // Proof-of-Render: prove a real browser folded the token with this body.
        try {
            formData.set('por_proof', await computeRenderProof(formData));
        } catch {
            formData.set('por_proof', ''); // empty -> soft "no-js" path, never dropped
        }
        // Coarse behavioral salt (soft signal only): interaction->submit time + paste flag.
        const base = firstInteractionTime || mountTime || Date.now();
        const ix = Math.max(0, Math.min(600000, Date.now() - base));
        formData.set('por_ix', (pasteDetected ? 'p' : 'n') + ix);

        try {
            // Not the FormData itself: multipart turns newlines into CRLF, which breaks the proof
            const body = new URLSearchParams([...formData].map(([key, value]) => [key, String(value)]));
            const response = await fetch("/api/contact", { method: "POST", body });
            const result: { success?: boolean; error?: string } = await response.json();
            if (result.success) {
                formState = 'success';
            } else {
                errorMessage = result.error || 'Failed to send message. Please try again.';
                formState = 'error';
            }
        } catch {
            // No JSON back means the server went away after the page loaded
            unavailable = true;
            formState = 'idle';
        }
    }

    // Anything already typed goes along to their mail app
    let mailto = $derived(
        `mailto:${contactEmail}` + (messageInput ? `?body=${encodeURIComponent(messageInput)}` : ""),
    );

</script>

<PrimaryLayout
    SEOData={{
        type: "mainpage",
        description: "Get in touch!",
        slug: "/contact",
        title: "Jasper M-W | Contact Me",
    }}
>
<div class="prose-wrapper">

    <h1 class="page-header">Send me a message!</h1>
    <p class="intro">Have a question, want to collaborate, or just want to say hello? Drop me a message below and I'll get back to you.</p>

    <noscript>
        <style>.contact-form { display: none !important; }</style>
        <p>The form needs JavaScript, but you can email me at <a href="mailto:{contactEmail}">{contactEmail}</a>.</p>
    </noscript>

    {#if formState === 'success'}
    <div class="result-card" in:fly={{ y: 20 }}>
        <LiveCard size="large" type="none">
            <div class="result-content">
                <CircleCheck size="2.5rem" strokeWidth="1.5" />
                <h2>Message sent!</h2>
                <p>Thanks for reaching out. I'll get back to you soon.</p>
                <button class="result-button success-button" onclick={resetForm}>
                    <Send />
                    Send another
                </button>
            </div>
        </LiveCard>
    </div>
    {:else if formState === 'error'}
    <div class="result-card" in:fly={{ y: 20 }}>
        <LiveCard size="large" type="none">
            <div class="result-content error">
                <TriangleAlert size="2.5rem" strokeWidth="1.5" />
                <h2>Something went wrong</h2>
                <p>{errorMessage}</p>
                <button class="result-button error-button" onclick={() => { formState = 'idle'; }}>
                    Try again
                </button>
            </div>
        </LiveCard>
    </div>
    {:else if unavailable}
    <div class="result-card" role="status" in:fly={{ y: 20 }}>
        <LiveCard size="large" type="none">
            <div class="result-content">
                <Mail size="2.5rem" strokeWidth="1.5" />
                <h2>The form is offline right now</h2>
                <p>
                    {messageInput
                        ? "Your message hasn't been sent, but this button will copy it into an email."
                        : "You can still email me and I'll get back to you."}
                </p>
                <div class="email-links">
                    <a class="result-button success-button" href={mailto}>
                        <Mail />
                        {contactEmail}
                    </a>
                    <CopyAction data={contactEmail}>
                        {#snippet copyIcon(copied: boolean)}
                            <span class="copy-button">
                                {#if copied}<Check /> Copied{:else}<Copy /> Copy{/if}
                            </span>
                        {/snippet}
                    </CopyAction>
                </div>
            </div>
        </LiveCard>
    </div>
    {:else}
    <form class="contact-form" oninput={noteInteraction} onpaste={notePaste} onsubmit={submit}>
            <!-- Proof-of-Render token (server-issued) + proof/salt (set by JS on submit) -->
            <input type="hidden" name="por" value={porToken} />
            <input type="hidden" name="por_proof" value="" />
            <input type="hidden" name="por_ix" value="" />

            <!-- Honeypot fields - visually hidden from users, traps bots -->
            <div class="hp-field" aria-hidden="true">
                <label for="website">Website</label>
                <input type="text" id="website" name="website" tabindex="-1" autocomplete="off" />
                <label for="contact_reason">Reason for contact</label>
                <input type="text" id="contact_reason" name="contact_reason" tabindex="-1" autocomplete="off" />
            </div>

            <div class="form-group">
                <div class="form-inside">
                    <label for="name">Name</label>
                    <LiveCard
                    size="wrap"
                    style={!nameInputValid && nameChanged ? "error" : "normal"}
                    >
                    <input
                    required
                    bind:value={nameInput}
                    type="text"
                    id="name"
                    name="name"
                    placeholder="John Smith"
                    onblur={() => {
                        nameChanged = true;
                    }}
                        />
                    </LiveCard>
                    <div class="helper-text">
                        {#if !nameInputValid && nameChanged}
                        <span class="validation" transition:fade>
                            Please enter a name, less than {messageMaxLength} characters
                        </span>
                        {:else}
                        &nbsp;
                        {/if}
                    </div>
                </div>
                <div class="form-inside">
                    <label for="email">Email</label>
                    <LiveCard
                    size="wrap"
                    style={!emailInputValid && emailChanged
                            ? "error"
                            : "normal"}
                    >
                    <input
                    required
                    bind:value={emailInput}
                    type="email"
                    id="email"
                    name="email"
                    placeholder="email@example.org"
                    onblur={() => {
                        emailChanged = true;
                    }}
                        />
                    </LiveCard>
                    <div class="helper-text">
                        {#if !emailInputValid && emailChanged}
                        <span class="validation" transition:fade>
                            Please enter a valid email address
                        </span>
                        {:else}
                        &nbsp;
                        {/if}
                    </div>
                </div>
            </div>
            <div class="form-inside">
                <label for="message"
                >Message
                
                <span class="helper-text">
                    {#if !messageInputValid && messageChanged}
                    &nbsp;
                    <span class="validation" transition:fade>
                        Please enter a message between 3 and {messageMaxLength}
                        characters
                    </span>
                    {:else}{/if}
                </span>
            </label>
            <LiveCard
            size="wrap"
            style={!messageInputValid && messageChanged
                        ? "error"
                        : "normal"}
                >
                <textarea
                required
                class=""
                bind:value={messageInput}
                id="message"
                name="message"
                placeholder="Interesting message here..."
                onblur={() => {
                    messageChanged = true;
                }}
                    ></textarea>
                </LiveCard>
                <div class="detail-row right">
                    <span class="helper-text message-length">
                        {messageInput?.length || 0} / {messageMaxLength}
                    </span>
                </div>
                <div class="detail-row left">
                    <button
                    class="submit-button"
                    type="submit"
                    disabled={!formValid || !porToken || formState === 'submitting'}
                    title={formValid
                            ? "Send message"
                            : "Please fill all fields"}
                    >
                    <Send />
                    {formState === 'submitting' ? 'Sending...' : 'Send'}
                </button>
            </div>
        </div>
    </form>
    {/if}
</div>
</PrimaryLayout>

<style lang="scss">
    @use "../../../variables.scss" as *;
    @use "sass:color";

    .intro {
        color: $hint-color;
        margin-bottom: $space-sm;
    }

    .result-card {
        margin-top: $space-sm;

        .result-content {
            display: flex;
            flex-direction: column;
            align-items: center;
            text-align: center;
            gap: 0.5rem;
            padding: $space-sm;

            h2 {
                margin: 0;
            }

            p {
                color: $hint-color;
                margin: 0;
            }

            &.error {
                color: $negative-color;
            }
        }

        .result-button {
            margin-top: $space-xs;
            border: none;
            padding: 0.75rem 1.5rem;
            border-radius: $border-radius;
            cursor: pointer;
            transition: background-color $transition-base;
            @include icon-inline;

            &.success-button {
                background-color: $primary-color;
                color: white;

                &:hover {
                    background-color: color.adjust($primary-color, $alpha: -0.2);
                }
            }

            &.error-button {
                background-color: $negative-color;
                color: white;

                &:hover {
                    background-color: color.adjust($negative-color, $alpha: -0.2);
                }
            }
        }
    }

    .email-links {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: center;
        gap: $space-xs;
        margin-top: $space-xs;

        a.result-button {
            margin-top: 0;
            text-decoration: none;
        }

        .copy-button {
            padding: 0.75rem 1rem;
            cursor: pointer;
            color: $hint-color;
            @include icon-inline;

            &:hover {
                color: $text-color;
            }
        }
    }

    .hp-field {
        position: absolute;
        left: -9999px;
        top: -9999px;
        opacity: 0;
        height: 0;
        width: 0;
        overflow: hidden;
    }

    form {
        color-scheme: light;
        display: flex;
        flex-direction: column;

        .form-group {
            display: flex;
            flex-direction: row;
            gap: 0 1rem;
            width: 100%;
            flex-grow: 1;

            @media screen and (max-width: $mobile-breakpoint) {
                flex-direction: column;
            }
        }

        .form-inside {
            width: 100%;
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
            border-radius: $border-radius;

            input,
            textarea {
                box-sizing: border-box;
                border: none;
                width: 100%;
                padding: 0.75rem;
                border-radius: $border-radius;
                background-color: $background-color;
                color: $text-color;

                &::placeholder {
                    color: $hint-color;
                }
            }
            textarea {
                resize: vertical;
                min-height: 6rem;
                @include body-font;
            }

            .helper-text {
                font-size: $font-size-sm;
                color: $hint-color;
            }
            .detail-row {
                display: flex;
                align-items: flex-start;
                justify-content: space-between;
                &.left {
                    flex-direction: row;
                }
                &.right {
                    flex-direction: row-reverse;
                }
            }

            .submit-button {
                background-color: $primary-color;
                color: white;
                border: none;
                padding: 1rem;
                border-radius: $border-radius;
                transition: background-color $transition-base;
                width: max-content;
                float: right;
                cursor: pointer;

                @include icon-inline;

                &:hover {
                    background-color: color.adjust(
                        $primary-color,
                        $alpha: -0.2
                    );
                }
                &:disabled {
                    background-color: color.adjust(
                        $primary-color,
                        $alpha: -0.5
                    );
                }
            }
        }
    }
</style>
