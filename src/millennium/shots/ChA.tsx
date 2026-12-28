import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { shotByNumber } from "../data";
import { colors, fonts } from "../theme";
import { CAM, MillenniumScene, NeighborTower, Tower, MidRise, toScreen, type CameraSpec, type V3 } from "../three/Tower";
import { Foundation, GroundCutaway, facePoint } from "../three/Ground";
import { at, beatAt, PlaceTag, ramp, shotLen, Tag, TopTag } from "./common";
import { ClayParticles, DepthGauge, Mark, MtTitleCard, Navy, SoilColumn, Sponge, Stamp, Svg, TiltTag, Tx, YearFlip, OldShorelineMap } from "./mt";

/*
 * Chapter group A: shots 1–27 ("950 piles, and none reached rock", "The ground under San Francisco"),
 * with the title card (10).
 */

const OUTC = "#14161c";
const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const mix3 = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
const camMix = (a: CameraSpec, b: CameraSpec, t: number): CameraSpec => ({ position: mix3(a.position, b.position, t), target: mix3(a.target, b.target, t), fov: lerp(a.fov ?? 40, b.fov ?? 40, t) });

/** Camera through keyframes at absolute video frames (linear between keys, eased at the ends). */
const camPath = (keys: [number, CameraSpec][], g: number): CameraSpec => {
  if (g <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const [fa, ca] = keys[i - 1];
    const [fb, cb] = keys[i];
    if (g <= fb) {
      const t = (g - fa) / (fb - fa);
      const first = i === 1, last = i === keys.length - 1;
      // ease in on the first segment, ease out on the last; steady between
      const e = first && last ? t * t * (3 - 2 * t) : first ? 0.5 * t * t + 0.5 * t : last ? 1 - 0.5 * (1 - t) * (1 - t) - 0.5 * (1 - t) : t;
      return camMix(ca, cb, e);
    }
  }
  return keys[keys.length - 1][1];
};
/** Global (video) frame of a local frame in shot n. */
const gOf = (n: number, f: number) => f + shotByNumber(n).from;

/** Fade a whole shot in over n frames. */
const FadeIn: React.FC<{ n?: number; children: React.ReactNode }> = ({ n = 10, children }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ opacity: interpolate(f, [0, n], [0, 1], C) }}>{children}</AbsoluteFill>;
};

/** Slow zoom of a 2D layer around a point. */
const Zoom: React.FC<{ s: number; ox?: number; oy?: number; children: React.ReactNode }> = ({ s, ox = 960, oy = 540, children }) => (
  <AbsoluteFill style={{ transform: `scale(${s})`, transformOrigin: `${ox}px ${oy}px` }}>{children}</AbsoluteFill>
);

/** HTML label centered at a screen point (for labels pinned to 3D). */
const PinTag: React.FC<{ x: number; y: number; from: number; size?: number; color?: string; border?: string; children: React.ReactNode }> = ({ x, y, from, size = 34, color = colors.white, border, children }) => {
  const f = useCurrentFrame();
  if (f < from - 1) return null;
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%" }}>
      <Tag from={from} size={size} color={color} style={border ? { border: `2px solid ${border}` } : undefined}>
        {children}
      </Tag>
    </div>
  );
};

/** Parchment tag (luggage-tag style) with mono text lines. */
const ParchTag: React.FC<{ x: number; y: number; p: number; lines: { text: string; p?: number; size?: number; color?: string }[]; rot?: number; anchor?: "center" | "left" }> = ({ x, y, p, lines, rot = -2, anchor = "center" }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: anchor === "center" ? "-50% -50%" : "0 -50%", rotate: `${rot}deg`, opacity: Math.min(1, p * 1.5), scale: String(0.9 + 0.1 * p) }}>
    <div style={{ position: "relative", background: colors.parchment, border: `3px solid ${colors.ink}`, boxShadow: "10px 12px 0 rgba(0,0,0,0.4)", padding: "18px 34px 18px 64px", clipPath: "polygon(30px 0, 100% 0, 100% 100%, 30px 100%, 0 50%)" }}>
      <div style={{ position: "absolute", left: 22, top: "50%", width: 18, height: 18, translate: "0 -50%", borderRadius: 9, background: "#2a2f3a", border: `3px solid ${colors.ink}` }} />
      {lines.map((l, i) => (
        <div key={i} style={{ ...mono, fontSize: l.size ?? 40, letterSpacing: 3, color: l.color ?? colors.ink, whiteSpace: "nowrap", opacity: l.p ?? 1, lineHeight: 1.25 }}>
          {l.text}
        </div>
      ))}
    </div>
  </div>
);

// =====================================================================
// 950 piles, and none reached rock (opening v2, 2026-12-28)
// =====================================================================

const SOUTH_CUT = { face: "south" as const, at: 0 };
/** Opening cameras (all with the ground cut south at z = 0). Shots 2 and 3 are one continuous fall. */
const OPEN_CAM = {
  foot0: { position: [40, -20, 560], target: [30, 18, 0], fov: 42 } as CameraSpec,
  foot1: { position: [40, -62, 520], target: [30, -14, 0], fov: 42 } as CameraSpec,
  under: { position: [44, -84, 205], target: [6, -52, 20], fov: 44 } as CameraSpec,
  rock: { position: [15, -140, 420], target: [25, -140, 0], fov: 40 } as CameraSpec,
  dusk: { position: [60, 10, 1150], target: [60, 85, 0], fov: 42 } as CameraSpec,
};
/** Front row of piles (south edge of the slab), tips and tops in feet. */
const PILE_Z = 65.2, PILE_TIP = -86.5, PILE_TOP = -11.5;

/** 1: daylight, the ground already cut away; the forest of piles drops into the sand while the counter runs to ~950. */
const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(1, "S1:built") - 22, b = at(1, "S1:fifty") + 4;
  const cam = camMix(OPEN_CAM.foot0, OPEN_CAM.foot1, ramp(f, -30, shotLen(1), 0, 1));
  const p = ramp(f, a, b, 0.04, 1, (t) => t);
  const n = Math.round((950 * p) / 10) * 10;
  return (
    <AbsoluteFill>
      <MillenniumScene mood="day" camera={cam} cut={SOUTH_CUT}>
        <GroundCutaway />
        <Foundation piles={p} />
        <Tower />
        <MidRise />
      </MillenniumScene>
      <PlaceTag text="MILLENNIUM TOWER · SAN FRANCISCO" from={2} />
      <div style={{ position: "absolute", left: 1250, top: 500 }}>
        <Tag from={a - 2} size={58}>
          <span style={{ display: "inline-block", minWidth: 150, textAlign: "right", fontVariantNumeric: "tabular-nums" }}>{p >= 1 ? "~950" : n}</span> PILES
        </Tag>
      </div>
    </AbsoluteFill>
  );
};

/** The underground scene of shots 2 and 3: slab, piles, the lit pile, the tape and the gold line across the tips. */
const TipsScene: React.FC<{ cam: CameraSpec; tape: number; line: number; ruler?: number; children?: React.ReactNode }> = ({ cam, tape, line, ruler = 0, children }) => {
  const px = -55 + 2 + (17 * 106) / 26; // the 18th pile of the front row
  const len = (PILE_TOP - PILE_TIP) * tape;
  const rulerTo = Math.max(10, Math.round(ruler / 10) * 10);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="underground" camera={cam} cut={SOUTH_CUT} streetProps={{ clearRadius: 250 }}>
        <GroundCutaway ruler={ruler > 0 ? 1 : 0} rulerTo={rulerTo} rulerX={-125} />
        <Foundation />
        <Tower lit={0.4} />
        <MidRise />
        {tape > 0.01 ? (
          <group>
            <mesh position={[px, PILE_TOP - len / 2, PILE_Z]}>
              <boxGeometry args={[1.9, len, 1]} />
              <meshBasicMaterial color="#ffd35a" fog={false} />
            </mesh>
            <mesh position={[px + 4, PILE_TOP - len / 2, PILE_Z + 1.4]}>
              <boxGeometry args={[2.6, len, 0.3]} />
              <meshBasicMaterial color="#f4efe2" fog={false} />
            </mesh>
            {Array.from({ length: 16 }, (_, i) => i * 5)
              .filter((d) => d <= len)
              .map((d) => (
                <mesh key={d} position={[px + (d % 10 === 0 ? 4.2 : 4.6), PILE_TOP - d - 0.3, PILE_Z + 2]}>
                  <boxGeometry args={[d % 10 === 0 ? 2 : 1.2, 0.45, 0.3]} />
                  <meshBasicMaterial color="#1a1a1a" fog={false} />
                </mesh>
              ))}
          </group>
        ) : null}
        {line > 0.005 ? (
          <mesh position={[-56 + 56 * line, PILE_TIP - 0.6, PILE_Z + 3]}>
            <boxGeometry args={[112 * line, 1.3, 0.4]} />
            <meshBasicMaterial color={colors.gold} fog={false} />
          </mesh>
        ) : null}
      </MillenniumScene>
      {children}
    </AbsoluteFill>
  );
};

/** 2: close under the slab: one pile lights up with a tape beside it; then a gold line snaps across all the tips. */
const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(2, 0);
  const cam = camMix(OPEN_CAM.under, CAM.pileTips, ramp(f, 18, b + 6));
  const line = ramp(f, b + 2, b + 14);
  return (
    <TipsScene cam={cam} tape={ramp(f, 2, at(2, "S1:eighty") + 8)} line={line}>
      {f < b ? (
        <div style={{ position: "absolute", left: 1330, top: 330 }}>
          <Tag from={at(2, "S1:eighty") - 4} size={60} color={colors.gold}>
            ~80 FT
          </Tag>
        </div>
      ) : (
        <TopTag from={b + 4} size={54}>
          THEY STOP HERE: SAND
        </TopTag>
      )}
    </TipsScene>
  );
};

/** 3: the camera keeps falling through the thick clay and lands on rock; the gap from tips to rock is bracketed. */
const Shot3: React.FC = () => {
  const f = useCurrentFrame();
  const hit = at(3, "S3:hundred");
  const cam = camMix(CAM.pileTips, OPEN_CAM.rock, ramp(f, 0, hit + 6));
  const ruler = ramp(f, 2, hit + 4, 80, 220);
  const br = ramp(f, hit - 4, hit + 10);
  const [bx, y0] = toScreen(cam, facePoint(SOUTH_CUT, 92, 88, 3));
  const [, y1] = toScreen(cam, facePoint(SOUTH_CUT, 92, 220, 3));
  const [rx, ry] = toScreen(cam, facePoint(SOUTH_CUT, -125, ruler, 3));
  const ey = lerp(y0, y1, br);
  return (
    <TipsScene cam={cam} tape={0} line={1} ruler={ruler}>
      {f >= 12 ? (
        <div style={{ position: "absolute", left: rx - 20, top: Math.min(ry, 830), translate: "-100% -50%", opacity: ramp(f, 12, 20), ...mono, fontSize: 38, letterSpacing: 2, color: colors.white, background: "rgba(0,0,0,0.75)", padding: "4px 14px", whiteSpace: "nowrap" }}>{Math.round(ruler)} FT</div>
      ) : null}
      {br > 0 ? (
        <Svg>
          <g stroke={colors.gold} strokeWidth={7} strokeLinecap="round">
            <line x1={bx} x2={bx} y1={y0} y2={ey} />
            <line x1={bx - 30} x2={bx + 30} y1={y0} y2={y0} />
            <line x1={bx - 30} x2={bx + 30} y1={ey} y2={ey} />
          </g>
        </Svg>
      ) : null}
      <div style={{ position: "absolute", left: bx + 40, top: (y0 + y1) / 2, translate: "0 -50%" }}>
        <Tag from={hit - 2} size={52} color={colors.gold}>
          ROCK: 220 FT DOWN
        </Tag>
      </div>
    </TipsScene>
  );
};

/** The pen of the paper shots, its nib at (x, y). */
const Pen: React.FC<{ x: number; y: number; opacity?: number }> = ({ x, y, opacity = 1 }) => (
  <Svg opacity={opacity}>
    <g transform={`translate(${x} ${y}) rotate(-40)`}>
      <path d="M 18 -9 L 170 -9 L 182 0 L 170 9 L 18 9 Z" fill="#1d3a8a" stroke={OUTC} strokeWidth={3} />
      <path d="M 0 0 L 20 -9 L 20 9 Z" fill="#d9c9a0" stroke={OUTC} strokeWidth={2} />
      <rect x={60} y={-12} width={10} height={24} fill="#c9b27a" stroke={OUTC} strokeWidth={2} />
    </g>
  </Svg>
);

/** 4: a generic foundation report; a pen ticks PILES END IN SAND, then writes the settlement line, 1 IN + 5 IN. */
const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(4, 0);
  const p = ramp(f, 0, 10);
  const tickA = at(4, "S4:knew") - 2;
  const tick = ramp(f, tickA, tickA + 12);
  const wa = at(4, "S5:sink") - 6, wb = at(4, "S5:inches") + 2;
  const write = ramp(f, wa, wb, 0, 1, (t) => t);
  const BLUE = "#1d3a8a";
  const X = 470, W = 980, T = 215;
  const row = (y: number, label: string) => (
    <g>
      <Tx x={X + 70} y={y} size={34} anchor="start" color={colors.ink}>
        {label}
      </Tx>
      <line x1={X + 60} x2={X + W - 60} y1={y + 24} y2={y + 24} stroke="rgba(26,26,26,0.35)" strokeWidth={2} />
    </g>
  );
  const yS = 545, y6 = 675;
  // nib: on the tick, then over to the settlement line
  const toLine = ramp(f, tickA + 16, wa);
  const tickX = X + W - 150 + 56 * tick, tickY = tick < 0.4 ? 418 + 60 * tick : 442 - 66 * ((tick - 0.4) / 0.6);
  const wx = X + 480 + 390 * write, wy = yS - 8 + 7 * Math.sin(f * 1.3) * (write > 0 && write < 1 ? 1 : 0);
  const penX = f < tickA + 16 ? tickX : lerp(tickX, wx, toLine);
  const penY = f < tickA + 16 ? tickY : lerp(tickY, wy, toLine);
  const penO = ramp(f, 4, 12) * (1 - ramp(f, wb + 4, wb + 14));
  return (
    <Navy>
      <Zoom s={1 + 0.03 * ramp(f, 0, shotLen(4), 0, 1)}>
        <Svg opacity={p}>
          <rect x={X + 16} y={T + 18} width={W} height={570} fill="rgba(0,0,0,0.45)" />
          <rect x={X} y={T} width={W} height={570} fill={colors.parchment} stroke={colors.ink} strokeWidth={4} />
          <Tx x={X + 70} y={T + 78} size={58} anchor="start" color={colors.ink} serif weight={700}>
            Foundation Report
          </Tx>
          <Tx x={X + W - 60} y={T + 74} size={28} anchor="end" color="#5a4a30">
            58-STORY TOWER
          </Tx>
          <line x1={X + 60} x2={X + W - 60} y1={T + 104} y2={T + 104} stroke={colors.ink} strokeWidth={4} />
          {row(432, "PILES END IN: SAND")}
          <rect x={X + W - 158} y={396} width={52} height={52} fill="none" stroke={colors.ink} strokeWidth={4} />
          <path d={`M ${X + W - 150} 418 L ${X + W - 130} 442 L ${X + W - 94} 376`} fill="none" stroke={BLUE} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - tick} opacity={tick > 0 ? 1 : 0} />
          {row(yS, "SETTLEMENT:")}
          <clipPath id="chA-write4">
            <rect x={X + 440} y={yS - 60} width={40 + 440 * write} height={90} />
          </clipPath>
          <g clipPath="url(#chA-write4)" opacity={write > 0 ? 1 : 0}>
            <Tx x={X + 480} y={yS} size={52} anchor="start" color={BLUE}>
              1 IN + 5 IN
            </Tx>
          </g>
          <g opacity={ramp(f, wb, wb + 10)}>
            <Tx x={X + 480} y={y6} size={64} anchor="start" color={colors.red}>
              = ~6 IN
            </Tx>
          </g>
        </Svg>
        <Pen x={penX} y={penY} opacity={penO} />
      </Zoom>
      {f < b ? (
        <TopTag from={at(4, "S4:knew") - 2} size={52}>
          IT WAS IN THE DESIGN
        </TopTag>
      ) : f >= at(4, "S5:six") - 8 ? (
        <TopTag key="six" from={at(4, "S5:six") - 6} size={52} color={colors.gold}>
          EXPECTED: ~6 IN, WHOLE LIFE
        </TopTag>
      ) : null}
    </Navy>
  );
};

/** 5: an empty tower beside a 0-to-6-inch gauge that fills up before the MOVE-IN page arrives, then breaks through the top. */
const Shot5: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(5);
  const b = beatAt(5, 0);
  const K = 66, base = 770, gx = 990; // px per inch
  const v = f < b ? ramp(f, at(5, "S6:used") - 3, at(5, "S6:six") + 6, 0, 6) : 6 + ramp(f, b + 1, L + 8, 0, 2.6, (t) => 1 - (1 - t) * (1 - t));
  const over = v > 6.02;
  const lid = ramp(f, b, b + 10); // the lid flips off
  const page = ramp(f, at(5, "S6:moved") - 12, at(5, "S6:moved") + 6);
  const top = base - 6 * K;
  const tx = 480, tw = 190, th = 560;
  return (
    <FadeIn n={6}>
      <Navy>
        <Svg>
          {/* the tower, nobody home */}
          <line x1={tx - 190} x2={tx + 190} y1={base} y2={base} stroke={colors.sand} strokeWidth={6} />
          <path d={`M ${tx - tw / 2} ${base} L ${tx - tw / 2} ${base - th} L ${tx - 6} ${base - th + 26} L ${tx - 6} ${base - th + 40} L ${tx + tw / 2} ${base - th + 62} L ${tx + tw / 2} ${base} Z`} fill={colors.glassDark} stroke={OUTC} strokeWidth={5} />
          {Array.from({ length: 13 }, (_, r) =>
            Array.from({ length: 5 }, (_, c) => <rect key={`${r}-${c}`} x={tx - tw / 2 + 15 + c * 34} y={base - 46 - r * 36} width={24} height={22} fill="#161d2b" stroke={OUTC} strokeWidth={2} />),
          )}
          {/* gauge */}
          <rect x={gx - 62} y={top} width={124} height={6 * K} fill="#1b2235" />
          <rect x={gx - 56} y={base - Math.min(v, 6) * K} width={112} height={Math.min(v, 6) * K} fill={over ? colors.redBright : colors.orange} />
          {over ? <path d={`M ${gx - 56} ${top + 2} L ${gx - 56} ${base - v * K + 10} Q ${gx - 28} ${base - v * K - 8 + 5 * Math.sin(f / 4)} ${gx} ${base - v * K + 4} T ${gx + 56} ${base - v * K + 4 + 4 * Math.sin(f / 5)} L ${gx + 56} ${top + 2} Z`} fill={colors.redBright} stroke={OUTC} strokeWidth={4} /> : null}
          <path d={`M ${gx - 62} ${top} L ${gx - 62} ${base} L ${gx + 62} ${base} L ${gx + 62} ${top}`} fill="none" stroke="#e9f1fb" strokeWidth={7} />
          <g transform={`translate(${gx + 62 + 150 * lid} ${top - 120 * Math.sin((Math.PI * lid) / 1.6)}) rotate(${115 * lid})`} opacity={1 - ramp(f, b + 12, b + 24)}>
            <rect x={-134} y={-9} width={144} height={18} fill="#e9f1fb" stroke={OUTC} strokeWidth={3} />
          </g>
          {Array.from({ length: 7 }, (_, i) => (
            <g key={i}>
              <line x1={gx + 62} x2={gx + 92} y1={base - i * K} y2={base - i * K} stroke="#e9f1fb" strokeWidth={5} />
              {i % 2 === 0 ? (
                <Tx x={gx + 106} y={base - i * K + 13} size={38} anchor="start" color={i === 6 ? colors.gold : colors.white}>
                  {i === 6 ? "6 IN" : String(i)}
                </Tx>
              ) : null}
            </g>
          ))}
          <Tx x={gx} y={base + 52} size={28}>
            SETTLEMENT
          </Tx>
        </Svg>
        {/* the MOVE-IN page flips up, too late */}
        {page > 0 ? (
          <div style={{ position: "absolute", left: 1330, top: 330, width: 360, height: 390, perspective: 1600 }}>
            <div style={{ position: "absolute", inset: 0, transformOrigin: "50% 100%", transform: `rotateX(${-86 * (1 - page)}deg)`, background: colors.parchment, border: `4px solid ${colors.ink}`, boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", display: "flex", flexDirection: "column", alignItems: "center" }}>
              <div style={{ width: "100%", height: 84, background: colors.redBright, borderBottom: `4px solid ${colors.ink}`, display: "flex", alignItems: "center", justifyContent: "center", ...mono, fontSize: 42, letterSpacing: 4, color: "#f4efe2" }}>2009</div>
              <div style={{ flex: 1, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 92, lineHeight: 0.98, color: colors.ink, textAlign: "center" }}>
                MOVE-
                <br />
                IN
              </div>
            </div>
          </div>
        ) : null}
        {f < b ? (
          <TopTag from={at(5, "S6:six") - 2} size={52}>
            6 OF 6 IN USED<span style={{ opacity: ramp(f, at(5, "S6:before") - 2, at(5, "S6:before") + 8) }}> · BEFORE MOVE-IN</span>
          </TopTag>
        ) : (
          <TopTag key="kept" from={b} size={52} color="#ff8a7a" top={90}>
            AND IT KEPT GOING
          </TopTag>
        )}
      </Navy>
    </FadeIn>
  );
};

/** 6: the whole tower at dusk; the gauge drops to 16, then it tips to the northwest beside a plumb line. */
const Shot6: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(6);
  const lean = beatAt(6, 0);
  const sinkT = ramp(f, 0, at(6, "S8:down") - 2);
  const t = ramp(f, 0, L + 20, 0, 1);
  const cam: CameraSpec = { position: [-60, 360, lerp(-1500, -1420, t)], target: [-230, 310, 0], fov: 34 };
  const tilt = 4 * ramp(f, lean, at(6, "S9:leaning") + 14);
  const top = toScreen(cam, [-48, 605, -60]);
  const foot = toScreen(cam, [-48, 0, -60]);
  const plumb = ramp(f, lean, lean + 14);
  const py = lerp(top[1], foot[1], plumb);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="dusk" camera={cam} supersample streetProps={{ clearRadius: 700, contextOpacity: 0.85 }}>
        <Tower lit={0.55} sink={(16 / 12) * sinkT} tilt={tilt} />
        <MidRise />
      </MillenniumScene>
      <div style={{ position: "absolute", left: 1130, top: 330 }}>
        {f < lean ? (
          <Tag from={0} size={54} color={colors.gold}>
            16 INCHES DOWN
          </Tag>
        ) : (
          <Tag key="lean" from={lean} size={54}>
            AND LEANING
          </Tag>
        )}
      </div>
      <DepthGauge value={16 * sinkT} max={20} x={210} y={190} h={460} label="SUNK" p={ramp(f, -8, 4)} />
      {plumb > 0 ? (
        <Svg opacity={plumb}>
          <line x1={top[0]} y1={top[1]} x2={top[0]} y2={py} stroke={colors.gold} strokeWidth={4} strokeDasharray="14 10" />
          <circle cx={top[0]} cy={top[1]} r={8} fill={colors.gold} />
          <path d={`M ${top[0] - 12} ${py - 10} L ${top[0] + 12} ${py - 10} L ${top[0]} ${py + 14} Z`} fill={colors.gold} stroke={OUTC} strokeWidth={2} />
        </Svg>
      ) : null}
      <TiltTag p={ramp(f, lean + 2, lean + 12)} x={1620} y={440} />
    </AbsoluteFill>
  );
};

/** 7: $100 MILLION FIX tag; the sinking arrow speeds up on "faster". How it ends stays open. */
const Shot7: React.FC = () => {
  const f = useCurrentFrame();
  const fast = at(7, "S10:faster");
  const sinkF = at(7, "S10:sink");
  // arrow speed: slow, then faster; phase is the running sum
  const speed = (g: number) => interpolate(g, [0, sinkF - 6, fast + 12], [1.2, 1.4, 7], C);
  let phase = 0;
  for (let g = 0; g < f; g++) phase += speed(g);
  const sunk = Math.min(phase * 0.16, 90);
  const money = at(7, "S10:hundredmilliondollar");
  const tagP = ramp(f, money - 4, money + 10);
  const gx = 1180, gy = 640;
  return (
    <Navy>
      <Svg>
        <rect x={gx - 330} y={gy} width={660} height={260} fill="#3b3228" stroke={OUTC} strokeWidth={4} />
        <clipPath id="chA-above7">
          <rect x={gx - 330} y={0} width={660} height={gy} />
        </clipPath>
        <g clipPath="url(#chA-above7)">
          <g transform={`translate(0 ${sunk})`}>
            <path d={`M ${gx - 70} ${gy + 100} L ${gx - 70} ${gy - 380} L ${gx - 40} ${gy - 420} L ${gx + 70} ${gy - 400} L ${gx + 70} ${gy + 100} Z`} fill={colors.glass} stroke={OUTC} strokeWidth={5} />
            {Array.from({ length: 14 }, (_, i) => (
              <line key={i} x1={gx - 60} x2={gx + 60} y1={gy + 66 - i * 32} y2={gy + 66 - i * 32} stroke={colors.glassDark} strokeWidth={3} />
            ))}
          </g>
        </g>
        <line x1={gx - 330} x2={gx + 330} y1={gy} y2={gy} stroke={colors.sand} strokeWidth={6} />
        <clipPath id="chA-arrowclip">
          <rect x={gx - 330} y={gy + 8} width={660} height={250} />
        </clipPath>
        <g clipPath="url(#chA-arrowclip)">
          {Array.from({ length: 6 }, (_, i) => {
            const y = gy + 20 + ((i * 50 + phase * 3) % 300) - 40;
            return <path key={i} d={`M ${gx - 50} ${y} L ${gx} ${y + 36} L ${gx + 50} ${y}`} fill="none" stroke={colors.redBright} strokeWidth={14} strokeLinecap="round" strokeLinejoin="round" opacity={0.9} />;
          })}
        </g>
        {f >= fast - 2 ? (
          <Tx x={gx + 210} y={gy + 130} size={40} color="#ff8a7a" opacity={ramp(f, fast - 2, fast + 8)}>
            FASTER
          </Tx>
        ) : null}
      </Svg>
      <ParchTag x={180} y={480} anchor="left" rot={-5} p={tagP} lines={[{ text: "$100 MILLION", size: 64, color: colors.red }, { text: "FIX", size: 48 }]} />
      <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center", gap: 20 }}>
        <Tag from={at(7, "S10:fix") - 6} size={46} color={colors.gold}>
          $100M FIX:
        </Tag>
        {f >= sinkF - 4 ? (
          <Tag from={sinkF - 2} size={46} color="#ff8a7a">
            SANK FASTER
          </Tag>
        ) : null}
      </div>
    </Navy>
  );
};

/** 8: generic city card (no real seal) with a SAFE stamp; then the check mark, NOBODY HURT. */
const Shot8: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 10);
  const b = beatAt(8, 0);
  const safe = at(8, "S11:safe");
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 520, width: 1100, translate: "-50% -50%", rotate: "-1deg", opacity: p, scale: String(0.94 + 0.06 * p + 0.02 * ramp(f, 0, shotLen(8), 0, 1)), background: colors.parchment, border: `3px solid ${colors.ink}`, boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "40px 56px", display: "flex", gap: 48, alignItems: "center" }}>
        <svg width={230} height={230} viewBox="-115 -115 230 230">
          <circle r={108} fill="none" stroke={colors.ink} strokeWidth={6} />
          <circle r={90} fill="none" stroke={colors.ink} strokeWidth={3} strokeDasharray="6 6" />
          <path d="M -26 50 L -26 -40 L -6 -60 L 26 -60 L 26 50 Z" fill="#8fa3b5" stroke={colors.ink} strokeWidth={4} />
          {[-34, -14, 6, 26].map((y) => (
            <line key={y} x1={-18} x2={18} y1={y} y2={y} stroke={colors.ink} strokeWidth={2} />
          ))}
          <line x1={-60} x2={60} y1={52} y2={52} stroke={colors.ink} strokeWidth={5} />
          <path d="M -60 -10 l 10 -6 l 10 6 M 40 -10 l 10 -6 l 10 6" fill="none" stroke={colors.ink} strokeWidth={4} />
        </svg>
        <div style={{ color: colors.ink }}>
          <div style={{ ...mono, fontSize: 28, letterSpacing: 5, color: "#5a4a30" }}>CITY OF SAN FRANCISCO</div>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 70, lineHeight: 1.05, marginTop: 6 }}>Engineering Review</div>
          {["STRUCTURE", "OCCUPANCY"].map((l) => (
            <div key={l} style={{ ...mono, fontSize: 30, letterSpacing: 3, borderBottom: "2px solid rgba(26,26,26,0.4)", padding: "12px 0 8px", marginTop: 8, width: 560 }}>
              {l}:
            </div>
          ))}
        </div>
      </div>
      <Stamp text="SAFE" at={safe} x={1240} y={600} size={110} rot={-10} color="#1f7a3e" />
      {f < b ? (
        <TopTag from={at(8, "S11:engineers") - 4} size={50}>
          CITY ENGINEERS: SAFE
        </TopTag>
      ) : (
        <TopTag key="hurt" from={b} size={50} color={colors.ok}>
          NOBODY HURT
        </TopTag>
      )}
      {f >= b ? <Mark kind="check" x={1270} y={140} s={0.9} p={ramp(f, at(8, "S11:hurt") - 10, at(8, "S11:hurt") + 4)} /> : null}
    </Navy>
  );
};

/** 9: shot 1 again at dusk: the same piles, the rock far below; pull back to the whole tower as its windows light floor by floor. */
const Shot9: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(9);
  const cam = camMix(OPEN_CAM.dusk, CAM.cutawayFull, ramp(f, 0, L + 14));
  const up = ramp(f, at(9, "S12:people") - 6, L - 6, 0, 650, (t) => t);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="dusk" camera={cam} cut={SOUTH_CUT}>
        <GroundCutaway />
        <Foundation tips={1} />
        <Tower lit={0.95} litTop={up} />
        <MidRise lit={0.25} />
      </MillenniumScene>
      <div style={{ position: "absolute", left: 1180, top: 190 }}>
        <Tag from={at(9, "S12:fiftyeightstory") - 4} size={58}>
          58 STORIES
        </Tag>
      </div>
    </AbsoluteFill>
  );
};

/** 10: title card (music only). */
const Shot10: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Zoom s={1 + 0.03 * ramp(f, 0, shotLen(10) + 20, 0, 1)}>
      <MtTitleCard from={2} title={["THE MILLENNIUM TOWER", "SAN FRANCISCO"]} />
    </Zoom>
  );
};

// =====================================================================
// The ground under San Francisco
// =====================================================================

const MISSION_CUT = { face: "north" as const, at: -120 };
/** Unrevealed soil: dark but clearly a block, not black. */
const BLANK = "#454b56";

/** 11: camera sinks from street level through the pavement into the dark, unlit ground. */
const Shot11: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(11);
  const b = beatAt(11, 0);
  const cam = camPath(
    [
      [0, { position: [-30, 60, -760], target: [-10, 70, -60], fov: 40 }],
      [100, { position: [-30, 0, -700], target: [-10, -20, -120], fov: 40 }],
      [L, { position: [-30, -80, -560], target: [-10, -90, -120], fov: 40 }],
    ],
    f,
  );
  const q = ramp(f, b - 6, b + 10);
  const pop = (d: number) => ramp(f, at(11, "S14:ground#2") - 4 + d, at(11, "S14:ground#2") + 4 + d);
  return (
    <FadeIn n={8}>
      <MillenniumScene mood="underground" camera={cam} cut={MISSION_CUT} streetProps={{ clearRadius: 250 }}>
        <GroundCutaway layers={{ fill: 0, bayMud: 0, sand: 0, clay: 0, rock: 0 }} blank={BLANK} />
        <Tower lit={0.4} />
        <MidRise />
      </MillenniumScene>
      {f < b ? (
        <TopTag from={at(11, "S13:ground") - 4} size={52}>
          THE GROUND UNDER IT
        </TopTag>
      ) : null}
      {q > 0 ? (
        <div style={{ position: "absolute", left: 960, top: 330, translate: "-50% -50%", opacity: q, display: "flex", alignItems: "flex-start", fontFamily: fonts.serif, fontWeight: 700, color: colors.white, textShadow: "0 6px 24px rgba(0,0,0,0.7)" }}>
          <span style={{ fontSize: 200, color: colors.gold, scale: String(0.4 + 0.6 * pop(0)), opacity: pop(0), lineHeight: 1 }}>“</span>
          <span style={{ fontSize: 180, letterSpacing: 10, lineHeight: 1.05 }}>GROUND</span>
          <span style={{ fontSize: 200, color: colors.gold, scale: String(0.4 + 0.6 * pop(6)), opacity: pop(6), lineHeight: 1 }}>”</span>
        </div>
      ) : null}
    </FadeIn>
  );
};

/** 12: the old shoreline map; the cove fills (a buried hull); then city blocks. */
const Shot12: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(12);
  const b1 = beatAt(12, 0);
  const b2 = beatAt(12, 1);
  const fill = ramp(f, at(12, "S16:filled") - 6, at(12, "S16:rubble") + 10);
  const hull = ramp(f, at(12, "S16:hulls") - 6, at(12, "S16:hulls") + 12);
  const blocks = ramp(f, b2 - 4, b2 + 50);
  const text = f < b1 ? "THIS WAS THE BAY" : f < b2 ? "1800s · FILLED IN" : "THEN THE CITY";
  const from = f < b1 ? at(12, "S15:bay") - 10 : f < b2 ? b1 : b2;
  return (
    <FadeIn n={8}>
      <Zoom s={1 + 0.07 * ramp(f, 0, L, 0, 1)} ox={1210} oy={640}>
        <OldShorelineMap oldLine={ramp(f, 4, 30)} fill={fill} hull={hull} blocks={blocks} pin={ramp(f, at(12, "S15:bay") - 10, at(12, "S15:bay") + 6)} frame={f} />
      </Zoom>
      <TopTag key={text} from={from} size={50} color={f >= b1 && f < b2 ? colors.gold : colors.white}>
        {text}
      </TopTag>
    </FadeIn>
  );
};

/** Shots 13–16: one continuous camera down the cutaway under Mission Street. */
const SOIL_CAM = (): [number, CameraSpec][] => {
  const s = (n: number) => shotByNumber(n).from;
  const c = (y: number, ty: number, d: number, x = -40): CameraSpec => ({ position: [x, y, -120 - d], target: [x * 0.4, ty, -120], fov: 40 });
  return [
    [s(13), c(30, 0, 330, -30)],
    [s(14), c(-10, -30, 300)],
    [s(15), c(-50, -75, 330)],
    [s(16), c(-140, -165, 420)],
    [s(16) + shotLen(16) + 20, c(-185, -215, 470)],
  ];
};

const soilLayers = (g: number) => {
  const A = (n: number, cue: string) => at(n, cue) + shotByNumber(n).from;
  return {
    fill: ramp(g, A(13, "S19:top") - 6, A(13, "S19:fill") + 4),
    bayMud: ramp(g, A(13, "S20:soft") - 8, A(13, "S20:mud") + 6),
    sand: ramp(g, A(14, "S21:sand") - 14, A(14, "S21:sand") + 10),
    clay: ramp(g, A(15, "S22:clay") - 16, A(15, "S22:clay") + 12),
    rock: ramp(g, A(16, "S23:bedrock") - 16, A(16, "S23:bedrock") + 8),
  };
};

/** The cutaway scene with layers, ruler and 2D labels, at global frame g. */
const SoilScene: React.FC<{ n: number; ruler: number; labels: { text: string; sub?: string; depth: number; from: number; color?: string }[]; depthMarks: { d: number; from: number }[] }> = ({ n, ruler, labels, depthMarks }) => {
  const f = useCurrentFrame();
  const g = gOf(n, f);
  const cam = camPath(SOIL_CAM(), g);
  const RX = -150;
  const rulerTo = Math.max(10, Math.round(ruler / 10) * 10);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="underground" camera={cam} cut={MISSION_CUT} streetProps={{ clearRadius: 250 }}>
        <GroundCutaway layers={soilLayers(g)} blank={BLANK} ruler={ruler > 0 ? 1 : 0} rulerTo={rulerTo} rulerX={RX} />
        <Tower lit={0.4} />
        <MidRise />
      </MillenniumScene>
      {depthMarks.map(({ d, from }) => {
        if (f < from) return null;
        const [x, y] = toScreen(cam, facePoint(MISSION_CUT, RX, d, 3));
        const o = ramp(f, from, from + 8);
        return (
          <div key={d} style={{ position: "absolute", left: x - 16, top: y, translate: "-100% -50%", opacity: o, ...mono, fontSize: 30, letterSpacing: 2, color: colors.white, background: "rgba(0,0,0,0.75)", padding: "4px 12px", whiteSpace: "nowrap" }}>
            {d} FT
          </div>
        );
      })}
      {labels.map((l) => {
        if (f < l.from - 1) return null;
        const [x, y] = toScreen(cam, facePoint(MISSION_CUT, 90, l.depth, 3));
        const w = (l.text.length * 0.68 * 40 + (l.sub ? (l.sub.length + 2) * 0.68 * 28 : 0)) + 50;
        return (
          <div key={l.text} style={{ position: "absolute", left: Math.min(x, 1880 - w), top: Math.max(220, Math.min(y, 800)), translate: "0 -50%" }}>
            <Tag from={l.from} size={40} color={l.color ?? colors.white}>
              {l.text}
              {l.sub ? <span style={{ fontSize: 28, opacity: 0.85 }}>{`  ${l.sub}`}</span> : null}
            </Tag>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/** 13: a slice under Mission Street, tower on top; fill, then bay mud. */
const Shot13: React.FC = () => {
  return (
    <FadeIn n={8}>
      <SoilScene
        n={13}
        ruler={0}
        depthMarks={[]}
        labels={[
          { text: "FILL", depth: 10, from: at(13, "S19:fill") - 4 },
          { text: "BAY MUD", depth: 30, from: at(13, "S20:mud") - 2 },
        ]}
      />
      <TopTag from={at(13, "S18:slice") - 4} size={50}>
        A SLICE UNDER MISSION STREET
      </TopTag>
    </FadeIn>
  );
};

/** 14: dense sand, ruler 40–90 ft. */
const Shot14: React.FC = () => {
  const f = useCurrentFrame();
  const r = ramp(f, at(14, "S21:forty") - 10, at(14, "S21:feet") + 4, 20, 90);
  return (
    <AbsoluteFill>
      <SoilScene
        n={14}
        ruler={r}
        depthMarks={[
          { d: 40, from: at(14, "S21:forty") - 2 },
          { d: 90, from: at(14, "S21:ninety") - 2 },
        ]}
        labels={[
          { text: "FILL", depth: 10, from: -10 },
          { text: "BAY MUD", depth: 30, from: -10 },
          { text: "DENSE SAND", sub: "40–90 FT", depth: 65, from: at(14, "S21:sand") - 4, color: colors.sand },
        ]}
      />
    </AbsoluteFill>
  );
};

/** 15: old clay, ruler 90–220 ft; the camera follows the ruler down. */
const Shot15: React.FC = () => {
  const f = useCurrentFrame();
  const r = ramp(f, at(15, "S22:ninety") - 6, at(15, "S22:twenty") + 6, 90, 220);
  return (
    <AbsoluteFill>
      <SoilScene
        n={15}
        ruler={r}
        depthMarks={[
          { d: 40, from: -10 },
          { d: 90, from: -10 },
          { d: 220, from: at(15, "S22:two") },
        ]}
        labels={[
          { text: "DENSE SAND", depth: 65, from: -10, color: colors.sand },
          { text: "OLD CLAY", sub: "90–220 FT", depth: 140, from: at(15, "S22:clay") - 4, color: "#b9c8d6" },
        ]}
      />
    </AbsoluteFill>
  );
};

/** 16: bedrock at about 220 ft. */
const Shot16: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <SoilScene
        n={16}
        ruler={220 + ramp(f, at(16, "S23:bedrock"), at(16, "S23:bedrock") + 20, 0, 30)}
        depthMarks={[
          { d: 90, from: -10 },
          { d: 220, from: -10 },
        ]}
        labels={[
          { text: "OLD CLAY", depth: 160, from: -10, color: "#b9c8d6" },
          { text: "BEDROCK", sub: "~220 FT", depth: 250, from: at(16, "S23:bedrock") - 4 },
        ]}
      />
    </AbsoluteFill>
  );
};

/** 17: the clay outlined in red; villain card. */
const Shot17: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Zoom s={1 + 0.04 * ramp(f, 0, shotLen(17), 0, 1)} ox={760} oy={520}>
        <SoilColumn y={200} k={2.5} x={700} clayHi={ramp(f, at(17, "S24:clay") - 6, at(17, "S24:clay") + 16)} villain={ramp(f, at(17, "S24:villain") - 4, at(17, "S24:villain") + 8)} frame={f} />
      </Zoom>
      <TopTag from={at(17, "S24:villain") - 6} size={50} color="#ff8a7a">
        THE VILLAIN: THE CLAY
      </TopTag>
    </Navy>
  );
};

/** 18–20: microscope view; plates and water; a weight presses (nothing moves, clock starts); water squeezes out. */
const clockT = (g: number) => Math.max(0, g - (shotByNumber(19).from + at(19, "S26:nothing"))) / 260;

const Shot18: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <FadeIn n={8}>
      <Navy>
        <ClayParticles x={960} y={540} r={290} p={ramp(f, 0, 10)} labels frame={f} />
        <div style={{ position: "absolute", top: 100, left: 110 }}>
          <Tag from={at(18, "S25:flat") - 4} size={50}>
            FLAT PARTICLES + WATER
          </Tag>
        </div>
      </Navy>
    </FadeIn>
  );
};

const Shot19: React.FC = () => {
  const f = useCurrentFrame();
  const g = gOf(19, f);
  return (
    <Navy>
      <ClayParticles x={960} y={540} r={290} press={ramp(f, 0, at(19, "S26:on") + 4)} clock={f >= at(19, "S26:nothing") - 6 ? clockT(g) : undefined} labels frame={f} />
      <div style={{ position: "absolute", top: 100, left: 110, display: "flex", gap: 20 }}>
        <Tag from={0} size={50} color={colors.gold}>
          PRESS:
        </Tag>
        {f >= at(19, "S26:nothing") - 4 ? (
          <Tag from={at(19, "S26:nothing") - 2} size={50}>
            NOTHING HAPPENS
          </Tag>
        ) : null}
      </div>
    </Navy>
  );
};

const Shot20: React.FC = () => {
  const f = useCurrentFrame();
  const g = gOf(20, f);
  const sq = ramp(f, at(20, "S27:water") - 10, at(20, "S27:thinner") + 14, 0, 1);
  return (
    <Navy>
      <ClayParticles x={960} y={540} r={290} press={1} squeeze={sq} clock={clockT(g)} labels frame={f} />
      <div style={{ position: "absolute", top: 100, left: 110, display: "flex", gap: 20 }}>
        <Tag from={at(20, "S27:water") - 4} size={50} color="#8cc4e6">
          WATER OUT
        </Tag>
        {f >= at(20, "S27:clay") - 4 ? (
          <Tag from={at(20, "S27:clay") - 2} size={50}>
            CLAY THINNER
          </Tag>
        ) : null}
      </div>
    </Navy>
  );
};

/** 21: term card CONSOLIDATION; then calendar pages flip: decades. */
const Shot21: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(21, 0);
  const up = ramp(f, b - 4, b + 14);
  const p = ramp(f, at(21, "S28:consolidation") - 6, at(21, "S28:consolidation") + 8);
  const yr = 1970 + Math.max(0, f - b) * 0.32;
  const lead = ramp(f, 0, 10) * (1 - up);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 330, translate: "-50% -50%", opacity: lead, ...mono, fontSize: 40, letterSpacing: 8, color: colors.gold, whiteSpace: "nowrap" }}>ENGINEERS CALL IT</div>
      <div style={{ position: "absolute", left: 960, top: lerp(470, 250, up), translate: "-50% -50%", opacity: p, scale: String((0.94 + 0.06 * p) * lerp(1, 0.72, up)), fontFamily: fonts.serif, fontWeight: 700, fontSize: 150, letterSpacing: 8, color: colors.white, whiteSpace: "nowrap", textShadow: "0 6px 24px rgba(0,0,0,0.6)" }}>
        CONSOLIDATION
        <div style={{ height: 8, marginTop: 4, background: colors.gold, width: `${ramp(f, at(21, "S28:consolidation") + 4, at(21, "S28:consolidation") + 24) * 100}%` }} />
      </div>
      {f >= b - 2 ? (
        <>
          <YearFlip year={yr} x={820} y={640} size={0.85} p={ramp(f, b - 2, b + 10)} />
          <div style={{ position: "absolute", left: 1110, top: 640, translate: "0 -50%" }}>
            <Tag from={at(21, "S29:decades") - 6} size={60} color={colors.gold}>
              DECADES
            </Tag>
          </div>
        </>
      ) : null}
    </Navy>
  );
};

/** 22: a sponge under a book, slowly flattening; a clock beside it. */
const Shot22: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(22);
  return (
    <FadeIn n={6}>
      <Navy>
        <Sponge squash={ramp(f, 6, L + 10, 0, 0.8)} clock={f / 120} x={760} y={700} s={1.4} p={ramp(f, 0, 8)} />
        <TopTag from={at(22, "S30:sponge") - 6} size={50}>
          A PATIENT SPONGE
        </TopTag>
      </Navy>
    </FadeIn>
  );
};

// ---- Two choices (23–25, 27) ----

const TWO_CUT = { face: "south" as const, at: 0 };
const BX = 210;
const TWO_CAM = (): [number, CameraSpec][] => {
  const s = (n: number) => shotByNumber(n).from;
  return [
    [s(23), { position: [0, 10, 1450], target: [0, -40, 0], fov: 40 }],
    [s(24), { position: [0, -10, 1280], target: [0, -50, 0], fov: 40 }],
    [s(24) + 40, { position: [-120, -50, 1020], target: [-BX + 20, -100, 0], fov: 40 }],
    [s(25), { position: [-150, -70, 950], target: [-BX + 40, -110, 0], fov: 40 }],
    [s(25) + 40, { position: [120, -40, 900], target: [BX - 20, -60, 0], fov: 40 }],
    [s(25) + shotLen(25), { position: [150, -40, 820], target: [BX - 10, -55, 0], fov: 40 }],
  ];
};

const TwoScene: React.FC<{ cam: CameraSpec; left: number; right: number; friction: number; glow?: number }> = ({ cam, left, right, friction, glow = 0 }) => (
  <MillenniumScene mood="underground" streets={false} camera={cam} cut={TWO_CUT}>
    <GroundCutaway clayGlow={glow} />
    <NeighborTower x={-BX} z={-30} w={80} d={80} h={380} opacity={0.55} pileTo={235} piles={left} />
    <NeighborTower x={BX} z={-30} w={80} d={80} h={380} opacity={0.55} pileTo={85} piles={right} friction={friction} />
  </MillenniumScene>
);

/** Letter tags A and B above the two ghost buildings. */
const ABTags: React.FC<{ cam: CameraSpec; from: number; hiA?: number; hiB?: number }> = ({ cam, from, hiA = 0, hiB = 0 }) => {
  const a = toScreen(cam, [-BX, 190, 10]);
  const b = toScreen(cam, [BX, 190, 10]);
  const ok = (p: [number, number]) => p[1] > 200 && p[0] > 80 && p[0] < 1840;
  return (
    <>
      {ok(a) ? (
        <PinTag x={a[0]} y={a[1]} from={from} size={44} color={hiA ? colors.gold : colors.white}>
          A
        </PinTag>
      ) : null}
      {ok(b) ? (
        <PinTag x={b[0]} y={b[1]} from={from + 4} size={44} color={hiB ? colors.gold : colors.white}>
          B
        </PinTag>
      ) : null}
    </>
  );
};

/** 23: soil cutaway with two ghost buildings, left and right. */
const Shot23: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camPath(TWO_CAM(), gOf(23, f));
  return (
    <FadeIn n={8}>
      <TwoScene cam={cam} left={0} right={0} friction={0} />
      <ABTags cam={cam} from={at(23, "S31:two")} />
      <TopTag from={at(23, "S31:two") - 4} size={52}>
        TWO CHOICES
      </TopTag>
    </FadeIn>
  );
};

/** 24: A, piles all the way to bedrock (200+ ft). */
const Shot24: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camPath(TWO_CAM(), gOf(24, f));
  const piles = ramp(f, at(24, "S32:piles") - 4, at(24, "S32:bedrock") + 8);
  const lab = at(24, "S32:two") - 4;
  const top = toScreen(cam, [-BX - 60, -12, 2]);
  const bot = toScreen(cam, [-BX - 60, -235, 2]);
  const dp = ramp(f, lab, lab + 14);
  return (
    <AbsoluteFill>
      <TwoScene cam={cam} left={piles} right={0} friction={0} />
      <ABTags cam={cam} from={-10} hiA={1} />
      {dp > 0 ? (
        <Svg opacity={dp}>
          <line x1={top[0]} x2={top[0]} y1={top[1]} y2={lerp(top[1], bot[1], dp)} stroke={colors.gold} strokeWidth={4} />
          <line x1={top[0] - 14} x2={top[0] + 14} y1={top[1]} y2={top[1]} stroke={colors.gold} strokeWidth={4} />
          <line x1={bot[0] - 14} x2={bot[0] + 14} y1={bot[1]} y2={bot[1]} stroke={colors.gold} strokeWidth={4} opacity={dp > 0.95 ? 1 : 0} />
        </Svg>
      ) : null}
      {dp > 0 ? (
        <PinTag x={top[0] - 140} y={(top[1] + bot[1]) / 2} from={lab} size={40} color={colors.gold}>
          200+ FT
        </PinTag>
      ) : null}
      <TopTag from={2} size={50}>
        A: PILES TO BEDROCK · 200+ FT
      </TopTag>
    </AbsoluteFill>
  );
};

/** 25: B, shorter piles stop in the sand; friction arrows along each pile. */
const Shot25: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camPath(TWO_CAM(), gOf(25, f));
  const right = ramp(f, at(25, "S33:stop") - 6, at(25, "S33:sand") + 6);
  const fr = ramp(f, at(25, "S33:friction") - 6, at(25, "S33:friction") + 14);
  const tip = toScreen(cam, [BX + 60, -70, 2]);
  return (
    <AbsoluteFill>
      <TwoScene cam={cam} left={1} right={right} friction={fr} />
      <ABTags cam={cam} from={-10} hiB={1} />
      {fr > 0 ? (
        <PinTag x={Math.min(tip[0] + 150, 1700)} y={tip[1]} from={at(25, "S33:friction") - 4} size={38} color="#f2a531">
          FRICTION
        </PinTag>
      ) : null}
      <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center", gap: 20 }}>
        <Tag from={2} size={50}>
          B: STOP IN THE SAND
        </Tag>
        {f >= at(25, "S33:friction") - 6 ? (
          <Tag from={at(25, "S33:friction") - 4} size={50} color="#f2a531">
            · FRICTION
          </Tag>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

/** Small skyline glyph (generic buildings). */
const Skyline: React.FC<{ p: number }> = ({ p }) => (
  <svg width={260} height={90} viewBox="0 0 260 90" style={{ overflow: "visible" }}>
    {[
      [0, 50, 34],
      [40, 70, 30],
      [76, 40, 40],
      [122, 82, 32],
      [160, 58, 36],
      [202, 66, 30],
    ].map(([x, h, w], i) => {
      const t = Math.max(0, Math.min(1, p * 2.2 - i * 0.22));
      return <rect key={i} x={x} y={90 - h * t} width={w} height={h * t} fill={i % 2 ? "#8fa3b5" : "#b8b2a4"} stroke={colors.ink} strokeWidth={3} />;
    })}
  </svg>
);

/** 26: ledger card: the sand route is cheaper, quicker, and common. */
const Shot26: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 12);
  const rows = [
    { text: "CHEAPER", cue: at(26, "S34:cheaper") },
    { text: "QUICKER", cue: at(26, "S34:quicker") },
    { text: "COMMON", cue: at(26, "S34:plenty") },
  ];
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 500, width: 1060, translate: "-50% -50%", rotate: "-0.8deg", opacity: p, scale: String(0.95 + 0.05 * p), background: colors.parchment, border: `3px solid ${colors.ink}`, boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "34px 60px 40px", color: colors.ink }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 62, lineHeight: 1.1 }}>Route B: stop in the sand</div>
        <div style={{ marginTop: 18 }}>
          {rows.map((r, i) => {
            const q = ramp(f, r.cue - 4, r.cue + 8);
            return (
              <div key={i} style={{ display: "flex", alignItems: "center", gap: 30, borderBottom: "2px solid rgba(26,26,26,0.35)", padding: "16px 0", height: 92 }}>
                <svg width={60} height={60} viewBox="-30 -30 60 60">
                  <rect x={-24} y={-24} width={48} height={48} fill="none" stroke={colors.ink} strokeWidth={4} />
                  <path d="M -14 0 L -4 12 L 18 -14" fill="none" stroke="#1f7a3e" strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - q} />
                </svg>
                <div style={{ ...mono, fontSize: 52, letterSpacing: 6, opacity: Math.min(1, q * 2) }}>{r.text}</div>
                {i === 2 ? (
                  <div style={{ marginLeft: "auto" }}>
                    <Skyline p={ramp(f, r.cue - 2, r.cue + 40)} />
                  </div>
                ) : null}
              </div>
            );
          })}
        </div>
      </div>
      <TopTag from={4} size={46}>
        THE SAND ROUTE
      </TopTag>
    </Navy>
  );
};

/** 27: the camera tilts down under B to the clay beneath the pile tips; the clay glows. */
const Shot27: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(27);
  const cam = camPath(
    [
      [0, { position: [160, -50, 760], target: [BX - 10, -70, 0], fov: 40 }],
      [L + 10, { position: [190, -110, 700], target: [BX, -175, 0], fov: 40 }],
    ],
    f,
  );
  const glow = ramp(f, at(27, "S35:sitting") - 10, at(27, "S35:clay") + 8);
  const tipL = toScreen(cam, [BX, -150, 2]);
  return (
    <AbsoluteFill>
      <TwoScene cam={cam} left={1} right={1} friction={1 - ramp(f, 0, 30)} glow={glow} />
      {glow > 0 ? (
        <PinTag x={Math.max(300, Math.min(tipL[0] - 420, 1500))} y={Math.max(300, Math.min(tipL[1], 760))} from={at(27, "S35:clay") - 4} size={42} color="#b9c8d6">
          THE CLAY
        </PinTag>
      ) : null}
      <TopTag from={at(27, "S35:sitting") - 6} size={50}>
        ...ON TOP OF THE CLAY
      </TopTag>
    </AbsoluteFill>
  );
};

export const CHA: Record<number, React.FC> = {
  1: Shot1,
  2: Shot2,
  3: Shot3,
  4: Shot4,
  5: Shot5,
  6: Shot6,
  7: Shot7,
  8: Shot8,
  9: Shot9,
  10: Shot10,
  11: Shot11,
  12: Shot12,
  13: Shot13,
  14: Shot14,
  15: Shot15,
  16: Shot16,
  17: Shot17,
  18: Shot18,
  19: Shot19,
  20: Shot20,
  21: Shot21,
  22: Shot22,
  23: Shot23,
  24: Shot24,
  25: Shot25,
  26: Shot26,
  27: Shot27,
};
