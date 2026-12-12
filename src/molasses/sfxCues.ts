import { shotByNumber } from "./data";

/** One sound: file in public/molasses/sfx, start frame, length in frames, volume, fades (frames), loop. */
export type Cue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

export const sfxCues = (): Cue[] => {
  const c: Cue[] = [];
  void shotByNumber;
  return c;
};
