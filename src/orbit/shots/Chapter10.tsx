import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { DecayChart, RadarScreen } from "../diagrams";
import { CableIcon, DomeIcon, SatIcon, TowerIcon } from "../icons";
import { colors, fonts } from "../theme";
import { OrbitView } from "../three/OrbitView";
import { EvidenceCard, IconTile, SpaceBg, Stamp } from "../ui";
import { CAM_NIGHT } from "./Chapter1";
import { CARD, DiagnosisCard, rowY } from "./Chapter9";
import { at, beatAt, ramp, shotLen, Tag, TopTag } from "./common";

const Center: React.FC<{ y: number; children: React.ReactNode }> = ({ y, children }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: y, display: "flex", justifyContent: "center" }}>{children}</div>
);

/** Fix label, top-left, green. */
const FixLabel: React.FC<{ text: string; from?: number }> = ({ text, from = 2 }) => (
  <div style={{ position: "absolute", left: 90, top: 80 }}>
    <Tag from={from} size={50} color={colors.ok}>
      {text}
    </Tag>
  </div>
);

/** 104: the diagnosis card flips to a green plan card. */
const Shot104: React.FC = () => {
  const f = useCurrentFrame();
  const a = ramp(f, 6, 30);
  const front = a < 0.5;
  const rot = front ? a * 180 : (a - 1) * 180;
  return (
    <SpaceBg>
      <AbsoluteFill style={{ perspective: 2400, transform: `rotateY(${rot}deg)`, transformOrigin: "640px 540px" }}>
        {front ? <DiagnosisCard filled={5} active={4} writeFrom={-100} /> : <DiagnosisCard filled={0} title="THE PLAN" green={1} />}
        {front ? <Stamp text="SINGLE POINT OF FAILURE" at={-20} x={CARD.x + CARD.w / 2 + 30} y={rowY(4) + 40} size={64} rot={-6} /> : null}
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 1250, top: 460, width: 580, textAlign: "center" }}>
        <Tag from={36} size={56} color={colors.ok}>
          THE FIXES EXIST
        </Tag>
      </div>
      <div style={{ position: "absolute", left: 1250, top: 560, width: 580, textAlign: "center" }}>
        <Tag from={at(104, "S198") - 2} size={38}>
          THEY NEED FINISHING
        </Tag>
      </div>
    </SpaceBg>
  );
};

/** 105: ban the tests: the 2022 pledge and UN vote. */
const Shot105: React.FC = () => {
  const b = beatAt(105, 0);
  return (
    <SpaceBg>
      <FixLabel text="1 · BAN THE TESTS" />
      <EvidenceCard year="2022" title="US PLEDGE · UN RESOLUTION 77/41" detail="No more destructive anti-satellite missile tests. Most of the world voted yes." from={b} y={520} />
    </SpaceBg>
  );
};

/** 106: a promise, not a treaty. */
const Shot106: React.FC = () => {
  const f = useCurrentFrame();
  const box = (x: number, label: string, solid: boolean) => (
    <div style={{ position: "absolute", left: x, top: 330, width: 520, height: 300, border: `6px ${solid ? "solid" : "dashed"} ${solid ? colors.white : "rgba(255,255,255,0.45)"}`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: fonts.mono, fontWeight: 700, fontSize: 64, letterSpacing: 6, color: solid ? colors.white : "rgba(255,255,255,0.45)" }}>
      {label}
    </div>
  );
  return (
    <SpaceBg>
      <FixLabel text="1 · BAN THE TESTS" from={-20} />
      {box(300, "PROMISE ✓", true)}
      {box(1100, "TREATY", false)}
      <Stamp text="A PROMISE, NOT A TREATY" at={at(106, "S201:treaty") - 2} x={960} y={480} size={66} />
      <Center y={760}>
        <Tag from={at(106, "S202")} size={50} color={colors.ok}>
          MAKE IT BINDING
        </Tag>
      </Center>
      <div style={{ display: "none" }}>{f}</div>
    </SpaceBg>
  );
};

/** 107: everyone's satellites share the same shells. */
const Shot107: React.FC = () => (
  <AbsoluteFill>
    <OrbitView d={shotLen(107)} t0={60} from={{ position: [0, 12, 46], target: [0, 0, 0], fov: 40 }} to={{ position: [8, 12, 42], target: [0, 0, 0], fov: 40 }} sats={{ dead: 0, lost: 0, oldDead: 0 }} />
    <TopTag from={6} size={44}>
      AN ATTACK ON ORBIT = AN ATTACK ON EVERYONE
    </TopTag>
    <Center y={800}>
      <Tag from={at(107, "S203:because")} size={40} color={colors.gold}>
        EVERYONE SHARES THE SAME SKY
      </Tag>
    </Center>
  </AbsoluteFill>
);

/** 108: clean up: a capture spacecraft grabs a dead satellite; biggest first. */
const Shot108: React.FC = () => {
  const f = useCurrentFrame();
  const [b0, b1] = [beatAt(108, 0), beatAt(108, 1)];
  const grab = b0 + 60;
  const arm = ramp(f, b0 + 20, grab);
  const down = ramp(f, grab + 20, b1 - 10);
  const tumble = f < grab ? f * 1.2 : grab * 1.2;
  const sc = 1 - ramp(f, b1 - 10, b1 + 4);
  const big = [
    { x: 360, y: 520, r: 46 },
    { x: 1500, y: 470, r: 40 },
    { x: 980, y: 560, r: 34 },
  ];
  return (
    <SpaceBg>
      {sc > 0 ? (
        <AbsoluteFill style={{ opacity: sc }}>
          <AbsoluteFill style={{ scale: "1.45", translate: "-60px -60px" }}>
          <div style={{ position: "absolute", left: 1080, top: 380 + down * 300, rotate: `${tumble}deg`, opacity: ramp(f, b0 - 6, b0 + 6) }}>
            <SatIcon size={240} broken={1} />
          </div>
          <div style={{ position: "absolute", left: 520 + down * 0, top: 400 + down * 300, opacity: ramp(f, b0 - 6, b0 + 6) }}>
            <svg width={600} height={240}>
              <rect x={20} y={70} width={150} height={100} rx={10} fill="#dfe3e8" stroke="#555" strokeWidth={5} />
              <rect x={-60} y={90} width={80} height={60} fill="#3d7bd9" />
              <line x1={170} y1={120} x2={170 + 380 * arm} y2={120} stroke="#ffd27a" strokeWidth={10} />
              <path d={`M${170 + 380 * arm} 90 l 30 30 l -30 30`} fill="none" stroke="#ffd27a" strokeWidth={10} />
            </svg>
          </div>
          </AbsoluteFill>
          <Center y={800}>
            <Tag from={b0 + 4} size={44} color={colors.ok}>
              ACTIVE DEBRIS REMOVAL
            </Tag>
          </Center>
        </AbsoluteFill>
      ) : null}
      {sc < 1 ? (
        <AbsoluteFill style={{ opacity: 1 - sc }}>
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
            <rect x={0} y={380} width={1920} height={300} fill={colors.dead} opacity={0.16} />
            {Array.from({ length: 70 }, (_, i) => (
              <circle key={i} cx={(i * 277) % 1920} cy={400 + ((i * 131) % 260)} r={3 + (i % 4) * 2} fill={colors.dead} opacity={0.7} />
            ))}
            {big.map((o, i) => (
              <g key={i} opacity={ramp(f, b1 + 6 + i * 10, b1 + 14 + i * 10)}>
                <circle cx={o.x} cy={o.y} r={o.r} fill="#c97a2a" />
                <circle cx={o.x} cy={o.y} r={o.r + 26} fill="none" stroke={colors.alert} strokeWidth={6} />
                <text x={o.x} y={o.y - o.r - 40} textAnchor="middle" fontFamily="monospace" fontWeight={700} fontSize={40} fill={colors.white}>
                  {i + 1}
                </text>
              </g>
            ))}
            <text x={1880} y={370} textAnchor="end" fontFamily="monospace" fontWeight={700} fontSize={28} fill={colors.dead}>~500 MI</text>
          </svg>
          <Center y={800}>
            <Tag from={b1 + 4} size={48} color={colors.ok}>
              BIGGEST FIRST
            </Tag>
          </Center>
        </AbsoluteFill>
      ) : null}
      <FixLabel text="2 · CLEAN UP" />
    </SpaceBg>
  );
};

/** 109: design to fail safely: fly low. */
const Shot109: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(109, 0);
  return (
    <SpaceBg>
      <div style={{ position: "absolute", inset: 0, translate: "0 40px" }}>
        <DecayChart low={ramp(f, b, b + 40)} high={1 - 0.6 * ramp(f, b, b + 12)} />
      </div>
      <FixLabel text="3 · DESIGN TO FAIL SAFELY" />
      <div style={{ position: "absolute", left: 560, top: 520 }}>
        <Tag from={b + 4} size={46} color={colors.ok}>
          FLY LOW
        </Tag>
      </div>
    </SpaceBg>
  );
};

/** 110: end-of-life path down to burn-up; the US five-year rule. */
const Shot110: React.FC = () => {
  const f = useCurrentFrame();
  const [b0, b1] = [beatAt(110, 0), beatAt(110, 1)];
  const p = ramp(f, 6, b0 - 6, 0, 1, (x) => x);
  const path = (s: number) => {
    const a = -2.2 + s * 1.5;
    const r = 820 - s * 260;
    return [960 + Math.cos(a) * r, 1540 + Math.sin(a) * r];
  };
  const pts = Array.from({ length: 50 }, (_, i) => path((i / 49) * p));
  const [sx, sy] = path(p);
  const card = ramp(f, b0 - 8, b0 + 6);
  return (
    <SpaceBg>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: 1 - 0.75 * card }}>
        <circle cx={960} cy={1540} r={560} fill="#1d4a7a" />
        <circle cx={960} cy={1540} r={600} fill="none" stroke="#9fd0ff" strokeWidth={30} opacity={0.25} />
        <circle cx={960} cy={1540} r={820} fill="none" stroke={colors.white} strokeWidth={3} strokeDasharray="10 12" opacity={0.4} />
        <polyline points={pts.map((q) => q.join(",")).join(" ")} fill="none" stroke="#9fd0ff" strokeWidth={6} />
        <circle cx={sx} cy={sy} r={p > 0.85 ? 18 + 10 * Math.sin(f) : 14} fill={p > 0.85 ? "#ffb347" : colors.white} />
      </svg>
      <AbsoluteFill style={{ opacity: card }}>
        <EvidenceCard year="US" title="DEORBIT WITHIN 5 YEARS" detail="FCC rule for US-licensed satellites in low orbit (2022)." from={b0} y={480} />
      </AbsoluteFill>
      <Stamp text="MAKE IT UNIVERSAL" at={b1} x={960} y={760} size={62} rot={-5} color={colors.ok} />
      <FixLabel text="3 · DESIGN TO FAIL SAFELY" from={-20} />
    </SpaceBg>
  );
};

/** 111: share the traffic data: one open catalog; air traffic control for orbit. */
const Shot111: React.FC = () => {
  const f = useCurrentFrame();
  const [b0, b1] = [beatAt(111, 0), beatAt(111, 1)];
  const radar = ramp(f, b1 - 8, b1 + 6);
  const ops = ["OPERATOR A", "OPERATOR B", "OPERATOR C", "AGENCY D", "OPERATOR E", "AGENCY F"];
  return (
    <SpaceBg>
      <AbsoluteFill style={{ opacity: (1 - radar) * ramp(f, b0 - 8, b0 + 4) }}>
        <div style={{ position: "absolute", left: 960, top: 520, translate: "-50% -50%", width: 1240, background: "#0a0d16", border: "3px solid #3a4a5a", padding: 30, fontFamily: fonts.mono }}>
          <div style={{ display: "flex", justifyContent: "space-between", fontSize: 32, color: colors.ok, marginBottom: 16, letterSpacing: 3 }}>
            <span>OPEN CATALOG</span>
            <span>AUTO-COORDINATION: ON</span>
          </div>
          {ops.map((o, i) => (
            <div key={o} style={{ display: "flex", justifyContent: "space-between", fontSize: 34, padding: "8px 0", borderBottom: "1px solid #222", color: colors.white }}>
              <span>{o}</span>
              <span style={{ color: "#9fd0ff" }}>{(((f + i * 37) * 13) % 900) + 3100} SATS</span>
              <span style={{ color: colors.ok }}>SHARED ✓</span>
            </div>
          ))}
        </div>
        <Center y={860}>
          <Tag from={b0 + 4} size={44} color={colors.ok}>
            ONE OPEN CATALOG
          </Tag>
        </Center>
      </AbsoluteFill>
      {radar > 0 ? (
        <AbsoluteFill style={{ opacity: radar }}>
          <RadarScreen blips={60} x={960} y={540} size={620} />
          <Center y={880}>
            <Tag from={b1 + 4} size={44} color={colors.ok}>
              AIR TRAFFIC CONTROL FOR ORBIT
            </Tag>
          </Center>
        </AbsoluteFill>
      ) : null}
      <FixLabel text="4 · SHARE THE TRAFFIC DATA" />
    </SpaceBg>
  );
};

/** 112: keep a plan B on the ground. */
const Shot112: React.FC = () => {
  const [b0, b1, b2] = [0, 1, 2].map((i) => beatAt(112, i));
  return (
    <SpaceBg>
      <FixLabel text="5 · KEEP A PLAN B" />
      <IconTile icon={<CableIcon size={260} />} label="OCEAN CABLES" from={b0} x={420} y={520} />
      <IconTile icon={<TowerIcon size={260} />} label="GROUND BACKUPS" from={b1} x={960} y={520} />
      <IconTile icon={<DomeIcon size={260} />} label="WEATHER RADARS" from={b2} x={1500} y={520} />
    </SpaceBg>
  );
};

/** 113: slower, not stopped. */
const Shot113: React.FC = () => {
  const f = useCurrentFrame();
  const v = interpolate(f, [0, 60], [0.9, 0.42], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const a = Math.PI * (1 - v);
  return (
    <SpaceBg>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <path d="M 560 640 A 400 400 0 0 1 1360 640" fill="none" stroke="rgba(255,255,255,0.25)" strokeWidth={40} />
        <path d="M 560 640 A 400 400 0 0 1 760 293.6" fill="none" stroke={colors.alert} strokeWidth={40} opacity={0.7} />
        <line x1={960} y1={640} x2={960 + Math.cos(a) * 340} y2={640 - Math.sin(a) * 340} stroke={colors.white} strokeWidth={14} strokeLinecap="round" />
        <circle cx={960} cy={640} r={30} fill={colors.white} />
        <text x={560} y={700} textAnchor="middle" fontFamily="monospace" fontWeight={700} fontSize={34} fill={colors.alert}>STOP</text>
      </svg>
      <Center y={780}>
        <Tag from={at(113, "S219:slower") - 2} size={52} color={colors.ok}>
          SLOWER, NOT STOPPED
        </Tag>
      </Center>
    </SpaceBg>
  );
};

/** 114: clean, orderly shells; pull back. */
const Shot114: React.FC = () => {
  const b = beatAt(114, 0);
  return (
    <AbsoluteFill>
      <OrbitView d={shotLen(114)} t0={80} from={{ position: [10, 8, 34], target: [0, 0, 0], fov: 40 }} to={{ position: [6, 14, 52], target: [0, 0, 0], fov: 40 }} sats={{ dead: 0, lost: 0, oldDead: 0 }} />
      <TopTag from={b} size={48} color={colors.ok}>
        KEEP THE LANES CLEAR
      </TopTag>
    </AbsoluteFill>
  );
};

/** 115: night Earth, "KEEP LOOKING UP", like-and-subscribe on the spoken words, then end-screen space. */
const Shot115: React.FC = () => {
  const f = useCurrentFrame();
  const b = at(115, "S223:hit") - 12;
  const clickAt = (cue: string) => at(115, cue) - b;
  const outAt = at(115, "S225") + 40;
  const demo = f >= b - 6 && f < outAt + 12;
  const demoOp = ramp(f, b - 6, b + 4) * (1 - ramp(f, outAt, outAt + 12));
  const titleOp = ramp(f, 6, 24) * (1 - ramp(f, b - 10, b + 4));
  return (
    <AbsoluteFill>
      <OrbitView d={shotLen(115)} t0={200} from={CAM_NIGHT} to={{ position: [30, 7, -34], target: [0, -1, 0], fov: 40 }} sats={{ dead: 0, lost: 0, oldDead: 0, fill: 0.5 }} />
      <AbsoluteFill style={{ background: "rgba(8,10,22,0.35)", opacity: ramp(f, b - 6, b + 6) }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "flex-start", paddingTop: 150, opacity: titleOp }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 104, letterSpacing: 4, color: colors.white, textShadow: "0 4px 30px rgba(0,0,0,0.7)" }}>Keep looking up.</div>
      </AbsoluteFill>
      {demo ? (
        <AbsoluteFill style={{ opacity: demoOp }}>
          <LikeSubscribe g={f - b} clicks={[clickAt("S223:like"), clickAt("S223:subscribe"), clickAt("S224:helps")]} title="THANKS FOR WATCHING" />
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

export const CH10: Record<number, React.FC> = {
  104: Shot104,
  105: Shot105,
  106: Shot106,
  107: Shot107,
  108: Shot108,
  109: Shot109,
  110: Shot110,
  111: Shot111,
  112: Shot112,
  113: Shot113,
  114: Shot114,
  115: Shot115,
};
