import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { QuoteCard } from "../../surfside/shots/cards";
import { camAt, SHORE_X, WaterfrontScene } from "../three/Waterfront";
import { colors, fonts } from "../theme";
import { at, beatAt, Blueprint, PhotoPrint, ramp, shotLen, TopTag } from "./common";
import { Arrow, ClockFace, FactorBars, HarborMap, Rivet, TankSection, TS } from "./diagrams";
import { ChapterOpen, Dark, StatBox } from "./kit";

const INK = "#e9f1fb";
const OUT = "#14161c";

// ---------------------------------------------------------------- The warm day

/** 59: chapter card; temperature chart, low near 2 °F, then a jump to 41 °F. */
const Shot59: React.FC = () => {
  const f = useCurrentFrame();
  const until = 40;
  const b = beatAt(59, 0);
  // schematic temperatures over the days (only the two labeled values come from the sources)
  const pts = [10, 6, 2, 4, 3, 2, 22, 41];
  const X = (i: number) => 360 + i * 175;
  const Y = (t: number) => 820 - t * 11;
  const show = (i: number) => (i < 6 ? ramp(f, until + i * 8, until + 8 + i * 8) : ramp(f, b + (i - 6) * 20, b + 20 + (i - 6) * 20));
  const path = pts.map((t, i) => `${i ? "L" : "M"} ${X(i)} ${Y(t)}`).join(" ");
  const shown = pts.reduce((n, _, i) => (show(i) > 0.5 ? i : n), 0);
  return (
    <ChapterOpen title="THE WARM DAY" sub="JANUARY 1919" until={until}>
      <Blueprint>
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          <line x1={300} y1={820} x2={1640} y2={820} stroke={INK} strokeWidth={4} />
          <line x1={300} y1={820} x2={300} y2={300} stroke={INK} strokeWidth={4} />
          {[0, 20, 40].map((t) => (
            <g key={t}>
              <line x1={290} y1={Y(t)} x2={1640} y2={Y(t)} stroke={INK} strokeOpacity={0.15} strokeWidth={2} />
              <text x={270} y={Y(t) + 10} textAnchor="end" fontFamily={fonts.mono} fontWeight={600} fontSize={28} fill={INK}>
                {t}°F
              </text>
            </g>
          ))}
          <path d={path} fill="none" stroke={colors.ice} strokeWidth={8} strokeLinejoin="round" pathLength={1} style={{ strokeDasharray: `${(shown + show(Math.min(shown + 1, pts.length - 1))) / (pts.length - 1)} 1` }} />
          {pts.map((t, i) => (i <= shown ? <circle key={i} cx={X(i)} cy={Y(t)} r={10} fill={i >= 6 ? colors.redBright : colors.ice} /> : null))}
        </svg>
        <div style={{ position: "absolute", left: X(2), top: Y(2) + 30, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.ice, opacity: ramp(f, until + 20, until + 30) }}>≈ 2 °F</div>
        <div style={{ position: "absolute", left: X(7) - 40, top: Y(41) - 80, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 48, color: "#ff8a7a", opacity: ramp(f, b + 40, b + 50) }}>41 °F</div>
        <div style={{ position: "absolute", left: 1300, top: 850, translate: "-50% 0", fontFamily: fonts.mono, fontSize: 24, color: INK, opacity: 0.6 }}>MID-JANUARY 1919 · SCHEMATIC</div>
        <TopTag from={until + 4} size={48} top={110}>
          BITTERLY COLD
        </TopTag>
        <TopTag from={b} size={40} top={200} color={colors.gold}>
          THEN, IN A COUPLE OF DAYS, JUST OVER 40 °F
        </TopTag>
      </Blueprint>
    </ChapterOpen>
  );
};

/** 60: a ship at the pier; the pump line to the tank. */
const Shot60: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [SHORE_X + 70, 22, 40], target: [SHORE_X + 10, 4, -24], fov: 42 }, { position: [SHORE_X + 62, 20, 34], target: [SHORE_X + 8, 4, -22], fov: 42 }, shotLen(60), f);
  return (
    <AbsoluteFill>
      <WaterfrontScene camera={cam} />
      <TopTag from={8} size={48}>
        A FRESH LOAD OF MOLASSES
      </TopTag>
      <TopTag from={at(60, "S105:warmed") - 4} size={38} top={200} color={colors.gold}>
        WARMED SO IT WOULD PUMP MORE EASILY
      </TopTag>
    </AbsoluteFill>
  );
};

/** 61: nearly full: warm on top of cold. */
const Shot61: React.FC = () => {
  const f = useCurrentFrame();
  const fill = ramp(f, 4, 50, 0.6, 0.93);
  const warm = ramp(f, 30, 70, 0, 0.35);
  const lvl = TS.base + 40 - TS.h * fill;
  return (
    <Blueprint>
      <TankSection fill={fill} fillColor={colors.molasses} warm={warm} ruler={1} dy={40} />
      <div style={{ position: "absolute", left: TS.cx + TS.w / 2 + 40, top: lvl + 10, opacity: ramp(f, 50, 60), fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: colors.molassesWarm }}>WARMER</div>
      <div style={{ position: "absolute", left: TS.cx + TS.w / 2 + 40, top: TS.base - 60, opacity: ramp(f, 50, 60), fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: "#b58a6a" }}>COLDER</div>
      <TopTag from={10} size={48} top={80}>
        NEARLY FULL
      </TopTag>
    </Blueprint>
  );
};

/** 62: expansion; maybe fermentation gas. */
const Shot62: React.FC = () => {
  const f = useCurrentFrame();
  const g = at(62, "S108");
  return (
    <Blueprint>
      <TankSection fill={0.93} fillColor={colors.molasses} warm={0.35} expand={ramp(f, 6, 30) * (0.7 + 0.3 * Math.sin(f / 8))} bubbles={f > g ? f - g : undefined} dy={40} />
      <TopTag from={6} size={48} top={80}>
        WARM MOLASSES EXPANDS
      </TopTag>
      <TopTag from={g} size={40} top={180} color={colors.gold}>
        FERMENTATION GAS? (POSSIBLY)
      </TopTag>
    </Blueprint>
  );
};

/** 63: the 1.8 margin again; a small push is enough. */
const Shot63: React.FC = () => {
  const f = useCurrentFrame();
  const t = at(63, "S110");
  const push = Math.max(0, Math.sin((f - t) / 6)) * ramp(f, t, t + 10);
  return (
    <Blueprint>
      <FactorBars factor={1.8} red={1} x={300} y={420} unit={300} text="≈ 1.8" />
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: ramp(f, t, t + 10) }}>
        <Arrow x1={570 + 300 + 160 + 20 * push} y1={465} x2={570 + 300 + 30 + 20 * push} y2={465} color={colors.gold} w={10} />
      </svg>
      <div style={{ position: "absolute", left: 1060, top: 400, opacity: ramp(f, t, t + 10), fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: colors.gold }}>A SMALL PUSH</div>
      <TopTag from={6} size={40} top={100}>
        WHICH PUSH WAS LAST? NOBODY CAN SAY
      </TopTag>
      <TopTag from={t} size={44} top={200} color="#ff8a7a">
        NO ROOM FOR EVEN A SMALL ONE
      </TopTag>
    </Blueprint>
  );
};

// ---------------------------------------------------------------- The wave (2D only)

/** 64: 12:30; the base seam opens in the side diagram. */
const Shot64: React.FC = () => {
  const f = useCurrentFrame();
  const o = at(64, "S111:opened");
  return (
    <Blueprint>
      <div style={{ position: "absolute", left: 0, top: 0, transform: "scale(0.45)", transformOrigin: "0 0" }}>
        <ClockFace x={330} y={330} minutes={30} />
      </div>
      <TankSection fill={0.93} fillColor={colors.molasses} warm={0.35} bottomRing={0.5} crack={ramp(f, o - 10, o + 10)} open={ramp(f, o, o + 30)} dy={40} />
      <TopTag from={4} size={52} top={80}>
        12:30 P.M.
      </TopTag>
      <TopTag from={o} size={40} top={180} color="#ff8a7a">
        IT OPENED FROM THE BOTTOM
      </TopTag>
    </Blueprint>
  );
};

/** 65: what people heard (summary of accounts); then the rivets. */
const Shot65: React.FC = () => {
  const f = useCurrentFrame();
  const [b1, b2] = [beatAt(65, 0), beatAt(65, 1)];
  const card = f < b1 - 4 ? 0 : f < b2 - 4 ? 1 : 2;
  return (
    <Dark>
      {card === 0 ? <QuoteCard quote="“Like a train going over the elevated tracks”" by="WHAT PEOPLE NEARBY HEARD · SUMMARY" from={2} size={68} /> : null}
      {card === 1 ? <QuoteCard quote="“Like a machine gun”" by="OTHER ACCOUNTS · SUMMARY" from={b1 - 4} size={80} /> : null}
      {card === 2 ? (
        <Blueprint>
          <svg width={1920} height={1080} style={{ position: "absolute" }}>
            <rect x={360} y={440} width={1200} height={70} fill="#8d949b" stroke={OUT} strokeWidth={5} />
            <rect x={360} y={510} width={1200} height={70} fill="#7b828a" stroke={OUT} strokeWidth={5} />
          </svg>
          {Array.from({ length: 9 }, (_, i) => {
            const t0 = b2 + i * 4;
            const k = ramp(f, t0, t0 + 24, 0, 1, (x) => x);
            const dir = i % 2 ? -1 : 1;
            return <Rivet key={i} x={480 + i * 120 + k * 160 * dir} y={510 - k * 420 + k * k * 300} rot={k * 540 * dir} s={1.1} />;
          })}
          <TopTag from={b2} size={48} top={120}>
            RIVETS SHEARING OUT OF THE SEAMS
          </TopTag>
        </Blueprint>
      ) : null}
    </Dark>
  );
};

/** 66: the wave: plan view. */
const Shot66: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <HarborMap spread={ramp(f, 0, shotLen(66), 0, 0.35, (x) => x)} />
      <TopTag from={4} size={52}>
        THE WAVE
      </TopTag>
    </AbsoluteFill>
  );
};

/** 67: wave height next to a three-story building outline; then the speed. */
const Shot67: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(67, 0);
  const H = 640 / 30; // px per ft (30 ft drawn)
  const base = 860;
  const wave = ramp(f, 10, 50);
  const wh = 25 * H * wave;
  return (
    <Blueprint>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={200} y1={base} x2={1720} y2={base} stroke={INK} strokeWidth={4} />
        {/* three-story building outline */}
        <rect x={1180} y={base - 32 * H} width={300} height={32 * H} fill="none" stroke={INK} strokeWidth={5} />
        {[1, 2].map((k) => (
          <line key={k} x1={1180} y1={base - k * 10.7 * H} x2={1480} y2={base - k * 10.7 * H} stroke={INK} strokeOpacity={0.4} strokeWidth={3} />
        ))}
        {/* the wave profile */}
        <path d={`M 200 ${base} L 200 ${base - wh} C ${600} ${base - wh} ${820} ${base - wh * 0.9} ${1000} ${base - wh * 0.4} C ${1080} ${base - wh * 0.1} 1120 ${base} 1160 ${base} Z`} fill={colors.molassesWarm} opacity={0.9} />
        <line x1={160} y1={base} x2={160} y2={base - wh} stroke={colors.gold} strokeWidth={6} />
      </svg>
      <div style={{ position: "absolute", left: 140, top: base - wh / 2, translate: "-100% -50%", opacity: wave, fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.gold, textAlign: "right" }}>
        ≈ 25 FT
        <div style={{ fontSize: 28 }}>(7.6 m)</div>
      </div>
      <div style={{ position: "absolute", left: 1330, top: base + 20, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 28, color: INK }}>3-STORY BUILDING</div>
      <TopTag from={20} size={44} top={70}>
        AT ITS HIGHEST: PERHAPS 25 FT
      </TopTag>
      <StatBox x={600} y={300} value="≈ 35 MPH" sub="(56 km/h)" p={ramp(f, b, b + 10)} />
    </Blueprint>
  );
};

/** 68: a piece of the tank wall knocks out an elevated-railway support (map). */
const Shot68: React.FC = () => {
  const f = useCurrentFrame();
  const s = ramp(f, 20, 60, 0, 1, (x) => x);
  return (
    <AbsoluteFill>
      <HarborMap spread={ramp(f, 0, shotLen(68), 0.35, 0.5, (x) => x)} shard={f < 60 ? s : 0} support={ramp(f, 58, 66)} />
      <TopTag from={60} size={44}>
        ELEVATED RAILWAY SUPPORT KNOCKED OUT
      </TopTag>
    </AbsoluteFill>
  );
};

/** The site the same day, as a print (owner approved): from the end of the wave through the pause. */
const AFTERMATH_FROM = 69;
const Aftermath: React.FC<{ p: number }> = ({ p }) => (
  <PhotoPrint src="molasses-alt/photos/aftermath.jpg" x={960} y={470} w={930} h={740} rot={-1.5} opacity={p} credit="THE SITE, JANUARY 15, 1919 · GLOBE NEWSPAPER CO. / BOSTON PUBLIC LIBRARY · PUBLIC DOMAIN" />
);

/** 69: buildings hit, including the firehouse; several blocks flooded; then the photo of the site. */
const Shot69: React.FC = () => {
  const f = useCurrentFrame();
  const ph = at(AFTERMATH_FROM, "S119:flooded") + 24;
  return (
    <AbsoluteFill>
      <HarborMap spread={ramp(f, 0, shotLen(69) - 30, 0.5, 0.65)} support={1} hit={ramp(f, 20, 80)} dim={ramp(f, ph, ph + 20, 0, 0.6)} />
      <TopTag from={at(69, "S119:flooded") - 6} size={48}>
        SEVERAL BLOCKS FLOODED
      </TopTag>
      {f >= ph ? <Aftermath p={ramp(f, ph, ph + 20)} /> : null}
    </AbsoluteFill>
  );
};

/** 70: music only: the photo of the site holds, quiet. */
const Shot70: React.FC = () => (
  <AbsoluteFill>
    <HarborMap spread={0.65} support={1} hit={1} dim={0.6} labels={0} />
    <Aftermath p={1} />
  </AbsoluteFill>
);

export const CH7: Record<number, React.FC> = { 59: Shot59, 60: Shot60, 61: Shot61, 62: Shot62, 63: Shot63, 64: Shot64, 65: Shot65, 66: Shot66, 67: Shot67, 68: Shot68, 69: Shot69, 70: Shot70 };
