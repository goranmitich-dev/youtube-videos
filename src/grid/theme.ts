// Visual style from narration/grid/style-guide.md (same channel look as the earlier videos).
import "@fontsource/eb-garamond/500.css";
import "@fontsource/eb-garamond/600.css";
import "@fontsource/eb-garamond/700.css";
import "@fontsource/eb-garamond/500-italic.css";
import "@fontsource/ibm-plex-mono/500.css";
import "@fontsource/ibm-plex-mono/600.css";
import "@fontsource/inter/600.css";
import "@fontsource/inter/700.css";

export const colors = {
  navy: "#0b1329",
  navyLight: "#16213f",
  grid: "rgba(150, 170, 220, 0.07)",
  parchment: "#dcd3b8",
  parchmentDark: "#c9bd99",
  ink: "#1a1a1a",
  red: "#8b0000",
  redBright: "#c0392b",
  orange: "#d97706",
  gold: "#d4a23a",
  white: "#f4efe2",
  // Night and cold
  sky: "#070b18",
  skyDusk: "#24305a",
  snow: "#e8eef5",
  snowShade: "#aab8cc",
  ice: "#9cc9e6",
  frost: "#bfe7f2",
  // Power on
  window: "#f4b860",
  windowDark: "#1b2133",
  // Frequency readout
  hzGreen: "#3ccf6e",
  hzAmber: "#ffb000",
  hzRed: "#ff4b3e",
  // Interconnections
  west: "#5fa8d3",
  texas: "#d98b3a",
  east: "#c9b46a",
  land: "#1d2a4a",
  landEdge: "#3d5287",
};

export const hzColor = (hz: number) => (hz < 59.5 ? colors.hzRed : hz < 59.9 ? colors.hzAmber : colors.hzGreen);

export const fonts = {
  serif: "'EB Garamond', Georgia, serif",
  mono: "'IBM Plex Mono', 'Courier New', monospace",
  sans: "'Inter', Arial, sans-serif",
};
