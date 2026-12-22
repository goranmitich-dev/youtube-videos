// Channel look (same as the earlier videos), with cockpit-display colors for the 737 MAX.
export { fonts } from "../grid/theme";
import { colors as base } from "../grid/theme";

export const colors = {
  ...base,
  ink2: "#e9f1fb",
  out: "#14161c",
  gray: "#4a5570",
  mcas: "#e2483b", // MCAS nose-down pulses
  pilot: "#f2c230", // pilot nose-up trim
  amber: "#f2a531", // cockpit caution text (AOA DISAGREE)
  display: "#05080d", // cockpit display glass
  sky: "#2a74c9", // attitude indicator sky
  earth: "#8a5a2b", // attitude indicator ground
  ok: "#3ccf6e",
  bad: "#c0392b",
  sea: "#1d3b5e",
  land: "#3a4562",
  landEdge: "#4b6696",
};
