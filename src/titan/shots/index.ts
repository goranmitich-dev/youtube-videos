import React from "react";
import { CHA } from "./ChA";
import { CHB } from "./ChB";
import { CHC } from "./ChC";
import { CHD } from "./ChD";

/** All shots by storyboard number; chapters register here as they are built. */
export const SHOTS: Record<number, React.FC> = { ...CHA, ...CHB, ...CHC, ...CHD };
