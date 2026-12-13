/** One sound: file in public/soyuz11/sfx, start frame, length in frames, volume, fades (frames), loop. */
export type Cue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

/**
 * The sound-effects cue list, in video order (filled in after the owner approves the sound list).
 * Sensitivity: no explosion, alarm or hiss-of-escaping-air sounds at the accident.
 */
export const sfxCues = (): Cue[] => [];
