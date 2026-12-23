import { Easing, interpolate } from "remotion";
import { cueFrame, shotByNumber } from "../data";

export { Tag, Typewriter, Center } from "../../grid/shots/common";

/** Duration of shot n (until the next shot starts). */
export const shotLen = (n: number) => shotByNumber(n).durationInFrames;
/** Cue as a frame local to shot n. */
export const at = (n: number, cue: string) => cueFrame(cue) - shotByNumber(n).from;
/** Frame of beat i local to shot n. */
export const beatAt = (n: number, i: number) => shotByNumber(n).beats[i].at;

const ease = Easing.inOut(Easing.cubic);
export const ramp = (f: number, a: number, b: number, from = 0, to = 1, easing = ease) =>
  interpolate(f, [a, b], [from, to], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing });
