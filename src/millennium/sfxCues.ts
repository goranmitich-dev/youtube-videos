import { cueFrame, shotByNumber } from "./data";

/** One sound: file in public/millennium/sfx, start frame, length in frames, volume, fades (frames), loop. */
export type SfxCue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

/** The sound-effects cue list, in video order (filled once the chapters are built). */
export const sfxCues = (): SfxCue[] => {
  void cueFrame;
  void shotByNumber;
  return [];
};
