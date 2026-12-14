// Same channel look as the earlier videos (grid / AI-team palette), plus the three fictional labs.
export { fonts } from "../grid/theme";
export { colors } from "../aiteam/theme";

/** Lab A blue, Lab B amber, Lab C green (fictional labs; no logos). */
export const LAB = { A: "#3d8bfd", B: "#f0a830", C: "#3ccf6e" } as const;
export type LabKey = keyof typeof LAB;
export const LABS: LabKey[] = ["A", "B", "C"];
/** Tag colors: their own words (gold), this really happened (red), planned (orange). */
export const TAG = { words: "#d4a23a", happened: "#c0392b", planned: "#d97706" } as const;
