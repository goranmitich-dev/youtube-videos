import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { useEnter } from "../../grid/ui";
import { shotByNumber } from "../data";
import { colors, fonts } from "../theme";
import { CAM, MillenniumScene, NeighborTower, Tower, MidRise, toScreen, type CameraSpec, type V3 } from "../three/Tower";
import { GroundCutaway, facePoint } from "../three/Ground";
import { at, beatAt, ramp, shotLen, Tag, TopTag, Typewriter } from "./common";
import { BarCompare, ClayParticles, DepthGauge, Mark, MtTitleCard, Navy, PostMortem, SoilColumn, Sponge, Stamp, Svg, TiltTag, Tx, YearFlip, OldShorelineMap } from "./mt";

/*
 * Chapter group A: shots 1–27 ("A tower that sank sixteen inches", "The ground under San Francisco"),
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

/** Date typed top-left. */
const DateType: React.FC<{ text: string; from?: number }> = ({ text, from = 4 }) => {
  const p = useEnter(from - 2);
  return (
    <div style={{ position: "absolute", top: 80, left: 80, opacity: p, background: "rgba(0,0,0,0.72)", border: "1px solid rgba(255,255,255,0.25)", padding: "12px 26px", color: colors.white }}>
      <Typewriter text={text} from={from} perChar={2} style={{ fontSize: 44, letterSpacing: 4 }} />
    </div>
  );
};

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
// A tower that sank sixteen inches
// =====================================================================

/** 1: dusk over downtown; the glass tower above the roofs; slow push-in; date types on. */
const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camMix(CAM.streetDusk, CAM.streetDuskEnd, ramp(f, 0, shotLen(1) + 40, 0, 1));
  return (
    <FadeIn n={14}>
      <MillenniumScene mood="dusk" camera={cam}>
        <Tower lit={0.25} />
        <MidRise />
      </MillenniumScene>
      <DateType text="SAN FRANCISCO · 2016" from={4} />
    </FadeIn>
  );
};

/** 2: the 2016 photo, slow zoom up the facade; parchment tag. */
const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(2);
  const t = ramp(f, 0, L + 20, 0, 1);
  const W = 1110, H = 740;
  return (
    <FadeIn n={8}>
      <Navy>
        <div style={{ position: "absolute", left: 960, top: 478, width: W + 28, translate: "-50% -50%", rotate: "-0.6deg" }}>
          <div style={{ background: "#f4f1e8", padding: 14, boxShadow: "14px 16px 0 rgba(0,0,0,0.4)" }}>
            <div style={{ width: W, height: H, overflow: "hidden", background: "#222" }}>
              <Img src={staticFile("millennium/photos/tower-2016.jpg")} style={{ width: W, height: H, objectFit: "cover", display: "block", transform: `scale(${1.06 + 0.16 * t})`, transformOrigin: `50% ${lerp(90, 10, t)}%` }} />
            </div>
          </div>
          <div style={{ display: "flex", justifyContent: "flex-end", marginTop: 10 }}>
            <div style={{ fontFamily: fonts.mono, fontSize: 18, letterSpacing: 1, color: "rgba(255,255,255,0.9)", background: "rgba(0,0,0,0.6)", padding: "4px 10px", whiteSpace: "nowrap" }}>Frank Schulenburg, CC BY-SA 4.0, via Wikimedia Commons</div>
          </div>
        </div>
        <ParchTag
          x={330}
          y={210}
          anchor="left"
          p={ramp(f, at(2, "S2:tower") - 6, at(2, "S2:tower") + 8)}
          lines={[
            { text: "MILLENNIUM TOWER", size: 44 },
            { text: "58 STORIES", size: 36, color: colors.red, p: ramp(f, at(2, "S2:fiftyeightstory") - 2, at(2, "S2:fiftyeightstory") + 8) },
          ]}
        />
      </Navy>
    </FadeIn>
  );
};

/** 3: camera rises up the facade to the crown; warm lit windows; a price tag pins to the crown. */
const Shot3: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(3);
  const t = ramp(f, -10, L, 0, 1);
  const cam = camMix({ ...CAM.riseStart, position: [-300, 300, 150], target: [0, 360, 0] }, CAM.riseEnd, t);
  const pin = toScreen(cam, [-48, 560, 10]);
  const p = ramp(f, at(3, "S3:top") - 6, at(3, "S3:top") + 8);
  const tx = 1260, ty = 380;
  return (
    <AbsoluteFill>
      <MillenniumScene mood="dusk" camera={cam}>
        <Tower lit={0.95} />
        <MidRise />
      </MillenniumScene>
      <Svg opacity={p}>
        <line x1={pin[0]} y1={pin[1]} x2={tx} y2={ty} stroke={colors.white} strokeWidth={4} />
        <circle cx={pin[0]} cy={pin[1]} r={10} fill={colors.redBright} stroke={OUTC} strokeWidth={3} />
      </Svg>
      <ParchTag
        x={tx}
        y={ty}
        anchor="left"
        rot={-4}
        p={p}
        lines={[
          { text: "THE TOP FLOORS:", size: 38 },
          { text: "$ MILLIONS", size: 60, color: colors.red, p: ramp(f, at(3, "S3:millions") - 2, at(3, "S3:millions") + 8) },
        ]}
      />
    </AbsoluteFill>
  );
};

/** 4: at the base the ground line rises 16 in up the facade (gauge drops); then the camera pulls back as the tower leans. */
const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  const lean = beatAt(4, 0);
  const sinkT = ramp(f, at(4, "S4:sunk") - 4, at(4, "S4:inches") + 14);
  const sink = (16 / 12) * sinkT;
  // close on the northwest corner from Mission Street, then out to the wide view from the north
  const close0: CameraSpec = { position: [-80, 5.5, -112], target: [-40, 3.2, -60], fov: 38 };
  const close1: CameraSpec = { position: [-74, 6.5, -104], target: [-40, 3.2, -60], fov: 36 };
  const wide: CameraSpec = { position: [-60, 360, -1450], target: [-230, 310, 0], fov: 38 };
  const out = ramp(f, lean - 36, lean + 30);
  const base = camMix(close0, close1, ramp(f, 0, lean - 36, 0, 1));
  // pull back along a log path so the move reads smooth from 50 ft to 1,500 ft
  const k = (Math.pow(30, out) - 1) / 29;
  const cam: CameraSpec = { position: mix3(base.position, wide.position, k), target: mix3(base.target, wide.target, Math.min(1, out * 1.1)), fov: lerp(base.fov ?? 38, 34, out) };
  const tilt = 4 * ramp(f, lean + 4, lean + 44);
  // the 16-in band painted at the base: it disappears into the pavement as the tower sinks
  const bandTop = 16 / 12;
  const corner = toScreen(cam, [-48, -sink + bandTop, -60]);
  const ground = toScreen(cam, [-48, 0, -60]);
  const top = toScreen(cam, [-48, 605, -60]);
  const foot = toScreen(cam, [-48, 0, -60]);
  const gaugeO = 1 - ramp(f, lean - 30, lean - 10);
  const closeO = 1 - ramp(f, lean - 40, lean - 26);
  const plumb = ramp(f, lean + 10, lean + 40);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="dusk" camera={cam} supersample streetProps={{ clearRadius: 700, contextOpacity: lerp(1, 0.85, out) }}>
        <Tower lit={0.55} sink={sink} tilt={tilt}>
          <mesh position={[-48 + 0.35, bandTop / 2, -20]}>
            <boxGeometry args={[0.6, bandTop, 70]} />
            <meshBasicMaterial color={colors.gold} />
          </mesh>
          <mesh position={[-20, bandTop / 2, -60 - 0.35]}>
            <boxGeometry args={[52, bandTop, 0.6]} />
            <meshBasicMaterial color={colors.gold} />
          </mesh>
        </Tower>
        <MidRise />
      </MillenniumScene>
      {closeO > 0 && sinkT > 0.02 ? (
        <Svg opacity={closeO}>
          <line x1={corner[0] - 60} x2={corner[0] - 20} y1={corner[1]} y2={corner[1]} stroke={colors.gold} strokeWidth={4} />
          <line x1={corner[0] - 60} x2={corner[0] - 20} y1={ground[1]} y2={ground[1]} stroke={colors.gold} strokeWidth={4} />
          <line x1={corner[0] - 40} x2={corner[0] - 40} y1={corner[1]} y2={ground[1]} stroke={colors.gold} strokeWidth={4} />
        </Svg>
      ) : null}
      {f < lean ? (
        <TopTag from={at(4, "S4:sunk")} color={colors.gold} size={54}>
          SUNK 16 INCHES
        </TopTag>
      ) : (
        <div style={{ position: "absolute", left: 1150, top: 330 }}>
          <Tag from={lean} size={54}>
            AND LEANING
          </Tag>
        </div>
      )}
      <DepthGauge value={16 * sinkT} max={20} x={1600} y={190} h={460} label="SUNK" p={gaugeO * ramp(f, 4, 16)} />
      {plumb > 0 ? (
        <Svg opacity={plumb}>
          <line x1={top[0]} y1={top[1]} x2={top[0]} y2={lerp(top[1], foot[1], plumb)} stroke={colors.gold} strokeWidth={4} strokeDasharray="14 10" />
          <circle cx={top[0]} cy={top[1]} r={8} fill={colors.gold} />
          <path d={`M ${top[0] - 12} ${lerp(top[1], foot[1], plumb) - 10} L ${top[0] + 12} ${lerp(top[1], foot[1], plumb) - 10} L ${top[0]} ${lerp(top[1], foot[1], plumb) + 14} Z`} fill={colors.gold} stroke={OUTC} strokeWidth={2} />
          <rect x={top[0] - 290} y={(top[1] + foot[1]) / 2 - 30} width={230} height={44} fill="rgba(0,0,0,0.75)" />
          <Tx x={top[0] - 175} y={(top[1] + foot[1]) / 2} size={26} color={colors.gold}>
            PLUMB LINE
          </Tx>
        </Svg>
      ) : null}
      <TiltTag p={ramp(f, lean + 4, lean + 16)} x={1640} y={440} />
    </AbsoluteFill>
  );
};

/** 5: daylight, upright, people-free; calm orbit. Check mark: nobody hurt. */
const Shot5: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(5);
  const b = beatAt(5, 0);
  const a = interpolate(f, [0, L], [-1.78, -1.62]);
  const cam: CameraSpec = { position: [Math.cos(a) * 1350, 230, Math.sin(a) * 1350], target: [0, 300, 0], fov: 34 };
  return (
    <FadeIn n={8}>
      <MillenniumScene mood="day" camera={cam}>
        <Tower />
        <MidRise />
      </MillenniumScene>
      <div style={{ position: "absolute", left: 110, top: 200, display: "flex", flexDirection: "column", gap: 26, alignItems: "flex-start" }}>
        <Tag from={at(5, "S6:standing") - 4} size={54}>
          STILL STANDING
        </Tag>
        {f >= b - 2 ? (
          <Tag from={b} size={54} color={colors.ok}>
            NOBODY HURT
          </Tag>
        ) : null}
      </div>
      {f >= b ? <Mark kind="check" x={740} y={340} s={1.1} p={ramp(f, at(5, "S7:hurt") - 6, at(5, "S7:hurt") + 8)} /> : null}
    </FadeIn>
  );
};

/** 6: generic city card (no real seal) and a SAFE stamp. */
const Shot6: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 12);
  const safe = at(6, "S8:safe");
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 520, width: 1100, translate: "-50% -50%", rotate: "-1deg", opacity: p, scale: String(0.94 + 0.06 * p + 0.02 * ramp(f, 0, shotLen(6), 0, 1)), background: colors.parchment, border: `3px solid ${colors.ink}`, boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "40px 56px", display: "flex", gap: 48, alignItems: "center" }}>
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
      <TopTag from={at(6, "S8:engineers") - 4} size={50}>
        CITY ENGINEERS: SAFE
      </TopTag>
    </Navy>
  );
};

/** 7: PROMISED 6 IN vs ACTUAL ~17 IN; the second bar grows past the card's edge. */
const Shot7: React.FC = () => {
  const f = useCurrentFrame();
  const p1 = ramp(f, at(7, "S9:six") - 6, at(7, "S9:inches") + 4);
  const a = ramp(f, at(7, "S9:went") - 4, at(7, "S9:that") + 10, 0, 1);
  return (
    <FadeIn n={8}>
      <Navy>
        <BarCompare promised={6} actual={17 * a} p1={p1} x={960} y={570} k={30} p={ramp(f, 0, 10)} />
        <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center", gap: 24 }}>
          <Tag from={at(7, "S9:promised") - 4} size={48}>
            PROMISED 6 IN
          </Tag>
          {f >= at(7, "S9:went") - 6 ? (
            <Tag from={at(7, "S9:went") - 4} size={48} color="#ff8a7a">
              WENT ~17 IN
            </Tag>
          ) : null}
        </div>
      </Navy>
    </FadeIn>
  );
};

/** 8: $100 MILLION FIX tag; the sinking arrow speeds up, then a STOP sign slams. */
const Shot8: React.FC = () => {
  const f = useCurrentFrame();
  const sinkF = at(8, "S10:sink");
  const fast = at(8, "S10:faster");
  const stop = at(8, "S10:stop");
  // arrow speed: slow, then faster, then stopped; phase is the running sum
  const speed = (g: number) => (g >= stop + 2 ? 0 : interpolate(g, [0, sinkF, fast + 14], [1.2, 1.4, 6], C));
  let phase = 0;
  for (let g = 0; g < f; g++) phase += speed(g);
  const sunk = Math.min(phase * 0.12, 70);
  const slam = ramp(f, stop - 2, stop + 5);
  const tagP = ramp(f, at(8, "S10:hundredmilliondollar") - 4, at(8, "S10:hundredmilliondollar") + 10);
  const gx = 1180, gy = 640;
  return (
    <Navy>
      <Svg>
        {/* ground */}
        <rect x={gx - 330} y={gy} width={660} height={260} fill="#3b3228" stroke={OUTC} strokeWidth={4} />
        <line x1={gx - 330} x2={gx + 330} y1={gy} y2={gy} stroke={colors.sand} strokeWidth={6} />
        {/* tower, sinking */}
        <g transform={`translate(0 ${sunk})`}>
          <path d={`M ${gx - 70} ${gy} L ${gx - 70} ${gy - 380} L ${gx - 40} ${gy - 420} L ${gx + 70} ${gy - 400} L ${gx + 70} ${gy} Z`} fill={colors.glass} stroke={OUTC} strokeWidth={5} />
          {Array.from({ length: 11 }, (_, i) => (
            <line key={i} x1={gx - 60} x2={gx + 60} y1={gy - 30 - i * 32} y2={gy - 30 - i * 32} stroke={colors.glassDark} strokeWidth={3} />
          ))}
        </g>
        <rect x={gx - 330} y={gy} width={660} height={4} fill={colors.sand} />
        {/* the down arrow: moving chevrons */}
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
          <Tx x={gx + 210} y={gy + 130} size={40} color="#ff8a7a" opacity={ramp(f, fast - 2, fast + 8) * (1 - slam * 0.6)}>
            FASTER
          </Tx>
        ) : null}
        {/* STOP sign */}
        {slam > 0 ? (
          <g transform={`translate(${gx} ${gy + 120}) scale(${1.8 - 0.8 * slam}) rotate(${-8 + 8 * slam})`} opacity={slam}>
            <path d={Array.from({ length: 8 }, (_, i) => { const q = (i / 8) * Math.PI * 2 + Math.PI / 8; return `${i ? "L" : "M"} ${Math.cos(q) * 120} ${Math.sin(q) * 120}`; }).join(" ") + " Z"} fill={colors.redBright} stroke="#f4efe2" strokeWidth={10} />
            <Tx x={0} y={22} size={64} color="#f4efe2" ls={4}>
              STOP
            </Tx>
          </g>
        ) : null}
      </Svg>
      <ParchTag x={180} y={480} anchor="left" rot={-5} p={tagP} lines={[{ text: "$100 MILLION", size: 64, color: colors.red }, { text: "FIX", size: 48 }]} />
      <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center", gap: 20 }}>
        <Tag from={at(8, "S10:fix") - 6} size={46} color={colors.gold}>
          $100M FIX:
        </Tag>
        {f >= fast - 4 ? (
          <Tag from={fast - 2} size={46} color="#ff8a7a">
            FASTER,
          </Tag>
        ) : null}
        {f >= stop - 4 ? (
          <Tag from={stop - 2} size={46}>
            THEN STOPPED
          </Tag>
        ) : null}
      </div>
    </Navy>
  );
};

/** 9: post-mortem form; a pen writes PROJECT: MILLENNIUM TOWER, then underlines the title. */
const Shot9: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(9, 0);
  const p = ramp(f, 0, 12);
  const write = ramp(f, at(9, "S11:project") - 30, at(9, "S11:postmortem") + 6, 0, 1);
  const under = ramp(f, at(9, "S12:do") - 8, at(9, "S12:one") + 6);
  // pen: writing on the PROJECT line, then along the title
  const wx = 822 + 430 * write;
  const wy = 488 + 4 * Math.sin(f * 1.3) * (write > 0 && write < 1 ? 1 : 0);
  const ux = 378 + 720 * under;
  const uy = 430;
  const toUnder = ramp(f, b - 6, at(9, "S12:do") - 8);
  const px = f < b - 6 ? wx : under > 0 ? ux : lerp(wx, 378, toUnder);
  const py = f < b - 6 ? wy : under > 0 ? uy : lerp(wy, uy, toUnder);
  const penO = ramp(f, 8, 18) * (1 - ramp(f, at(9, "S12:one") + 8, at(9, "S12:one") + 18));
  return (
    <Navy>
      <PostMortem
        p={p}
        underline={under}
        fields={[{ label: "PROJECT", value: "MILLENNIUM TOWER", p: 0.38 * write }, { label: "ROOT CAUSE" }, { label: "CONTRIBUTING FACTORS" }, { label: "LESSONS" }]}
      />
      <Svg opacity={penO}>
        <g transform={`translate(${px} ${py}) rotate(-40)`}>
          <path d="M 18 -9 L 170 -9 L 182 0 L 170 9 L 18 9 Z" fill="#1d3a8a" stroke={OUTC} strokeWidth={3} />
          <path d="M 0 0 L 20 -9 L 20 9 Z" fill="#d9c9a0" stroke={OUTC} strokeWidth={2} />
          <rect x={60} y={-12} width={10} height={24} fill="#c9b27a" stroke={OUTC} strokeWidth={2} />
        </g>
      </Svg>
    </Navy>
  );
};

/** 10: title card (music only). */
const Shot10: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Zoom s={1 + 0.03 * ramp(f, 0, shotLen(10) + 20, 0, 1)}>
      <MtTitleCard from={2} />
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
