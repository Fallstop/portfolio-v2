<script lang="ts">
    import type { Post } from "$lib/types";
    import { send } from "$lib/utilities/sendTransition";
    import { flip } from "svelte/animate";

    interface Props {
        posts: Post[];
        showArtwork?: boolean;
    }

    let { posts, showArtwork = false }: Props = $props();
</script>

{#each posts as post (post.slug)}
    <a
        href={post.slug}
        class="post-wrapper"
        class:artwork={showArtwork}
        in:send={{ key: post.slug}}
        animate:flip={{duration: 200}}
    >
        <div class="background" style="--thumbnail-link: url({post.thumbnail})"></div>
        <li class="post">
            <div class="post-metadata">
                <span class="date">{post.date}</span>
                <h2 class="header">
                    {post.title}
                </h2>
                <p class="description">{post.description}</p>
            </div>
        </li>
    </a>
{/each}

<style lang="scss">
    @use "../../../variables.scss" as *;
    @use "sass:color";
    @use "sass:math";

    .post-wrapper {
        text-decoration: none;
        flex-grow: 1;
        flex-shrink: 1;
        min-width: 200px;
        display: table;
        width: 1%;
        position: relative;
        aspect-ratio: 16/9;
        overflow: hidden;
        border-radius: $border-radius;

        page-break-inside: avoid;
        break-inside: avoid;

        overflow: hidden;

        print-color-adjust: exact !important;
        -webkit-print-color-adjust: exact !important;

        .post {
            display: table-cell;
            vertical-align: bottom;
            .post-metadata {
                $feather-size: 3rem;
                padding: calc($feather-size/2 + 1rem) 1rem 1rem 1rem;
                // Gradient fading from transparent to black in padding
                background: linear-gradient(
                    transparent,
                    color.adjust($dark-background-color, $alpha: -0.5)
                        $feather-size
                );
            }
            .header {
                font-size: $font-size-xl;
                color: $dark-text-color;
                white-space: nowrap;

                margin: 0;
            }
            .date {
                font-size: $font-size-md;
                font-weight: $font-weight-bold;
                color: $accent-color;
                @include body-font;
            }
            .description {
                font-size: $font-size-md;
                color: $dark-text-color;
                margin: 0.5rem 0;
            }
            @media screen and (min-width: $chonk-breakpoint) {
                .header {
                    margin-right: 1em;
                }
            }
            @media screen and (max-width: $tablet-breakpoint) {
                .header {
                    font-size: 1.5rem;
                }
                .description {
                    font-size: 1rem;
                }
            }
            @media screen and (max-width: $mobile-breakpoint) {
                .header {
                    white-space: unset;
                }
            }
            
            @media print {
                .header {
                    font-size: 1.5rem;
                }
                .description {
                    font-size: 0.9rem;
                    line-height: 1;
                }
            }
        }
        .background {
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: -1;
            transition: all $transition-base;
            filter: brightness(0.7);
            border-radius: $border-radius;
            overflow: hidden;

            &::after {
                background-image: var(--thumbnail-link);
                background-size: cover;
                background-position: center;
                background-repeat: no-repeat;
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                opacity: 0.6;
                content: "";
                filter: grayscale(50%);
                transition: all $transition-base;
                transform: scale(1.1);
            }
            &::before {
                position: absolute;
                content: "";
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: linear-gradient(
                    -45deg,
                    $primary-color,
                    $tint-color,
                    $secondary-color,
                    $accent-color
                );

                $time-delay: math.random() * math.$pi + s;
                animation-delay: calc($time-delay * -1);
                transform: scale(1.1);

                background-size: 400% 400%;
                animation: gradient 10s ease infinite;

                @keyframes gradient {
                    0% {
                        background-position: 0% 50%;
                    }
                    50% {
                        background-position: 100% 50%;
                    }
                    100% {
                        background-position: 0% 50%;
                    }
                }

            }


        }

        &:hover {
            .background {
                &::before,
                &::after {
                    transform: scale(1);
                }
                &::after {
                    filter: grayscale(0%);
                    opacity: 1;
                }
            }
        }

        // The project index has room for an unobscured strip of the cover above the text.
        @media screen {
            &.artwork {
                min-width: min(100%, 16rem);

                .background {
                    filter: none;

                    &::after {
                        opacity: .96;
                        filter: none;
                        transform: scale(1.025);
                    }
                }

                &:is(:hover, :focus-visible) .background::after {
                    opacity: 1;
                    transform: scale(1);
                }

                .post .post-metadata {
                    --cover-space: clamp(6rem, 12vw, 8rem);
                    padding: var(--cover-space) $space-sm $space-xs;
                    background: linear-gradient(transparent 2rem, #131627c9 var(--cover-space), #10101df5);

                    .date { font-size: $font-size-base; }
                    .description {
                        font-size: $font-size-base;
                        line-height: $line-height-snug;
                        margin: .25rem 0 .5rem;
                    }
                }
            }
        }

        @media print {
            aspect-ratio: unset;
        }
    }

    @media screen and (max-width: $mobile-breakpoint) {
        .post-wrapper {
            width: 100%;
        }
    }
</style>
