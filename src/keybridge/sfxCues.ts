/** Sound effects for the Key Bridge video. Empty until the SFX list is approved by the owner. */
export type SfxCue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };
export const sfxCues = (): SfxCue[] => [];
