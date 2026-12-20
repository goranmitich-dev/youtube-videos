// Channel look (same as the earlier videos), with a San Francisco palette: glass tower, bay fog, soil layers.
export { fonts } from "../grid/theme";
import { colors as base } from "../grid/theme";

export const colors = {
  ...base,
  sky: "#9fc4de",
  skyDusk: "#2a3d63",
  night: "#070b18",
  glass: "#7f9bb3", // the tower's blue-gray glass
  glassDark: "#4d6479",
  glassLit: "#ffd98a",
  midrise: "#c9c2b4",
  street: "#3a3f47",
  sidewalk: "#a9a39a",
  concrete: "#b8b2a4",
  // soil layers, top to bottom
  fill: "#8a7a62",
  bayMud: "#4f5a4a",
  sand: "#d2b77a",
  clay: "#6e7d8b", // blue-gray old clay (storyboard S15)
  rock: "#5f5f66",
  water: "#3c6b86",
  pile: "#d9d4c8",
  newPile: "#f2a531",
  ok: "#3ccf6e",
  bad: "#c0392b",
};
