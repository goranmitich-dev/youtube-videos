// Channel look (same as the earlier videos), with Sun, aurora and grid colors for the solar superstorm video.
export { fonts } from "../grid/theme";
import { colors as base } from "../grid/theme";

export const colors = {
  ...base,
  ink2: "#e9f1fb",
  out: "#14161c",
  gray: "#4a5570",
  ok: "#3ccf6e",
  bad: "#c0392b",
  amber: "#f2a531",
  sea: "#10203c",
  land: "#27365a",
  landEdge: "#4b6696",
  /** Sun and the cloud */
  sun: "#f6b23a",
  sunHot: "#ffe9a8",
  spot: "#5a2c10",
  cloud: "#f2c230",
  /** AC (blue) and the storm's steady current (gold) */
  ac: "#63c3ff",
  gic: "#f2c230",
  /** Aurora */
  auroraG: "#4be38a",
  auroraR: "#e2483b",
  /** REAL tags */
  real: "#e8c15a",
  space: "#05070f",
};
