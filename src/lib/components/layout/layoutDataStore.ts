import { writable, type Writable } from "svelte/store";

/** "home" is the landing page, "post" a project write-up, and "page" everything else */
export type PageLayout = "home" | "page" | "post";
export interface FluidSimFunctions {
    /** Adds this many random splats, one per frame */
    splash: (amount: number) => void;
    splatPoint: (x: number, y: number, dx: number, dy: number, color: RGBColour | undefined) => void;
}

export let fluidSimFunctions: Writable<FluidSimFunctions | null> = writable(null);
