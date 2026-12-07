import React, { useMemo } from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import * as THREE from "three";
import { cueFrame, shotByNumber } from "../data";
import { DRAG_X1, RWY_L_Z, RWY_LEN, RWY_W } from "../three/Airfield";
import { Plume, Sparks } from "../three/Effects";
import { Jet767 } from "../three/Jet767";
import { SKY_CRUISE } from "../three/Sky";
import { CameraSpec, toScreen } from "../three/World";
import { colors, fonts } from "../theme";
import { DataBox, GridBackground, Label, ParchmentCard, useEnter } from "../ui";
import { CruiseScene, useAbs } from "./Chapter1";
import { FieldScene } from "./Chapter6";
import { ChapterCard, clamp, lerp, local, mix3, PlaneIcon } from "./common";
import type { V3 } from "./common";

const ease = Easing.inOut(Easing.cubic);
const GREEN = "#3fae5a";

const rise = (p: number): React.CSSProperties => ({ opacity: p, transform: `translateY(${interpolate(p, [0, 1], [24, 0])}px)` });

const TopCard: React.FC<{ text: React.ReactNode; p: number; size?: number; color?: string; top?: number }> = ({ text, p, size = 54, color, top = 80 }) => (
  <AbsoluteFill style={{ alignItems: "center", top }}>
    <div style={{ ...rise(p), height: "fit-content" }}>
      <ParchmentCard style={{ fontSize: size, fontWeight: 700, letterSpacing: 4, color }}>{text}</ParchmentCard>
    </div>
  </AbsoluteFill>
);

/* ------------------------------------------------------------------ the landing, as one motion */

const V0 = 2.5; // m per frame on final (~145 knots)
const X_STOP = -330; // main gear position when the jet stops
const SLOPE = 0.14; // steep, slipping approach
const NOSE_PITCH = 0.147; // nose on the concrete

/** Key frames of the landing, from the narration. */
const K = () => ({
  cross: cueFrame("S128:crosses"),
  straight: cueFrame("S129:straightens"),
  touch: cueFrame("S130:hit"),
  burst: cueFrame("S131:tires"),
  collapse: cueFrame("S132:collapses"),
  brake: cueFrame("S133:brakes"),
  stop: cueFrame("S134:stops"),
});

type JetState = { x: number; y: number; yaw: number; roll: number; pitch: number; noseCollapse: number; speed: number };

/** Where the jet is at absolute frame `t`: main-gear contact point (x, y) on the left runway's centerline. */
const jetAt = (t: number): JetState => {
  const k = K();
  const N = k.stop - k.touch;
  const xTouch = X_STOP + (V0 * N) / 2;
  let x: number;
  let speed: number;
  if (t <= k.touch) {
    x = xTouch + V0 * (k.touch - t);
    speed = V0;
  } else if (t < k.stop) {
    const r = k.stop - t;
    x = X_STOP + (V0 * r * r) / (2 * N);
    speed = (V0 * r) / N;
  } else {
    x = X_STOP;
    speed = 0;
  }
  const yS = 10;
  const y =
    t < k.straight
      ? yS + SLOPE * V0 * (k.straight - t)
      : interpolate(t, [k.straight, k.touch], [yS, 0], { ...clamp, easing: Easing.out(Easing.quad) });
  const slipIn = interpolate(t, [k.cross - 10, k.cross + 40], [0, 1], { ...clamp, easing: ease });
  const slipOut = interpolate(t, [k.straight - 6, k.straight + 16], [1, 0], { ...clamp, easing: ease });
  const slip = Math.min(slipIn, slipOut);
  const flare = interpolate(t, [k.straight, k.touch - 6, k.touch + 8], [0, -0.06, 0], clamp);
  const noseCollapse = interpolate(t, [k.collapse - 2, k.collapse + 10], [0, 1], { ...clamp, easing: Easing.in(Easing.quad) });
  return { x, y, yaw: 0.36 * slip, roll: -0.24 * slip, pitch: flare + NOSE_PITCH * noseCollapse, noseCollapse, speed };
};

/** World matrix of the jet: contact point at (x, y, runway z), heading -x. */
const jetMatrix = (s: JetState) => {
  const m = new THREE.Matrix4();
  const o = new THREE.Object3D();
  o.position.set(s.x, s.y, RWY_L_Z);
  o.rotation.set(0, Math.PI + s.yaw, 0);
  o.updateMatrix();
  m.copy(o.matrix);
  m.multiply(new THREE.Matrix4().makeRotationX(s.roll));
  m.multiply(new THREE.Matrix4().makeRotationZ(-s.pitch));
  m.multiply(new THREE.Matrix4().makeTranslation(2.2, 5.5, 0));
  return m;
};

/** A point on the jet (jet-local coordinates) in world space. */
const onJet = (s: JetState, p: V3): V3 => {
  const v = new THREE.Vector3(...p).applyMatrix4(jetMatrix(s));
  return [v.x, v.y, v.z];
};

const NOSE_BOTTOM: V3 = [20, -2.3, 0];
const WHEELS: V3[] = [-1, 1].flatMap((sd) => [0.7, -0.7].map((dx) => [-2.2 + dx, -4.9, sd * 4.6] as V3));

/** The landing jet with its effects. */
const LandingJet: React.FC<{ abs: number; slides?: number; fire?: number; spray?: number }> = ({ abs, slides = 0, fire = 0, spray = 0 }) => {
  const s = jetAt(abs);
  const k = K();
  const m = useMemo(() => jetMatrix(s), [s.x, s.y, s.yaw, s.roll, s.pitch]); // eslint-disable-line react-hooks/exhaustive-deps
  const nose = onJet(s, NOSE_BOTTOM);
  const scraping = abs >= k.collapse + 8 && abs < k.stop ? Math.min(1, s.speed / 0.6) : 0;
  const brakeGlow = interpolate(abs, [k.brake - 4, k.brake + 10, k.stop + 60, k.stop + 160], [0, 1, 1, 0], clamp);
  const glowMat = useMemo(() => new THREE.MeshBasicMaterial({ color: new THREE.Color("#3a0a00").lerp(new THREE.Color("#ff5a1a"), brakeGlow) }), [brakeGlow]);
  return (
    <group>
      <group matrixAutoUpdate={false} matrix={m}>
        <Jet767 gear={1} noseGear={1} noseCollapse={s.noseCollapse} rat={1} ratSpin={abs * 0.9} lit={0.3} />
        {brakeGlow > 0
          ? WHEELS.map((w, i) => (
              <mesh key={i} position={[w[0], w[1], w[2] + (w[2] > 0 ? 0.24 : -0.24)]} material={glowMat}>
                <cylinderGeometry args={[0.45, 0.45, 0.1, 14]} />
              </mesh>
            ))
          : null}
        {slides > 0 ? <Slides p={slides} /> : null}
      </group>
      {/* tire smoke at touchdown, then the bursts */}
      <Plume origin={[jetAt(k.touch).x - 2.2, 0.5, RWY_L_Z]} age={abs - k.touch} life={50} count={16} drift={[8, 4, 0]} spread={9} size={[0.8, 4]} color="#e9e4da" opacity={0.65} once />
      <Plume origin={[jetAt(k.burst).x - 2.2, 0.6, RWY_L_Z - 4.6]} age={abs - k.burst} life={45} count={12} drift={[10, 3, -2]} spread={3} size={[0.6, 3.5]} color="#4a4a4a" opacity={0.7} once seed={30} />
      <Plume origin={[jetAt(k.burst).x - 2.2, 0.6, RWY_L_Z + 4.6]} age={abs - k.burst} life={45} count={12} drift={[10, 3, 2]} spread={3} size={[0.6, 3.5]} color="#4a4a4a" opacity={0.7} once seed={60} />
      {/* nose on the concrete: sparks and a trail of grit */}
      <Sparks origin={[nose[0], 0.2, nose[2]]} dir={[1, 0, 0]} age={abs} strength={scraping} />
      <Plume origin={[nose[0] + 2, 0.4, nose[2]]} age={abs - k.collapse - 8} life={40} count={14} drift={[12, 3, 0]} spread={2} size={[0.5, 2.5]} color="#c9bfae" opacity={0.5} strength={scraping} seed={90} />
      {/* dust hanging in the air after the stop */}
      <Plume origin={[X_STOP - 10, 1, RWY_L_Z]} age={abs - k.stop + 30} life={150} count={20} drift={[6, 6, 0]} spread={30} size={[2, 7]} color="#d7c9a8" opacity={interpolate(abs, [k.stop, k.stop + 200], [0.3, 0], clamp)} once seed={120} />
      {/* small fire in the nose, then extinguisher spray */}
      {fire > 0 ? (
        <>
          <Plume origin={[nose[0] - 1, 1.5, nose[2]]} age={abs} life={50} count={16} drift={[3, 10, 1]} spread={1.2} size={[0.4, 2]} color="#3b3a3a" opacity={0.5} strength={fire} seed={150} />
          <Plume origin={[nose[0] - 0.5, 0.8, nose[2]]} age={abs} life={10} count={6} drift={[0, 1.5, 0]} spread={0.8} size={[0.3, 0.7]} color="#ff7a1a" opacity={0.9} strength={fire * (1 - spray)} seed={170} />
        </>
      ) : null}
      {spray > 0 ? (
        <>
          <Plume origin={[nose[0] - 3, 1.3, nose[2] - 6]} age={abs} life={16} count={14} drift={[1, 0.5, 5]} spread={0.6} size={[0.3, 1.6]} color="#ffffff" opacity={0.8} strength={spray} seed={190} />
          <Plume origin={[nose[0] - 2, 1.3, nose[2] + 6]} age={abs} life={16} count={14} drift={[1, 0.5, -5]} spread={0.6} size={[0.3, 1.6]} color="#ffffff" opacity={0.8} strength={spray} seed={210} />
        </>
      ) : null}
    </group>
  );
};

/** Escape slides (jet-local): two front doors and two rear doors. The rear ones end up steep. */
const DOORS: { x: number; z: number }[] = [
  { x: 14.2, z: -2.5 },
  { x: 14.2, z: 2.5 },
  { x: -15.8, z: -2.45 },
  { x: -15.8, z: 2.45 },
];
const Slides: React.FC<{ p: number }> = ({ p }) => {
  const yellow = useMemo(() => new THREE.MeshToonMaterial({ color: "#f2c230" }), []);
  return (
    <group>
      {DOORS.map((d, i) => {
        const len = (d.x > 0 ? 8.5 : 9.5) * p;
        // slide hangs out from the door sill (local y ≈ -0.6) down and out to the side
        const out = d.z > 0 ? 1 : -1;
        const down = d.x > 0 ? 0.85 : 1.25; // angle below horizontal, local frame (the rear is steeper once pitched)
        const dir = new THREE.Vector3(0, -Math.sin(down), out * Math.cos(down)).normalize();
        const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, out), dir);
        const mid = new THREE.Vector3(d.x, -0.6, d.z).addScaledVector(dir, len / 2);
        return (
          <mesh key={i} position={mid} quaternion={q} material={yellow}>
            <boxGeometry args={[1.8, 0.25, len]} />
          </mesh>
        );
      })}
    </group>
  );
};

/* ------------------------------------------------------------------ shots */

/** Shot 87: under the wings, the main gear drops on its own weight. */
export const Shot87: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(87);
  const { durationInFrames: d } = shotByNumber(87);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  const dropAt = local(87, "S121:drop");
  // falls under gravity, then a small bounce as it reaches the stop
  const gear = interpolate(f, [dropAt, dropAt + 16, dropAt + 20, dropAt + 24], [0, 1, 0.93, 1], { ...clamp, easing: Easing.in(Easing.quad) });
  const card = useEnter(local(87, "S121:gravity") - 6, 200, 16);
  return (
    <AbsoluteFill>
      <CruiseScene
        camera={{ position: mix3(p, [-14, -12, 18], [-10, -11, 15]), target: [-1, -4, 2], fov: 46 }}
        abs={abs}
        leftStop={-1}
        rightStop={-1}
        contrails={false}
        clouds={false}
        jet={{ gear, noseGear: gear, rat: 1, ratSpin: abs * 0.9 }}
      />
      <TopCard text="GEAR DOWN BY GRAVITY" p={card} />
      <ChapterCard number={6} title="THE LANDING" outAt={20} />
    </AbsoluteFill>
  );
};

/** Gear position lights: nose on top, the mains below. */
const GearLight: React.FC<{ label: string; green: boolean; x: number; y: number }> = ({ label, green, x, y }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", display: "flex", flexDirection: "column", alignItems: "center", gap: 14 }}>
    <div
      style={{
        width: 150,
        height: 150,
        borderRadius: 22,
        background: green ? "#2fd15a" : "#e0342b",
        border: "8px solid #111",
        boxShadow: `0 0 50px ${green ? "rgba(47,209,90,0.8)" : "rgba(224,52,43,0.8)"}`,
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        fontFamily: fonts.mono,
        fontWeight: 700,
        fontSize: 32,
        color: "#111",
      }}
    >
      {green ? "DOWN" : "UNSAFE"}
    </div>
    <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: colors.parchment, letterSpacing: 3 }}>{label}</div>
  </div>
);

/** Shot 88: gear lights; the mains go green, the nose stays red. */
export const Shot88: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(88);
  const noseAt = shot.beats[0].at;
  const lockAt = local(88, "S122:lock");
  const z = lerp(f, 0, shot.durationInFrames, 1, 1.06, Easing.linear);
  const card = useEnter(lockAt - 4, 200, 16);
  const card2 = useEnter(noseAt + 2, 200, 16);
  const blink = f >= noseAt ? Math.floor((f - noseAt) / 8) % 2 === 0 : true;
  return (
    <GridBackground>
      <AbsoluteFill style={{ scale: String(z) }}>
        <div style={{ position: "absolute", left: 960, top: 600, translate: "-50% -50%", width: 760, height: 560, background: "#2b2f35", border: "6px solid #111", borderRadius: 24, boxShadow: "14px 16px 0 rgba(0,0,0,0.45)" }} />
        <div style={{ opacity: blink ? 1 : 0.45 }}>
          <GearLight label="NOSE" green={false} x={960} y={470} />
        </div>
        <GearLight label="LEFT" green={f >= lockAt} x={780} y={700} />
        <GearLight label="RIGHT" green={f >= lockAt} x={1140} y={700} />
      </AbsoluteFill>
      {f < noseAt ? <TopCard text="MAIN GEAR: LOCKED" p={card} color={GREEN} /> : <TopCard text="NOSE GEAR: NOT LOCKED" p={card2} color={colors.redBright} />}
    </GridBackground>
  );
};

/** Shot 89: the approach profile is above the glide slope; projected path overshoots. */
export const Shot89: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(89);
  const overAt = shot.beats[0].at;
  const RW0 = 880;
  const RW1 = 1500;
  const GY = 800;
  // normal 3° slope (drawn steeper for legibility) and the jet's high path
  const slope = (x: number) => GY - (RW0 + 40 - x) * 0.3;
  const high = (x: number) => GY - 150 - (RW0 + 40 - x) * 0.3;
  const draw = interpolate(f, [4, 30], [0, 1], { ...clamp, easing: ease });
  const jetX = interpolate(f, [0, overAt], [260, 520], clamp);
  const proj = interpolate(f, [overAt, overAt + 30], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const card = useEnter(local(89, "S124:high") - 4, 200, 16);
  const pX0 = jetX;
  const pts = Array.from({ length: 31 }, (_, i) => {
    const x = pX0 + (RW1 + 80 - pX0) * (i / 30) * proj;
    // the projected path: a straight continuation from the high path, meeting the ground past the runway end
    const yy = high(pX0) + (x - pX0) * ((GY - high(pX0)) / (RW1 + 80 - pX0));
    return `${x.toFixed(1)},${yy.toFixed(1)}`;
  }).join(" ");
  const z = lerp(f, 0, shot.durationInFrames, 1, 1.05, Easing.linear);
  return (
    <GridBackground>
      <AbsoluteFill style={{ scale: String(z) }}>
        <svg width={1920} height={1080}>
          <line x1={120} y1={GY} x2={1820} y2={GY} stroke="rgba(244,239,226,0.5)" strokeWidth={4} />
          <rect x={RW0} y={GY - 6} width={RW1 - RW0} height={12} fill={colors.runway} stroke={colors.parchment} strokeWidth={3} />
          <text x={(RW0 + RW1) / 2} y={GY + 56} textAnchor="middle" fontFamily={fonts.mono} fontSize={34} fill={colors.parchment}>
            RUNWAY
          </text>
          <line x1={200} y1={slope(200)} x2={200 + (RW0 + 40 - 200) * draw} y2={slope(200 + (RW0 + 40 - 200) * draw)} stroke={GREEN} strokeWidth={5} strokeDasharray="16 12" />
          <text x={260} y={slope(260) + 60} fontFamily={fonts.mono} fontSize={30} fill={GREEN} opacity={draw}>
            NORMAL APPROACH
          </text>
          <line x1={120} y1={high(120)} x2={jetX} y2={high(jetX)} stroke={colors.amber} strokeWidth={6} />
          {proj > 0 ? <polyline points={pts} fill="none" stroke={colors.redBright} strokeWidth={6} strokeDasharray="14 10" /> : null}
          {proj > 0.95 ? (
            <g stroke={colors.redBright} strokeWidth={9} strokeLinecap="round">
              <line x1={RW1 + 50} y1={GY - 30} x2={RW1 + 110} y2={GY + 30} />
              <line x1={RW1 + 110} y1={GY - 30} x2={RW1 + 50} y2={GY + 30} />
            </g>
          ) : null}
        </svg>
        <div style={{ position: "absolute", left: jetX, top: high(jetX), translate: "-50% -50%", rotate: `${(Math.atan(0.3) * 180) / Math.PI + 90}deg` }}>
          <PlaneIcon size={110} color={colors.parchment} />
        </div>
        <div style={{ position: "absolute", left: RW1 + 80, top: GY - 110, translate: "-50% -50%", fontFamily: fonts.mono, fontWeight: 700, fontSize: 40, color: colors.redBright, opacity: proj > 0.95 ? 1 : 0, whiteSpace: "nowrap" }}>
          OVERSHOOT
        </div>
      </AbsoluteFill>
      <TopCard text="TOO HIGH" p={card} color={colors.amber} />
    </GridBackground>
  );
};

/** Shot 90: chase camera behind the jet, the runway ahead. */
export const Shot90: React.FC = () => {
  const abs = useAbs(90);
  const s = jetAt(abs);
  const cam: CameraSpec = { position: [s.x + 70, s.y + 18, RWY_L_Z + 22], target: [s.x - 400, s.y * 0.3, RWY_L_Z], fov: 46 };
  return (
    <AbsoluteFill>
      <FieldScene camera={cam} frame={abs}>
        <LandingJet abs={abs} />
      </FieldScene>
    </AbsoluteFill>
  );
};

/** Shot 91: FORWARD SLIP card. */
export const Shot91: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(91);
  const p = useEnter(2, 12, 20);
  const sub = useEnter(local(91, "S127:glider") - 4, 200, 16);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
        <div style={{ opacity: p, scale: String(lerp(f, 0, d, 1, 1.06, Easing.linear) * interpolate(p, [0, 1], [0.85, 1])), textAlign: "center" }}>
          <ParchmentCard style={{ padding: "30px 80px" }}>
            <div style={{ fontSize: 130, fontWeight: 700, letterSpacing: 12 }}>FORWARD SLIP</div>
          </ParchmentCard>
          <div style={{ marginTop: 34, fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 600, fontSize: 54, color: colors.parchment, ...rise(sub) }}>a glider pilot&apos;s trick</div>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/** Rear view of a jet with crossed controls: rudder one way, ailerons the other. */
const ControlsInset: React.FC<{ p: number }> = ({ p }) => (
  <div style={{ background: "rgba(11,19,41,0.86)", border: `3px solid ${colors.parchment}`, padding: "16px 22px", width: 440 }}>
    <svg width={440} height={210} viewBox="0 0 440 210">
      <g transform={`rotate(${-12 * p} 220 120)`}>
        <rect x={20} y={112} width={400} height={14} rx={6} fill={colors.parchment} />
        <circle cx={220} cy={120} r={34} fill={colors.parchment} />
        <rect x={214} y={30} width={12} height={66} fill={colors.parchment} />
        {/* rudder deflected */}
        <rect x={214} y={34} width={10} height={56} fill={colors.lb} transform={`rotate(${-28 * p} 220 34)`} />
        {/* ailerons: left up, right down */}
        <rect x={28} y={112} width={60} height={10} fill={colors.kg} transform={`rotate(${-22 * p} 88 117)`} />
        <rect x={352} y={116} width={60} height={10} fill={colors.kg} transform={`rotate(${-22 * p} 352 121)`} />
      </g>
    </svg>
    <div style={{ fontFamily: fonts.mono, fontSize: 26, color: colors.parchment, display: "flex", justifyContent: "space-between" }}>
      <span style={{ color: colors.lb }}>RUDDER ←</span>
      <span style={{ color: colors.kg }}>→ AILERONS</span>
    </div>
  </div>
);

/** Shot 92: head-on, the jet yaws sideways and banks: crossed controls. */
export const Shot92: React.FC = () => {
  const abs = useAbs(92);
  const s = jetAt(abs);
  const cam: CameraSpec = { position: [s.x - 140, s.y + 6, RWY_L_Z - 18], target: [s.x, s.y + 2, RWY_L_Z], fov: 34 };
  const k = K();
  const inset = interpolate(abs, [k.cross - 6, k.cross + 30], [0, 1], { ...clamp, easing: ease });
  const brakeAt = local(92, "S128:brake");
  const body = toScreen(cam, onJet(s, [0, 0, 0]));
  return (
    <AbsoluteFill>
      <FieldScene camera={cam} frame={abs}>
        <LandingJet abs={abs} />
      </FieldScene>
      <div style={{ position: "absolute", left: 80, top: 80, opacity: Math.min(1, inset * 2) }}>
        <ControlsInset p={inset} />
      </div>
      <Label text="CROSSED CONTROLS" sub="THE FUSELAGE AS A BRAKE" x={Math.min(1450, body[0] + 420)} y={200} pinX={body[0]} pinY={body[1]} from={brakeAt - 14} fontSize={46} />
    </AbsoluteFill>
  );
};

/** Shot 93: side view; a steep drop, then he straightens just before the runway. */
export const Shot93: React.FC = () => {
  const abs = useAbs(93);
  const s = jetAt(abs);
  const camPos: V3 = [180, 4, RWY_L_Z - 150];
  const cam: CameraSpec = { position: camPos, target: [s.x, s.y + 3, RWY_L_Z], fov: 30 };
  return (
    <AbsoluteFill>
      <FieldScene camera={cam} frame={abs}>
        <LandingJet abs={abs} />
      </FieldScene>
    </AbsoluteFill>
  );
};

/** Shot 94: the main wheels touch; beat: tires burst. */
export const Shot94: React.FC = () => {
  const abs = useAbs(94);
  const k = K();
  const xT = jetAt(k.touch).x;
  const s = jetAt(abs);
  const cam: CameraSpec = { position: [xT - 95, 2.4, RWY_L_Z - 48], target: [s.x - 4, 3, RWY_L_Z], fov: 38 };
  const flash = interpolate(abs, [k.burst - 1, k.burst + 1, k.burst + 6], [0, 0.5, 0], clamp);
  return (
    <AbsoluteFill>
      <FieldScene camera={cam} frame={abs}>
        <LandingJet abs={abs} />
      </FieldScene>
      <AbsoluteFill style={{ background: `rgba(255,240,200,${flash})` }} />
    </AbsoluteFill>
  );
};

/** Shot 95: the nose gear folds, the nose scrapes in a shower of sparks; beat: brakes glow, guardrail between the gear. */
export const Shot95: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(95);
  const shot = shotByNumber(95);
  const brakeAt = shot.beats[0].at;
  const s = jetAt(abs);
  const nose = onJet(s, NOSE_BOTTOM);
  if (f >= brakeAt) {
    // low behind the jet: the guardrail runs between the main gear, brakes glowing
    const cam: CameraSpec = { position: [s.x + 60, 5.5, RWY_L_Z + 10], target: [s.x - 6, 1.2, RWY_L_Z], fov: 40 };
    const g = toScreen(cam, [s.x + 8, 0.6, RWY_L_Z]);
    return (
      <AbsoluteFill>
        <FieldScene camera={cam} frame={abs}>
          <LandingJet abs={abs} />
        </FieldScene>
        <Label text="GUARDRAIL" sub="BETWEEN THE MAIN WHEELS" x={Math.min(1500, g[0] + 360)} y={220} pinX={g[0]} pinY={g[1]} from={brakeAt + 4} fontSize={42} />
      </AbsoluteFill>
    );
  }
  // tracking alongside, low, near the nose
  const cam: CameraSpec = { position: [s.x - 26, 3.2, RWY_L_Z - 30], target: [nose[0] + 4, 2.2, RWY_L_Z], fov: 44 };
  return (
    <AbsoluteFill>
      <FieldScene camera={cam} frame={abs}>
        <LandingJet abs={abs} />
      </FieldScene>
    </AbsoluteFill>
  );
};

/** Shot 96: wide from the crowd end; the jet stops; distance to the people. */
export const Shot96: React.FC = () => {
  const abs = useAbs(96);
  const zEdge = RWY_L_Z - RWY_W / 2;
  const cam: CameraSpec = { position: [-445, 24, zEdge - 210], target: [-445, 0, RWY_L_Z - 25], fov: 40 };
  const s = jetAt(abs);
  const nose = toScreen(cam, onJet(s, [24, -1.5, 0]));
  const people = toScreen(cam, [-470, 0.8, zEdge - 6]);
  const k = K();
  const line = interpolate(abs, [k.stop + 4, k.stop + 22], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const card = useEnter(local(96, "S134:few") - 4, 200, 16);
  const midX = (nose[0] + people[0]) / 2;
  const y = Math.max(nose[1], people[1]) + 40;
  return (
    <AbsoluteFill>
      <FieldScene camera={cam} frame={abs}>
        <LandingJet abs={abs} />
      </FieldScene>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g stroke={colors.white} strokeWidth={5} opacity={line} style={{ filter: "drop-shadow(2px 3px 0 rgba(0,0,0,0.5))" }}>
          <line x1={people[0]} y1={y} x2={people[0] + (nose[0] - people[0]) * line} y2={y} />
          <line x1={people[0]} y1={y - 18} x2={people[0]} y2={y + 18} />
          {line > 0.98 ? <line x1={nose[0]} y1={y - 18} x2={nose[0]} y2={y + 18} /> : null}
        </g>
      </svg>
      <div style={{ position: "absolute", left: midX, top: y + 70, translate: "-50% -50%" }}>
        <div style={rise(card)}>
          <ParchmentCard style={{ fontSize: 44, fontWeight: 700, letterSpacing: 4, padding: "8px 26px", whiteSpace: "nowrap" }}>A FEW HUNDRED FEET</ParchmentCard>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** Shot 97 (music only): dust settles; the jet nose-down on the strip in evening light. */
export const Shot97: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(97);
  const { durationInFrames: d } = shotByNumber(97);
  const a = lerp(f, 0, d, 0.9, 1.5, Easing.inOut(Easing.sin));
  const c: V3 = [X_STOP + 6, 4, RWY_L_Z];
  const cam: CameraSpec = { position: [c[0] - Math.cos(a) * 85, 16, c[2] - Math.sin(a) * 85], target: c, fov: 40 };
  return (
    <AbsoluteFill>
      <FieldScene camera={cam} frame={abs}>
        <LandingJet abs={abs} />
      </FieldScene>
    </AbsoluteFill>
  );
};

/** Shot 98: smoke from the nose. */
export const Shot98: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(98);
  const { durationInFrames: d } = shotByNumber(98);
  const s = jetAt(abs);
  const nose = onJet(s, NOSE_BOTTOM);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  const cam: CameraSpec = { position: mix3(p, [nose[0] - 26, 4, RWY_L_Z - 22], [nose[0] - 22, 3.6, RWY_L_Z - 19]), target: [nose[0] + 2, 3, RWY_L_Z], fov: 44 };
  const pin = toScreen(cam, [nose[0] - 1, 2.5, nose[2]]);
  return (
    <AbsoluteFill>
      <FieldScene camera={cam} frame={abs}>
        <LandingJet abs={abs} fire={interpolate(f, [0, 10], [0.4, 1], clamp)} />
      </FieldScene>
      <Label text="SMALL FIRE · NOSE" x={Math.min(1500, pin[0] + 340)} y={210} pinX={pin[0]} pinY={pin[1]} from={4} fontSize={46} />
    </AbsoluteFill>
  );
};

/** Running racer with an extinguisher. */
const Runner: React.FC<{ from: V3; to: V3; t: number; shirt: string }> = ({ from, to, t, shirt }) => {
  const k = Math.min(1, t);
  const p: V3 = [from[0] + (to[0] - from[0]) * k, 0, from[2] + (to[2] - from[2]) * k];
  const bob = k < 1 ? Math.abs(Math.sin(t * 40)) * 0.15 : 0;
  const yaw = Math.atan2(-(to[2] - from[2]), to[0] - from[0]);
  const mats = useMemo(
    () => ({
      top: new THREE.MeshToonMaterial({ color: shirt }),
      legs: new THREE.MeshToonMaterial({ color: "#2e3a52" }),
      skin: new THREE.MeshToonMaterial({ color: "#d9a982" }),
      red: new THREE.MeshToonMaterial({ color: "#d0261e" }),
    }),
    [shirt],
  );
  return (
    <group position={[p[0], bob, p[2]]} rotation={[0, yaw, 0]}>
      <mesh position={[0, 0.45, 0]} material={mats.legs}>
        <boxGeometry args={[0.28, 0.9, 0.34]} />
      </mesh>
      <mesh position={[0, 1.15, 0]} rotation={[0, 0, -0.15]} material={mats.top}>
        <capsuleGeometry args={[0.2, 0.4, 3, 8]} />
      </mesh>
      <mesh position={[0, 1.58, 0]} material={mats.skin}>
        <sphereGeometry args={[0.13, 10, 8]} />
      </mesh>
      <mesh position={[0.25, 0.95, 0.15]} material={mats.red}>
        <cylinderGeometry args={[0.11, 0.11, 0.5, 8]} />
      </mesh>
    </group>
  );
};

/** Shot 99: racers run over with extinguishers; white spray. */
export const Shot99: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(99);
  const { durationInFrames: d } = shotByNumber(99);
  const s = jetAt(abs);
  const nose = onJet(s, NOSE_BOTTOM);
  const p = lerp(f, 0, d, 0, 1, Easing.inOut(Easing.sin));
  const cam: CameraSpec = { position: mix3(p, [nose[0] - 40, 6, RWY_L_Z - 34], [nose[0] - 34, 5, RWY_L_Z - 28]), target: [nose[0] + 4, 2, RWY_L_Z - 4], fov: 46 };
  const run = interpolate(f, [0, 56], [0, 1], clamp);
  const spray = interpolate(f, [52, 62], [0, 1], clamp);
  const fire = interpolate(f, [56, 100], [1, 0], clamp);
  const zEdge = RWY_L_Z - RWY_W / 2;
  const runners: { from: V3; to: V3; c: string }[] = [
    { from: [-470, 0, zEdge - 6], to: [nose[0] - 3, 0, RWY_L_Z - 6], c: "#2a6fb0" },
    { from: [-480, 0, zEdge - 2], to: [nose[0] - 2, 0, RWY_L_Z + 6], c: "#e0b43a" },
    { from: [-460, 0, zEdge - 10], to: [nose[0] - 6, 0, RWY_L_Z - 8], c: "#3f8f5a" },
  ];
  return (
    <AbsoluteFill>
      <FieldScene camera={cam} frame={abs}>
        <LandingJet abs={abs} fire={fire} spray={spray} />
        {runners.map((r, i) => (
          <Runner key={i} from={r.from} to={r.to} t={run * (1 - i * 0.06) + 0.06 * i * run} shirt={r.c} />
        ))}
      </FieldScene>
    </AbsoluteFill>
  );
};

/** Shot 100: slides deploy; beat: the rear slide is almost vertical. */
export const Shot100: React.FC = () => {
  const f = useCurrentFrame();
  const abs = useAbs(100);
  const shot = shotByNumber(100);
  const rearAt = shot.beats[0].at;
  const s = jetAt(abs);
  const slides = interpolate(f, [6, 22], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.4)) });
  const card = useEnter(8, 200, 16);
  if (f >= rearAt) {
    const door = onJet(s, [-15.8, -0.6, -2.45]);
    const cam: CameraSpec = { position: [door[0] - 26, 3, door[2] - 30], target: [door[0], door[1] * 0.55, door[2] - 3], fov: 40 };
    const pin = toScreen(cam, onJet(s, [-15.8, -3.8, -4.6]));
    return (
      <AbsoluteFill>
        <FieldScene camera={cam} frame={abs}>
          <LandingJet abs={abs} slides={1} />
        </FieldScene>
        <Label text="REAR SLIDE" sub="ALMOST VERTICAL" x={Math.min(1500, pin[0] + 380)} y={220} pinX={pin[0]} pinY={pin[1]} from={rearAt + 4} fontSize={46} />
      </AbsoluteFill>
    );
  }
  const c = onJet(s, [0, 0, 0]);
  const cam: CameraSpec = { position: [c[0] - 46, 10, c[2] - 62], target: [c[0] - 4, 2, c[2]], fov: 44 };
  return (
    <AbsoluteFill>
      <FieldScene camera={cam} frame={abs}>
        <LandingJet abs={abs} slides={slides} />
      </FieldScene>
      <TopCard text="EVACUATION" p={card} />
    </AbsoluteFill>
  );
};

/** Shot 101: injuries card. */
export const Shot101: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(101);
  const noneAt = shot.beats[0].at;
  const a = useEnter(4, 200, 16);
  const b = useEnter(noneAt, 12, 20);
  const z = lerp(f, 0, shot.durationInFrames, 1, 1.05, Easing.linear);
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", gap: 50, paddingBottom: 90, scale: String(z) }}>
        <div style={rise(a)}>
          <ParchmentCard style={{ fontSize: 70, fontWeight: 700, letterSpacing: 6 }}>MINOR INJURIES</ParchmentCard>
        </div>
        <div style={{ opacity: b, scale: String(interpolate(b, [0, 1], [0.85, 1])) }}>
          <ParchmentCard style={{ fontSize: 84, fontWeight: 700, letterSpacing: 6, color: GREEN }}>NO SERIOUS INJURIES</ParchmentCard>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};

/** A real photo with a slow zoom and pan, vignette, optional date tag and a credit line. */
export const ArchivePhoto: React.FC<{ src: string; f: number; dur: number; zoom: [number, number]; pan: [[number, number], [number, number]]; credit: string; tag?: string }> = ({
  src,
  f,
  dur,
  zoom,
  pan,
  credit,
  tag,
}) => {
  const k = interpolate(f, [0, dur], [0, 1], clamp);
  const z = zoom[0] + (zoom[1] - zoom[0]) * k;
  const x = pan[0][0] + (pan[1][0] - pan[0][0]) * k;
  const y = pan[0][1] + (pan[1][1] - pan[0][1]) * k;
  const tagIn = interpolate(f, [8, 22], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  return (
    <AbsoluteFill style={{ background: "#0b0d12", overflow: "hidden" }}>
      {/* blurred fill behind, so a small photo never leaves black bars */}
      <Img src={staticFile(src)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", filter: "blur(30px) brightness(0.5)", scale: "1.2" }} />
      <Img src={staticFile(src)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "contain", scale: String(z), translate: `${x}% ${y}%`, filter: "saturate(0.85) contrast(1.05) sepia(0.1)" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.6) 100%)" }} />
      {tag ? (
        <div
          style={{
            position: "absolute",
            top: 80,
            left: 80,
            opacity: tagIn,
            transform: `translateY(${interpolate(tagIn, [0, 1], [-16, 0])}px)`,
            background: colors.parchment,
            color: colors.ink,
            fontFamily: fonts.mono,
            fontWeight: 600,
            fontSize: 40,
            letterSpacing: 3,
            padding: "12px 26px",
            boxShadow: "0 8px 24px rgba(0,0,0,0.45)",
          }}
        >
          {tag}
        </div>
      ) : null}
      <div style={{ position: "absolute", right: 40, bottom: 44, fontFamily: fonts.mono, fontSize: 22, letterSpacing: 2, color: "rgba(255,255,255,0.82)", textShadow: "0 1px 4px rgba(0,0,0,0.9)" }}>{credit}</div>
    </AbsoluteFill>
  );
};

/** Shot 102: the real aircraft at Gimli; 17 minutes, 69 people, 0 dead. */
export const Shot102: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(102);
  const rows = [
    { label: "OUT OF FUEL → STOP", value: "17 MIN", at: local(102, "S141:seventeen") },
    { label: "ON BOARD", value: "69", at: local(102, "S141:sixtynine") },
    { label: "DEAD", value: "0", at: local(102, "S141:walk") },
  ].filter((r) => f >= r.at - 4);
  return (
    <AbsoluteFill>
      <ArchivePhoto src="gimli/photos/gimli-1983-faa.jpg" f={f} dur={d} zoom={[1.0, 1.08]} pan={[[0, 0], [0, -1]]} tag="23 JULY 1983 · GIMLI" credit="PHOTO: FAA · PUBLIC DOMAIN" />
      <DataBox from={local(102, "S141:seventeen") - 4} rows={rows.map((r) => ({ label: r.label, value: r.value, color: r.value === "0" ? GREEN : undefined }))} />
    </AbsoluteFill>
  );
};

/** Shot 103 (music only): a second real photo, slow push-in. */
export const Shot103: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(103);
  return <ArchivePhoto src="gimli/photos/gimli-1983-front.jpg" f={f} dur={d} zoom={[1.0, 1.1]} pan={[[0, 0], [0, 0.5]]} credit="PHOTO: WIKIMEDIA COMMONS · CC BY-SA 3.0" />;
};

// Keep these referenced so the airfield layout stays the single source of truth.
void DRAG_X1;
void RWY_LEN;
void SKY_CRUISE;
