import React from "react";
import { AbsoluteFill, Composition, Img, staticFile } from "remotion";
import { Ship, GUN_ROWS, hullHalfWidth } from "./three/Ship";
import { CameraSpec, Harbor, Scene3D, toScreen, Water } from "./three/World";
import { colors, fonts } from "./theme";
import { HeelGauge } from "./shots/Chapter4";
import { Crown } from "./shots/Opening2D";

/** YouTube thumbnails in the video's style. 1920×1080 compositions, rendered at scale 2/3 → 1280×720. */

const DEG = Math.PI / 180;
type V3 = [number, number, number];

const STORM_SKY = "linear-gradient(180deg, #1b2433 0%, #3a4656 45%, #6c6f6a 75%, #8a826c 100%)";
const BRIGHT_SKY = "linear-gradient(180deg, #4f86c6 0%, #8fb7d9 40%, #f0d9a6 70%, #f3cf8e 100%)";

/** Big thumbnail text: heavy serif caps, white with a thick dark outline; words in `red` are red. */
export const BigText: React.FC<{
  lines: string[];
  red?: string[];
  /** Line indices to underline with a red bar (white text stays white: easier to read than red text). */
  underline?: number[];
  size: number;
  style?: React.CSSProperties;
  align?: "left" | "center" | "right";
  /** Horizontal stretch of the lettering (1 = natural), to make a line span a given width. */
  stretch?: number;
  /** Letter color (default: the theme's warm white). */
  color?: string;
}> = ({ lines, red = [], underline = [], size, style, align = "left", stretch = 1, color = colors.white }) => (
  <div
    style={{
      position: "absolute",
      fontFamily: fonts.sans,
      fontWeight: 700,
      fontSize: size,
      lineHeight: 0.95,
      letterSpacing: -1,
      textAlign: align,
      color,
      WebkitTextStroke: `${Math.round(size * 0.09)}px #0b0b0b`,
      paintOrder: "stroke fill",
      textShadow: `0 ${size * 0.06}px ${size * 0.12}px rgba(0,0,0,0.65)`,
      transform: stretch !== 1 ? `scaleX(${stretch})` : undefined,
      transformOrigin: "center",
      ...style,
    }}
  >
    {lines.map((l, i) => (
      <div key={i}>
        <span style={{ position: "relative", display: "inline-block" }}>
          {underline.includes(i) ? (
            <span
              style={{
                position: "absolute",
                left: -size * 0.02,
                right: -size * 0.02,
                bottom: -size * 0.14,
                height: size * 0.2,
                background: "#ff3b2f",
                border: `${Math.round(size * 0.03)}px solid #0b0b0b`,
                boxShadow: `0 ${size * 0.04}px ${size * 0.1}px rgba(0,0,0,0.6)`,
              }}
            />
          ) : null}
          <span style={{ position: "relative" }}>
            {l.split(" ").map((w, j) => (
              <span key={j} style={{ color: red.includes(w) ? "#ff3b2f" : color }}>
                {j > 0 ? " " : ""}
                {w}
              </span>
            ))}
          </span>
        </span>
      </div>
    ))}
  </div>
);

/** Vasa at a given heel (radians, starboard/+z down) and sink depth, on the water. */
const Vasa: React.FC<{ heel: number; sink?: number; sails?: number; ports?: number; highlight?: number; pos?: V3; yaw?: number }> = ({
  heel,
  sink = 0,
  sails = 1,
  ports = 1,
  highlight = 0,
  pos = [0, 0, 0],
  yaw = 0,
}) => (
  <group position={[pos[0], pos[1] - sink, pos[2]]} rotation={[heel, yaw, 0]}>
    <Ship sailsSet={sails} gunportsOpen={ports} gunsOut={ports} wave={1.3} ensign={1} highlight={highlight} />
  </group>
);

/** Where a point on the ship ends up after heel/sink (same transform as <Vasa>, yaw 0). */
const onShip = (p: V3, heel: number, sink = 0): V3 => {
  const [x, y, z] = p;
  const c = Math.cos(heel);
  const s = Math.sin(heel);
  return [x, y * c - z * s - sink, y * s + z * c];
};

/** White water churning where the heeled hull meets the sea, from bow to stern. */
const Spray: React.FC<{ cam: CameraSpec; heel: number; sink: number; strength?: number }> = ({ cam, heel, sink, strength = 1 }) => {
  const pts: [number, number][] = [];
  for (let x = -5.4; x <= 5.6; x += 0.35) {
    // Find the hull height on the starboard side that sits at the waterline after heel and sink
    let best: [number, number] | null = null;
    for (let y = -0.6; y <= 2.2; y += 0.05) {
      const p = onShip([x, y, hullHalfWidth(x, Math.max(0, y)) + 0.02], heel, sink);
      if (Math.abs(p[1]) < 0.04) {
        best = toScreen(cam, p);
        break;
      }
    }
    if (best) pts.push(best);
  }
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", filter: "blur(1.5px)" }} opacity={strength}>
      {pts.map(([x, y], i) => (
        <g key={i}>
          <ellipse cx={x} cy={y} rx={46} ry={13} fill="#eef7f8" opacity={0.75} />
          <ellipse cx={x + 10} cy={y - 10} rx={18} ry={14} fill="#ffffff" opacity={0.6} />
        </g>
      ))}
    </svg>
  );
};

export const ParchmentTag: React.FC<{ text: string; style?: React.CSSProperties }> = ({ text, style }) => (
  <div
    style={{
      position: "absolute",
      background: colors.parchment,
      color: colors.ink,
      fontFamily: fonts.mono,
      fontWeight: 600,
      fontSize: 52,
      letterSpacing: 4,
      padding: "14px 30px",
      boxShadow: "0 10px 30px rgba(0,0,0,0.5)",
      border: `3px solid ${colors.ink}`,
      ...style,
    }}
  >
    {text}
  </div>
);

export const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.55 }) => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 50%, rgba(0,0,0,${strength}) 100%)` }} />
);

/* ---------- 1. WHAT HAPPENED? (before / after split) ---------- */

const TEAR = "polygon(0 0, 52% 0, 49% 14%, 53% 27%, 48% 41%, 52% 55%, 47% 69%, 51% 83%, 46% 100%, 0 100%)";
const TEAR_R = "polygon(52% 0, 100% 0, 100% 100%, 46% 100%, 51% 83%, 47% 69%, 52% 55%, 48% 41%, 53% 27%, 49% 14%)";

export const ThumbWhatHappened: React.FC = () => {
  const camL: CameraSpec = { position: [6.5, 1.6, 15.5], target: [-1.8, 3.4, 0], fov: 44 };
  const camR: CameraSpec = { position: [6, 2.0, 16], target: [-3.2, 2.4, 0], fov: 44 };
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ clipPath: TEAR }}>
        <Scene3D camera={camL} sky={BRIGHT_SKY} fog="#f0d9a6">
          <Water t={2} amp={0.5} color="#3f7d97" />
          <Harbor />
          <Vasa heel={0.02} highlight={0.6} pos={[-3.2, 0, 0]} />
        </Scene3D>
      </AbsoluteFill>
      <AbsoluteFill style={{ clipPath: TEAR_R }}>
        <Scene3D camera={camR} sky={STORM_SKY} fog="#4a5058">
          <Water t={5} amp={1.2} color="#3a5058" />
          <Vasa heel={-58 * DEG} sink={2.6} sails={0.5} pos={[0, 0, -1]} />
        </Scene3D>
        <AbsoluteFill style={{ background: "rgba(10,20,35,0.25)" }} />
      </AbsoluteFill>
      {/* Torn edge */}
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <polyline
          points="998,0 941,151 1018,292 922,443 998,594 902,745 979,896 883,1080"
          fill="none"
          stroke={colors.parchment}
          strokeWidth={14}
          strokeLinejoin="round"
        />
      </svg>
      <ParchmentTag text="1628" style={{ left: 60, bottom: 60, fontSize: 46 }} />
      <ParchmentTag text="20 MIN LATER" style={{ right: 60, bottom: 60, fontSize: 46, background: "#ff3b2f", color: colors.white }} />
      <Vignette strength={0.45} />
      <BigText lines={["WHAT", "HAPPENED?"]} red={["HAPPENED?"]} size={200} align="center" style={{ left: 0, right: 0, top: 40 }} />
    </AbsoluteFill>
  );
};

/* ---------- 2. SANK ON DAY ONE (frozen mid-capsize) ---------- */

export const ThumbSankDayOne: React.FC = () => {
  const heel = 27 * DEG;
  const sink = 0.25;
  const cam: CameraSpec = { position: [12.5, 2.4, 9.5], target: [-1.6, 2.0, 0], fov: 46 };
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky={STORM_SKY} fog="#59606a">
        <Water t={3} amp={1.4} color="#2f454d" />
        <group position={[0, 0, -26]}>
          <Harbor />
        </group>
        <Vasa heel={heel} sink={sink} sails={1} />
      </Scene3D>
      <Spray cam={cam} heel={heel} sink={sink} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0) 45%)" }} />
      <Vignette strength={0.5} />
      <BigText lines={["SANK", "ON DAY", "ONE"]} red={["ONE", "DAY"]} size={190} style={{ left: 60, top: 70 }} />
      <ParchmentTag text="10 AUG 1628" style={{ left: 66, bottom: 70 }} />
    </AbsoluteFill>
  );
};

/* ---------- 3. FATAL MISTAKE? (the clue) ---------- */

export const ThumbFatalMistake: React.FC = () => {
  const heel = 17 * DEG;
  const sink = 0.05;
  const cam: CameraSpec = { position: [11.5, 2.0, 9.5], target: [-1.8, 1.7, 0], fov: 44 };
  // Red circle around the lower gunport row, in screen space
  const row = GUN_ROWS[0];
  const pts = [row.xs[1], row.xs[row.xs.length - 2]].map((x) => toScreen(cam, onShip([x, row.y, hullHalfWidth(x, row.y)], heel, sink)));
  const cx = (pts[0][0] + pts[1][0]) / 2;
  const cy = (pts[0][1] + pts[1][1]) / 2 - 22;
  const rx = Math.abs(pts[1][0] - pts[0][0]) / 2 + 70;
  const ang = (Math.atan2(pts[1][1] - pts[0][1], pts[1][0] - pts[0][0]) * 180) / Math.PI;
  return (
    <AbsoluteFill>
      <Scene3D camera={cam} sky={STORM_SKY} fog="#59606a">
        <Water t={4} amp={1.1} color="#2f454d" />
        <group position={[0, 0, -26]}>
          <Harbor />
        </group>
        <Vasa heel={heel} sink={sink} sails={1} />
      </Scene3D>
      <Spray cam={cam} heel={heel} sink={sink} strength={0.35} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <ellipse
          cx={cx}
          cy={cy}
          rx={rx}
          ry={78}
          transform={`rotate(${ang} ${cx} ${cy})`}
          fill="none"
          stroke="#ff3b2f"
          strokeWidth={14}
          style={{ filter: "drop-shadow(0 4px 8px rgba(0,0,0,0.6))" }}
        />
      </svg>
      <Vignette strength={0.5} />
      <div style={{ position: "absolute", left: 0, top: 0, transform: "scale(1.45)", transformOrigin: "1700px 330px" }}>
        <HeelGauge roll={-15 * DEG} from={-100} x={1660} y={330} />
      </div>
      <div style={{ position: "absolute", left: 1735, top: 640, transform: "scale(0.6)", transformOrigin: "top left", filter: "brightness(0) drop-shadow(0 0 10px rgba(255,220,150,0.6))", textAlign: "center" }}>
        <Crown size={120} />
        <div style={{ width: 96, height: 190, margin: "-6px auto 0", background: "#000", borderRadius: "54px 54px 8px 8px" }} />
      </div>
      <BigText lines={["FATAL", "MISTAKE?"]} red={["MISTAKE?"]} size={190} style={{ left: 60, top: 50 }} />
    </AbsoluteFill>
  );
};

/* ---------- Realistic versions: generated photo backgrounds, same text treatment ---------- */

export const Photo: React.FC<{ src: string; style?: React.CSSProperties }> = ({ src, style }) => (
  <Img src={staticFile(src)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", ...style }} />
);

const STRETCH_1 = 1.16;
const STRETCH_3 = 1.08;

export const RealWhatHappened: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    <AbsoluteFill style={{ clipPath: TEAR }}>
      <Photo src="vasa/thumbs/real-before.png" style={{ objectPosition: "30% 50%" }} />
    </AbsoluteFill>
    <AbsoluteFill style={{ clipPath: TEAR_R }}>
      <Photo src="vasa/thumbs/real-after.png" style={{ objectPosition: "70% 50%" }} />
    </AbsoluteFill>
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      <polyline points="998,0 941,151 1018,292 922,443 998,594 902,745 979,896 883,1080" fill="none" stroke="#f4efe2" strokeWidth={14} strokeLinejoin="round" />
    </svg>
    <Vignette strength={0.5} />
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,0.6) 0%, rgba(0,0,0,0) 30%)" }} />
    <ParchmentTag text="1628" style={{ left: 50, top: 50, fontSize: 46 }} />
    <ParchmentTag text="20 MIN LATER" style={{ right: 50, top: 50, fontSize: 46, background: "#ff3b2f", color: colors.white }} />
    <BigText lines={["WHAT HAPPENED?"]} underline={[0]} size={170} stretch={STRETCH_1} align="center" style={{ left: 0, right: 0, bottom: 44 }} />
  </AbsoluteFill>
);

export const RealSankDayOne: React.FC = () => (
  <AbsoluteFill>
    <Photo src="vasa/thumbs/real-capsize.png" style={{ filter: "brightness(1.28) contrast(1.08) saturate(1.1)" }} />
    <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 45%)" }} />
    <Vignette strength={0.3} />
    <BigText lines={["SANK ON", "DAY ONE"]} underline={[1]} size={190} style={{ left: 60, top: 90 }} />
    <ParchmentTag text="10 AUG 1628" style={{ left: 66, bottom: 70 }} />
  </AbsoluteFill>
);

/** circle: center x, y, radius x, radius y, rotation (deg), all in 1920×1080 space; set after looking at the image. */
export const RealFatalMistake: React.FC<{ circle?: [number, number, number, number, number] }> = ({ circle = [892, 661, 650, 165, -7] }) => (
  <AbsoluteFill>
    {/* Zoomed 1.1× toward the ship (origin right edge, vertical center); circle is in the zoomed space */}
    <Photo src="vasa/thumbs/real-ports.png" style={{ transform: "scale(1.1)", transformOrigin: "100% 50%" }} />
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0) 28%)" }} />
    <Vignette strength={0.45} />
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      <ellipse
        cx={circle[0]}
        cy={circle[1]}
        rx={circle[2]}
        ry={circle[3]}
        transform={`rotate(${circle[4]} ${circle[0]} ${circle[1]})`}
        fill="none"
        stroke="#ff3b2f"
        strokeWidth={14}
        style={{ filter: "drop-shadow(0 4px 8px rgba(0,0,0,0.7))" }}
      />
    </svg>
    <BigText lines={["FATAL MISTAKE?"]} underline={[0]} size={175} stretch={STRETCH_3} align="center" style={{ left: 0, right: 0, bottom: 44 }} />
  </AbsoluteFill>
);

export const ThumbnailCompositions: React.FC = () => (
  <>
    <Composition id="ThumbWhatHappened" component={ThumbWhatHappened} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="ThumbSankDayOne" component={ThumbSankDayOne} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="ThumbFatalMistake" component={ThumbFatalMistake} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="RealWhatHappened" component={RealWhatHappened} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="RealSankDayOne" component={RealSankDayOne} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="RealFatalMistake" component={RealFatalMistake} durationInFrames={1} fps={30} width={1920} height={1080} />
  </>
);
