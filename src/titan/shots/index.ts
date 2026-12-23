import React from "react";
import { CHA } from "./ChA";
import { CHB } from "./ChB";
import { CHC } from "./ChC";
import { CHD } from "./ChD";
import { CHE } from "./ChE";

/** All shots by storyboard number. */
export const SHOTS: Record<number, React.FC> = { ...CHA, ...CHB, ...CHC, ...CHD, ...CHE };
