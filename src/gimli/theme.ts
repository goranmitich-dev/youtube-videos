// Visual style from narration/gimli/style-guide.md (same channel look as the Vasa video).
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
  goldDark: "#9a7224",
  // Units: kilograms teal, pounds orange (the mix-up as color)
  kg: "#2a9d8f",
  lb: "#e07b1a",
  // Aircraft (livery suggested, not copied)
  fuselage: "#eef0f2",
  belly: "#9aa1a8",
  tail: "#c8202c",
  engine: "#cfd4d8",
  metal: "#7d858c",
  window: "#1d2633",
  // Ground
  prairie: "#8a9a52",
  prairieDark: "#6d7c3e",
  lake: "#5d7f93",
  runway: "#5b5e60",
  screen: "#7cff9a",
  amber: "#ffb000",
  white: "#f4efe2",
};

export const fonts = {
  serif: "'EB Garamond', Georgia, serif",
  mono: "'IBM Plex Mono', 'Courier New', monospace",
  sans: "'Inter', Arial, sans-serif",
};

export const VIDEO = { width: 1920, height: 1080 };
