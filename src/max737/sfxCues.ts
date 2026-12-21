/** One sound: file in public/max737/sfx, start frame, length in frames, volume, fades (frames), loop. */
export type SfxCue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

/**
 * The sound-effects cue list, in video order. Empty until the owner approves the SFX proposal.
 * Sensitivity: no crash, alarm or stick-shaker sounds anywhere.
 */
export const sfxCues = (): SfxCue[] => [];
