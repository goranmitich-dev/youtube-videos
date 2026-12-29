// Channel look (same as the earlier videos), with the signal, error and REAL colors for the GPS video.
export { fonts } from "../grid/theme";
import { colors as base } from "../solarstorm/theme";

export const colors = {
  ...base,
  /** a healthy satellite's signal */
  sig: "#63c3ff",
  /** a satellite broadcasting bad data */
  warn: "#f2a531",
  /** flagged unhealthy (switched off) */
  off: "#6b7388",
  flag: "#e2483b",
};
