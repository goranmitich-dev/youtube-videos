import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { colors, fonts } from "../theme";
import { camAt, OrbitScene } from "../three/scenes";
import { Ol, useToon } from "../three/Craft";
import { at, beatAt, ramp, shotLen, TopTag } from "./common";
import { ValveDrawing } from "./Chapter1";
import { StampBox } from "./Chapter2";
import { BeatTag } from "./Chapter3";
import { Big, CapsuleCut, CrewCard, Dial, INK, Mark, Navy, OUT, Struck } from "./parts";

const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;

// ---------- The investigation ----------

/** Typed sheet on parchment (no seal, no letterhead of a real body). */
const Sheet: React.FC<{ x: number; y: number; w: number; h: number; title: string; rot?: number; p?: number; children?: React.ReactNode }> = ({ x, y, w, h, title, rot = 0, p = 1, children }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: h, translate: `-50% ${-50 + (1 - p) * 12}%`, rotate: `${rot}deg`, opacity: p, background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", padding: "40px 54px", boxSizing: "border-box" }}>
    <div style={{ ...mono, fontSize: 34, letterSpacing: 5, color: colors.ink, borderBottom: `3px solid ${colors.ink}`, paddingBottom: 14 }}>{title}</div>
    {children}
  </div>
);

/** Gray typed lines standing in for body text. */
const Lines: React.FC<{ n: number; top?: number }> = ({ n, top = 26 }) => (
  <div style={{ marginTop: top }}>
    {Array.from({ length: n }, (_, i) => (
      <div key={i} style={{ height: 12, width: `${[92, 84, 96, 70, 88, 60, 90, 78][i % 8]}%`, background: "rgba(42,34,20,0.22)", marginBottom: 20 }} />
    ))}
  </div>
);

/** 89: the commission's finding, typed onto a plain report sheet. */
const Shot89: React.FC = () => {
  const f = useCurrentFrame();
  const t = at(89, "S122:loss");
  const n = Math.max(0, Math.min(23, Math.floor((f - t + 4) / 1.4)));
  return (
    <Navy>
      <Sheet x={960} y={500} w={1060} h={600} title="COMMISSION FINDINGS · SOYUZ 11" p={ramp(f, 0, 14)}>
        <Lines n={4} />
        <div style={{ ...mono, fontSize: 44, letterSpacing: 3, color: colors.ink, marginTop: 34 }}>
          CAUSE: <span style={{ color: "#a3271c" }}>{"LOSS OF CABIN PRESSURE".slice(0, n)}</span>
        </div>
      </Sheet>
      <TopTag from={4}>CAUSE: LOSS OF CABIN PRESSURE</TopTag>
    </Navy>
  );
};

/** 90: a big question mark over the empty cutaway. */
const Shot90: React.FC = () => {
  const f = useCurrentFrame();
  const q = ramp(f, 6, 18);
  return (
    <Navy>
      <CapsuleCut p={ramp(f, 0, 10) * 0.55} />
      <Big text="?" y={520} size={360} color={colors.gold} p={q} />
      <TopTag from={2}>HOW?</TopTag>
    </Navy>
  );
};

const PARTS: { k: string; x: number; y: number; red?: boolean }[] = [
  { k: "HATCH", x: 420, y: 380 },
  { k: "PARACHUTE", x: 800, y: 380 },
  { k: "HEAT SHIELD", x: 1180, y: 380 },
  { k: "RADIO", x: 1530, y: 380 },
  { k: "SEATS", x: 420, y: 640 },
  { k: "VALVE", x: 800, y: 640, red: true },
  { k: "BOLTS", x: 1180, y: 640, red: true },
  { k: "WIRING", x: 1530, y: 640 },
];

/** 91: the spacecraft taken apart, each part tagged; the valve and the bolts turn red. */
const Shot91: React.FC = () => {
  const f = useCurrentFrame();
  const redV = ramp(f, at(91, "S124:valve"), at(91, "S124:valve") + 8);
  const redB = ramp(f, at(91, "S124:bolts"), at(91, "S124:bolts") + 8);
  return (
    <Navy>
      {PARTS.map((pt, i) => {
        const p = ramp(f, 6 + i * 7, 16 + i * 7);
        const r = pt.k === "VALVE" ? redV : pt.k === "BOLTS" ? redB : 0;
        const dim = (redV > 0 || redB > 0) && !pt.red ? 0.45 : 1;
        const c = r > 0.5 ? colors.redBright : INK;
        return (
          <div key={pt.k} style={{ position: "absolute", left: pt.x, top: pt.y, translate: `-50% ${-50 + (1 - p) * 20}%`, opacity: p * dim }}>
            <div style={{ width: 280, height: 150, border: `4px dashed ${c}`, borderRadius: 14, display: "flex", alignItems: "center", justifyContent: "center", background: r > 0.5 ? "rgba(214,69,58,0.12)" : "rgba(233,241,251,0.04)" }}>
              <div style={{ ...mono, fontSize: 32, letterSpacing: 4, color: c, whiteSpace: "nowrap" }}>{pt.k}</div>
            </div>
          </div>
        );
      })}
      <BeatTag items={[{ at: 0, text: "TAKEN APART, PART BY PART" }, { at: at(91, "S124:valve"), text: "VALVE · BOLTS", color: colors.redBright }]} />
    </Navy>
  );
};

/** 92: Leonov's card comes back, grayed (he never flew). */
const Shot92: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <CrewCard name="Alexei Leonov" role="BACKUP COMMANDER" x={960} y={500} w={560} gray={0.55} p={ramp(f, 0, 14)} />
      <TopTag from={4}>THE COMMANDER WHO NEVER FLEW</TopTag>
    </Navy>
  );
};

/** 93: the trainer: the cabin on a stand, drawn as a blueprint. */
const Shot93: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 16);
  return (
    <Navy>
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
        <rect x={540} y={220} width={840} height={640} fill="none" stroke="rgba(233,241,251,0.35)" strokeWidth={4} strokeDasharray="18 12" />
        <path d="M 640 860 L 610 915 M 1280 860 L 1310 915 M 570 915 L 1350 915" stroke="rgba(233,241,251,0.45)" strokeWidth={6} fill="none" />
        <path d="M 1380 420 L 1500 420 L 1500 300 L 1620 300" stroke="rgba(233,241,251,0.35)" strokeWidth={4} fill="none" />
        <rect x={1620} y={250} width={130} height={100} fill="rgba(233,241,251,0.06)" stroke="rgba(233,241,251,0.45)" strokeWidth={4} />
      </svg>
      <div style={{ position: "absolute", left: 1685, top: 380, translate: "-50% 0", opacity: p, ...mono, fontSize: 22, letterSpacing: 3, color: "#9aa6ba" }}>CONSOLE</div>
      <CapsuleCut p={p} />
      <TopTag from={4}>IN THE SIMULATOR</TopTag>
    </Navy>
  );
};

/** 94: the valve with a question mark. */
const Shot94: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <ValveDrawing x={820} y={560} s={1.3} open={0} p={ramp(f, 0, 12)} />
      <Big text="?" x={1360} y={520} size={300} color={colors.gold} p={ramp(f, 10, 22)} />
      <TopTag from={4}>"I DON'T TRUST THEM" (PARAPHRASED)</TopTag>
    </Navy>
  );
};

/** A crank wheel next to the valve, turned by hand. */
const Crank: React.FC<{ x: number; y: number; rot: number; p?: number }> = ({ x, y, rot, p = 1 }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
    <g transform={`translate(${x} ${y}) rotate(${rot})`} fill="none" stroke={colors.gold} strokeWidth={10} strokeLinecap="round">
      <circle r={90} />
      <path d="M -90 0 L 90 0 M 0 -90 L 0 90" strokeWidth={8} />
      <circle r={16} fill={colors.gold} />
      <path d="M 64 -64 L 110 -110" strokeWidth={14} />
      <circle cx={118} cy={-118} r={14} fill={colors.gold} />
    </g>
  </svg>
);

/** 95: close them by hand: the crank turns, the valve shuts. */
const Shot95: React.FC = () => {
  const f = useCurrentFrame();
  const turn = ramp(f, 8, shotLen(95) - 6, 0, 1, (x) => x);
  return (
    <Navy>
      <ValveDrawing x={760} y={560} s={1.3} open={1 - turn} />
      <Crank x={1360} y={560} rot={turn * 540} p={ramp(f, 0, 8)} />
      <TopTag from={2}>CLOSE THEM BY HAND</TopTag>
    </Navy>
  );
};

/** 96: Leonov's test: crank turning, a stopwatch running to nearly a minute. */
const Shot96: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(96, 0);
  const t0 = 14;
  const secs = ramp(f, t0, b + 6, 0, 57, (x) => x);
  const running = f < b + 6;
  return (
    <Navy>
      <ValveDrawing x={620} y={640} s={1.0} open={1 - ramp(f, t0, b + 6, 0, 1, (x) => x)} />
      <Crank x={620} y={310} rot={running ? Math.max(0, f - t0) * 9 : (b + 6 - t0) * 9} p={ramp(f, 0, 10)} />
      <Dial x={1300} y={520} r={210} t={secs} max={60} label="SECONDS" p={ramp(f, 4, 14)} />
      <BeatTag items={[{ at: 0, text: "LEONOV'S TEST" }, { at: b, text: "NEARLY A MINUTE", color: colors.gold }]} />
    </Navy>
  );
};

/** 97: a minute to fix vs. twenty seconds to act; BACKUP PLAN struck, A HOPE written in. */
const Shot97: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(97, 0);
  const g1 = ramp(f, 6, 40);
  const g2 = ramp(f, at(97, "S131:failure"), at(97, "S131:failure") + 20);
  const W = 1100 / 60;
  const strike = ramp(f, at(97, "S131:plan"), at(97, "S131:plan") + 12);
  const bar = (y: number, secs: number, g: number, color: string, label: string, val: string) => (
    <>
      <div style={{ position: "absolute", left: 420, top: y - 52, opacity: Math.min(1, g * 3), ...mono, fontSize: 28, letterSpacing: 4, color: INK }}>{label}</div>
      <div style={{ position: "absolute", left: 420, top: y, height: 70, width: secs * W * g, background: color, border: `3px solid ${OUT}` }} />
      <div style={{ position: "absolute", left: 440 + secs * W * g, top: y + 12, opacity: g, ...mono, fontSize: 40, color }}>{val}</div>
    </>
  );
  return (
    <Navy>
      {bar(300, 60, g1, colors.gold, "CLOSING THE VALVE BY HAND", "~60 S")}
      {bar(480, 20, g2, colors.redBright, "USEFUL CONSCIOUSNESS", "<20 S")}
      <Struck text="BACKUP PLAN" strike={strike} y={720} size={70} p={ramp(f, at(97, "S131:backup") - 4, at(97, "S131:backup") + 6)} />
      <Big text="A HOPE" y={830} size={80} color={colors.gold} p={ramp(f, b, b + 10)} />
      <BeatTag items={[{ at: 0, text: "60 S FIX · 20 S FAILURE" }, { at: b, text: "A HOPE", color: colors.gold }]} />
    </Navy>
  );
};

/** 98: the paperwork: a stack of files, stamped CLASSIFIED. */
const Shot98: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      {[0, 1, 2, 3].map((i) => (
        <Sheet key={i} x={960 + (i - 1.5) * 16} y={520 - i * 14} w={760} h={460} title={i === 3 ? "SOYUZ 11 · FILE" : ""} rot={[-4, 3, -2, 1][i]} p={ramp(f, i * 3, i * 3 + 10)}>
          {i === 3 ? <Lines n={6} /> : null}
        </Sheet>
      ))}
      <StampBox text="CLASSIFIED" x={980} y={540} p={ramp(f, 35, 45)} />
      <TopTag from={2}>THE PAPERWORK</TopTag>
    </Navy>
  );
};

/** 99: the years go by: 1971 → 1973, a bar for "almost two years". */
const Shot99: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(99);
  const yr = ramp(f, 14, L - 30, 0, 1.85, (x) => x);
  const year = 1971 + Math.floor(yr + 0.45);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 450, translate: "-50% -50%", opacity: ramp(f, 0, 10), border: `4px solid ${colors.gold}`, background: "rgba(7,11,24,0.6)", padding: "18px 60px" }}>
        <div style={{ ...mono, fontSize: 170, letterSpacing: 10, color: colors.gold }}>{year}</div>
      </div>
      <div style={{ position: "absolute", left: 460, top: 680, width: 1000, height: 18, background: "rgba(233,241,251,0.12)", opacity: ramp(f, 4, 14) }}>
        <div style={{ height: "100%", width: `${(yr / 2) * 100}%`, background: colors.gold }} />
      </div>
      <div style={{ position: "absolute", left: 460, top: 716, opacity: ramp(f, 4, 14), ...mono, fontSize: 26, letterSpacing: 4, color: "#9aa6ba" }}>JUNE 1971</div>
      <div style={{ position: "absolute", left: 1460, top: 716, translate: "-100% 0", opacity: ramp(f, L - 40, L - 28), ...mono, fontSize: 26, letterSpacing: 4, color: INK }}>ALMOST 2 YEARS LATER</div>
      <TopTag from={4}>CAUSE NOT MADE PUBLIC FOR ~2 YEARS</TopTag>
    </Navy>
  );
};

/** A generic long-stay station: one big workshop tank, a docking adapter, solar wings. Built along +X. */
const GenericStation: React.FC = () => {
  const white = useToon("#dcdccf");
  const gold = useToon("#c9a25a");
  const dark = useToon("#5a6158");
  const cell = useToon(colors.panel);
  const cyl = (r0: number, r1: number, x0: number, x1: number, m: THREE.Material, key: string) => (
    <mesh key={key} position={[(x0 + x1) / 2, 0, 0]} rotation={[0, 0, -Math.PI / 2]} material={m}>
      <cylinderGeometry args={[r1, r0, x1 - x0, 28]} />
      <Ol />
    </mesh>
  );
  return (
    <group>
      {cyl(3.3, 3.3, -7, 5, white, "ws")}
      {cyl(3.3, 1.6, 5, 6.2, gold, "cone")}
      {cyl(1.6, 1.6, 6.2, 10.2, white, "am")}
      {cyl(1.1, 1.1, 10.2, 12.4, dark, "mda")}
      {/* workshop wing */}
      <mesh position={[-1, 3.3 + 4.2, 0]} material={cell}>
        <boxGeometry args={[9, 8, 0.08]} />
        <Ol />
      </mesh>
      <mesh position={[-1, 3.45, 0]} material={dark}>
        <boxGeometry args={[1.2, 0.4, 0.5]} />
      </mesh>
      {/* telescope mount with four panels in an X */}
      <group position={[11.3, 2.8, 0]}>
        <mesh material={gold}>
          <cylinderGeometry args={[1.1, 1.1, 1.8, 20]} />
          <Ol />
        </mesh>
        {[0, 1, 2, 3].map((i) => (
          <group key={i} rotation={[(i * Math.PI) / 2 + Math.PI / 4, 0, 0]}>
            <mesh position={[0, 0, 3.4]} material={cell}>
              <boxGeometry args={[0.06, 2.6, 4.6]} />
              <Ol />
            </mesh>
          </group>
        ))}
      </group>
    </group>
  );
};

/** 100: NASA's question, over a generic long-stay station in orbit. */
const Shot100: React.FC = () => {
  const f = useCurrentFrame();
  const L = shotLen(100);
  const cam = camAt({ position: [-44, 13, 56], target: [3, 1.5, 0], fov: 40 }, { position: [-40, 12, 51], target: [3, 1.5, 0], fov: 40 }, L, f);
  return (
    <AbsoluteFill>
      <OrbitScene camera={cam} spin={0.5}>
        <group rotation={[0.25, 0.4, 0.06]}>
          <GenericStation />
        </group>
      </OrbitScene>
      <div style={{ position: "absolute", left: 1290, top: 400, translate: "-50% -50%", opacity: ramp(f, at(100, "S135:weightlessness") - 4, at(100, "S135:weightlessness") + 8), ...mono, fontSize: 150, color: colors.gold }}>?</div>
      <TopTag from={4}>NASA: IS WEIGHTLESSNESS FATAL?</TopTag>
    </AbsoluteFill>
  );
};

/** 101: NASA doctor Charles Berry: "no"; beat: he was right. */
const Shot101: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(101, 0);
  return (
    <Navy>
      <CrewCard name="Charles Berry" role="NASA DOCTOR" x={760} y={500} w={560} p={ramp(f, 0, 14)} />
      <div style={{ position: "absolute", left: 1300, top: 470, translate: "0 -50%", opacity: ramp(f, at(101, "S136:insisted"), at(101, "S136:insisted") + 10), ...mono, fontSize: 36, letterSpacing: 3, color: INK, lineHeight: 1.5 }}>
        WEIGHTLESSNESS
        <br />
        CAN KILL YOU?
        <br />
        <span style={{ color: colors.gold, fontSize: 64 }}>NO.</span>
      </div>
      <Mark kind="check" x={1610} y={640} s={1.3} p={ramp(f, b, b + 12)} />
      <BeatTag items={[{ at: 0, text: 'CHARLES BERRY · NASA: "NO"' }, { at: b, text: "HE WAS RIGHT", color: colors.ok }]} />
    </Navy>
  );
};

/** 102: the most important safety finding, stamped SECRET. */
const Shot102: React.FC = () => {
  const f = useCurrentFrame();
  const s = at(102, "S138:secret");
  return (
    <Navy>
      <Sheet x={960} y={510} w={820} h={560} title="SAFETY FINDING" rot={-1.5} p={ramp(f, 0, 14)}>
        <div style={{ ...mono, fontSize: 30, letterSpacing: 2, color: colors.ink, marginTop: 26, lineHeight: 1.45 }}>
          CABIN AIR LOST THROUGH
          <br />
          A BREATHING VALVE.
        </div>
        <Lines n={4} />
      </Sheet>
      <StampBox text="SECRET" x={1000} y={560} p={ramp(f, s + 2, s + 12)} size={110} />
      <TopTag from={4}>A STATE SECRET</TopTag>
    </Navy>
  );
};

export const CH6: Record<number, React.FC> = {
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
};
