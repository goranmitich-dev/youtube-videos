import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Fix, Foundation, GroundCutaway, DrillRig, rulerPoint } from "../three/Ground";
import { MidRise, MillenniumScene, Tower, camAt, toScreen, type CameraSpec, type V3 } from "../three/Tower";
import { colors, fonts } from "../theme";
import { at, beatAt, PhotoPrint, ramp, shotLen } from "./common";
import { ArrowLine, BoxTag, BumperJack, CasingSection, CityLetter, INK, LeanBar, Mark, Navy, RateDial, Stamp, Tx, YearFlip } from "./mt";

/*
 * Chapter "The fix that made it worse" (shots 84–105): years of design, the bumper-jack idea, 52 piles to rock,
 * the collar and jacks, the casing detail, work begins, the sinking speeds up, the pause, the city letter,
 * the extra inch, 7 in of lean from the repair, the brochure lesson.
 * No names on screen; humor on soil, paperwork and the fix only.
 */

const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const cl = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const OUTC = "#14161c";

// ---------------------------------------------------------------------
// Local helpers
// ---------------------------------------------------------------------

/** Black mono label centered near the top; parts separated by " · " appear at their own frames. */
const TopLabel: React.FC<{ parts: { text: string; at: number; color?: string }[]; top?: number; size?: number }> = ({ parts, top = 44, size = 44 }) => {
  const f = useCurrentFrame();
  const shown = parts.filter((p) => f >= p.at - 2);
  if (!shown.length) return null;
  const p0 = ramp(f, parts[0].at - 2, parts[0].at + 8);
  return (
    <div style={{ position: "absolute", top, width: "100%", display: "flex", justifyContent: "center", opacity: p0, translate: `0px ${(1 - p0) * -14}px` }}>
      <div style={{ ...mono, fontSize: size, letterSpacing: size * 0.08, color: colors.white, background: "rgba(0,0,0,0.8)", border: "2px solid rgba(255,255,255,0.3)", padding: "10px 28px", whiteSpace: "nowrap", display: "flex" }}>
        {parts.map((p, i) => {
          const q = ramp(f, p.at - 2, p.at + 8);
          if (q <= 0) return null;
          return (
            <span key={i} style={{ opacity: q, color: p.color ?? colors.white }}>
              {i ? <span style={{ color: "rgba(255,255,255,0.5)" }}>{"\u00a0·\u00a0"}</span> : null}
              {p.text}
            </span>
          );
        })}
      </div>
    </div>
  );
};

const Layer: React.FC<{ children: React.ReactNode; opacity?: number }> = ({ children, opacity = 1 }) => (
  <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", left: 0, top: 0, overflow: "visible", opacity }}>
    {children}
  </svg>
);

/** 2D tag pinned to a 3D point (leader line from the point up/down to a box). */
const Pin: React.FC<{ cam: CameraSpec; p: V3; text: string; sub?: string; dx?: number; dy?: number; q: number; color?: string; size?: number }> = ({ cam, p, text, sub, dx = 0, dy = -90, q, color = colors.gold, size = 32 }) => {
  if (q <= 0) return null;
  const [x, y] = toScreen(cam, p);
  return (
    <Layer>
      <line x1={x} y1={y} x2={x + dx * cl(q * 1.5)} y2={y + dy * cl(q * 1.5)} stroke={color} strokeWidth={3} opacity={cl(q * 2)} />
      <circle cx={x} cy={y} r={8} fill={color} stroke={OUTC} strokeWidth={3} opacity={cl(q * 2)} />
      <BoxTag x={x + dx} y={y + dy} text={text} sub={sub} size={size} color={color} border={color} p={q} />
    </Layer>
  );
};


// ---------------------------------------------------------------------
// 84 · Years of design
// ---------------------------------------------------------------------

const Sheet: React.FC<{ i: number; q: number }> = ({ i, q }) => {
  if (q <= 0) return null;
  const rot = [-4, 3, -2, 5, -1][i % 5];
  const dx = [-30, 24, -12, 30, 0][i % 5];
  return (
    <div style={{ position: "absolute", left: 640 + dx, top: 480 - i * 10 - (1 - q) * 120, translate: "-50% -50%", rotate: `${rot}deg`, opacity: cl(q * 2), width: 640, height: 440, background: "#1d3a6b", border: "4px solid #e9f1fb", boxShadow: "10px 12px 0 rgba(0,0,0,0.4)", backgroundImage: "linear-gradient(rgba(233,241,251,0.12) 1px, transparent 1px), linear-gradient(90deg, rgba(233,241,251,0.12) 1px, transparent 1px)", backgroundSize: "32px 32px" }}>
      <svg width={640} height={440} style={{ position: "absolute", left: 0, top: 0 }}>
        <g stroke={INK} strokeWidth={3} fill="none" opacity={0.85}>
          <rect x={60} y={60} width={200} height={260} />
          <line x1={60} y1={320} x2={60 + i * 20} y2={400} />
          {Array.from({ length: 6 }, (_, k) => (
            <line key={k} x1={90 + k * 30} y1={320} x2={90 + k * 30} y2={400} strokeDasharray="8 6" />
          ))}
          <circle cx={430} cy={160} r={70 + i * 6} />
          <line x1={330} y1={300} x2={580} y2={300} />
          <line x1={330} y1={340} x2={520} y2={340} />
        </g>
        <rect x={420} y={370} width={200} height={56} fill="none" stroke={INK} strokeWidth={3} />
        <text x={520} y={406} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={20} fill={INK} letterSpacing={2}>{`SHEET ${i + 1}`}</text>
      </svg>
    </div>
  );
};

const Shot84: React.FC = () => {
  const f = useCurrentFrame();
  const n = 84;
  const L = shotLen(n);
  const year = 2014 + 5 * ramp(f, 4, L - 16, 0, 1, (t) => t);
  return (
    <AbsoluteFill>
      <Navy />
      {Array.from({ length: 6 }, (_, i) => (
        <Sheet key={i} i={i} q={ramp(f, i * 9, i * 9 + 12)} />
      ))}
      <YearFlip year={Math.min(2019, year)} x={1380} y={470} size={0.95} label="DESIGN" />
      <TopLabel parts={[{ text: "YEARS OF DESIGN", at: Math.max(4, at(n, "S105:years") - 6) }]} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 85 · A bumper jack by a flat tire
// ---------------------------------------------------------------------

const Shot85: React.FC = () => {
  const f = useCurrentFrame();
  const n = 85;
  const L = shotLen(n);
  const jack = at(n, "S106:jack");
  return (
    <AbsoluteFill>
      <Navy />
      <BumperJack p={ramp(f, 2, 70)} lift={ramp(f, jack + 10, L - 4)} x={960} y={640} s={1.05 + 0.06 * ramp(f, 0, L, 0, 1, (t) => t)} />
      <TopLabel parts={[{ text: "A BUMPER JACK", at: at(n, "S106:bumper") - 4, color: colors.gold }, { text: "BY A FLAT TIRE", at: at(n, "S106:flat") - 4, color: colors.orange }]} />
      <div style={{ position: "absolute", top: 140, width: "100%", textAlign: "center", ...mono, fontSize: 28, letterSpacing: 4, color: "rgba(233,241,251,0.8)", opacity: ramp(f, at(n, "S106:magazine") - 4, at(n, "S106:magazine") + 8) }}>
        AN ENGINEERING MAGAZINE'S COMPARISON
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 86 · 52 new piles (top-down plan), beat: side cutaway, all the way down
// ---------------------------------------------------------------------

const PLAN0: CameraSpec = { position: [-10, 600, 0.1], target: [-10, 0, 0], fov: 40 };
const PLAN1: CameraSpec = { position: [-40, 470, -19.9], target: [-40, 0, -20], fov: 40 };

const PlanView: React.FC<{ f: number; n: number }> = ({ f, n }) => {
  const L = shotLen(n);
  const cam = camAt(PLAN0, PLAN1, L, f);
  const sides = ramp(f, at(n, "S107:sinking") - 4, at(n, "S107:sides") + 10);
  const drillAt = at(n, "S107:drill");
  const count = interpolate(f, [drillAt, at(n, "S107:piles") + 12], [0, 52], C);
  const pt = (p: V3) => toScreen(cam, p);
  const [nwx, nwy] = pt([-48, 1, -60]);
  const [nex, ney] = pt([48, 1, -60]);
  const [swx, swy] = pt([-48, 1, 60]);
  const [mx, my] = pt([120, 1, -120]);
  const [fx, fy] = pt([-110, 1, 0]);
  const [tx, ty] = pt([5, 1, 10]);
  const qMission = ramp(f, at(n, "S107:mission") - 4, at(n, "S107:mission") + 8);
  const qFremont = ramp(f, at(n, "S107:fremont") - 4, at(n, "S107:fremont") + 8);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="day" camera={cam} streetProps={{ context: false }}>
        <Foundation heat={0.85} />
        <Fix plan={52} count={count} markers={1} drill={0} collar={0} />
      </MillenniumScene>
      <Layer>
        <path d={`M ${nex} ${ney} L ${nwx} ${nwy} L ${swx} ${swy}`} fill="none" stroke={colors.redBright} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - sides} opacity={1 - 0.5 * ramp(f, drillAt, drillAt + 20)} />
        <Tx x={tx} y={ty} size={30} color={OUTC} opacity={0.75}>
          TOWER
        </Tx>
        <BoxTag x={nwx - 40} y={nwy - 90} text="SINKING SIDES" size={26} color="#ff8a7a" border={colors.redBright} p={sides * (1 - ramp(f, drillAt - 10, drillAt))} />
        <Tx x={mx} y={my + 12} size={34} color={colors.white} opacity={qMission}>
          MISSION ST
        </Tx>
        <g transform={`translate(${fx + 12} ${fy}) rotate(-90)`}>
          <Tx x={0} y={0} size={34} color={colors.white} opacity={qFremont}>
            FREMONT ST
          </Tx>
        </g>
        <g transform="translate(1720 300)" opacity={0.9}>
          <path d="M 0 -46 L 16 8 L 0 0 L -16 8 Z" fill={INK} />
          <Tx x={0} y={44} size={28}>
            N
          </Tx>
        </g>
      </Layer>
      <div style={{ position: "absolute", left: 1500, top: 420, ...mono, fontSize: 92, color: colors.gold, opacity: ramp(f, drillAt - 4, drillAt + 6), background: "rgba(0,0,0,0.75)", border: `3px solid ${colors.gold}`, padding: "4px 26px", translate: "-50% 0" }}>
        {Math.round(count)}
        <div style={{ fontSize: 26, letterSpacing: 4, color: INK, textAlign: "center" }}>NEW PILES</div>
      </div>
      <TopLabel parts={[{ text: "52 NEW PILES", at: at(n, "S107:fiftytwo") - 2, color: colors.gold }, { text: "MISSION + FREMONT", at: at(n, "S107:fiftytwo") + 10 }]} />
    </AbsoluteFill>
  );
};

/** Side cutaway from the north (Mission row cut in half), shared by the 86 beat and 87. g = frames since the beat. */
const CUT0: CameraSpec = { position: [-230, -70, -700], target: [-10, -150, -74], fov: 44 };
const CUT1: CameraSpec = { position: [-300, -120, -640], target: [-20, -175, -74], fov: 44 };
const CUT_SPAN = 170;
const RULER_X = 120;
const cutCam = (g: number) => camAt(CUT0, CUT1, CUT_SPAN, g);

const FixCut: React.FC<{ g: number; drill: number; ruler?: number }> = ({ g, drill, ruler = 0 }) => (
  <MillenniumScene mood="day" camera={cutCam(g)} cut={{ face: "north", at: -74 }}>
    <GroundCutaway ruler={ruler} rulerTo={300} rulerX={RULER_X} />
    <Foundation />
    <Fix plan={52} count={52} drill={drill} collar={0} />
    <Tower />
    <MidRise />
  </MillenniumScene>
);

const Shot86: React.FC = () => {
  const f = useCurrentFrame();
  const n = 86;
  const b = beatAt(n, 0);
  const g = f - b;
  const allWay = at(n, "S108:all");
  return (
    <AbsoluteFill>
      {f < b + 12 ? <PlanView f={f} n={n} /> : null}
      {g >= 0 ? (
        <AbsoluteFill style={{ opacity: ramp(f, b, b + 12) }}>
          <FixCut g={g} drill={ramp(f, b + 2, allWay + 30, 0.08, 1)} />
          <TopLabel parts={[{ text: "ALL THE WAY", at: allWay - 2, color: colors.newPile }]} />
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 87 · ~300 ft, 30+ ft into rock
// ---------------------------------------------------------------------

const Shot87: React.FC = () => {
  const f = useCurrentFrame();
  const n = 87;
  const g = f + shotLen(86) - beatAt(86, 0);
  const cam = cutCam(g);
  const cut = { face: "north" as const, at: -74 };
  const q300 = ramp(f, at(n, "S109:hundred") - 4, at(n, "S109:feet") + 6);
  const qRock = ramp(f, at(n, "S109:thirty") - 4, at(n, "S109:rock") + 4);
  const [rx, ry] = toScreen(cam, rulerPoint(cut, 300, RULER_X));
  const [rx2, ry2] = toScreen(cam, rulerPoint(cut, 220, RULER_X));
  const wx = toScreen(cam, [-58, -270, -74])[0] < toScreen(cam, [50, -270, -74])[0] ? -58 : 50;
  const [px, pyTop] = toScreen(cam, [wx, -220, -74]);
  const pyTip = toScreen(cam, [wx, -300, -74])[1];
  return (
    <AbsoluteFill>
      <FixCut g={g} drill={1} ruler={ramp(f, 0, at(n, "S109:down") + 6)} />
      <Layer>
        {q300 > 0 ? <BoxTag x={rx + 120} y={ry} text="~300 FT" size={40} color={colors.gold} border={colors.gold} p={q300} /> : null}
        {qRock > 0 ? (
          <g opacity={qRock}>
            <path d={`M ${px - 30} ${pyTop} L ${px - 50} ${pyTop} L ${px - 50} ${pyTip} L ${px - 30} ${pyTip}`} fill="none" stroke={colors.newPile} strokeWidth={5} />
            <BoxTag x={px - 250} y={(pyTop + pyTip) / 2} text="30+ FT INTO ROCK" size={32} color={colors.newPile} border={colors.newPile} p={qRock} />
          </g>
        ) : null}
        <Tx x={rx2 + 70} y={ry2 - 16} size={24} opacity={0.85 * q300}>
          ROCK
        </Tx>
      </Layer>
      <TopLabel parts={[{ text: "~300 FT", at: at(n, "S109:hundred") - 4, color: colors.gold }, { text: "30+ FT INTO ROCK", at: at(n, "S109:thirty") - 4, color: colors.newPile }]} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 88 · Collar poured, tied in, jacked
// ---------------------------------------------------------------------

const COL0: CameraSpec = { position: [-210, 20, -330], target: [-10, -30, -74], fov: 42 };
const COL1: CameraSpec = { position: [-170, 5, -270], target: [-20, -28, -74], fov: 42 };

const Shot88: React.FC = () => {
  const f = useCurrentFrame();
  const n = 88;
  const L = shotLen(n);
  const cam = camAt(COL0, COL1, L, f);
  const aCol = at(n, "S110:collar");
  const aTie = at(n, "S110:tie");
  const aJack = at(n, "S110:jack");
  const aUp = at(n, "S110:up");
  const collar = ramp(f, aCol - 8, aTie + 4);
  const jacks = ramp(f, aJack - 4, aJack + 16);
  const load = ramp(f, aUp - 6, aUp + 14);
  return (
    <AbsoluteFill>
      <>
        <MillenniumScene mood="day" camera={cam} cut={{ face: "north", at: -74 }}>
          <GroundCutaway />
          <Foundation />
          <Fix plan={52} collar={collar} jacks={jacks} load={{ mission: load, fremont: load }} />
          <Tower />
          <MidRise />
        </MillenniumScene>
      </>
      <Pin cam={cam} p={[30, -7, -80]} text="NEW COLLAR" q={ramp(f, aCol, aCol + 12)} dx={60} dy={-150} color={colors.white} />
      <Pin cam={cam} p={[-29.6, -14, -74]} text="JACKS" q={jacks} dx={-120} dy={130} color={colors.newPile} />
      <TopLabel parts={[{ text: "NEW COLLAR", at: aCol - 4 }, { text: "TIED IN", at: aTie - 2 }, { text: "JACKED", at: aJack - 2, color: colors.newPile }]} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 89 · A crutch on bedrock
// ---------------------------------------------------------------------

const CR0: CameraSpec = { position: [-210, 40, -250], target: [-55, -45, -74], fov: 40 };
const CR1: CameraSpec = { position: [-190, 20, -215], target: [-58, -50, -74], fov: 40 };

const Shot89: React.FC = () => {
  const f = useCurrentFrame();
  const n = 89;
  const cam = camAt(CR0, CR1, shotLen(n), f);
  return (
    <AbsoluteFill>
      <>
        <MillenniumScene mood="day" camera={cam} cut={{ face: "north", at: -74 }}>
          <GroundCutaway />
          <Foundation />
          <Fix plan={52} jacks={1} load={{ mission: 1, fremont: 1 }} />
          <Tower />
          <MidRise />
        </MillenniumScene>
      </>
      <Pin cam={cam} p={[-58, -10, -80]} text="SINKING CORNER" q={ramp(f, 4, 16)} dx={220} dy={30} color="#ff8a7a" size={28} />
      <TopLabel parts={[{ text: "A CRUTCH", at: at(n, "S111:crutch") - 4, color: colors.newPile }, { text: "ON BEDROCK", at: at(n, "S111:bedrock") - 4 }]} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 90 · One clever detail
// ---------------------------------------------------------------------

const Bulb: React.FC<{ p: number; glow: number; x: number; y: number; s?: number }> = ({ p, glow, x, y, s = 1 }) => (
  <Layer>
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      {Array.from({ length: 9 }, (_, i) => {
        const a = Math.PI + (i / 8) * Math.PI;
        return <line key={i} x1={Math.cos(a) * 120} y1={-20 + Math.sin(a) * 120} x2={Math.cos(a) * (120 + 50 * glow)} y2={-20 + Math.sin(a) * (120 + 50 * glow)} stroke={colors.gold} strokeWidth={8} strokeLinecap="round" opacity={glow} />;
      })}
      <circle cx={0} cy={-20} r={95} fill={colors.gold} opacity={0.18 * glow} />
      <path d="M -40 70 Q -40 30 -62 4 A 80 80 0 1 1 62 4 Q 40 30 40 70 Z" fill={glow > 0.3 ? "#ffe9a8" : "none"} fillOpacity={glow * 0.9} stroke={INK} strokeWidth={8} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
      <path d="M -18 70 L -18 20 L 0 0 L 18 20 L 18 70" fill="none" stroke={OUTC} strokeWidth={5} opacity={glow} />
      <rect x={-42} y={74} width={84} height={18} rx={4} fill="#9aa3ab" opacity={cl(p * 2 - 0.6)} />
      <rect x={-38} y={96} width={76} height={18} rx={4} fill="#9aa3ab" opacity={cl(p * 2 - 0.8)} />
      <rect x={-24} y={118} width={48} height={14} rx={6} fill="#6b737c" opacity={cl(p * 2 - 1)} />
    </g>
  </Layer>
);

const Shot90: React.FC = () => {
  const f = useCurrentFrame();
  const n = 90;
  const clever = at(n, "S112:clever");
  return (
    <AbsoluteFill>
      <Navy />
      <Bulb p={ramp(f, -8, 14)} glow={ramp(f, clever - 4, clever + 6)} x={960} y={330} s={1.1} />
      <div style={{ position: "absolute", top: 560, width: "100%", textAlign: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 104, letterSpacing: 3, color: colors.white, opacity: ramp(f, -4, 8), scale: String(0.95 + 0.05 * ramp(f, -4, 8)) }}>
        ONE <span style={{ color: colors.gold }}>CLEVER</span> DETAIL
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 91–92 · Pile inside a wider casing; load to rock, not to the clay
// ---------------------------------------------------------------------

const CX = 900;
const CY = 140;
const CK = 2.0;
const CW = 1000;

/** The kit section without its arrows; arrows drawn here so each lands on its own word. */
const CasingArrows: React.FC<{ soil: number; load: number; no: number }> = ({ soil, load, no }) => {
  const dy = (ft: number) => CY + ft * CK;
  return (
    <Layer>
      {[20, 55, 85].map((d, i) => (
        <g key={d} opacity={cl(soil * 3)}>
          <ArrowLine x1={CX - 80} y1={dy(d) - 26} x2={CX - 80} y2={dy(d) + 26} p={cl(soil * 3 - i * 0.6)} color={colors.white} w={5} head={18} />
          <ArrowLine x1={CX + 80} y1={dy(d) - 26} x2={CX + 80} y2={dy(d) + 26} p={cl(soil * 3 - i * 0.6)} color={colors.white} w={5} head={18} />
        </g>
      ))}
      <BoxTag x={CX + 330} y={dy(80)} text="SOIL SLIDES PAST" sub="NO GRIP" size={26} p={cl(soil * 2 - 0.6)} />
      <ArrowLine x1={CX} y1={dy(6)} x2={CX} y2={dy(292)} p={load} color="#14213d" w={12} head={34} />
      <BoxTag x={CX + 330} y={dy(262)} text="LOAD TO ROCK" size={30} color={colors.gold} border={colors.gold} p={cl(load * 2 - 1)} />
      <ArrowLine x1={CX + 30} y1={dy(158)} x2={CX + 190} y2={dy(158)} p={no} color={colors.bad} w={10} head={30} />
      <Mark kind="cross" x={CX + 112} y={dy(158)} s={0.8} p={ramp(no, 0.5, 1)} />
      <BoxTag x={CX + 410} y={dy(158)} text="NOT TO THE CLAY" size={28} color="#ff8a7a" border={colors.bad} p={cl(no * 2 - 0.8)} />
    </Layer>
  );
};

const Shot91: React.FC = () => {
  const f = useCurrentFrame();
  const n = 91;
  const aPipe = at(n, "S113:steel");
  const aCas = at(n, "S113:casing");
  return (
    <AbsoluteFill>
      <Navy />
      <CasingSection x={CX} y={CY} k={CK} w={CW} p={ramp(f, aPipe - 10, aPipe + 30)} casing={ramp(f, at(n, "S113:wider") - 6, at(n, "S113:top") + 10)} labels={1} />
      <TopLabel
        top={30}
        size={40}
        parts={[
          { text: "2-FT PILE", at: at(n, "S113:two") - 4, color: colors.newPile },
          { text: "WIDER CASING", at: aCas - 6 },
          { text: "TOP ~100 FT", at: at(n, "S113:top") - 4 },
        ]}
      />
    </AbsoluteFill>
  );
};

const Shot92: React.FC = () => {
  const f = useCurrentFrame();
  const n = 92;
  const aGrip = at(n, "S114:grip");
  const aLoad = at(n, "S114:load");
  const aNot = at(n, "S114:not");
  return (
    <AbsoluteFill>
      <Navy />
      <CasingSection x={CX} y={CY} k={CK} w={CW} p={1} casing={1} labels={1 - ramp(f, aGrip - 8, aGrip + 4)} />
      <CasingArrows soil={ramp(f, aGrip - 6, aGrip + 40)} load={ramp(f, aLoad - 4, at(n, "S114:rock") + 4)} no={ramp(f, aNot - 4, at(n, "S114:clay") + 8)} />
      <TopLabel top={30} size={40} parts={[{ text: "LOAD TO ROCK", at: aLoad - 4, color: colors.gold }, { text: "NOT TO CLAY", at: aNot - 4, color: "#ff8a7a" }]} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 93 · Work begins (photo)
// ---------------------------------------------------------------------

const Shot93: React.FC = () => {
  const f = useCurrentFrame();
  const n = 93;
  const L = shotLen(n);
  const z = ramp(f, 0, L, 0, 1, (t) => t);
  return (
    <AbsoluteFill>
      <Navy />
      <div style={{ position: "absolute", inset: 0, scale: String(1 + 0.05 * z) }}>
        <PhotoPrint src="millennium/photos/pile-2022.jpg" x={1190} y={430} w={1100} h={640} credit="ArnoldReinhold, CC BY-SA 4.0, via Wikimedia Commons" fit="cover" position={`50% ${46 + 4 * z}%`} rot={-1} />
      </div>
      <div style={{ position: "absolute", left: 70, top: 300, background: "rgba(0,0,0,0.8)", border: `2px solid ${colors.gold}`, padding: "16px 26px", opacity: ramp(f, 2, 10), translate: `${(1 - ramp(f, 2, 10)) * -30}px 0px` }}>
        <div style={{ ...mono, fontSize: 44, color: colors.gold, letterSpacing: 3 }}>LATE 2020</div>
        <div style={{ ...mono, fontSize: 36, color: colors.white, letterSpacing: 3 }}>WORK BEGINS</div>
        <div style={{ ...mono, fontSize: 20, color: "rgba(233,241,251,0.75)", letterSpacing: 2, marginTop: 8 }}>PHOTO: NEW PILE SECTION, 2022</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 94 · Survey readout, a red dot blinks
// ---------------------------------------------------------------------

const Spark: React.FC<{ bend: number; w?: number; color: string }> = ({ bend, w = 300, color }) => {
  const pts = Array.from({ length: 21 }, (_, i) => {
    const t = i / 20;
    const y = 10 + t * 14 + (t > 0.6 ? (t - 0.6) * 140 * bend : 0);
    return `${i ? "L" : "M"} ${t * w} ${y}`;
  }).join(" ");
  return (
    <svg width={w} height={80} style={{ overflow: "visible" }}>
      <path d={pts} fill="none" stroke={color} strokeWidth={5} strokeLinejoin="round" />
    </svg>
  );
};

const Shot94: React.FC = () => {
  const f = useCurrentFrame();
  const n = 94;
  const aStr = at(n, "S116:something");
  const rows = [
    { label: "MISSION ST", bad: false },
    { label: "FREMONT ST", bad: true },
    { label: "NW CORNER", bad: true },
    { label: "SE CORNER", bad: false },
  ];
  const blink = f > aStr - 10 ? 0.35 + 0.65 * (Math.sin((f - aStr) * 0.45) > 0 ? 1 : 0) : 1;
  const bend = ramp(f, 10, aStr + 10);
  return (
    <AbsoluteFill>
      <Navy />
      <div style={{ position: "absolute", left: 960, top: 430, translate: "-50% -50%", width: 1180, background: "#0b1120", border: "3px solid #3a4560", padding: "26px 40px", boxShadow: "14px 16px 0 rgba(0,0,0,0.5)", opacity: ramp(f, 0, 8), scale: String(0.97 + 0.03 * ramp(f, 0, 10) + 0.02 * ramp(f, 0, shotLen(n), 0, 1, (t) => t)) }}>
        <div style={{ ...mono, fontSize: 30, letterSpacing: 5, color: "#8a93ad", marginBottom: 14, display: "flex", justifyContent: "space-between" }}>
          <span>SURVEY READINGS</span>
          <span>2021</span>
        </div>
        {rows.map((r, i) => (
          <div key={i} style={{ display: "flex", alignItems: "center", gap: 26, padding: "12px 0", borderTop: i ? "1px solid #24304a" : undefined, opacity: ramp(f, 2 + i * 4, 10 + i * 4) }}>
            <div style={{ width: 38, height: 38, borderRadius: 19, background: r.bad ? colors.redBright : colors.ok, opacity: r.bad ? blink : 1, boxShadow: `0 0 22px ${r.bad ? colors.redBright : colors.ok}` }} />
            <div style={{ ...mono, fontSize: 40, color: colors.white, letterSpacing: 3, width: 380 }}>{r.label}</div>
            <Spark bend={r.bad ? bend : 0} color={r.bad ? "#ff8a7a" : "#8fd3a6"} w={420} />
            <div style={{ ...mono, fontSize: 30, letterSpacing: 3, color: r.bad ? "#ff8a7a" : "#8fd3a6", opacity: r.bad ? ramp(f, aStr - 4, aStr + 6) : 1 }}>{r.bad ? "▼ ?" : "STEADY"}</div>
          </div>
        ))}
      </div>
      <TopLabel parts={[{ text: "SOMETHING STRANGE", at: aStr - 4, color: "#ff8a7a" }]} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 95 · Sinking faster (monitoring chart)
// ---------------------------------------------------------------------

/** Zoomed settlement chart, 2019–2022 (values from chart-data.json, read off the city's monitoring figure). */
const ZOOM_PTS: [number, number][] = [
  [2019, 15.6],
  [2021.35, 16],
  [2021.7, 16.9],
  [2022.5, 17.2],
];
const Shot95: React.FC = () => {
  const f = useCurrentFrame();
  const n = 95;
  const aF = at(n, "S117:faster");
  const until = interpolate(f, [0, aF + 8], [2020.4, 2021.7], { ...C, easing: (t) => 1 - (1 - t) * (1 - t) });
  const L = 380, R = 1560, T = 200, B = 640;
  const X0 = 2019, X1 = 2022.2, V0 = 15.4, V1 = 17.1;
  const px = (y: number) => L + ((y - X0) / (X1 - X0)) * (R - L);
  const py = (v: number) => T + ((v - V0) / (V1 - V0)) * (B - T);
  const val = (y: number) => {
    for (let i = 1; i < ZOOM_PTS.length; i++) if (y <= ZOOM_PTS[i][0]) { const [a0, v0] = ZOOM_PTS[i - 1]; const [a1, v1] = ZOOM_PTS[i]; return v0 + ((v1 - v0) * (y - a0)) / (a1 - a0); }
    return ZOOM_PTS[ZOOM_PTS.length - 1][1];
  };
  const seg = (from: number, to: number) => {
    const pts: string[] = [];
    for (let y = from; y <= to + 1e-6; y += 0.02) pts.push(`${pts.length ? "L" : "M"} ${px(y).toFixed(1)} ${py(val(y)).toFixed(1)}`);
    return pts.join(" ");
  };
  const hi = ramp(f, aF - 6, aF + 10);
  const [hx, hy] = [px(until), py(val(until))];
  return (
    <AbsoluteFill>
      <Navy />
      <Layer>
        <rect x={L - 160} y={T - 120} width={R - L + 230} height={B - T + 230} fill="rgba(5,9,22,0.82)" stroke="rgba(233,241,251,0.3)" strokeWidth={2.5} />
        <Tx x={L - 120} y={T - 64} size={34} anchor="start" color={colors.gold}>
          SETTLEMENT · ZOOMED IN ON 2019–2022
        </Tx>
        {[2019, 2020, 2021, 2022].map((y) => (
          <g key={y}>
            <line x1={px(y)} x2={px(y)} y1={T} y2={B} stroke="rgba(233,241,251,0.1)" strokeWidth={2} />
            <Tx x={px(y)} y={B + 46} size={28} opacity={0.85}>
              {y}
            </Tx>
          </g>
        ))}
        <line x1={L} x2={R} y1={B} y2={B} stroke="rgba(233,241,251,0.6)" strokeWidth={2.5} />
        <line x1={L} x2={L} y1={T} y2={B} stroke="rgba(233,241,251,0.6)" strokeWidth={2.5} />
        <ArrowLine x1={L - 60} y1={T + 40} x2={L - 60} y2={T + 200} color={INK} w={4} head={16} />
        <Tx x={L - 60} y={T + 240} size={22} opacity={0.85}>
          DOWN
        </Tx>
        <path d={seg(2019, Math.min(until, 2021.35))} fill="none" stroke={colors.redBright} strokeWidth={8} strokeLinecap="round" />
        {until > 2021.35 ? <path d={seg(2021.35, until)} fill="none" stroke={hi > 0.2 ? "#ff5a45" : colors.redBright} strokeWidth={8 + 6 * hi} strokeLinecap="round" /> : null}
        <circle cx={hx} cy={hy} r={20} fill={colors.redBright} opacity={0.3} />
        <circle cx={hx} cy={hy} r={10} fill={colors.redBright} stroke={OUTC} strokeWidth={3} />
        <BoxTag x={px(2021.5) - 300} y={py(16.75)} text="SINKING FASTER" size={36} color="#ff8a7a" border={colors.bad} p={hi} />
        {hi > 0 ? <line x1={px(2021.5) - 96} y1={py(16.75)} x2={px(2021.58) - 14} y2={py(16.75)} stroke="#ff8a7a" strokeWidth={3} opacity={hi} /> : null}
        <Tx x={R + 50} y={B + 96} size={22} anchor="end" opacity={0.75} ls={2}>
          REDRAWN FROM CITY MONITORING DATA (APPROXIMATE) · LINE = AVERAGE
        </Tx>
      </Layer>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 96–97 · Rate dial: 1/8 in a year → about an inch a year
// ---------------------------------------------------------------------

const DIAL = { x: 960, y: 600, r: 300 };

const Shot96: React.FC = () => {
  const f = useCurrentFrame();
  const n = 96;
  const aE = at(n, "S118:eighth");
  const v = interpolate(f, [0, aE + 4], [0, 0.125], { ...C, easing: (t) => 1 - Math.pow(1 - t, 3) });
  return (
    <AbsoluteFill>
      <Navy />
      <>
        <RateDial value={v + 0.004 * Math.sin(f * 0.5)} {...DIAL} readout={f >= aE - 4 ? "BEFORE: ~1/8 IN / YEAR" : undefined} />
      </>
    </AbsoluteFill>
  );
};

const Shot97: React.FC = () => {
  const f = useCurrentFrame();
  const n = 97;
  const aFr = at(n, "S119:fremont");
  const aPace = at(n, "S119:pace");
  const aInch = at(n, "S119:inch");
  const v = interpolate(f, [aPace - 10, aInch + 4], [0.125, 0.875], { ...C, easing: (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2) });
  const qF = ramp(f, at(n, "S119:casings") - 4, aFr + 8);
  return (
    <AbsoluteFill>
      <Navy />
      <RateDial value={v + 0.006 * Math.sin(f * 0.6)} {...DIAL} readout={f >= aInch ? "DURING CASINGS: ~1 IN / YEAR PACE" : "BEFORE: ~1/8 IN / YEAR"} />
      <Layer>
        <BoxTag x={1530} y={430} text="FREMONT ST" sub="CASINGS GOING IN" size={34} color={colors.newPile} border={colors.newPile} p={qF} />
      </Layer>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 98 · The fix caused the problem
// ---------------------------------------------------------------------

const Shot98: React.FC = () => {
  const f = useCurrentFrame();
  const n = 98;
  const loop = ramp(f, 4, at(n, "S120:problem"));
  const aCause = at(n, "S120:causing");
  // loop arrow: leaves FIX on the right, circles over the top, comes back into the left side
  const d = "M 1210 380 C 1420 380 1440 110 1150 110 L 770 110 C 480 110 500 380 700 380";
  const len = 1;
  const t = loop;
  const ang = Math.atan2(0, 1);
  return (
    <AbsoluteFill>
      <Navy />
      <div style={{ position: "absolute", left: 960, top: 380, translate: "-50% -50%", ...mono, fontSize: 200, letterSpacing: 20, color: colors.white, opacity: ramp(f, 0, 8), scale: String(0.94 + 0.06 * ramp(f, 0, 10)) }}>FIX</div>
      <Layer>
        <path d={d} fill="none" stroke={colors.orange} strokeWidth={14} strokeLinecap="round" pathLength={len} strokeDasharray={len} strokeDashoffset={len * (1 - t)} />
        {t > 0.97 ? <path d={`M 740 380 l -40 -24 l 0 48 Z`} fill={colors.orange} transform={`rotate(${ang} 740 380)`} /> : null}
      </Layer>
      <div style={{ position: "absolute", top: 560, width: "100%", textAlign: "center", ...mono, fontSize: 56, letterSpacing: 4, color: "#ff8a7a", opacity: ramp(f, aCause - 4, aCause + 8) }}>
        THE FIX CAUSED THE PROBLEM
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 99 · Drilling disturbs the soil around the old pile tips
// ---------------------------------------------------------------------

const DR0: CameraSpec = { position: [-180, 60, -330], target: [-25, -32, -74], fov: 46 };
const DR1: CameraSpec = { position: [-150, 45, -290], target: [-28, -36, -74], fov: 46 };
const RIG_X = -38;

const Shot99: React.FC = () => {
  const f = useCurrentFrame();
  const n = 99;
  const cam = camAt(DR0, DR1, shotLen(n), f);
  const aDist = at(n, "S121:disturbing");
  const rip = ramp(f, aDist - 20, aDist + 10);
  const tips: V3[] = [-50, -38, -26, -14, -2].map((x) => [x, -86.5, -64] as V3);
  return (
    <AbsoluteFill>
      <MillenniumScene mood="day" camera={cam} cut={{ face: "north", at: -74 }}>
        <GroundCutaway opacity={0.55} />
        <Foundation tips={rip} />
        <DrillRig position={[RIG_X, 0, -74]} depth={interpolate(f, [0, shotLen(n)], [30, 95], C)} frame={f} />
        <Tower />
        <MidRise />
      </MillenniumScene>
      <Layer>
        {tips.map((p, i) => {
          const [x, y] = toScreen(cam, p);
          return [0, 1, 2].map((k) => {
            const ph = ((f * 0.025 + k / 3 + i * 0.13) % 1 + 1) % 1;
            return <ellipse key={`${i}${k}`} cx={x} cy={y} rx={14 + ph * 95} ry={6 + ph * 34} fill="none" stroke={colors.redBright} strokeWidth={4} opacity={rip * (1 - ph) * 0.9} />;
          });
        })}
      </Layer>
      <Pin cam={cam} p={[RIG_X + 8.4, -60, -74]} text="DRILLING" q={ramp(f, 4, 16)} dx={-180} dy={-60} color={colors.newPile} size={28} />
      <Pin cam={cam} p={[-14, -86.5, -64]} text="OLD PILE TIPS" q={ramp(f, at(n, "S121:old") - 4, at(n, "S121:old") + 8)} dx={220} dy={90} color={colors.white} size={28} />
      <TopLabel parts={[{ text: "DISTURBING THE SOIL", at: aDist - 4, color: "#ff8a7a" }]} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 100 · Aug 2021: 39 of 52, PAUSED
// ---------------------------------------------------------------------

const Shot100: React.FC = () => {
  const f = useCurrentFrame();
  const n = 100;
  const aAug = at(n, "S122:august");
  const a39 = at(n, "S122:thirtynine");
  const aP = at(n, "S122:paused");
  const done = interpolate(f, [8, a39 + 8], [0, 39], C);
  const cols = 13;
  const gap = 78;
  const x0 = 960 - ((cols - 1) * gap) / 2;
  const y0 = 330;
  return (
    <AbsoluteFill>
      <Navy />
      <Layer>
        <Tx x={960} y={235} size={30} color={colors.gold} opacity={ramp(f, 0, 8)}>
          NEW PILES INSTALLED
        </Tx>
        {Array.from({ length: 52 }, (_, i) => {
          const cx = x0 + (i % cols) * gap;
          const cy = y0 + Math.floor(i / cols) * gap;
          const on = cl(done - i);
          return (
            <g key={i} opacity={ramp(f, i * 0.2, i * 0.2 + 6)}>
              <circle cx={cx} cy={cy} r={26} fill="rgba(0,0,0,0.4)" stroke="rgba(233,241,251,0.45)" strokeWidth={3} />
              {on > 0 ? <circle cx={cx} cy={cy} r={26 * (0.6 + 0.4 * on)} fill={colors.newPile} stroke={OUTC} strokeWidth={3} opacity={on} /> : null}
            </g>
          );
        })}
        <Tx x={960} y={680} size={64} color={colors.white} opacity={ramp(f, 6, 14)}>
          {`${Math.round(done)} OF 52`}
        </Tx>
      </Layer>
      <div style={{ position: "absolute", left: 80, top: 70, ...mono, fontSize: 40, letterSpacing: 3, color: colors.ink, background: colors.parchment, padding: "10px 24px", border: `3px solid ${OUTC}`, opacity: ramp(f, aAug - 4, aAug + 6), rotate: "-2deg" }}>AUG 2021</div>
      <Stamp text="PAUSED" at={aP} x={1060} y={430} size={120} rot={-9} color={colors.redBright} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 101 · City: don't restart yet
// ---------------------------------------------------------------------

const Shot101: React.FC = () => {
  const f = useCurrentFrame();
  const n = 101;
  const aRev = at(n, "S123:reviewed");
  return (
    <AbsoluteFill>
      <Navy />
      <CityLetter date="2021" line="WAIT FOR REVIEW OF A NEW METHOD" hi={ramp(f, at(n, "S123:start") - 4, aRev + 10)} p={ramp(f, 0, 12)} y={470} w={1040} />
      <TopLabel top={30} size={40} parts={[{ text: "CITY: DON'T RESTART YET", at: at(n, "S123:city") }]} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 102 · The gauge ticks down one more inch; beat: doesn't sound like much
// ---------------------------------------------------------------------

const Shot102: React.FC = () => {
  const f = useCurrentFrame();
  const n = 102;
  const aIn = at(n, "S124:another");
  const b = beatAt(n, 0);
  const drop = ramp(f, aIn - 6, at(n, "S124:inch") + 10);
  const k = 180; // px per inch (zoomed ruler)
  const x = 860;
  const top = 160;
  const lvl = top + 120 + drop * k;
  const small = ramp(f, b - 2, b + 10);
  return (
    <AbsoluteFill>
      <Navy />
      <Layer>
        <rect x={x - 200} y={top - 40} width={430} height={540} fill="rgba(0,0,0,0.6)" stroke="rgba(255,255,255,0.3)" strokeWidth={2} />
        <Tx x={x + 15} y={top - 60} size={30} color={colors.gold}>
          SETTLEMENT GAUGE (ZOOMED)
        </Tx>
        <rect x={x - 30} y={top} width={60} height={460} fill="#1b2235" stroke={INK} strokeWidth={3} />
        <rect x={x - 30} y={top} width={60} height={lvl - top} fill={colors.redBright} />
        {Array.from({ length: 11 }, (_, i) => {
          const y = top + i * (k / 4);
          const major = i % 4 === 0;
          return <line key={i} x1={x + 30} x2={x + (major ? 70 : 50)} y1={y} y2={y} stroke={INK} strokeWidth={major ? 4 : 2} />;
        })}
        <line x1={x - 60} x2={x + 110} y1={top + 120} y2={top + 120} stroke={INK} strokeWidth={3} strokeDasharray="10 8" opacity={0.8} />
        <Tx x={x - 70} y={top + 129} size={24} anchor="end">
          BEFORE
        </Tx>
        <path d={`M ${x - 36} ${lvl} l -26 -16 l 0 32 Z`} fill={colors.gold} />
        {drop > 0.05 ? (
          <g>
            <ArrowLine x1={x + 120} y1={top + 125} x2={x + 120} y2={lvl} p={1} color={colors.gold} w={6} head={20} />
            <BoxTag x={x + 330} y={(top + 120 + lvl) / 2} text="+~1 IN" size={52} color={colors.gold} border={colors.gold} p={drop} />
          </g>
        ) : null}
      </Layer>
      <div style={{ position: "absolute", left: 1150, top: 560, ...mono, fontSize: 30, letterSpacing: 3, color: "rgba(233,241,251,0.85)", fontStyle: "italic", opacity: small, translate: `${(1 - small) * 20}px 0px` }}>(DOESN'T SOUND LIKE MUCH)</div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 103 · 7 in of the lean from the repair
// ---------------------------------------------------------------------

const Shot103: React.FC = () => {
  const f = useCurrentFrame();
  const n = 103;
  return (
    <AbsoluteFill>
      <Navy />
      <LeanBar p={ramp(f, 0, at(n, "S126:seven") - 2)} repairP={ramp(f, at(n, "S126:seven") - 4, at(n, "S126:seven") + 14)} backP={0} y={380} />
      <TopLabel top={40} size={40} parts={[{ text: "7 IN OF THE LEAN", at: at(n, "S126:seven") - 4, color: colors.orange }, { text: "FROM THE REPAIR", at: at(n, "S126:repair") - 4 }]} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 104 · Not in the brochure
// ---------------------------------------------------------------------

const Shot104: React.FC = () => {
  const f = useCurrentFrame();
  const n = 104;
  const aB = at(n, "S127:brochure");
  const p = ramp(f, 0, 10);
  return (
    <AbsoluteFill>
      <Navy />
      <div style={{ position: "absolute", left: 960, top: 420, translate: "-50% -50%", rotate: `${-2 + 1 * ramp(f, 0, shotLen(n))}deg`, width: 1240, height: 640, background: "#f7f3ea", boxShadow: "18px 20px 0 rgba(0,0,0,0.45)", display: "flex", opacity: p, scale: String(0.95 + 0.05 * p) }}>
        <div style={{ width: 560, height: "100%", background: "linear-gradient(180deg, #f3b47a 0%, #c7708a 45%, #3a3f6e 100%)", position: "relative", overflow: "hidden" }}>
          <svg width={560} height={640} style={{ position: "absolute", left: 0, top: 0 }}>
            <rect x={240} y={90} width={90} height={560} fill="#7f9bb3" stroke={OUTC} strokeWidth={3} />
            {Array.from({ length: 24 }, (_, i) => (
              <line key={i} x1={240} x2={330} y1={110 + i * 22} y2={110 + i * 22} stroke="#ffd98a" strokeWidth={2} opacity={0.7} />
            ))}
            <rect x={80} y={430} width={120} height={220} fill="#4d6479" />
            <rect x={370} y={380} width={140} height={270} fill="#4d6479" />
          </svg>
        </div>
        <div style={{ flex: 1, padding: "50px 56px", display: "flex", flexDirection: "column" }}>
          <div style={{ ...mono, fontSize: 22, letterSpacing: 6, color: "#a06a3a" }}>NOW SELLING</div>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 72, color: colors.ink, lineHeight: 1.02, marginTop: 10 }}>Live above it all.</div>
          <div style={{ fontFamily: fonts.serif, fontStyle: "italic", fontSize: 32, color: "#5a5248", marginTop: 12 }}>Views · Light · Luxury</div>
          <div style={{ flex: 1, marginTop: 30, border: "4px dashed #b9ae92", display: "flex", alignItems: "center", justifyContent: "center", position: "relative" }}>
            <div style={{ ...mono, fontSize: 22, color: "#b9ae92", letterSpacing: 4, opacity: 1 - ramp(f, aB - 6, aB + 4) }}>(THIS SPACE LEFT BLANK)</div>
            <div style={{ position: "absolute", ...mono, fontSize: 40, letterSpacing: 4, whiteSpace: "nowrap", color: colors.redBright, border: `5px solid ${colors.redBright}`, padding: "6px 20px", rotate: "-6deg", opacity: ramp(f, aB - 4, aB + 4), scale: String(1.4 - 0.4 * ramp(f, aB - 4, aB + 4)) }}>NOT IN THE BROCHURE</div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------------
// 105 · Worst moment: during the work
// ---------------------------------------------------------------------

const Shot105: React.FC = () => {
  const f = useCurrentFrame();
  const n = 105;
  const aW = at(n, "S128:worst");
  const aWork = at(n, "S128:working");
  const segs = [
    { t: "BEFORE", c: "#3d6b4f" },
    { t: "DURING THE WORK", c: colors.redBright },
    { t: "AFTER", c: "#3d6b4f" },
  ];
  const hi = ramp(f, aWork - 6, aWork + 8);
  return (
    <AbsoluteFill>
      <Navy />
      <div style={{ position: "absolute", top: 190, width: "100%", textAlign: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 80, whiteSpace: "nowrap", color: colors.white, letterSpacing: 3, opacity: ramp(f, -2, aW + 6) }}>
        WORST MOMENT FOR A FOUNDATION:
      </div>
      <div style={{ position: "absolute", left: 960, top: 480, translate: "-50% -50%", display: "flex", gap: 14, opacity: ramp(f, aW + 4, aW + 16) }}>
        {segs.map((s, i) => {
          const isD = i === 1;
          return (
            <div key={i} style={{ width: isD ? 640 : 330, height: 150, background: isD ? `rgba(192,57,43,${0.25 + 0.75 * hi})` : "rgba(60,107,79,0.45)", border: `4px solid ${isD ? colors.redBright : "#6fae86"}`, display: "flex", alignItems: "center", justifyContent: "center", ...mono, fontSize: isD ? 50 : 40, letterSpacing: 4, color: colors.white, scale: String(isD ? 1 + 0.08 * hi : 1), zIndex: isD ? 1 : 0 }}>
              {s.t}
            </div>
          );
        })}
      </div>
      <div style={{ position: "absolute", left: 960, top: 610, translate: "-50% 0", ...mono, fontSize: 30, letterSpacing: 4, color: "#ff8a7a", opacity: hi }}>▲ WHEN SOMEBODY IS WORKING ON IT</div>
    </AbsoluteFill>
  );
};

export const CHD: Record<number, React.FC> = {
  84: Shot84,
  85: Shot85,
  86: Shot86,
  87: Shot87,
  88: Shot88,
  89: Shot89,
  90: Shot90,
  91: Shot91,
  92: Shot92,
  93: Shot93,
  94: Shot94,
  95: Shot95,
  96: Shot96,
  97: Shot97,
  98: Shot98,
  99: Shot99,
  100: Shot100,
  101: Shot101,
  102: Shot102,
  103: Shot103,
  104: Shot104,
  105: Shot105,
};
