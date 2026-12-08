import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { project } from "../map";
import { ALL_LIT, Car, ControlRoom, FreqReadout, Kitchen, Street } from "../scenes";
import { colors, fonts } from "../theme";
import { ClockBox, clamp, GridBackground, lerp, SlowZoom, useEnter } from "../ui";
import { at, BalanceScale, BatteryIcon, HouseIcon, PlantIcon, PowerLine, settle, shotLen, Tag, USMap, weights } from "./common";

const ease = Easing.inOut(Easing.cubic);
const ramp = (f: number, a: number, b: number, from = 0, to = 1, easing = ease) =>
  interpolate(f, [a, b], [from, to], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing });

/** Weather map: the arctic air mass slides south over three days. */
export const AirMass: React.FC<{ f: number; d: number }> = ({ f, d }) => {
  const t = ramp(f, 4, d - 8, 0, 1, Easing.inOut(Easing.quad));
  const day = 1 + Math.min(2, Math.floor(t * 3));
  const [cx, cy] = project(-95, lerp(49, 38, t));
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        <USMap>
          <defs>
            <radialGradient id="airmass">
              <stop offset="0" stopColor={colors.ice} stopOpacity="0.75" />
              <stop offset="0.7" stopColor={colors.ice} stopOpacity="0.35" />
              <stop offset="1" stopColor={colors.ice} stopOpacity="0" />
            </radialGradient>
          </defs>
          <ellipse cx={cx} cy={cy} rx={lerp(520, 700, t)} ry={lerp(260, 380, t)} fill="url(#airmass)" />
          <text x={cx} y={cy + 14} opacity={clamp((cy - 230) / 60)} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={40} fill="#0b1329" letterSpacing={4}>
            ARCTIC AIR
          </text>
        </USMap>
      </SlowZoom>
      <div style={{ position: "absolute", top: 90, width: "100%", display: "flex", justifyContent: "center", gap: 24 }}>
        {[1, 2, 3].map((k) => (
          <div
            key={k}
            style={{
              fontFamily: fonts.mono,
              fontWeight: 600,
              fontSize: 42,
              letterSpacing: 4,
              padding: "6px 22px",
              border: `2px solid ${k <= day ? colors.frost : "rgba(255,255,255,0.2)"}`,
              color: k === day ? "#0b1329" : k < day ? colors.frost : "rgba(255,255,255,0.3)",
              background: k === day ? colors.frost : "rgba(0,0,0,0.6)",
            }}
          >
            DAY {k}
          </div>
        ))}
      </div>
    </GridBackground>
  );
};

/** 12: dusk street, a car pulls into a driveway; then the weather map. */
export const Shot12: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(12);
  const b = 40;
  if (f >= b) return <AirMass f={f - b} d={d - b} />;
  const carX = ramp(f, 0, 34, -320, 610, Easing.out(Easing.cubic));
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={b + 30} to={1.04} origin="40% 70%">
        <Street lit={ALL_LIT} dusk={0.8} lamps={1} snow={0.6}>
          <Car x={carX} y={830} lights={1} />
        </Street>
      </SlowZoom>
      <ClockBox time="6:00 PM" temp="8°F" hz="60.00 Hz" from={0} />
    </AbsoluteFill>
  );
};

/** 13: kitchen; the thermostat goes up, dinner on the stove. */
export const Shot13: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(13);
  const turn = ramp(f, at(13, "S20:turn"), at(13, "S20:turn") + 26);
  return (
    <SlowZoom durationInFrames={d} to={1.07} origin="45% 45%">
      <Kitchen setpoint={lerp(66, 72, turn)} turn={turn} />
    </SlowZoom>
  );
};

/** Plant → line → house card (shots 14 and 15 share the layout). */
const PlantHouse: React.FC<{ d: number; battery?: boolean }> = ({ d, battery }) => {
  const f = useCurrentFrame();
  const bp = useEnter(8);
  const x = ramp(f, 26, 36);
  const label = useEnter(30);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={battery ? 1.04 : 1} to={battery ? 1.08 : 1.04}>
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          <PowerLine x1={560} y1={470} x2={1360} y2={470} />
        </svg>
        <div style={{ position: "absolute", left: 300, top: 330 }}>
          <PlantIcon size={280} />
        </div>
        <div style={{ position: "absolute", left: 1360, top: 340 }}>
          <HouseIcon size={260} />
        </div>
        {battery ? (
          <div style={{ position: "absolute", left: 960, top: 690, translate: "-50% -50%", opacity: bp, scale: String(interpolate(bp, [0, 1], [0.8, 1])) }}>
            <BatteryIcon size={240} />
            <svg width={240} height={240} style={{ position: "absolute", left: 0, top: -50 }}>
              <line x1={20} y1={20} x2={220} y2={220} stroke={colors.hzRed} strokeWidth={22} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - x} />
              <line x1={220} y1={20} x2={20} y2={220} stroke={colors.hzRed} strokeWidth={22} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, 32, 42)} />
            </svg>
          </div>
        ) : null}
      </SlowZoom>
      {battery ? (
        <div style={{ position: "absolute", top: 110, width: "100%", display: "flex", justifyContent: "center", opacity: label }}>
          <Tag size={56} color={colors.white}>
            ALMOST NO STORAGE
          </Tag>
        </div>
      ) : null}
    </GridBackground>
  );
};

export const Shot14: React.FC = () => <PlantHouse d={shotLen(14)} />;
export const Shot15: React.FC = () => <PlantHouse d={shotLen(15)} battery />;

/** 16: the balance scale; SUPPLY = DEMAND; NOT ROUGHLY crossed out; EXACTLY stamps down. */
export const Shot16: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(16);
  const b1 = 157;
  const b2 = 187;
  // pairs of weights: one plant drops in (the beam dips a little), then one house (it levels again)
  const pairs = 4;
  const T = (k: number) => 20 + k * 32;
  let supply = 2;
  let demand = 2;
  let tilt = 0;
  for (let k = 0; k < pairs; k++) {
    supply += weights(f, 0, 1, T(k));
    demand += weights(f, 0, 1, T(k) + 14);
    tilt += 3 * settle(f, T(k) + 6) - 3 * settle(f, T(k) + 20);
  }
  const head = useEnter(4);
  const rough = useEnter(b1);
  const strike = ramp(f, b1 + 10, b1 + 20);
  const exact = useEnter(b2, 12, 12);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05} origin="50% 60%">
        <BalanceScale tilt={tilt} supply={supply} demand={demand} y={540} />
      </SlowZoom>
      <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center", opacity: head }}>
        <Tag size={56}>SUPPLY = DEMAND</Tag>
      </div>
      <div style={{ position: "absolute", top: 210, width: "100%", display: "flex", justifyContent: "center", gap: 60, alignItems: "center" }}>
        <div style={{ position: "relative", opacity: rough, fontFamily: fonts.mono, fontWeight: 600, fontSize: 52, color: "rgba(255,255,255,0.75)", letterSpacing: 4 }}>
          NOT ROUGHLY
          <div style={{ position: "absolute", left: -10, top: "50%", height: 8, width: `${strike * 105}%`, background: colors.hzRed }} />
        </div>
        <div
          style={{
            opacity: clamp(exact * 1.5),
            scale: String(interpolate(exact, [0, 1], [1.5, 1])),
            fontFamily: fonts.mono,
            fontWeight: 600,
            fontSize: 60,
            color: colors.hzGreen,
            border: `5px solid ${colors.hzGreen}`,
            padding: "2px 20px",
            letterSpacing: 6,
            rotate: "-3deg",
            background: "rgba(0,0,0,0.6)",
          }}
        >
          EXACTLY
        </div>
      </div>
    </GridBackground>
  );
};

/** 17: an operator looks up at the frequency display. */
export const Shot17: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(17);
  return (
    <SlowZoom durationInFrames={d} from={1.05} to={1.15} origin="50% 40%">
      <ControlRoom hz={60} operatorLook={ramp(f, 10, 40)} />
    </SlowZoom>
  );
};

/** 18: a sine wave; a counter runs to 60 cycles in one second. */
export const Shot18: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(18);
  const t = ramp(f, 10, d - 20, 0, 1, Easing.linear);
  const cycles = Math.round(t * 60);
  const phase = f * 0.5;
  const pts = Array.from({ length: 241 }, (_, i) => {
    const x = 160 + i * 6.66;
    const y = 520 - Math.sin(i / 12 + phase) * 170;
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(" ");
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05}>
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          <line x1={160} y1={520} x2={1760} y2={520} stroke="rgba(255,255,255,0.25)" strokeWidth={3} />
          <polyline points={pts} fill="none" stroke={colors.gold} strokeWidth={9} strokeLinejoin="round" />
        </svg>
        <div style={{ position: "absolute", left: 960, top: 820, translate: "-50% -50%", fontFamily: fonts.mono, fontWeight: 600, fontSize: 60, color: colors.white }}>
          <span style={{ color: colors.gold }}>{String(cycles).padStart(2, "0")}</span> CYCLES ·{" "}
          <span style={{ opacity: 0.75 }}>{t.toFixed(2)} s</span>
        </div>
      </SlowZoom>
      <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center" }}>
        <Tag from={4} size={54}>
          60 Hz = 60 CYCLES PER SECOND
        </Tag>
      </div>
    </GridBackground>
  );
};

/** 19: the scale tips to supply (60.02, green), then to demand (59.97, amber). */
export const Shot19: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(19);
  const b = 116;
  const up = settle(f, 14, 50);
  const down = settle(f, b, 50);
  const tilt = up * 9 - down * 18;
  // at the beat, two plants lift out and three houses drop in, one after another
  const supply = 6 - weights(f, 0, 1, b - 6) - weights(f, 0, 1, b + 2);
  const demand = 4 + weights(f, 0, 1, b - 2) + weights(f, 0, 1, b + 6) + weights(f, 0, 1, b + 14);
  const hz = lerp(60, 60.02, up) - 0.05 * down;
  const shown = Math.round(hz * 100) / 100;
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.05} origin="50% 60%">
        <BalanceScale tilt={tilt} supply={supply} demand={demand} y={560} />
      </SlowZoom>
      <div style={{ position: "absolute", top: 90, width: "100%", display: "flex", justifyContent: "center" }}>
        <FreqReadout hz={shown} size={120} label={false} />
      </div>
      <div style={{ position: "absolute", top: 250, width: "100%", display: "flex", justifyContent: "center" }}>
        {f < b ? (
          <Tag from={20} size={44} color={colors.hzGreen}>
            MORE SUPPLY → ABOVE 60
          </Tag>
        ) : (
          <Tag from={b + 6} size={44} color={colors.hzAmber}>
            MORE DEMAND → BELOW 60
          </Tag>
        )}
      </div>
    </GridBackground>
  );
};

/** 20: a blank US outline draws itself on. */
export const Shot20: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(20);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.03}>
        <USMap draw={ramp(f, 0, d - 6)} />
      </SlowZoom>
    </GridBackground>
  );
};

const GridLabels: React.FC<{ west: number; texas: number; east: number }> = ({ west, texas, east }) => {
  const lab = (lon: number, lat: number, text: string, c: string, from: number) => {
    const [x, y] = project(lon, lat);
    return (
      <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%" }}>
        <Tag from={from} size={42} color={c}>
          {text}
        </Tag>
      </div>
    );
  };
  return (
    <>
      {lab(-114, 41, "WESTERN", colors.west, west)}
      {lab(-99, 30.5, "TEXAS", colors.texas, texas)}
      {lab(-86, 39, "EASTERN", colors.east, east)}
    </>
  );
};

/** 21: the three interconnections fill in on their words. */
export const Shot21: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(21);
  const w = at(21, "S31:West");
  const t = at(21, "S31:Texas");
  const e = at(21, "S31:Eastern");
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} to={1.04}>
        <USMap west={ramp(f, w, w + 12) * 0.85} texas={ramp(f, t, t + 12) * 0.85} east={ramp(f, e, e + 12) * 0.85} />
        <GridLabels west={w} texas={t} east={e} />
      </SlowZoom>
    </GridBackground>
  );
};

/** 22: the Eastern grid glows; two-thirds of Americans. */
export const Shot22: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(22);
  const fill = ramp(f, 6, 40);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.04} to={1.07}>
        <USMap west={0.35} texas={0.35} east={0.95} eastColor={colors.window} />
        <GridLabels west={-100} texas={-100} east={-100} />
      </SlowZoom>
      <div style={{ position: "absolute", top: 90, width: "100%", display: "flex", flexDirection: "column", alignItems: "center", gap: 14 }}>
        <Tag from={0} size={52} color={colors.window}>
          ≈ 2/3 OF AMERICANS
        </Tag>
        <div style={{ display: "flex", gap: 8 }}>
          {Array.from({ length: 15 }, (_, i) => (
            <svg key={i} width={40} height={60} viewBox="0 0 40 60">
              <circle cx={20} cy={12} r={10} fill={i < 10 * fill ? colors.window : "rgba(255,255,255,0.25)"} />
              <path d="M4,58 Q4,26 20,26 Q36,26 36,58Z" fill={i < 10 * fill ? colors.window : "rgba(255,255,255,0.25)"} />
            </svg>
          ))}
        </div>
      </div>
    </GridBackground>
  );
};

/** 23: the Eastern grid pulses red: tonight's trouble. */
export const Shot23: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(23);
  const pulse = 0.5 + 0.5 * Math.sin((f / 30) * Math.PI * 2 * 0.8);
  const red = ramp(f, 0, 20);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.07} to={1.12} origin="68% 45%">
        <USMap west={0.3} texas={0.3} east={0.95} eastColor={lerpColor(red * (0.6 + 0.4 * pulse))} />
      </SlowZoom>
      <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", justifyContent: "center" }}>
        <Tag from={6} size={56} color={colors.hzRed}>
          TONIGHT'S TROUBLE
        </Tag>
      </div>
    </GridBackground>
  );
};

/** window amber → alarm red */
const lerpColor = (t: number) => {
  const a = [0xf4, 0xb8, 0x60];
  const b = [0xd0, 0x2a, 0x22];
  return `rgb(${a.map((v, i) => Math.round(lerp(v, b[i], t))).join(",")})`;
};
