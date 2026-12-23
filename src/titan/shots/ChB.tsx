import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Hull } from "../three/Sub";
import { camAt, Ocean, orbit, Platform, Studio } from "../three/scenes";
import { colors, fonts } from "../theme";
import { PCard } from "./bits";
import { at, beatAt, ramp, shotLen } from "./common";
import { Badge, C, CalStrip, Cap, CheckBox, count, Cover, DepthColumn, DMark, dX, dY, FadeIn, FULL, GOLD, Hdr, HullSide, INK, mono, Navy, OK, OUT, QDoc, RED, Row, serif, Stamp, Svg, T, TagAt, Ticks, WallSection } from "./kit";
import type { DV } from "./kit";

/*
 * Chapters 3–4: shots 22–49 ("Why carbon fiber?", "The first hull, and the first warnings").
 * People are job-title badges with no face and no name. The scale-model failure (shot 34) is a gauge
 * that stops and an outline that turns red: no burst.
 */

const SRC = "NTSB · MIR-25-36";

/** 22: the company card, then the three requirements. */
const Shot22: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(22, 0);
  const rows: [string, string][] = [
    ["5 PEOPLE", "S30:five"],
    ["LIGHT: ALMOST ANY SHIP", "S30:light"],
    ["AFFORDABLE TO RUN", "S30:cheap"],
  ];
  return (
    <Navy>
      <PCard x={480} y={480} w={720} p={ramp(f, 2, 12)} rot={-2} pad="44px 30px">
        <div style={{ ...serif, fontSize: 92, letterSpacing: 6 }}>OCEANGATE</div>
        <div style={{ ...mono, fontSize: 30, letterSpacing: 5, color: "#5a4a30", marginTop: 8 }}>EVERETT, WASHINGTON</div>
      </PCard>
      <Svg>
        {rows.map(([t, cue], i) => {
          const a = at(22, cue);
          return <Row key={i} x={1000} y={360 + i * 120} text={t} kind="check" p={ramp(f, a - 4, a + 6)} mark={ramp(f, a + 4, a + 14)} size={46} />;
        })}
      </Svg>
      <Cap a={4} out={b - 4} text="OCEANGATE WANTED SOMETHING DIFFERENT" />
      <Cap a={b + 2} text="5 PEOPLE · LIGHT · AFFORDABLE" />
    </Navy>
  );
};

/** 23: a dark carbon fiber tube on a turntable. */
const Shot23: React.FC = () => {
  const f = useCurrentFrame();
  const cam = orbit([0, -0.1, 0], 7.6, 1.6, 0.6, 1.2, shotLen(23), f, 34);
  return (
    <FadeIn n={8}>
      <Studio camera={cam} table tableY={-1.0}>
        <Hull />
      </Studio>
      <Cap a={at(23, "S31:carbon")} text="THE CHOICE: CARBON FIBER" />
    </FadeIn>
  );
};

/** 24: the CEO's view, as a former director recalled it. */
const Shot24: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(24, "S32:better");
  return (
    <Navy>
      <QDoc title="Why carbon fiber" sub="THE CEO'S VIEW" quote="“better in compression than tension”" source={`AS RECALLED BY A FORMER DIRECTOR · ${SRC}`} p={ramp(f, 0, 10)} hi={ramp(f, a, a + 24)} size={72} y={480} />
    </Navy>
  );
};

/** A bundle of fibers with pull arrows at both ends. */
const Fibers: React.FC<{ pull: number; frame: number }> = ({ pull, frame }) => (
  <g>
    {Array.from({ length: 9 }, (_, i) => (
      <line key={i} x1={520 - pull * 26} x2={1400 + pull * 26} y1={430 + i * 15} y2={430 + i * 15} stroke={i % 2 ? "#5a6475" : "#2c313a"} strokeWidth={11} strokeLinecap="round" />
    ))}
    <rect x={510 - pull * 26} y={418} width={900 + pull * 52} height={144} fill="none" stroke={INK} strokeWidth={4} rx={8} />
    {[-1, 1].map((s) => {
      const x0 = 960 + s * (470 + pull * 26);
      const len = 90 + 150 * pull + 6 * Math.sin(frame / 6);
      return (
        <g key={s} opacity={Math.min(1, pull * 3 + 0.25)}>
          <line x1={x0} x2={x0 + s * len} y1={490} y2={490} stroke={GOLD} strokeWidth={16} strokeLinecap="round" />
          <path d={`M ${x0 + s * (len + 44)} 490 L ${x0 + s * len} 456 L ${x0 + s * len} 524 Z`} fill={GOLD} />
        </g>
      );
    })}
  </g>
);

/** 25: the engineering problem: carbon fiber is famous in tension. */
const Shot25: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(25, "S34:famous");
  const b = beatAt(25, 0);
  const pull = ramp(f, a, a + 30) * 0.4 + ramp(f, b, b + 24) * 0.6;
  return (
    <Navy>
      <Svg>
        <Fibers pull={pull} frame={f} />
        <T x={520} y={690} size={30} anchor="start">
          STRENGTH IN TENSION
        </T>
        <rect x={520} y={710} width={880} height={44} fill="#0c1530" stroke={INK} strokeWidth={4} />
        <rect x={524} y={714} width={872 * (0.25 * ramp(f, a, a + 20) + 0.7 * ramp(f, b, b + 30))} height={36} fill={OK} />
      </Svg>
      <Cap a={a} out={b - 4} text="CARBON FIBER: FAMOUS IN TENSION" />
      <Cap a={b + 2} text="PULL: VERY STRONG" />
      <Hdr text="THE ENGINEERING PROBLEM" until={at(25, "S34") - 2} size={96} />
    </Navy>
  );
};

/** 26: race cars and fishing rods. */
const Shot26: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(26, "S36:race");
  const b = at(26, "S36:fishing");
  return (
    <Navy>
      <Svg>
        <g opacity={ramp(f, a - 4, a + 6)} transform="translate(520 520)" stroke={INK} strokeWidth={6} strokeLinejoin="round" fill="#22335c">
          <path d="M -330 30 L -310 -20 L -250 -26 L -120 -34 L -60 -80 L 60 -80 L 100 -34 L 250 -20 L 330 4 L 330 30 Z" />
          <path d="M -340 -70 L -250 -70 L -250 -26 L -310 -20 Z" />
          <path d="M -40 -72 L 44 -72 L 70 -38 L -70 -38 Z" fill="#0a0d12" />
          <circle cx={-210} cy={36} r={56} fill="#14161c" />
          <circle cx={220} cy={36} r={56} fill="#14161c" />
          <circle cx={-210} cy={36} r={20} fill="#9aa3ad" />
          <circle cx={220} cy={36} r={20} fill="#9aa3ad" />
        </g>
        <g opacity={ramp(f, b - 4, b + 6)} stroke={INK} strokeLinecap="round" fill="none">
          <path d="M 1130 700 Q 1380 520 1760 300" strokeWidth={9} />
          <path d="M 1130 700 L 1070 742" stroke={GOLD} strokeWidth={20} />
          <circle cx={1180} cy={690} r={26} fill="#22335c" strokeWidth={6} />
          <path d="M 1760 300 Q 1770 500 1700 640" strokeWidth={3} opacity={0.7} />
          <path d="M 1700 640 q -12 26 10 30" stroke={GOLD} strokeWidth={5} />
        </g>
        <g opacity={ramp(f, a - 2, a + 8)}>
          <T x={520} y={690} size={36}>
            RACE CARS
          </T>
        </g>
        <g opacity={ramp(f, b - 2, b + 8)}>
          <T x={1420} y={800} size={36}>
            FISHING RODS
          </T>
        </g>
      </Svg>
      <Cap a={4} text="RACE CARS · FISHING RODS" />
    </Navy>
  );
};

/** 27: squeezed from outside, a thick layered wall can separate and buckle (diagram only). */
const Shot27: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(27, "S37:separate");
  const b = at(27, "S37:buckle");
  return (
    <Navy>
      <Svg>
        <WallSection y={300} squeeze={ramp(f, 6, 24)} frame={f} gaps={[{ joint: 2, open: 0.8 * ramp(f, a, a + 26) }]} bow={0.7 * ramp(f, b, b + 24)} />
      </Svg>
      <Cap a={at(27, "S37:squeeze") + 2} text="SQUEEZE: LAYERS CAN SEPARATE AND BUCKLE" />
      <TagAt a={6} x={80} y={840} text="A THICK CARBON FIBER WALL, IN CROSS-SECTION" size={30} color={INK} />
    </Navy>
  );
};

/** 28: the cylinder, then a titanium ring glued onto each end. */
const Shot28: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(28, "S38:titanium");
  const ring = 1.3 * (1 - ramp(f, a, a + 34));
  const cam = orbit([0, 0, 0], 9.6, 1.9, 0.55, 0.95, shotLen(28), f, 34);
  return (
    <FadeIn n={8}>
      <Studio camera={cam}>
        <Hull ringOff={f < a - 6 ? undefined : ring} glue={interpolate(f, [a + 34, a + 44, a + 70], [0, 1, 0.5], C)} />
      </Studio>
      <Cap a={at(28, "S38:carbon")} text="CARBON FIBER CYLINDER · 5 IN THICK" sub={f > a + 30 ? "TITANIUM RINGS GLUED ON" : undefined} />
    </FadeIn>
  );
};

/** 29: a dome on each ring, 18 bolts; then around to the window. */
const Shot29: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(29);
  const b = beatAt(29, 0);
  const d = at(29, "S39:dome");
  const e = at(29, "S39:eighteen");
  const t = ramp(f, b - 20, b + 26);
  const az = 0.95 - 0.75 * t;
  const cam = orbit([0.5 * t, 0, 0], 9.6 - 2.2 * t, 1.6 - 0.9 * t, az, az - 0.06, L, f, 34);
  const n = count(f, e, e + 30, 18);
  return (
    <AbsoluteFill>
      <Studio camera={cam}>
        <Hull ringOff={0} domeOff={1.4 * (1 - ramp(f, d - 10, d + 22))} bolts={f < e ? 0 : n} ghosts boltGlow={interpolate(f, [e, e + 30, e + 50], [0, 1, 0], C)} />
      </Studio>
      <Cap a={d} out={b - 4} text={`TITANIUM DOMES · ${f < e ? "" : n + " "}BOLTS`} />
      <Cap a={b + 2} text="ONE WINDOW" />
    </AbsoluteFill>
  );
};

const COL: DV = { ...FULL, x: 560, w: 400 };
/** A small certificate icon. */
const Cert: React.FC<{ x: number; y: number; p: number }> = ({ x, y, p }) => (
  <g opacity={p} transform={`translate(${x} ${y})`}>
    <rect x={-70} y={-50} width={140} height={100} fill={colors.parchment} stroke={OUT} strokeWidth={4} />
    <rect x={-50} y={-32} width={100} height={8} fill="#5a4a30" />
    <rect x={-50} y={-14} width={76} height={8} fill="rgba(26,26,26,0.35)" />
    <rect x={-50} y={4} width={90} height={8} fill="rgba(26,26,26,0.35)" />
    <circle cx={36} cy={30} r={15} fill={colors.redBright} stroke={OUT} strokeWidth={3} />
  </g>
);

/** 30–31: the window was certified to 1,000 m; the Titanic is at nearly 4,000. */
const Window: React.FC<{ stage: 0 | 1 }> = ({ stage }) => {
  const f = useCurrentFrame();
  const a = stage === 0 ? at(30, "S41:one") : 0;
  const t = stage === 1 ? ramp(f, 2, 22) : 0;
  const x = dX(COL, 1) + 150;
  return (
    <Navy>
      <Svg>
        <DepthColumn v={COL} id="win" titanic={0.35 + 0.65 * t}>
          <DMark v={COL} m={1000} label="WINDOW CERTIFIED" sub="1,000 m" p={ramp(f, a, a + 10)} dy={-4} />
          <Cert x={dX(COL, 1) + 560} y={dY(COL, 1000) + 6} p={ramp(f, a + 6, a + 16)} />
          <DMark v={COL} m={3840} label="TITANIC" sub="3,840 m" p={t} color={RED} dy={-40} />
          <g opacity={ramp(f, 14, 30) * (stage === 1 ? 1 : 0)} stroke={RED} strokeWidth={6} fill="none">
            <path d={`M ${x - 20} ${dY(COL, 1000) + 60} L ${x} ${dY(COL, 1000) + 60} L ${x} ${dY(COL, 3840) - 70} L ${x - 20} ${dY(COL, 3840) - 70}`} />
          </g>
          <g opacity={ramp(f, 22, 34) * (stage === 1 ? 1 : 0)}>
            <T x={x + 24} y={(dY(COL, 1000) + dY(COL, 3840)) / 2 + 10} size={40} color={RED} anchor="start">
              NEARLY 4× DEEPER
            </T>
          </g>
        </DepthColumn>
      </Svg>
      {stage === 0 ? <TagAt a={a} x={1040} y={70} text="WINDOW CERTIFIED TO 1,000 m" /> : <TagAt a={0} x={1040} y={70} text="TITANIC: NEARLY 4,000 m" red />}
    </Navy>
  );
};

const GOALS = ["6,000 m", "SAFETY FACTOR 2.25", "10,000 DIVES"];
/** The design-goal card. `pin` 0..1 lifts the safety-factor line out and pins it to the top-right corner. */
export const GoalCard: React.FC<{ p: number[]; pin?: number; circle?: number }> = ({ p, pin = 0, circle = 0 }) => (
  <>
    <div style={{ position: "absolute", left: 960, top: 500, width: 1000, translate: "-50% -50%", rotate: "-1deg", background: colors.parchment, color: colors.ink, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "34px 60px 44px", boxSizing: "border-box", opacity: 1 - 0.75 * pin }}>
      <div style={{ ...mono, fontSize: 30, letterSpacing: 6, color: "#5a4a30", borderBottom: "3px solid #1a1a1a", paddingBottom: 10 }}>DESIGN GOAL</div>
      {GOALS.map((g, i) => (
        <div key={i} style={{ ...serif, fontSize: 84, lineHeight: 1.25, opacity: p[i] * (i === 1 ? 1 - pin : 1), translate: `${(1 - p[i]) * -30}px 0px`, whiteSpace: "nowrap" }}>
          {g}
        </div>
      ))}
    </div>
    {pin > 0.001 || circle > 0.001 ? <Pinned t={pin} circle={circle} /> : null}
  </>
);
/** The SAFETY FACTOR 2.25 tag: t = 0 on the goal card's middle line, t = 1 pinned in the top-right corner. */
export const Pinned: React.FC<{ t: number; circle?: number; p?: number }> = ({ t, circle = 0, p = 1 }) => {
  const x = 960 + (1560 - 960) * t;
  const y = 522 + (90 - 522) * t;
  const s = 1 - 0.52 * t;
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", scale: String(s), rotate: `${-1 + 4 * t}deg`, opacity: p }}>
      <div style={{ ...serif, fontSize: 84, color: colors.ink, background: colors.parchment, padding: "4px 30px", whiteSpace: "nowrap", border: t > 0.3 ? `3px solid ${OUT}` : "3px solid transparent", boxShadow: t > 0.3 ? "10px 12px 0 rgba(0,0,0,0.45)" : undefined }}>SAFETY FACTOR 2.25</div>
      <svg width={900} height={220} style={{ position: "absolute", left: -60, top: -50, overflow: "visible" }}>
        <ellipse cx={450} cy={105} rx={440} ry={84} fill="none" stroke={colors.redBright} strokeWidth={8} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - circle} opacity={1 - t} />
        <g opacity={ramp(t, 0.7, 1)}>
          <circle cx={450} cy={48} r={20} fill={colors.redBright} stroke={OUT} strokeWidth={4} />
          <circle cx={444} cy={42} r={6} fill="#ffb3aa" />
        </g>
      </svg>
    </div>
  );
};

/** 32: the design goal. */
const Shot32: React.FC = () => {
  const f = useCurrentFrame();
  const c = ["S43:six", "S43:safety", "S43:ten"].map((q) => at(32, q));
  return (
    <Navy>
      <GoalCard p={c.map((a) => ramp(f, a - 2, a + 8))} />
      <Cap a={4} text="THE DESIGN GOAL" />
    </Navy>
  );
};

/** 33: hold on to that safety factor: circled, then pinned to the corner. */
const Shot33: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(33, "S45");
  return (
    <Navy>
      <GoalCard p={[1, 1, 1]} circle={ramp(f, 4, 24)} pin={ramp(f, a - 4, a + 20)} />
    </Navy>
  );
};

/** 34: 2016: a one-third scale model fails in a pressure test at about 4,200 m. */
const Shot34: React.FC = () => {
  const f = useCurrentFrame();
  const y16 = at(34, "S47:2016");
  const a = at(34, "S47:pressure");
  const e = at(34, "S47:forty-two");
  const m = interpolate(f, [a, e + 14], [0, 4200], C);
  const red = ramp(f, e + 14, e + 22);
  return (
    <Navy>
      <Svg opacity={ramp(f, y16 - 8, y16 + 4)}>
        {/* test chamber */}
        <rect x={300} y={300} width={760} height={420} rx={210} fill="#12305a" stroke={INK} strokeWidth={8} />
        <rect x={1052} y={440} width={46} height={140} fill="#3a4050" stroke={INK} strokeWidth={6} />
        <T x={680} y={270} size={30}>
          PRESSURE-TEST CHAMBER
        </T>
        <HullSide x={680} y={510} s={1.0} red={red} fill={red > 0.5 ? "#3a1a1a" : "#262a32"} />
        <T x={680} y={770} size={30} color={GOLD}>
          ⅓-SCALE MODEL
        </T>
        {/* depth gauge */}
        <rect x={1300} y={300} width={80} height={420} fill="#0c1530" stroke={INK} strokeWidth={5} />
        <rect x={1306} y={306} width={68} height={(408 * m) / 5000} fill={red > 0.5 ? RED : "#63c3ff"} />
        {[0, 1000, 2000, 3000, 4000, 5000].map((k) => (
          <g key={k}>
            <line x1={1380} x2={1400} y1={306 + (408 * k) / 5000} y2={306 + (408 * k) / 5000} stroke={INK} strokeWidth={4} />
            <T x={1414} y={316 + (408 * k) / 5000} size={24} anchor="start" opacity={0.8}>
              {k.toLocaleString("en-US")} m
            </T>
          </g>
        ))}
        <T x={1340} y={270} size={30}>
          TEST DEPTH
        </T>
        <text x={1340} y={800} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={64} fill={red > 0.5 ? RED : INK}>
          {(Math.round(m / 100) * 100).toLocaleString("en-US")} m
        </text>
      </Svg>
      <Cap a={y16} text="2016 · ⅓-SCALE MODEL FAILS AT ~4,200 m" />
      <Hdr text="THE WARNINGS START EARLY" until={at(34, "S47") - 2} size={96} />
    </Navy>
  );
};

/** 35: delamination: a separation between the layers. */
const Shot35: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(35, "S48:delamination");
  const g = ramp(f, a, a + 30);
  return (
    <Navy>
      <Svg>
        <WallSection y={300} gaps={[{ joint: 3, open: 0.9 * g, at: 0.45 }]} />
        <g opacity={ramp(f, a + 20, a + 32)}>
          <path d="M 800 860 L 870 640" stroke={GOLD} strokeWidth={6} fill="none" />
          <T x={800} y={900} size={36} color={GOLD}>
            A GAP BETWEEN TWO LAYERS
          </T>
        </g>
      </Svg>
      <Cap a={a} text="DELAMINATION = LAYERS SEPARATING" />
    </Navy>
  );
};

/** 36: January 2018: the director of marine operations inspects the first full-size hull. */
const Shot36: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(36, "S49:director");
  const b = at(36, "S49:inspected");
  return (
    <Navy>
      <Svg>
        <HullSide x={1300} y={520} s={1.7} p={ramp(f, b - 20, b)} domes={false} />
        <g opacity={ramp(f, b, b + 12)}>
          <T x={1300} y={760} size={34} color={GOLD}>
            HULL No. 1 · FULL SIZE
          </T>
        </g>
      </Svg>
      <Badge x={520} y={500} title={"DIRECTOR OF\nMARINE OPERATIONS"} p={ramp(f, a - 6, a + 6)} />
      <Cap a={at(36, "S49:january")} text="JANUARY 2018 · INSPECTION OF HULL No. 1" />
    </Navy>
  );
};

/** 37: his written report. */
const Shot37: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(37, "S50:very");
  return (
    <Navy>
      <QDoc title="Quality control inspection report" sub="JANUARY 2018" quote="“very visible signs of delamination and porosity”" source={`DIRECTOR OF MARINE OPERATIONS · QUOTED IN ${SRC}`} p={ramp(f, 0, 10)} hi={ramp(f, a, a + 60)} size={64} y={480} />
    </Navy>
  );
};

/** 38: four days after a recorded meeting, he was fired. */
const Shot38: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(38, "S51:fired");
  const out = ramp(f, a, a + 22);
  return (
    <Navy>
      <Svg>
        <CalStrip
          x={960}
          y={380}
          days={[19, 20, 21, 22, 23].map((d, i) => ({ top: "JAN 2018", n: String(d), color: i === 0 ? "#a57a1c" : i === 4 ? (f >= a ? colors.redBright : "#5a4a30") : "#5a4a30", note: i === 0 ? "MEETING" : i === 4 && f >= a ? "FIRED" : undefined }))}
          p={ramp(f, 0, 8)}
          w={210}
        />
      </Svg>
      <Badge x={960 + out * 1500} y={740} title={"DIRECTOR OF\nMARINE OPERATIONS"} s={0.62} rot={-3 + out * 14} dim={out} />
      <Cap a={a} text="4 DAYS LATER: FIRED" red />
    </Navy>
  );
};

/** 39: the cut-off ends "like Swiss cheese". */
const Shot39: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(39, "S52:swiss");
  return (
    <Navy>
      <Svg>
        <WallSection y={320} w={900} x={960} voids={ramp(f, 10, 50)} pores={ramp(f, 20, 60)} labels={0} />
        <T x={960} y={290} size={30} opacity={ramp(f, 4, 14)}>
          A CUT-OFF END OF THE CYLINDER, IN CROSS-SECTION (DIAGRAM)
        </T>
      </Svg>
      <Cap a={a} text="“LIKE SWISS CHEESE”" sub="TO A FEDERAL INVESTIGATOR" size={52} />
    </Navy>
  );
};

/** The industry letter (a parchment page). */
const Letter: React.FC<{ sig: number; children?: React.ReactNode; p?: number }> = ({ sig, children, p = 1 }) => (
  <div style={{ position: "absolute", left: 960, top: 520, width: 1100, height: 720, translate: "-50% -50%", rotate: "-0.6deg", opacity: p, background: colors.parchment, color: colors.ink, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "40px 60px", boxSizing: "border-box" }}>
    <div style={{ display: "flex", justifyContent: "space-between", borderBottom: "3px solid #1a1a1a", paddingBottom: 10 }}>
      <div style={{ ...serif, fontSize: 40 }}>Letter to OceanGate&rsquo;s CEO</div>
      <div style={{ ...mono, fontSize: 22, letterSpacing: 3, color: "#5a4a30" }}>FEBRUARY 2018</div>
    </div>
    {children}
    <div style={{ position: "absolute", left: 60, right: 60, bottom: 40, display: "grid", gridTemplateColumns: "repeat(6, 1fr)", gap: "22px 26px" }}>
      {Array.from({ length: 36 }, (_, i) => (
        <div key={i} style={{ height: 30, borderBottom: "2px solid rgba(26,26,26,0.5)", position: "relative" }}>
          <svg width={150} height={30} style={{ position: "absolute", left: 0, top: 0, opacity: i / 36 < sig ? 1 : 0 }}>
            <path d={`M 4 22 q 10 -${14 + (i % 5) * 3} 22 -4 t ${18 + (i % 3) * 6} -6 t ${22 + (i % 4) * 5} 4 t 30 -8`} fill="none" stroke="#1d3a8a" strokeWidth={3} strokeLinecap="round" />
          </svg>
        </div>
      ))}
    </div>
  </div>
);
const bars = (n: number, k = 0) => Array.from({ length: n }, (_, i) => <div key={i} style={{ height: 13, margin: "17px 0", background: "rgba(26,26,26,0.2)", width: `${72 + (((i + k) * 37) % 26)}%` }} />);

/** 40: dozens from the industry sign a letter: "unanimous concern". */
const Shot40: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(40, "S53:dozens");
  const b = at(40, "S53:unanimous");
  return (
    <Navy>
      <Letter sig={ramp(f, a, b)} p={ramp(f, 0, 10)}>
        <div style={{ marginTop: 16 }}>{bars(2)}</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontStyle: "italic", fontSize: 64, margin: "6px 0" }}>
          <span style={{ backgroundImage: "linear-gradient(rgba(242,194,48,0.78), rgba(242,194,48,0.78))", backgroundRepeat: "no-repeat", backgroundSize: `${ramp(f, b, b + 20) * 100}% 100%`, padding: "2px 8px" }}>“unanimous concern”</span>
        </div>
        {bars(3, 3)}
      </Letter>
      <Cap a={4} text="FEBRUARY 2018 · “UNANIMOUS CONCERN”" y={40} />
    </Navy>
  );
};

/** 41: the letter's key line. */
const Shot41: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(41, "S54:experimental");
  return (
    <Navy>
      <QDoc
        title="Letter to OceanGate’s CEO"
        sub="FEBRUARY 2018"
        quote="“the current ‘experimental’ approach adopted by OceanGate could result in negative outcomes (from minor to catastrophic)”"
        source={`FROM DOZENS IN THE SUBMERSIBLE INDUSTRY · QUOTED IN ${SRC}`}
        p={1}
        hi={ramp(f, a, at(41, "S54:catastrophic") + 10)}
        size={52}
        y={480}
        before={1}
        after={1}
      />
    </Navy>
  );
};

/** 42: classing was "too expensive" and "not doable". */
const Shot42: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(42, "S55:too");
  const b = at(42, "S55:not");
  const r = at(42, "S55:rule");
  return (
    <Navy>
      <Cover x={520} y={520} top="CLASSIFICATION" title={"RULES FOR\nSUBMERSIBLES"} sub="CHECKED BY AN OUTSIDE BODY" p={ramp(f, r - 14, r)} />
      <div style={{ position: "absolute", left: 680, top: 250, rotate: "12deg", opacity: ramp(f, a - 4, a + 6), background: "#f4efe2", border: `4px solid ${OUT}`, padding: "6px 26px", ...mono, fontSize: 56, color: colors.redBright, boxShadow: "8px 10px 0 rgba(0,0,0,0.45)" }}>$$$</div>
      <Svg>
        <CheckBox x={1010} y={420} s={1.5} kind="cross" mark={ramp(f, a + 4, a + 18)} p={ramp(f, 6, 16)} />
        <CheckBox x={1010} y={600} s={1.5} kind="cross" mark={ramp(f, b + 4, b + 18)} p={ramp(f, 6, 16)} />
        <g opacity={ramp(f, a, a + 8)}>
          <T x={1080} y={438} size={56} anchor="start" color={GOLD}>
            “TOO EXPENSIVE”
          </T>
        </g>
        <g opacity={ramp(f, b, b + 8)}>
          <T x={1080} y={618} size={56} anchor="start" color={GOLD}>
            “NOT DOABLE”
          </T>
        </g>
        <T x={1010} y={720} size={22} anchor="start" opacity={0.8 * ramp(f, a, a + 8)}>
          THE CEO ON CLASSING, PER ONE SIGNER OF THE LETTER
        </T>
      </Svg>
      <Cap a={4} text="CLASSING = CHECKED AGAINST A RULE BOOK" />
    </Navy>
  );
};

/** 43: the first hull went diving anyway: lowered into calm tropical water. 49 dives. */
const Shot43: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(43);
  const b = beatAt(43, 0);
  const cam = camAt({ position: [22, 6, 30], target: [0, 1.6, 0], fov: 34 }, { position: [19, 5, 28], target: [0, 1, 0], fov: 34 }, L, f);
  return (
    <FadeIn n={8}>
      <Ocean mood="tropic" camera={cam} frame={f}>
        <Platform frame={f} sink={interpolate(f, [10, L], [0, 1.5], C)} amp={0.12} />
      </Ocean>
      <Cap a={4} text="HULL No. 1 WENT DIVING ANYWAY" />
      <TagAt a={b} x={80} y={170} size={72} text={`${count(f, b, b + 24, 49)} DIVES`} />
    </FadeIn>
  );
};

/** 44: 2019: cracking sounds. */
const Shot44: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(44, "S58:cracking");
  return (
    <Navy>
      <Svg>
        <HullSide x={960} y={520} s={2.2} />
        {[0, 1, 2, 3, 4].map((i) => {
          const s = a + i * 9;
          return <Ticks key={i} x={760 + ((i * 2) % 5) * 100} y={390 + (i % 2) * 230} p={interpolate(f, [s, s + 26], [0, 1], C)} s={1.5} />;
        })}
      </Svg>
      <Cap a={4} text="2019 · CRACKING SOUNDS" />
    </Navy>
  );
};

/** 45: a hairline crack. */
const Shot45: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(45, "S59:hairline");
  return (
    <Navy>
      <Svg>
        <HullSide x={960} y={520} s={2.2} />
        <path d="M 1010 420 l 14 34 l -10 30 l 16 40 l -8 36" fill="none" stroke={GOLD} strokeWidth={4} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, a - 10, a + 8)} />
        <g opacity={ramp(f, a, a + 10)} fill="none" stroke={INK} strokeWidth={10} strokeLinecap="round">
          <circle cx={1020} cy={490} r={120} fill="rgba(140,200,255,0.1)" />
          <line x1={1105} y1={575} x2={1220} y2={690} strokeWidth={22} />
        </g>
      </Svg>
      <Cap a={a} text="A HAIRLINE CRACK" />
    </Navy>
  );
};

/** 46: the director of engineering: the hull was "done". */
const Shot46: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(46, "S60:done");
  return (
    <Navy>
      <Badge x={600} y={500} title={"DIRECTOR OF\nENGINEERING"} p={ramp(f, 2, 12)} />
      <div style={{ position: "absolute", left: 1330, top: 480, translate: "-50% -50%", opacity: ramp(f, a - 2, a + 6), ...serif, fontStyle: "italic", fontSize: 200, color: colors.white }}>“done”</div>
      <Svg opacity={ramp(f, a + 4, a + 14)}>
        <T x={1330} y={640} size={28} opacity={0.85}>
          HIS WORD FOR THE HULL · {SRC}
        </T>
      </Svg>
    </Navy>
  );
};

/** 47: he would not sign off on the 2019 Titanic trip; he was let go shortly after. */
const Shot47: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(47, 0);
  const out = ramp(f, b, b + 22);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 1180, top: 500, width: 880, translate: "-50% -50%", rotate: "1deg", opacity: ramp(f, 0, 10), background: colors.parchment, color: colors.ink, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "36px 54px 46px", boxSizing: "border-box" }}>
        <div style={{ ...serif, fontSize: 52, borderBottom: "3px solid #1a1a1a", paddingBottom: 8 }}>2019 Titanic expedition</div>
        <div style={{ ...mono, fontSize: 26, letterSpacing: 4, color: "#5a4a30", marginTop: 22 }}>HULL CLEARED TO DIVE</div>
        <div style={{ ...mono, fontSize: 24, letterSpacing: 3, color: "#5a4a30", marginTop: 54 }}>SIGNED, DIRECTOR OF ENGINEERING:</div>
        <div style={{ height: 90, borderBottom: "4px solid #1a1a1a", position: "relative" }}>
          <div style={{ position: "absolute", left: 0, bottom: 10, ...mono, fontSize: 44, color: colors.redBright }}>✕</div>
        </div>
      </div>
      <Badge x={420 - out * 1300} y={520} s={0.8} title={"DIRECTOR OF\nENGINEERING"} rot={-3 - out * 14} dim={out} />
      <Cap a={4} out={b - 4} text="NO SIGN-OFF FOR THE 2019 TITANIC TRIP" />
      <Cap a={b + 2} text="LET GO SHORTLY AFTER" red />
    </Navy>
  );
};

/** 48: the trip was canceled and the first hull scrapped. */
const Shot48: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(48, "S63:canceled");
  const b = at(48, "S63:scrapped");
  return (
    <Navy>
      <PCard x={520} y={480} w={560} p={ramp(f, 0, 8)} rot={-2} pad="30px 30px 44px">
        <div style={{ ...mono, fontSize: 28, letterSpacing: 5, color: "#5a4a30" }}>TITANIC EXPEDITION</div>
        <div style={{ ...serif, fontSize: 190, lineHeight: 1.1 }}>2019</div>
      </PCard>
      <Svg>
        <HullSide x={1370} y={470} s={1.5} p={ramp(f, 0, 8)} />
        <T x={1370} y={690} size={32} color={GOLD}>
          HULL No. 1
        </T>
      </Svg>
      <Stamp text="CANCELED" at={a} x={520} y={500} size={84} rot={-10} color={colors.redBright} />
      <Stamp text="SCRAPPED" at={b} x={1370} y={470} size={84} rot={-8} color={colors.redBright} />
    </Navy>
  );
};

/** 49: that part of the system worked. Once. */
const Shot49: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(49, "S64:worked");
  const b = at(49, "S65");
  return (
    <Navy>
      <Svg>
        <rect x={420} y={390} width={760} height={200} rx={16} fill="#121a33" stroke={INK} strokeWidth={6} />
        <T x={800} y={480} size={44}>
          AN ENGINEER SAYS STOP
        </T>
        <T x={800} y={540} size={34} color={GOLD}>
          → THE HULL IS RETIRED
        </T>
        <g transform="translate(1290 490)" fill="none" strokeLinecap="round" strokeLinejoin="round">
          <circle r={80} fill="#0c1530" stroke={OK} strokeWidth={8} opacity={ramp(f, a - 4, a + 4)} />
          <path d="M -40 0 L -12 30 L 44 -34" stroke={OK} strokeWidth={18} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, a, a + 12)} />
        </g>
        <text x={1420} y={540} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={150} fill={RED} opacity={ramp(f, b - 2, b + 4)}>
          ×1
        </text>
      </Svg>
      <Cap a={a} text={f >= b ? "THAT PART WORKED. ONCE." : "THAT PART WORKED."} />
    </Navy>
  );
};

export const CHB: Record<number, React.FC> = {
  22: Shot22,
  23: Shot23,
  24: Shot24,
  25: Shot25,
  26: Shot26,
  27: Shot27,
  28: Shot28,
  29: Shot29,
  30: () => <Window stage={0} />,
  31: () => <Window stage={1} />,
  32: Shot32,
  33: Shot33,
  34: Shot34,
  35: Shot35,
  36: Shot36,
  37: Shot37,
  38: Shot38,
  39: Shot39,
  40: Shot40,
  41: Shot41,
  42: Shot42,
  43: Shot43,
  44: Shot44,
  45: Shot45,
  46: Shot46,
  47: Shot47,
  48: Shot48,
  49: Shot49,
};
