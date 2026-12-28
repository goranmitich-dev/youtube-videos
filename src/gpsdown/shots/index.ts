import type React from "react";
import { SHOTS_A } from "./ChA";
import { SHOTS_B } from "./ChB";
import { SHOTS_C } from "./ChC";
import { SHOTS_D } from "./ChD";
import { SHOTS_E } from "./ChE";
import { SHOTS_F } from "./ChF";
import { SHOTS_G } from "./ChG";

/** Every shot by number (ranges are in narration/gpsdown/build-plan.md). */
export const SHOTS: Record<number, React.FC> = { ...SHOTS_A, ...SHOTS_B, ...SHOTS_C, ...SHOTS_D, ...SHOTS_E, ...SHOTS_F, ...SHOTS_G };
