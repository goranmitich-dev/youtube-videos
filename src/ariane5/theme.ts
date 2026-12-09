// Visual style from narration/ariane5/style-guide.md (same channel look as the earlier videos).
export { fonts } from "../grid/theme";
import { colors as base } from "../grid/theme";

export const colors = {
  ...base,
  // Rocket
  rocket: "#eef1f4",
  panel: "#c9d0d8",
  nozzle: "#3a3f47",
  esaBlue: "#1f4f9c",
  // Kourou
  jungle: "#2f6b3a",
  jungleLight: "#4f8a4a",
  laterite: "#9a4f2c",
  sea: "#2a7f8f",
  skyDay: "#a9cde6",
  // Exhaust
  plume: "#f3ecdc",
  flame: "#ffb43a",
  // Software
  term: "#0f1419",
  termGreen: "#7ee787",
  termAmber: "#e3b341",
  termRed: "#ff5f56",
  // Status
  ok: "#3ccf6e",
  alert: "#ff4b3e",
  amber: "#ffb000",
  a4: "#5fa8d3",
};
