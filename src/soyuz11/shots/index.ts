import React from "react";
import { CH1 } from "./Chapter1";
import { CH2 } from "./Chapter2";
import { CH3 } from "./Chapter3";

/** All shots by storyboard number; chapters register here as they are built. */
export const SHOTS: Record<number, React.FC> = { ...CH1, ...CH2, ...CH3 };
