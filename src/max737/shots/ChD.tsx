import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { shotByNumber } from "../data";
import { REMIND_FROM, remindClicks } from "../remind";
import { camAt, fanAt, GateScene, ON_GROUND, PlaneAt } from "../three/scenes";
import { colors } from "../theme";
import { at, beatAt, ramp, shotLen } from "./common";
import { DateType, TagAt } from "./ChA";
import { Box, C, Checklist, Cutout, FadeIn, FlightLine, GeoMap, GRAY, INKC, mixView, mono, Navy, OUTC, PFD, PilotCap, PLACES, PlaneTop, Pulse, serif, Svg, Town, TraceChart, TrimWheel, VaneDial, VaneIcon, VIEWS, Wrench } from "./kit";

/*
 * Chapter group D: shots 56–71: the reminder, Lion Air's two-month-old MAX, the vane replaced in Bali
 * (calibrated about 21° high), the flight from Bali to Jakarta the evening before, the logbook,
 * and the AOA DISAGREE message that never appeared. No people: pilots are cap icons.
 */

/** 56: like and subscribe (music only; remind.mp3 is placed by Max737Video). */
const Shot56: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + shotByNumber(56).from - REMIND_FROM;
  const d = shotLen(56);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: interpolate(f, [d - 10, d], [1, 0], C) }}>
        <LikeSubscribe g={g} clicks={remindClicks()} title="LIKING THIS VIDEO?" />
      </AbsoluteFill>
    </Navy>
  );
};

/** 57: a red-and-white MAX (no logo) at a gate. */
const Shot57: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-26, 5, 46], target: [1, 2, -4], fov: 38 }, { position: [-20, 4.6, 42], target: [2, 2, -4], fov: 37 }, shotLen(57), f);
  return (
    <FadeIn n={8}>
      <GateScene camera={cam} frame={f}>
        <PlaneAt position={[0, ON_GROUND, 0]} livery="red" fan={fanAt(f) * 0.05} />
      </GateScene>
      <TagAt a={6} text="IN SERVICE: 2017" />
    </FadeIn>
  );
};

/** 58: map of Indonesia; a plane icon at Jakarta. */
const Shot58: React.FC = () => {
  const f = useCurrentFrame();
  const v = mixView(VIEWS.indonesia, { ...VIEWS.indonesia, scale: 62, lon: 111 }, ramp(f, 0, shotLen(58)));
  return (
    <FadeIn n={6}>
      <GeoMap view={v} fills={{ Indonesia: "#4a5a86" }}>
        {(vv) => {
          const [x, y] = [960 + (PLACES.jakarta[0] - vv.lon) * vv.scale, 540 - (PLACES.jakarta[1] - vv.lat) * vv.scale];
          return (
            <>
              <Town v={vv} at={PLACES.jakarta} text="JAKARTA" p={ramp(f, 6, 16)} dy={56} dx={0} anchor="middle" />
              <PlaneTop x={x + 10} y={y - 70} s={0.5} rot={20} color={colors.gold} p={ramp(f, 12, 22)} />
              <text x={960} y={330} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={44} fill={INKC} letterSpacing={10} opacity={ramp(f, 4, 14) * 0.8}>
                INDONESIA
              </text>
            </>
          );
        }}
      </GeoMap>
      <TagAt a={at(58, "S82:lion")} text="LION AIR · 2 MONTHS OLD" />
    </FadeIn>
  );
};

/** 59: the display with SPD and ALT flags; the date. */
const Shot59: React.FC = () => {
  const f = useCurrentFrame();
  const w = at(59, "S83:speed");
  return (
    <Navy>
      <Svg>
        <PFD x={1180} y={620} s={0.92} p={ramp(f, 2, 12)} spd="230" alt="9000" flags={ramp(f, w, w + 6) * (f % 20 < 14 || f > w + 40 ? 1 : 0.4)} />
      </Svg>
      <DateType text="OCT 26, 2018" from={4} />
      <TagAt a={w} text="SPEED AND ALTITUDE FLAGS" y={180} color={colors.amber} />
    </Navy>
  );
};

const BALI_VIEW = { lon: 115.6, lat: -8.4, scale: 300 };

/** 60: Bali; a wrench; the left vane swaps out. */
const Shot60: React.FC = () => {
  const f = useCurrentFrame();
  const v = mixView(VIEWS.indonesia, BALI_VIEW, ramp(f, 0, 50));
  const s = at(60, "S84:replaced");
  const swap = ramp(f, s, s + 30);
  return (
    <FadeIn n={6}>
      <GeoMap view={v}>
        {(vv) => (
          <>
            <Town v={vv} at={PLACES.bali} text="BALI (DENPASAR)" p={ramp(f, 30, 42)} dy={60} dx={0} anchor="middle" />
            <Wrench x={960 + (PLACES.bali[0] - vv.lon) * vv.scale + 90} y={540 - (PLACES.bali[1] - vv.lat) * vv.scale - 110} s={0.7} rot={-30 + 12 * Math.sin(f / 4) * ramp(f, 40, 50)} p={ramp(f, 40, 50)} color={colors.gold} />
          </>
        )}
      </GeoMap>
      <Svg>
        <g opacity={ramp(f, s - 12, s)}>
          <rect x={1300} y={300} width={500} height={420} rx={16} fill="rgba(5,10,22,0.88)" stroke={INKC} strokeWidth={3} />
          <text x={1550} y={350} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} fill={INKC} letterSpacing={3}>LEFT AOA VANE</text>
          <g transform={`translate(${-260 * swap} 0)`} opacity={1 - swap}>
            <VaneIcon x={1550} y={530} s={1.1} deg={10} color={GRAY} />
          </g>
          <g transform={`translate(${260 * (1 - swap)} 0)`} opacity={swap}>
            <VaneIcon x={1550} y={530} s={1.1} deg={10} color={colors.gold} />
          </g>
          <text x={1550} y={680} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={colors.gold} opacity={swap}>REPLACED</text>
        </g>
      </Svg>
      <TagAt a={s} text="BALI · LEFT VANE REPLACED" />
    </FadeIn>
  );
};

/** 61: the replacement vane in a parts box with a repair tag; beat: the calibration set wrong. */
const Shot61: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(61, 0);
  const wrong = ramp(f, b, b + 20);
  return (
    <Navy>
      <Svg>
        <g opacity={ramp(f, 2, 12)}>
          <path d="M 420 520 L 1020 520 L 1020 860 L 420 860 Z" fill="#7a5b36" stroke={OUTC} strokeWidth={6} />
          <path d="M 420 520 L 520 440 L 1120 440 L 1020 520 Z" fill="#9a7446" stroke={OUTC} strokeWidth={6} />
          <path d="M 1020 520 L 1120 440 L 1120 780 L 1020 860 Z" fill="#5e4528" stroke={OUTC} strokeWidth={6} />
          <VaneIcon x={720} y={470} s={1.3} deg={12} color={INKC} />
          <g transform="translate(1100 600) rotate(8)">
            <line x1={-80} y1={-60} x2={0} y2={0} stroke={INKC} strokeWidth={3} />
            <rect x={0} y={-30} width={300} height={130} rx={8} fill={colors.parchment} stroke={OUTC} strokeWidth={4} />
            <text x={150} y={22} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={colors.ink}>REPAIRED</text>
            <text x={150} y={66} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={22} fill={colors.ink} opacity={0.7}>REPAIR SHOP · SPARE</text>
          </g>
        </g>
        <g opacity={ramp(f, b - 8, b)} transform="translate(1500 300)">
          <circle r={130} fill="#0c1326" stroke={INKC} strokeWidth={6} />
          {Array.from({ length: 12 }, (_, i) => (
            <line key={i} x1={0} y1={-118} x2={0} y2={-98} stroke={INKC} strokeWidth={4} transform={`rotate(${i * 30})`} />
          ))}
          <line x1={0} y1={0} x2={0} y2={-108} stroke={colors.ok} strokeWidth={5} strokeDasharray="10 8" />
          <g transform={`rotate(${50 * wrong})`}>
            <line x1={0} y1={0} x2={0} y2={-108} stroke={colors.redBright} strokeWidth={10} strokeLinecap="round" />
          </g>
          <circle r={14} fill={INKC} />
          <text x={0} y={180} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} fill={INKC} letterSpacing={3}>CALIBRATION</text>
        </g>
      </Svg>
      <TagAt a={4} text="A REPAIRED SPARE" />
      <TagAt a={b} text="CALIBRATED WRONG" y={180} red />
    </Navy>
  );
};

/** 62: the vane reads about 21° above the true angle. */
const Shot62: React.FC = () => {
  const f = useCurrentFrame();
  const truth = 4 + Math.sin(f / 18);
  return (
    <Navy>
      <Svg>
        <VaneDial x={960} y={760} r={460} deg={truth + 21 * ramp(f, 4, 26)} truth={truth} red label="LEFT VANE" />
      </Svg>
      <TagAt a={10} text="+21° TOO HIGH" red />
    </Navy>
  );
};

/** 63: the installation test: ticked, but nothing in the values field. */
const Shot63: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Checklist
        title="AFTER INSTALLATION: TEST"
        y={600}
        w={1200}
        size={48}
        p={ramp(f, 2, 12)}
        rows={[
          { text: "NEW VANE INSTALLED", at: 8, mark: "check" },
          { text: "TEST DONE", at: 18, mark: "check" },
          { text: "READING CORRECT?  ______", at: 30, mark: "none", color: GRAY },
        ]}
      />
      <TagAt a={at(63, "S88:didn't")} text="THE TEST DIDN'T CATCH IT" red />
    </Navy>
  );
};

/** The Bali → Jakarta route, the evening before. */
const ROUTE: [number, number][] = [PLACES.bali, [112.0, -7.3], [109.0, -6.4], PLACES.jakarta];
const EVENING = { lon: 110.9, lat: -7.3, scale: 125 };

const RouteMap: React.FC<{ p: number; f: number; children?: React.ReactNode }> = ({ p, f, children }) => (
  <GeoMap view={EVENING} dim={0.35}>
    {(vv) => (
      <>
        <FlightLine id="dps-cgk" v={vv} pts={ROUTE} p={p} color={colors.amber} />
        <Town v={vv} at={PLACES.bali} text="BALI" p={ramp(f, 2, 10)} dy={56} dx={0} anchor="middle" />
        <Town v={vv} at={PLACES.jakarta} text="JAKARTA" p={ramp(f, 2, 10)} dy={-28} dx={0} anchor="middle" />
        {children}
      </>
    )}
  </GeoMap>
);

/** 64: the evening flight from Bali to Jakarta. */
const Shot64: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <FadeIn n={6}>
      <RouteMap p={ramp(f, 6, shotLen(64)) * 0.35} f={f} />
      <TagAt a={4} text="BALI → JAKARTA" sub="THAT EVENING" />
    </FadeIn>
  );
};

/** Repeating MCAS pushes on the flight from Bali, each trimmed back by the crew (shape only). */
const BALI_PULSES: Pulse[] = Array.from({ length: 9 }, (_, i) => [
  { t: 0.08 + i * 0.1, kind: "mcas" as const, len: 0.03, amt: 1 },
  { t: 0.12 + i * 0.1, kind: "pilot" as const, len: 0.03, amt: 1 },
]).flat();

/** 65: the trace: red nose-down pulses repeat. */
const Shot65: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <TraceChart pulses={BALI_PULSES} u={ramp(f, 0, shotLen(65), 0.05, 0.62)} y={600} p={ramp(f, 0, 8)} counter title="STABILIZER TRIM · BALI → JAKARTA" />
      </Svg>
      <TagAt a={6} text="MCAS, AGAIN AND AGAIN" red />
    </Navy>
  );
};

/** 66: the two STAB TRIM CUTOUT switches flip; three cap icons (the third pilot in the jump seat). */
const Shot66: React.FC = () => {
  const f = useCurrentFrame();
  const fl = at(66, "S91:flipped");
  const r = at(66, "S91:riding");
  return (
    <Navy>
      <Svg>
        <Cutout x={1200} y={620} s={0.95} state={ramp(f, fl, fl + 10)} p={ramp(f, fl - 40, fl - 26)} />
        <PilotCap x={260} y={480} s={1.1} p={ramp(f, 4, 12)} />
        <PilotCap x={480} y={480} s={1.1} p={ramp(f, 8, 16)} />
        <PilotCap x={370} y={700} s={0.95} p={ramp(f, r, r + 10)} color={colors.gold} />
        <text x={370} y={790} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={26} fill={colors.gold} letterSpacing={2} opacity={ramp(f, r, r + 10)}>
          THIRD PILOT
        </text>
        <text x={370} y={826} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={24} fill={INKC} opacity={ramp(f, r, r + 10) * 0.7}>
          (JUMP SEAT)
        </text>
      </Svg>
      <TagAt a={at(66, "S91:running")} text="TRIM RUNNING AWAY" />
      <TagAt a={fl} text="STAB TRIM: CUTOUT" y={180} red />
    </Navy>
  );
};

/** 67: trimming by hand; the line reaches Jakarta. */
const Shot67: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(67);
  return (
    <FadeIn n={4}>
      <RouteMap p={0.35 + 0.65 * ramp(f, 0, L - 20)} f={60} />
      <Svg>
        <rect x={1330} y={110} width={480} height={440} rx={16} fill="rgba(5,10,22,0.88)" stroke={INKC} strokeWidth={3} />
        <TrimWheel x={1570} y={310} r={140} rot={f * 4} />
        <text x={1570} y={520} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} fill={INKC} letterSpacing={3}>TRIM BY HAND</text>
      </Svg>
      <TagAt a={4} text="HAND TRIM" />
      <TagAt a={at(67, "S92:landed")} text="LANDED" y={180} color={colors.ok} />
    </FadeIn>
  );
};

/** The logbook page: what was written, and (optionally) what was not. */
const Logbook: React.FC<{ f: number; enter: number; missing: number }> = ({ f, enter, missing }) => (
  <div style={{ position: "absolute", left: 960, top: 620, translate: "-50% -50%", width: 1180, opacity: ramp(f, enter, enter + 10), background: colors.parchment, color: colors.ink, boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84", padding: "30px 50px 40px", rotate: "-1deg" }}>
    <div style={{ ...serif, fontSize: 56, borderBottom: "3px solid #1a1a1a", paddingBottom: 8, marginBottom: 18 }}>Aircraft Technical Log</div>
    {["IAS DISAGREE", "ALT DISAGREE"].map((t, i) => (
      <div key={t} style={{ fontFamily: "Caveat, 'Comic Sans MS', cursive", fontSize: 58, color: "#1f3b8a", borderBottom: "2px solid rgba(26,26,26,0.25)", padding: "2px 10px", opacity: ramp(f, enter + 8 + i * 12, enter + 18 + i * 12) }}>
        {t}
      </div>
    ))}
    {["STICK SHAKER: WHOLE FLIGHT", "TRIM: CUT OUT"].map((t, i) => (
      <div key={t} style={{ ...mono, fontSize: 40, color: colors.redBright, border: `3px dashed ${colors.redBright}`, padding: "10px 16px", marginTop: 18, opacity: ramp(missing, i * 0.4, i * 0.4 + 0.5) * 0.85 }}>
        <span style={{ opacity: 0.55 }}>{t}</span>
      </div>
    ))}
  </div>
);

/** 68: the logbook: speed and altitude written in. */
const Shot68: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Logbook f={f} enter={2} missing={0} />
      <TagAt a={4} text="THE LOGBOOK" />
    </Navy>
  );
};

/** 69: the two missing lines appear, empty and dashed. */
const Shot69: React.FC = () => {
  const f = useCurrentFrame();
  const s = at(69, "S94:stall");
  const t = at(69, "S94:cut");
  return (
    <Navy>
      <Logbook f={f} enter={-40} missing={interpolate(f, [s - 4, s + 10, t - 6, t + 8], [0, 0.45, 0.45, 1], C)} />
      <TagAt a={-20} text="THE LOGBOOK" />
      <TagAt a={s} text="NOT WRITTEN DOWN" y={180} red />
    </Navy>
  );
};

/** 70: the display's message area stays blank; a dashed ghost; beat: a gray X. */
const Shot70: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(70, 0);
  const n = at(70, "S95:never");
  return (
    <Navy>
      <Svg>
        <PFD x={1180} y={620} s={0.92} p={ramp(f, 2, 12)} spd="230" alt="9000" flags={1} ghost={ramp(f, 30, 44)} cross={ramp(f, b, b + 8)} />
      </Svg>
      <TagAt a={n} text="AOA DISAGREE: NEVER APPEARED" red />
    </Navy>
  );
};

/** 71: night hangar: wrenches on the two written items only. */
const Shot71: React.FC = () => {
  const f = useCurrentFrame();
  const items = [
    { x: 500, text: "IAS", fixed: true },
    { x: 960, text: "ALT", fixed: true },
    { x: 1420, text: "AOA VANE", fixed: false },
  ];
  return (
    <Navy>
      <Svg>
        <path d="M 160 900 L 160 420 Q 960 140 1760 420 L 1760 900" fill="none" stroke={GRAY} strokeWidth={6} opacity={ramp(f, 0, 10)} />
        <line x1={120} y1={900} x2={1800} y2={900} stroke={GRAY} strokeWidth={6} />
        {items.map((it, i) => (
          <g key={it.text} opacity={ramp(f, 4 + i * 6, 14 + i * 6)}>
            <Box x={it.x} y={680} w={340} h={130} text={it.text} color={it.fixed ? colors.ok : GRAY} size={46} />
            {it.fixed ? <Wrench x={it.x + 150} y={560} s={0.6} rot={-30 + 14 * Math.sin(f / 3 + i)} color={colors.gold} /> : null}
          </g>
        ))}
        <text x={1420} y={800} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} fill={GRAY} letterSpacing={2} opacity={ramp(f, 30, 40)}>NOT ON THE LIST</text>
      </Svg>
      <TagAt a={4} text="FIXED WHAT WAS WRITTEN DOWN" />
    </Navy>
  );
};

export const CHD: Record<number, React.FC> = {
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
  67: Shot67,
  68: Shot68,
  69: Shot69,
  70: Shot70,
  71: Shot71,
};

