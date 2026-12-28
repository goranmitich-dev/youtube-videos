import type React from "react";
import { SHOTS_A } from "./ChA";
import { SHOTS_B } from "./ChB";
import { SHOTS_C } from "./ChC";
import { SHOTS_D } from "./ChD";
import { SHOTS_E } from "./ChE";
import { SHOTS_F } from "./ChF";

/** Every shot by number. A: 1–23 · B: 24–50 · C: 51–69 · D: 70–91 · E: 92–113 · F: 114–137. */
export const SHOTS: Record<number, React.FC> = { ...SHOTS_A, ...SHOTS_B, ...SHOTS_C, ...SHOTS_D, ...SHOTS_E, ...SHOTS_F };
