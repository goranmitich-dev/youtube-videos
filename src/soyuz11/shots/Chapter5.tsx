import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { useEnter } from "../../grid/ui";
import { camAt, OrbitScene, orbit, Parachute, Soyuz, SoyuzFlying, SteppeScene } from "../three/scenes";
import { colors, fonts } from "../theme";
import { at, beatAt, ramp, shotLen, TopTag } from "./common";
import { ValveDrawing } from "./Chapter1";
import { BeatTag } from "./Chapter3";
import { BoltChart, CAP, CapsuleCut, Dial, INK, Mark, Navy, OUT, PressureGauge, Profile, profilePoint, STAGES, VALVES } from "./parts";

const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;
const ALL_LABELS = { burn: 1, sep: 1, entry: 1, chute: 1, land: 1 };

// ---------- The ride home ----------

/** 64: the plan: the profile draws in, stage by stage. */
const Shot64: React.FC = () => {
  const f = useCurrentFrame();
  const draw = ramp(f, 0, 50, 0, 1, (x) => x);
  const lab = (k: keyof typeof STAGES) => ramp(f, STAGES[k] * 50 - 2, STAGES[k] * 50 + 8);
  return (
    <Navy>
      <Profile draw={draw} labels={{ burn: lab("burn"), sep: lab("sep"), entry: lab("entry"), chute: lab("chute"), land: lab("land") }} />
      <TopTag from={2}>THE PLAN</TopTag>
    </Navy>
  );
};

/** 65: the deorbit burn: engine glow at the back. */
const Shot65: React.FC = () => {
  const f = useCurrentFrame();
  const cam = orbit([0, 0, 0], 16, 3, 2.3, 2.6, shotLen(65), f, 38);
  return (
    <AbsoluteFill>
      <OrbitScene camera={cam} spin={1.9}>
        <SoyuzFlying position={[0, 0, 0]} yaw={Math.PI} roll={0.25} burn={ramp(f, 10, 20) * (0.85 + 0.15 * Math.sin(f * 1.3))} />
      </OrbitScene>
      <TopTag from={4}>DEORBIT BURN</TopTag>
    </AbsoluteFill>
  );
};

/** Small side schematic: orbital sphere, descent bell, service cylinder, with bolts at the joints. */
const ModuleStrip: React.FC<{ x: number; y: number; bolts: number; apart?: number; p?: number }> = ({ x, y, bolts, apart = 0, p = 1 }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
    <g transform={`translate(${x} ${y})`} stroke={INK} strokeWidth={4} fill="rgba(233,241,251,0.1)" strokeLinejoin="round">
      <g transform={`translate(${-apart * 40} 0)`}>
        <circle cx={-150} cy={0} r={46} />
      </g>
      <path d="M -104 -30 Q -100 -46 -80 -46 L 20 -60 L 20 60 L -80 46 Q -100 46 -104 30 Z" />
      <g transform={`translate(${apart * 40} 0)`}>
        <rect x={20} y={-50} width={120} height={100} rx={8} />
      </g>
      {[
        [-104, 0],
        [20, -36],
        [20, 36],
      ].map(([bx, by], i) => (
        <circle key={i} cx={bx} cy={by} r={11} fill={colors.gold} stroke={OUT} opacity={Math.min(1, Math.max(0, bolts * 3 - i))} />
      ))}
    </g>
  </svg>
);

/** 66: a marker runs from the burn to separation: +12 min; the explosive bolts. */
const Shot66: React.FC = () => {
  const f = useCurrentFrame();
  const m = ramp(f, 6, 90);
  const pos = STAGES.burn + (STAGES.sep - STAGES.burn) * m;
  const [mx, my] = profilePoint(pos);
  const b = ramp(f, at(66, "S92:explosive") - 4, at(66, "S92:explosive") + 20, 0, 1, (x) => x);
  return (
    <Navy>
      <Profile marker={pos} labels={{ burn: 1, sep: ramp(f, 86, 96) }} bolts={b} />
      <div style={{ position: "absolute", left: mx, top: my - 110, translate: "-50% -50%", opacity: ramp(f, 10, 20), background: colors.gold, padding: "4px 14px", ...mono, fontSize: 30, letterSpacing: 2, color: colors.ink }}>+{Math.round(m * 12)} MIN</div>
      <ModuleStrip x={560} y={760} bolts={b} />
      <div style={{ position: "absolute", left: 1400, top: 800, translate: "-50% 0", opacity: b, ...mono, fontSize: 28, letterSpacing: 3, color: colors.gold, whiteSpace: "nowrap" }}>EXPLOSIVE BOLTS</div>
      <TopTag from={4}>+12 MIN · EXPLOSIVE BOLTS</TopTag>
    </Navy>
  );
};

/** 67: the orbital and service modules separate and drift away. */
const Shot67: React.FC = () => {
  const f = useCurrentFrame();
  const s = ramp(f, 6, shotLen(67) + 20, 0, 1, (x) => x * x);
  const cam = camAt({ position: [-3, 4, 22], target: [1, 0, 0], fov: 40 }, { position: [-3, 4, 26], target: [1, 0, 0], fov: 40 }, shotLen(67), f);
  return (
    <AbsoluteFill>
      <OrbitScene camera={cam} spin={2.0}>
        <SoyuzFlying position={[0, 0, 0]} roll={0.25} sepFront={s * 12} sepBack={s * 12} />
      </OrbitScene>
    </AbsoluteFill>
  );
};

/** 68: the descent module alone turns its heat shield forward and heads down. */
const Shot68: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(68);
  const turn = ramp(f, 4, 70);
  const down = ramp(f, 50, d, 0, 1, (x) => x * x);
  const cam = camAt({ position: [-4, 3, 14], target: [0, 0, 0], fov: 40 }, { position: [-4, 2, 16], target: [1.5, -1.5, 0], fov: 40 }, d, f);
  return (
    <AbsoluteFill>
      <OrbitScene camera={cam} spin={2.02}>
        <group position={[down * 5, -down * 5, 0]} rotation={[0, 0, -Math.PI / 2 + turn * (Math.PI / 2 + 0.7)]}>
          <group position={[0, -1, 0]}>
            <Soyuz descentOnly char={0.35} />
          </group>
        </group>
      </OrbitScene>
      <TopTag from={4}>DESCENT MODULE ALONE</TopTag>
    </AbsoluteFill>
  );
};

/** 69: two small breathing valves under the couches; beat: their job is at the end of the profile. */
const Shot69: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(69, 0);
  if (f >= b) {
    const p = ramp(f, b, b + 12);
    return (
      <Navy>
        <Profile labels={ALL_LABELS} valve={{ at: 0.93, open: 0, p }} />
        <TopTag from={b + 2}>THEIR JOB: AT THE END</TopTag>
      </Navy>
    );
  }
  return (
    <Navy>
      <CapsuleCut y={20} valves={ramp(f, 10, 22)} valveHi={ramp(f, 22, 34)} />
      <TopTag from={4}>2 BREATHING VALVES</TopTag>
    </Navy>
  );
};

/** Blue air arrows flowing toward a point (in), or away from it (out). */
const AirArrows: React.FC<{ x: number; y: number; dir: 1 | -1; p: number; f: number; color?: string }> = ({ x, y, dir, p, f, color = colors.air }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
    {[0, 1, 2, 3].map((i) => {
      const t = ((f / 26 + i / 4) % 1 + 1) % 1;
      const a = -Math.PI / 2 - 0.9 + i * 0.6;
      const r = dir > 0 ? 170 - t * 120 : 50 + t * 120;
      const ax = x + Math.cos(a) * r;
      const ay = y + Math.sin(a) * r;
      const rot = (a * 180) / Math.PI + (dir > 0 ? 180 : 0);
      return (
        <g key={i} transform={`translate(${ax} ${ay}) rotate(${rot})`} opacity={Math.sin(t * Math.PI)}>
          <path d="M -26 0 L 16 0 M 4 -11 L 18 0 L 4 11" fill="none" stroke={color} strokeWidth={7} strokeLinecap="round" />
        </g>
      );
    })}
  </svg>
);

/** 70: low, under the parachute, the valve opens and fresh air flows in. */
const Shot70: React.FC = () => {
  const f = useCurrentFrame();
  const open = ramp(f, 40, 56);
  const [vx, vy] = profilePoint(0.93);
  return (
    <Navy>
      <Profile labels={ALL_LABELS} marker={0.93} valve={{ at: 0.93, open, p: 1 }} />
      <AirArrows x={vx} y={vy + 60} dir={1} p={ramp(f, 56, 70)} f={f} />
      <TopTag from={4}>OPEN LOW, UNDER THE PARACHUTE</TopTag>
    </Navy>
  );
};

/** 71: until then: shut, for everything above. */
const Shot71: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Profile labels={ALL_LABELS} green={ramp(f, 4, 20)} valve={{ at: 0.5, open: 0, p: ramp(f, 10, 22) }} />
      <TopTag from={4} color={colors.ok}>
        UNTIL THEN: SHUT
      </TopTag>
    </Navy>
  );
};

/** Big mission clock. */
const MissionClock: React.FC<{ text: string; sub: string; p: number; x?: number; y?: number; red?: boolean }> = ({ text, sub, p, x = 960, y = 430, red }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p, scale: String(0.94 + 0.06 * p), background: "rgba(0,0,0,0.75)", border: `3px solid ${red ? colors.redBright : colors.gold}`, padding: "20px 60px", textAlign: "center" }}>
    <div style={{ ...mono, fontSize: 150, color: red ? "#ff8a7a" : colors.gold, letterSpacing: 8, lineHeight: 1.05 }}>{text}</div>
    <div style={{ ...mono, fontSize: 32, color: INK, letterSpacing: 6, opacity: 0.85 }}>{sub}</div>
  </div>
);

/** 72: 22:35 GMT, the engine fires; beat: a row of green checks: on schedule. */
const Shot72: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(72, 0);
  return (
    <Navy>
      <MissionClock text="22:35" sub="GREENWICH TIME · JUNE 29" p={ramp(f, 0, 12)} />
      {["UNDOCK", "ORIENT", "BURN"].map((t, i) => (
        <React.Fragment key={t}>
          <Mark kind="check" x={640 + i * 320} y={700} p={ramp(f, b + 4 + i * 8, b + 16 + i * 8)} />
          <div style={{ position: "absolute", left: 640 + i * 320, top: 760, translate: "-50% 0", opacity: ramp(f, b + 4 + i * 8, b + 16 + i * 8), ...mono, fontSize: 30, letterSpacing: 3, color: INK }}>{t}</div>
        </React.Fragment>
      ))}
      <BeatTag
        items={[
          { at: 2, text: "22:35 GMT · ENGINE FIRES" },
          { at: b, text: "ON SCHEDULE", color: colors.ok },
        ]}
      />
    </Navy>
  );
};

/** 73: the clock runs to 22:47; 168 km: the bolts fire. */
const Shot73: React.FC = () => {
  const f = useCurrentFrame();
  const m = Math.round(ramp(f, 4, 40, 35, 47, (x) => x));
  return (
    <Navy>
      <MissionClock text={`22:${m}`} sub="GREENWICH TIME" p={1} y={400} />
      <div style={{ position: "absolute", left: 960, top: 700, translate: "-50% -50%", opacity: ramp(f, 36, 48), ...mono, fontSize: 64, letterSpacing: 6, color: INK }}>
        ALTITUDE <span style={{ color: colors.gold }}>168 KM</span>
      </div>
      <TopTag from={4}>22:47 · 168 KM · BOLTS FIRE</TopTag>
    </Navy>
  );
};

/** 74: planned: the bolts fire one after another; beat: actual: all at the same moment. */
const Shot74: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(74, 0);
  return (
    <Navy>
      <BoltChart staggered={ramp(f, 6, 50, 0, 1, (x) => x)} together={ramp(f, b + 4, b + 18)} />
      <BeatTag
        items={[
          { at: 2, text: "PLANNED: ONE AFTER ANOTHER" },
          { at: b, text: "ACTUAL: ALL AT ONCE", color: colors.redBright },
        ]}
      />
    </Navy>
  );
};

/** 75: the shock runs through the capsule to the valve; inset: the valve opens. */
const Shot75: React.FC = () => {
  const f = useCurrentFrame();
  const shock = ramp(f, 6, 50, 0, 1, (x) => x);
  const seal = at(75, "S104:seal");
  const open = ramp(f, at(75, "S104:opened") - 4, at(75, "S104:opened") + 10);
  const inset = ramp(f, seal - 6, seal + 6);
  return (
    <Navy>
      <CapsuleCut x={-260} y={30} valves={1} shock={shock} valveHi={ramp(f, 40, 56)} valveOpen={open} />
      <div style={{ position: "absolute", left: 1170, top: 250, width: 640, height: 420, opacity: inset, background: "rgba(7,11,24,0.9)", border: `3px solid ${colors.gold}`, boxShadow: "12px 14px 0 rgba(0,0,0,0.45)" }} />
      <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, opacity: inset }}>
        <ValveDrawing x={1490} y={480} s={0.85} open={open} color={open > 0.5 ? colors.redBright : INK} />
      </div>
      <div style={{ position: "absolute", left: 1490, top: 620, translate: "-50% 0", opacity: inset, ...mono, fontSize: 30, letterSpacing: 3, color: open > 0.5 ? colors.redBright : INK, whiteSpace: "nowrap" }}>{open > 0.5 ? "VALVE OPEN" : "SEAL KNOCKED LOOSE"}</div>
      <TopTag from={4} size={44}>
        SEAL KNOCKED LOOSE · VALVE OPEN
      </TopTag>
    </Navy>
  );
};

/** 76: outside the capsule: 168 km up, no air. */
const Shot76: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <CapsuleCut y={30} valves={1} valveOpen={1} valveHi={1} />
      <div style={{ position: "absolute", left: 300, top: 420, translate: "-50% -50%", opacity: ramp(f, 10, 22), textAlign: "center", ...mono, color: "#8a8f99", letterSpacing: 4 }}>
        <div style={{ fontSize: 34 }}>OUTSIDE</div>
        <div style={{ fontSize: 60, color: INK }}>168 KM</div>
      </div>
      <div style={{ position: "absolute", left: 1620, top: 420, translate: "-50% -50%", opacity: ramp(f, 26, 38), textAlign: "center", ...mono, color: "#8a8f99", letterSpacing: 4 }}>
        <div style={{ fontSize: 34 }}>AIR PRESSURE</div>
        <div style={{ fontSize: 60, color: INK }}>≈ 0</div>
      </div>
      <TopTag from={4}>OUTSIDE: NO AIR</TopTag>
    </Navy>
  );
};

/** 77: the arrows reverse: the air goes out through the valve. Held. */
const Shot77: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <CapsuleCut y={30} valves={1} valveOpen={1} valveHi={1} air={-ramp(f, 0, 12)} cabinAir={ramp(f, 0, 60, 1, 0.15)} f={f} />
    </Navy>
  );
};

// ---------- Under a minute ----------

/** 78: the valve under the seats, out of sight: a dashed sightline blocked. */
const Shot78: React.FC = () => {
  const f = useCurrentFrame();
  const [vx, vy] = VALVES[0];
  const line = ramp(f, 10, 30);
  const ex = CAP.cx;
  const ey = 470;
  return (
    <Navy>
      <CapsuleCut y={0} valves={1} valveOpen={1} valveHi={1} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={ex} y1={ey} x2={ex + (vx - ex) * line} y2={ey + (vy - ey) * line} stroke={INK} strokeWidth={4} strokeDasharray="12 10" />
        <circle cx={ex} cy={ey} r={10} fill={INK} opacity={line > 0 ? 1 : 0} />
      </svg>
      <Mark kind="cross" x={ex + (vx - ex) * 0.62} y={ey + (vy - ey) * 0.62} s={0.6} p={ramp(f, 30, 42)} />
      <TopTag from={4} size={44}>
        UNDER THE SEATS · OUT OF SIGHT
      </TopTag>
    </Navy>
  );
};

/** 79: scale card: a small hole, and a small cabin. */
const Shot79: React.FC = () => {
  const a = useEnter(4);
  const b = useEnter(at(79, "S108:cabin") - 6);
  return (
    <Navy>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g opacity={a}>
          <circle cx={560} cy={500} r={150} fill="none" stroke={INK} strokeWidth={3} strokeDasharray="8 10" opacity={0.4} />
          <circle cx={560} cy={500} r={12} fill={colors.redBright} />
        </g>
        <g opacity={b} transform="translate(1360 500) scale(0.42) translate(-960 -540)">
          <path d={`M ${CAP.cx - CAP.w / 2} ${CAP.base} L ${CAP.cx - CAP.w * 0.31} ${CAP.top + 120} Q ${CAP.cx - CAP.w * 0.31} ${CAP.top} ${CAP.cx} ${CAP.top} Q ${CAP.cx + CAP.w * 0.31} ${CAP.top} ${CAP.cx + CAP.w * 0.31} ${CAP.top + 120} L ${CAP.cx + CAP.w / 2} ${CAP.base} Z`} fill="rgba(111,182,255,0.15)" stroke={INK} strokeWidth={10} />
        </g>
      </svg>
      <div style={{ position: "absolute", left: 560, top: 720, translate: "-50% 0", opacity: a, ...mono, fontSize: 40, letterSpacing: 5, color: INK }}>SMALL HOLE</div>
      <div style={{ position: "absolute", left: 1360, top: 720, translate: "-50% 0", opacity: b, ...mono, fontSize: 40, letterSpacing: 5, color: INK }}>SMALL CABIN</div>
      <TopTag from={4}>SMALL HOLE · SMALL CABIN</TopTag>
    </Navy>
  );
};

/** 80: under twenty seconds of useful consciousness. */
const Shot80: React.FC = () => {
  const f = useCurrentFrame();
  const t = ramp(f, 10, shotLen(80) - 10, 0, 20, (x) => x);
  return (
    <Navy>
      <Dial x={960} y={480} r={210} t={t} max={20} label="USEFUL CONSCIOUSNESS (SECONDS)" p={ramp(f, 0, 10)} />
      <TopTag from={4}>{"< 20 SECONDS"}</TopTag>
    </Navy>
  );
};

/** 81: about forty seconds (one cosmonaut wore medical sensors): a gray dial, a trace that goes flat. */
const Shot81: React.FC = () => {
  const f = useCurrentFrame();
  const t = ramp(f, 8, 110, 0, 40, (x) => x);
  const flat = ramp(f, 100, 112);
  const pts = Array.from({ length: 61 }, (_, i) => {
    const x = 1180 + i * 9;
    const ph = (i + Math.floor(f / 2)) % 20;
    const beat = ph === 8 ? -60 : ph === 9 ? 40 : ph === 10 ? -14 : 0;
    return `${i ? "L" : "M"} ${x} ${500 + beat * (1 - flat)}`;
  }).join(" ");
  return (
    <Navy>
      <Dial x={620} y={470} r={190} t={t} max={60} label="SECONDS" color="#8a8f99" p={ramp(f, 0, 10)} />
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: ramp(f, 6, 16) }}>
        <path d={pts} fill="none" stroke="#8a8f99" strokeWidth={5} strokeLinejoin="round" />
      </svg>
      <div style={{ position: "absolute", left: 1450, top: 640, translate: "-50% 0", opacity: ramp(f, 20, 30), ...mono, fontSize: 28, letterSpacing: 3, color: "#b9bfca", textAlign: "center", lineHeight: 1.4 }}>
        MEDICAL SENSORS
        <br />
        (ONE COSMONAUT)
      </div>
      <TopTag from={4}>~40 SECONDS</TopTag>
    </Navy>
  );
};

/** 82: the cabin pressure gauge falls to zero. */
const Shot82: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <PressureGauge x={960} y={490} v={ramp(f, 6, 70, 0.35, 0)} p={ramp(f, 0, 10)} />
      <TopTag from={4}>CABIN PRESSURE: 0</TopTag>
    </Navy>
  );
};

/** 83: a gold marker by the valve (no figure); beat: it pulses once. */
const Shot83: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(83, 0);
  const pulse = f >= b ? Math.sin(Math.min(1, (f - b) / 20) * Math.PI) : 0;
  return (
    <Navy>
      <CapsuleCut y={20} valves={1} valveOpen={1} marker={ramp(f, 14, 28) * (1 + 0.35 * pulse)} />
      <TopTag from={4}>FOUND NEAR THE VALVE</TopTag>
    </Navy>
  );
};

/** Mission-control console icon with telemetry traces. */
const Console: React.FC<{ f: number; flat: number }> = ({ f, flat }) => (
  <svg width={1920} height={1080} style={{ position: "absolute" }}>
    <g transform="translate(960 470)" stroke={INK} strokeWidth={5} strokeLinejoin="round">
      <path d="M -420 160 L -380 -40 L 380 -40 L 420 160 Z" fill="rgba(233,241,251,0.06)" />
      {[-250, 0, 250].map((x, i) => (
        <g key={x}>
          <rect x={x - 110} y={-230} width={220} height={160} rx={10} fill="#0b1329" />
          <path
            d={Array.from({ length: 41 }, (_, k) => `${k ? "L" : "M"} ${x - 100 + k * 5} ${-150 + Math.sin(k / 3 + f / 6 + i) * 30 * (1 - flat)}`).join(" ")}
            fill="none"
            stroke={colors.ok}
            strokeWidth={3}
            opacity={0.8}
          />
        </g>
      ))}
    </g>
  </svg>
);

/** 84: nobody on the ground knew; beat: the radio cut at separation, before the normal blackout. */
const Shot84: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(84, 0);
  if (f >= b) {
    return (
      <Navy>
        <Profile labels={ALL_LABELS} radioCut={ramp(f, b + 4, b + 18)} blackout={ramp(f, b + 30, b + 44)} />
        <TopTag from={b + 2}>RADIO SILENT · EARLY</TopTag>
      </Navy>
    );
  }
  return (
    <Navy>
      <Console f={f} flat={ramp(f, 10, 30)} />
      <TopTag from={4}>THE GROUND DIDN'T KNOW</TopTag>
    </Navy>
  );
};

/** 85: entry: the descent module glows; beat: the glow fades, the heat shield held; beat: the parachute opens over the steppe. */
const Shot85: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(85, 0);
  const b2 = beatAt(85, 1);
  if (f >= b2) {
    const g = f - b2;
    const open = ramp(g, 0, 16, 0.1, 1);
    const cam = camAt({ position: [-26, 6, 30], target: [0, 26, 0], fov: 40 }, { position: [-24, 6, 28], target: [0, 25, 0], fov: 40 }, shotLen(85) - b2, g);
    return (
      <AbsoluteFill>
        <SteppeScene camera={cam} light={0.8}>
          <group position={[0, 24 - g * 0.05, 0]}>
            <Soyuz descentOnly char={0.85} />
            <Parachute open={open} height={9} />
          </group>
        </SteppeScene>
        <TopTag from={b2 + 2} color={colors.ok}>
          PARACHUTE ✓
        </TopTag>
      </AbsoluteFill>
    );
  }
  const glow = f < b1 ? ramp(f, 0, 14) : ramp(f, b1, b1 + 24, 1, 0);
  const cam = camAt({ position: [-6, 2, 12], target: [0, 0.6, 0], fov: 40 }, { position: [-5, 1, 11], target: [0, 0.4, 0], fov: 40 }, b2, f);
  return (
    <AbsoluteFill>
      <OrbitScene camera={cam} spin={2.1} sun={[-0.5, 0.2, 0.7]}>
        <group rotation={[0.25, 0, 0.35]} position={[0, Math.sin(f / 5) * 0.03, 0]}>
          <Soyuz descentOnly char={0.6 + 0.3 * ramp(f, 0, b1)} glow={glow} />
        </group>
      </OrbitScene>
      {f >= b1 ? (
        <TopTag from={b1 + 2} color={colors.ok}>
          HEAT SHIELD ✓
        </TopTag>
      ) : null}
    </AbsoluteFill>
  );
};

/** 86: touchdown, softly, on target (callback to the opening). */
const Shot86: React.FC = () => {
  const f = useCurrentFrame();
  const land = 50;
  const t = Math.min(1, f / land);
  const y = 10 * Math.pow(1 - t, 1.2);
  const collapse = ramp(f, land + 4, land + 40);
  const cam = { position: [-30, 5, 34] as [number, number, number], target: [0, 3 + y * 0.5, 0] as [number, number, number], fov: 40 };
  return (
    <AbsoluteFill>
      <SteppeScene camera={cam} light={0.9}>
        <group position={[0, y + 0.25, 0]} rotation={[0, 0.6, 0]}>
          <Soyuz descentOnly char={0.85} />
          <Parachute open={1} height={9} collapse={collapse} />
        </group>
      </SteppeScene>
      <TopTag from={land - 6} color={colors.ok}>
        ON TARGET ✓
      </TopTag>
    </AbsoluteFill>
  );
};

/** 87: every step green. */
const Shot87: React.FC = () => {
  const f = useCurrentFrame();
  const keys = Object.keys(STAGES) as (keyof typeof STAGES)[];
  return (
    <Navy>
      <Profile labels={ALL_LABELS} green={ramp(f, 6, 30)} />
      {keys.map((k, i) => {
        const [x, y] = profilePoint(STAGES[k]);
        return <Mark key={k} kind="check" x={x} y={y + 70} s={0.7} p={ramp(f, 14 + i * 8, 26 + i * 8)} />;
      })}
      <TopTag from={4} color={colors.ok}>
        EVERYTHING ELSE: PERFECT
      </TopTag>
    </Navy>
  );
};

/** 88: one red segment: the twelve minutes after the burn (music only). */
const Shot88: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Profile labels={ALL_LABELS} green={1} red={[STAGES.burn, STAGES.sep]} redP={ramp(f, 4, 30)} />
      <TopTag from={6} color={colors.redBright}>
        EXCEPT 12 MINUTES
      </TopTag>
    </Navy>
  );
};

export const CH5: Record<number, React.FC> = {
  64: Shot64,
  65: Shot65,
  66: Shot66,
  67: Shot67,
  68: Shot68,
  69: Shot69,
  70: Shot70,
  71: Shot71,
  72: Shot72,
  73: Shot73,
  74: Shot74,
  75: Shot75,
  76: Shot76,
  77: Shot77,
  78: Shot78,
  79: Shot79,
  80: Shot80,
  81: Shot81,
  82: Shot82,
  83: Shot83,
  84: Shot84,
  85: Shot85,
  86: Shot86,
  87: Shot87,
  88: Shot88,
};
