import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Stamp } from "../../aiteam/ui";
import { Bubble, Caption, Doc, Navy, NumberBox, ObcBox, Person, Plot, RocketGlyph, SriBox, Term } from "../parts";
import { colors, fonts } from "../theme";
import { ChapterOpen } from "./kit";
import { at, beatAt, ramp, TopTag } from "./common";

const OUT = "#0c0f18";

/** 55: chapter card. */
const Shot55: React.FC = () => <ChapterOpen title="THE TEST THAT" sub="NEVER HAPPENED" until={9999} />;

/** 56: two flight paths; then sideways-speed bars. */
const Shot56: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(56, 0);
  const out = ramp(f, b + 30, b + 42);
  const bar = ramp(f, b + 36, b + 90);
  return (
    <Navy>
      <TopTag from={4} size={44}>
        ARIANE 4 vs. ARIANE 5
      </TopTag>
      <AbsoluteFill style={{ opacity: 1 - out }}>
        <Plot
          y={560}
          p={ramp(f, 4, b + 26)}
          xLabel="FIRST 60 S"
          yLabel="ALTITUDE"
          series={[
            { color: colors.a4, fn: (t) => 0.55 * t * t + 0.05, label: "ARIANE 4" },
            { color: colors.white, fn: (t) => 0.85 * t * t + 0.05, label: "ARIANE 5" },
          ]}
        />
      </AbsoluteFill>
      {f >= b + 30 ? (
        <AbsoluteFill style={{ opacity: out }}>
          <Caption x={960} y={230} from={b + 34} size={40}>
            SIDEWAYS SPEED, FIRST MINUTE
          </Caption>
          {[
            ["ARIANE 4", colors.a4, 0.22],
            ["ARIANE 5", colors.white, 1],
          ].map(([l, c, v], i) => (
            <React.Fragment key={i}>
              <div style={{ position: "absolute", left: 230, top: 430 + i * 200, fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: c as string }}>{l}</div>
              <div style={{ position: "absolute", left: 500, top: 410 + i * 200, height: 90, width: 1200 * (v as number) * bar, background: c as string, border: `5px solid ${OUT}` }} />
            </React.Fragment>
          ))}
        </AbsoluteFill>
      ) : null}
    </Navy>
  );
};

/** 57: BH races toward 32,767. */
const Shot57: React.FC = () => {
  const f = useCurrentFrame();
  const v = Math.round(ramp(f, 6, 70, 2000, 32767));
  return (
    <Navy>
      <TopTag from={4} size={54} color={colors.gold}>
        BH ↑
      </TopTag>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={260} y={480} width={1400} height={110} fill="#1b2236" stroke="#cfd6e4" strokeWidth={6} />
        <rect x={266} y={486} width={1388 * (v / 32767)} height={98} fill={v > 30000 ? colors.alert : colors.gold} />
        <line x1={1660} y1={420} x2={1660} y2={650} stroke={colors.alert} strokeWidth={8} />
        <text x={1660} y={700} fill={colors.alert} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={40} textAnchor="middle">
          32,767
        </text>
        <text x={266} y={450} fill={colors.white} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={44}>
          BH = {v.toLocaleString("en-US")}
        </text>
      </svg>
    </Navy>
  );
};

/** A test bench: a table with a box under a magnifier. */
const Bench: React.FC<{ x: number; y: number; p?: number }> = ({ x, y, p = 1 }) => (
  <svg width={600} height={420} viewBox="0 0 600 420" style={{ position: "absolute", left: x - 300, top: y - 210, opacity: p }}>
    <rect x={40} y={260} width={520} height={30} fill="#8a6a48" stroke={OUT} strokeWidth={6} />
    <rect x={80} y={290} width={26} height={120} fill="#6b5640" stroke={OUT} strokeWidth={5} />
    <rect x={494} y={290} width={26} height={120} fill="#6b5640" stroke={OUT} strokeWidth={5} />
    <rect x={200} y={150} width={200} height={110} fill="#868e99" stroke={OUT} strokeWidth={6} />
    <circle cx={430} cy={110} r={70} fill="rgba(160,210,255,0.25)" stroke="#cfd6e4" strokeWidth={10} />
    <line x1={480} y1={160} x2={540} y2={220} stroke="#cfd6e4" strokeWidth={16} strokeLinecap="round" />
  </svg>
);

/** 58: could testing have caught it? Yes. */
const Shot58: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(58, 0);
  return (
    <Navy>
      <TopTag from={2} size={44}>
        COULD TESTING HAVE CAUGHT IT?
      </TopTag>
      <Bench x={960} y={560} p={ramp(f, 0, 10)} />
      <div style={{ position: "absolute", left: 1300, top: 380, fontFamily: fonts.serif, fontWeight: 700, fontSize: 200, color: colors.gold, opacity: ramp(f, 6, 14) * (1 - ramp(f, b - 2, b + 4)) }}>?</div>
      <Stamp text="YES" at={b} x={1400} y={600} size={150} rot={-8} color={colors.ok} />
    </Navy>
  );
};

/** 59: requirements without Ariane 5's flight path. */
const Shot59: React.FC = () => {
  const f = useCurrentFrame();
  const miss = at(59, "S79:flight");
  return (
    <Navy>
      <TopTag from={4} size={40}>
        SRI REQUIREMENTS: NO ARIANE 5 TRAJECTORY
      </TopTag>
      <Doc
        y={560}
        w={1150}
        p={ramp(f, 0, 12)}
        title="SRI REQUIREMENTS"
        rows={[
          { text: "ARIANE 4 FLIGHT PATH ....... ✓", at: 10 },
          { text: "ARIANE 4 LIMITS ............ ✓", at: 22 },
          { text: "ARIANE 5 FLIGHT PATH ....... ____", at: miss - 10, mark: "red" },
        ]}
      />
    </Navy>
  );
};

/** 60: old code, empty sheet, a check line that goes nowhere. */
const Shot60: React.FC = () => {
  const f = useCurrentFrame();
  const d = ramp(f, at(60, "S80:checked") - 16, at(60, "S80:checked") + 6);
  return (
    <Navy>
      <TopTag from={4} size={46}>
        NOBODY CHECKED
      </TopTag>
      <Term lines={[{ text: "bh16 := to_int16(bh64)", at: 0 }, { text: "-- no guard", at: 0, color: "#8d97ab" }]} x={520} y={540} w={760} size={40} title="old code" perChar={0.01} />
      <Doc x={1440} y={540} w={600} title="ARIANE 5 DATA" rows={[{ text: "_______", mark: "blank" }, { text: "_______", mark: "blank" }, { text: "_______", mark: "blank" }]} rot={2} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={910} y1={540} x2={910 + 220 * d} y2={540 + 60 * Math.sin(d * 3)} stroke="#cfd6e4" strokeWidth={7} strokeDasharray="14 12" />
      </svg>
      <div style={{ position: "absolute", left: 1130, top: 620, fontFamily: fonts.serif, fontWeight: 700, fontSize: 110, color: colors.gold, opacity: ramp(f, at(60, "S80:checked"), at(60, "S80:checked") + 8) }}>?</div>
    </Navy>
  );
};

/** The full system test rig: a flight simulator feeding the SRI boxes, which feed the flight computer. `model` swaps the boxes for a software model. */
const Rig: React.FC<{ p?: number; model?: number; f: number; dim?: number }> = ({ p = 1, model = 0, f, dim = 0 }) => {
  const flow = (k: number) => ((f * 0.03 + k / 3) % 1) * p;
  return (
    <AbsoluteFill style={{ opacity: 1 - dim * 0.5 }}>
      <div style={{ position: "absolute", left: 330, top: 540, translate: "-50% -50%", width: 400, height: 240, background: "#1b2236", border: `7px solid ${colors.a4}`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 12, opacity: p }}>
        <RocketGlyph kind={5} x={200} y={150} h={110} />
        <div style={{ position: "absolute", bottom: 22, fontFamily: fonts.mono, fontWeight: 600, fontSize: 28, color: colors.a4, letterSpacing: 2 }}>ARIANE 5 FLIGHT SIM</div>
      </div>
      <div style={{ opacity: 1 - model }}>
        <SriBox x={900} y={430} s={0.75} label="SRI 1" p={p} />
        <SriBox x={900} y={680} s={0.75} label="SRI 2" p={p} />
      </div>
      {model > 0 ? (
        <div style={{ position: "absolute", left: 900, top: 560, translate: "-50% -50%", opacity: model, scale: String(0.8 + 0.2 * model) }}>
          <svg width={360} height={260} viewBox="0 0 360 260">
            <rect x={40} y={20} width={280} height={180} rx={12} fill="#2b3344" stroke={OUT} strokeWidth={7} />
            <rect x={62} y={42} width={236} height={136} fill="#0d1a12" />
            <text x={180} y={120} fill={colors.termGreen} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={32} textAnchor="middle">
              SRI MODEL
            </text>
            <path d="M 10 210 L 350 210 L 330 240 L 30 240 Z" fill="#6f7782" stroke={OUT} strokeWidth={6} />
          </svg>
        </div>
      ) : null}
      <ObcBox x={1500} y={560} p={p} s={0.9} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {[
          [530, 540, 740, 540],
          [1060, 540, 1330, 540],
        ].map(([x1, y1, x2, y2], i) => (
          <g key={i} opacity={p}>
            <line x1={x1} y1={y1} x2={x2} y2={y2} stroke="#cfd6e4" strokeWidth={7} />
            <path d={`M ${x2} ${y2} l -24 -14 l 0 28 Z`} fill="#cfd6e4" />
            {[0, 1, 2].map((k) => (
              <circle key={k} cx={x1 + (x2 - x1) * flow(k)} cy={y1} r={10} fill={colors.gold} />
            ))}
          </g>
        ))}
        <path d="M 1500 680 Q 1500 800 900 800 Q 330 800 330 680" fill="none" stroke="#cfd6e4" strokeWidth={6} strokeDasharray="16 12" opacity={p} />
        <text x={915} y={850} fill="#cfd6e4" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} textAnchor="middle" opacity={p}>
          CLOSED LOOP
        </text>
      </svg>
    </AbsoluteFill>
  );
};

/** 61: the full system test, never done. */
const Shot61: React.FC = () => {
  const f = useCurrentFrame();
  const never = at(61, "S81:never");
  return (
    <Navy>
      <TopTag from={4} size={44}>
        FULL SYSTEM TEST
      </TopTag>
      <Rig f={f} p={ramp(f, 6, 26)} dim={ramp(f, never, never + 8)} />
      <Stamp text="NEVER DONE" at={never} x={960} y={540} size={130} rot={-8} color={colors.redBright} />
    </Navy>
  );
};

const PLAN_ROWS = (strike?: number) => [
  { text: "SIMULATED ARIANE 5 FLIGHT", at: 0 },
  { text: "REAL SRI BOXES IN THE LOOP", at: 0, mark: "hl" as const, strikeAt: strike },
  { text: "FLIGHT COMPUTER IN THE LOOP", at: 0 },
];

/** 62: the original plan included the real boxes. */
const Shot62: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <TopTag from={4} size={44}>
        ORIGINAL PLAN: REAL BOXES
      </TopTag>
      <Doc y={560} w={1150} p={ramp(f, 0, 12)} title="SYSTEM TEST PLAN" rows={PLAN_ROWS()} />
    </Navy>
  );
};

/** 63: 1992: the line is crossed out. */
const Shot63: React.FC = () => (
  <Navy>
    <Doc y={560} w={1150} title="SYSTEM TEST PLAN" rows={PLAN_ROWS(8)} />
    <Stamp text="1992" at={4} x={1380} y={320} size={140} rot={8} color={colors.redBright} />
  </Navy>
);

/** 64: the boxes are replaced with a computer model; "fully qualified". */
const Shot64: React.FC = () => {
  const f = useCurrentFrame();
  const q = at(64, "S84:qualified");
  const m = at(64, "S84:model");
  return (
    <Navy>
      <TopTag from={4} size={42}>
        REPLACED WITH A COMPUTER MODEL
      </TopTag>
      <Rig f={f} model={ramp(f, m - 10, m + 6)} />
      <Stamp text="FULLY QUALIFIED" at={q} x={900} y={260} size={60} rot={-6} color={colors.ok} />
    </Navy>
  );
};

/** 65: the one test that would have shown it was the one that assumed there was no problem. */
const Shot65: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(65, "S85:assumed");
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 500, translate: "-50% -50%", width: 1100, padding: "50px 60px", background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", opacity: ramp(f, 0, 12), rotate: "-1deg" }}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: "#5a4a30", letterSpacing: 3 }}>THE ONE TEST THAT WOULD HAVE SHOWN THE BUG</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 72, color: colors.ink, marginTop: 20 }}>Real SRIs + Ariane 5 flight data</div>
      </div>
      <Stamp text="ASSUMED OK" at={a} x={1220} y={680} size={110} rot={-8} color={colors.redBright} />
    </Navy>
  );
};

/** 66: "same part we used last time"; the bubble drifts toward a rocket on the pad. */
const Shot66: React.FC = () => {
  const f = useCurrentFrame();
  const drift = ramp(f, 110, 190);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, opacity: 1 - drift * 0.6 }}>
        <div style={{ position: "absolute", left: 220, top: 700, width: 900, height: 60, background: "#6b5640", border: `5px solid ${OUT}` }} />
        <Person x={330} y={700} s={1.4} color="#5a6a88" />
        <Person x={560} y={700} s={1.4} color="#3f8a6a" />
        <Person x={790} y={700} s={1.4} color="#6b5a88" />
        <Person x={1010} y={700} s={1.4} color="#88705a" />
      </div>
      <div style={{ position: "absolute", left: interpolate(drift, [0, 1], [0, 760]), top: interpolate(drift, [0, 1], [0, -40]), width: 1920, height: 1080, scale: String(1 - 0.25 * drift) }}>
        <Bubble x={640} y={380} p={ramp(f, 6, 16)} size={50} tail="down">
          "SAME PART WE USED LAST TIME"
        </Bubble>
      </div>
      <div style={{ opacity: ramp(f, 100, 130) }}>
        <div style={{ position: "absolute", left: 1450, top: 712, width: 300, height: 40, background: "#9a9488", border: `5px solid ${OUT}` }} />
        <RocketGlyph kind={5} x={1600} y={850} h={480} />
      </div>
    </Navy>
  );
};

export const CH4: Record<number, React.FC> = {
  55: Shot55,
  56: Shot56,
  57: Shot57,
  58: Shot58,
  59: Shot59,
  60: Shot60,
  61: Shot61,
  62: Shot62,
  63: Shot63,
  64: Shot64,
  65: Shot65,
  66: Shot66,
};

export const _u4 = [NumberBox];
