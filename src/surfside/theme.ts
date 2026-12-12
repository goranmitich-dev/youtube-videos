// Visual style from narration/surfside/style-guide.md (same channel look as the earlier videos).
export { fonts } from "../grid/theme";
import { colors as base } from "../grid/theme";

export const colors = {
  ...base,
  // Concrete and steel
  concrete: "#c8c4bb",
  concreteShade: "#8f8a80",
  concreteOld: "#a39a88",
  rust: "#8a4b2a",
  rebar: "#6b3b22",
  // Building
  facade: "#efe9dc",
  glass: "#6fa3a0",
  rail: "#f7f5ef",
  // Beach and sea
  sand: "#e6d3a3",
  sea: "#2e9ab0",
  seaDeep: "#1d5f7a",
  palm: "#3f7f4a",
  skyDay: "#9fd0ea",
  pool: "#5cc6d8",
  // Water
  water: "#4aa3df",
  // Night
  night: "#0a1124",
  garage: "#e0a040",
  // Demand vs. capacity
  demand: "#d97706",
  capacity: "#2fa39a",
  drawn: "#d4a23a",
  built: "#c0392b",
  ok: "#3ccf6e",
  lost: "#4a5163",
};
