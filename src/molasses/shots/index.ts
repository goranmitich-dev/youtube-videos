import React from "react";
import { CH1 } from "./Chapter1";
import { CH2 } from "./Chapter2";
import { CH3 } from "./Chapter3";
import { CH4 } from "./Chapter4";
import { CH5 } from "./Chapter5";
import { CH6 } from "./Chapter6";
import { CH7 } from "./Chapter7";
import { CH8 } from "./Chapter8";
import { CH9 } from "./Chapter9";

/** All shots by storyboard number; chapters register here as they are built. */
export const SHOTS: Record<number, React.FC> = { ...CH1, ...CH2, ...CH3, ...CH4, ...CH5, ...CH6, ...CH7, ...CH8, ...CH9 };
