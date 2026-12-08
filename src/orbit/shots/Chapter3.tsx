import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { toScreen } from "../../gimli/three/World";
import { camAt } from "../../hyatt/three/AtriumScene";
import { useEnter } from "../../grid/ui";
import { LaunchSite } from "../diagrams";
import { CityIcon, MissileIcon, SatIcon } from "../icons";
import { OpsRoom } from "../ops";
import { colors, fonts } from "../theme";
import { ATTACK_CAM, AttackLayer, DRIFT, HITS, attackTimes } from "../three/attack";
import { CloseUp, ShardField } from "../three/scenes";
import { OrbitView } from "../three/OrbitView";
import { Flash, Haze, SatModel, cloudCenter } from "../three/Space";
import { BigStat, CountUp, EvidenceCard, SpaceBg, TimeTag } from "../ui";
import { at, beatAt, PhotoPrint, ramp, shotLen, Tag, TopTag } from "./common";

const Center: React.FC<{ y: number; children: React.ReactNode }> = ({ y, children }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: y, display: "flex", justifyContent: "center" }}>{children}</div>
);

/** 34: a few years from now; the shells much denser. */
const Shot34: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(34, 0);
  const card = 1 - ramp(f, b - 8, b + 8);
  return (
    <AbsoluteFill>
      <OrbitView d={shotLen(34)} t0={80} from={{ position: [-8, 8, 40], target: [0, 0, 0], fov: 40 }} to={{ position: [-4, 10, 36], target: [0, 0, 0], fov: 40 }} sats={{ glow: 1.1 }}>
        {(t) => <Haze t={t} amount={ramp(f, b - 10, b + 30, 0, 1.1)} color="#f2f6ff" count={6000} />}
      </OrbitView>
      <AbsoluteFill style={{ background: "rgba(8,12,28,0.8)", opacity: card }} />
      <BigStat value="A FEW YEARS FROM NOW" from={2} y={500} size={96} caption="SCENARIO" />
      <AbsoluteFill style={{ opacity: 1 - card }}>
        <TopTag from={b + 4} size={42}>
          THE FIRST OF THE MILLION ARE UP
        </TopTag>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** 35: hour zero in a tracking room. */
const Shot35: React.FC = () => (
  <OpsRoom blips={60}>
    <TimeTag text="HOUR 0" sub="6:00 A.M. EASTERN" from={2} />
  </OpsRoom>
);

/** 36: a plain map grid; a generic marker for the fictional adversary. */
const Shot36: React.FC = () => {
  const f = useCurrentFrame();
  const p = useEnter(10, 14);
  return (
    <SpaceBg>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <ellipse cx={960} cy={540} rx={760} ry={380} fill="#0d1b33" stroke="#3d5287" strokeWidth={3} />
        {Array.from({ length: 11 }, (_, i) => (
          <ellipse key={i} cx={960} cy={540} rx={760 * Math.abs(Math.cos((i / 10) * Math.PI))} ry={380} fill="none" stroke="#3d5287" strokeWidth={1.5} opacity={0.6} />
        ))}
        {Array.from({ length: 7 }, (_, i) => {
          const y = 540 + ((i - 3) / 3.3) * 380;
          const w = 760 * Math.sqrt(1 - Math.pow((y - 540) / 380, 2));
          return <line key={`l${i}`} x1={960 - w} y1={y} x2={960 + w} y2={y} stroke="#3d5287" strokeWidth={1.5} opacity={0.6} />;
        })}
        <circle cx={1240} cy={420} r={18 + 30 * p + 8 * Math.sin(f / 5)} fill={colors.alert} opacity={0.25} />
        <circle cx={1240} cy={420} r={14} fill={colors.alert} stroke="#fff" strokeWidth={3} opacity={p} />
      </svg>
      <div style={{ position: "absolute", left: 1280, top: 450, opacity: p }}>
        <Tag from={14} size={40} color={colors.alert}>
          ADVERSARY (FICTIONAL)
        </Tag>
      </div>
      <TopTag from={at(36, "S60:standoff") - 4} size={44}>
        A STANDOFF WITH THE WEST
      </TopTag>
    </SpaceBg>
  );
};

/** 37: not a city: the sky. Then the camera tilts up to the shells. */
const Shot37: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(37, 0);
  const sky = ramp(f, b - 10, b + 6);
  const arrow = ramp(f, at(37, "S62:aim") - 20, at(37, "S62:aim") + 4);
  return (
    <AbsoluteFill>
      {sky < 1 ? (
        <SpaceBg>
          <div style={{ position: "absolute", left: 760, top: 470 }}>
            <CityIcon size={400} />
          </div>
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
            <g transform={`rotate(${-90 * arrow} 600 700)`}>
              <line x1={600} y1={700} x2={760} y2={700} stroke={colors.gold} strokeWidth={14} strokeLinecap="round" />
              <path d="M760 670 L810 700 L760 730 Z" fill={colors.gold} />
            </g>
          </svg>
          <TopTag from={10} size={46}>
            NO SHOT AT A CITY
          </TopTag>
        </SpaceBg>
      ) : null}
      {sky > 0 ? (
        <AbsoluteFill style={{ opacity: sky }}>
          <OrbitView d={shotLen(37) - b + 10} f0={0} t0={90} from={{ position: [4, 3, 26], target: [0, -6, 0], fov: 44 }} to={{ position: [4, 4, 26], target: [0, 9, 0], fov: 44 }} />
          <TopTag from={b + 6} size={46} color={colors.alert}>
            THEY AIM AT THE SKY
          </TopTag>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** 38: four missiles lift off from a remote site at dawn. */
const Shot38: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <LaunchSite>
      {/* Exhaust: from each missile's flame straight down to its launch point. */}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {[0, 1, 2, 3].map((i) => {
          const go = Math.max(0, f - 6 - i * 9);
          if (go <= 0) return null;
          const x = 300 + i * 220 + 95;
          const tail = 700 - go * go * 0.09 + 176;
          const ground = 700 + 176;
          return (
            <g key={i}>
              <path d={`M ${x - 9} ${tail} L ${x + 9} ${tail} L ${x + 22} ${ground} L ${x - 22} ${ground} Z`} fill="#e8dcc8" opacity={0.55} />
              <ellipse cx={x} cy={ground} rx={30 + Math.min(go, 40) * 1.2} ry={14 + Math.min(go, 40) * 0.4} fill="#e8dcc8" opacity={0.45} />
            </g>
          );
        })}
      </svg>
      {[0, 1, 2, 3].map((i) => {
        const go = Math.max(0, f - 6 - i * 9);
        const y = 700 - go * go * 0.09;
        return (
          <div key={i} style={{ position: "absolute", left: 300 + i * 220, top: y }}>
            <MissileIcon size={190} />
          </div>
        );
      })}
      <TopTag from={10} size={50} color={colors.alert}>
        4 LAUNCHES
      </TopTag>
    </LaunchSite>
  );
};

/** 39: the kill vehicle: no explosive. */
const Shot39: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(39, 0);
  return (
    <SpaceBg>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(${760 + f * 1.2} 480)`}>
          <rect x={0} y={-70} width={380} height={140} rx={20} fill="#8a96a3" stroke={colors.white} strokeWidth={5} />
          <path d="M380 -70 Q470 0 380 70 Z" fill="#6b7480" stroke={colors.white} strokeWidth={5} />
          <rect x={40} y={-40} width={160} height={80} fill="none" stroke={colors.gold} strokeWidth={4} strokeDasharray="12 8" />
          {[0, 1, 2, 3, 4].map((i) => (
            <line key={i} x1={-60 - i * 50} y1={-50 + i * 25} x2={-20 - i * 50} y2={-50 + i * 25} stroke={colors.frost} strokeWidth={6} strokeLinecap="round" opacity={0.7} />
          ))}
        </g>
      </svg>
      <div style={{ position: "absolute", left: 800 + f * 1.2, top: 580, fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: colors.gold }}>EMPTY: NO WARHEAD</div>
      <TopTag from={4} size={50}>
        NO EXPLOSIVE
      </TopTag>
      <Center y={760}>
        <Tag from={b - 2} size={56} color={colors.frost}>
          SPEED IS THE WEAPON
        </Tag>
      </Center>
    </SpaceBg>
  );
};

/** The attack seen in 3D from the shot-40 start (g) with a gentle camera drift. */
const Attack: React.FC<{ g0: number; d: number; children?: React.ReactNode }> = ({ g0, d, children }) => (
  <OrbitView d={d} f0={g0} t0={100} from={ATTACK_CAM} to={{ position: [30, 20, 38], target: [1, 1, 0], fov: 42 }} sats={{ oldDead: 0.8 }}>
    {(t, _cam, g) => <AttackLayer g={g} t={t} />}
  </OrbitView>
);

const ATTACK_D = () => shotLen(40) + shotLen(41) + shotLen(42) + 60;

/** 40: four trails curve up toward the shells. */
const Shot40: React.FC = () => <Attack g0={0} d={ATTACK_D()} />;

/** 41: the two high hits. */
const Shot41: React.FC = () => (
  <AbsoluteFill>
    <Attack g0={shotLen(40)} d={ATTACK_D()} />
    <TopTag from={at(41, "S67:hit") + 8} size={42} color={colors.shellHigh}>
      ~500 MI / 800 KM · DEBRIS LASTS DECADES
    </TopTag>
  </AbsoluteFill>
);

/** 42: the two low hits. */
const Shot42: React.FC = () => (
  <AbsoluteFill>
    <Attack g0={shotLen(40) + shotLen(41)} d={ATTACK_D()} />
    <TopTag from={at(42, "S68:hit") + 8} size={42} color={colors.shellLow}>
      ~340 MI / 550 KM · THE BUSIEST LAYER
    </TopTag>
  </AbsoluteFill>
);

/** 43: slow-motion close-up: a satellite breaks into fragments. */
const Shot43: React.FC = () => {
  const d = shotLen(43);
  const hit = 16;
  return (
    <AbsoluteFill>
      <CloseUp d={d} from={[0.25, 0.3, 0.55]} to={[0.3, 0.34, 0.7]} look={[0, -0.06, -0.1]} fov={48}>
        {(A, f) => (
          <>
            {f < hit + 3 ? <SatModel position={A([0, 0, 0])} rotation={[0.2, 0.5, 0]} scale={0.035} /> : null}
            <Flash at={A([0, 0, 0])} p={(f - hit) / 30} scale={0.5} />
            <ShardField at={A} f={f} seed={21} n={170} burst={1} start={hit} speed={0.0016} scale={0.006} />
          </>
        )}
      </CloseUp>
      <TopTag from={at(43, "S69:thousands") - 6} size={44} color={colors.hot}>
        THOUSANDS OF FRAGMENTS FROM EACH HIT
      </TopTag>
      <div style={{ position: "absolute", left: 90, top: 96, fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 4, color: colors.frost, opacity: 0.9 }}>SLOW MOTION</div>
    </AbsoluteFill>
  );
};

/** 44: 2007, China's test. */
const Shot44: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(44, 0);
  return (
    <SpaceBg>
      <EvidenceCard year="2007" title="China destroys its own weather satellite" detail="FENGYUN-1C · HIT BY A MISSILE AT ~535 MI (865 KM)" from={2} detailFrom={b}>
        <div style={{ display: "flex", alignItems: "center", gap: 40, justifyContent: "center" }}>
          <MissileIcon size={130} style={{ rotate: "50deg", translate: `${-40 + 60 * ramp(f, 10, 50)}px 0` }} />
          <SatIcon size={170} broken={ramp(f, 48, 60)} />
        </div>
      </EvidenceCard>
    </SpaceBg>
  );
};

/** 45: more than 3,000 pieces; half still up 14 years later. */
const Shot45: React.FC = () => {
  const f = useCurrentFrame();
  const h = at(45, "S72:half") - 4;
  return (
    <SpaceBg>
      <BigStat value={<CountUp to={3000} a={4} b={40} suffix="+" />} caption="PIECES OF TRACKED DEBRIS" y={330} size={170} color={colors.dead} />
      <div style={{ position: "absolute", left: 460, right: 460, top: 600, height: 60, border: "3px solid rgba(255,255,255,0.5)", opacity: ramp(f, h, h + 10) }}>
        <div style={{ width: "100%", height: "100%", background: colors.dead }} />
        <div style={{ position: "absolute", top: 0, right: 0, height: "100%", width: `${50 * ramp(f, h + 10, h + 50)}%`, background: "#1b2133" }} />
      </div>
      <Center y={690}>
        <Tag from={h + 30} size={44}>
          HALF STILL IN ORBIT 14 YEARS LATER
        </Tag>
      </Center>
    </SpaceBg>
  );
};

/** 46: 2021, Russia's test. */
const Shot46: React.FC = () => (
  <SpaceBg>
    <EvidenceCard year="2021" title="Russia does the same thing" detail="COSMOS 1408 · ~1,500 PIECES OF TRACKED DEBRIS" from={2} detailFrom={20} />
  </SpaceBg>
);

/** 47: the space station crew shelters (real photo). */
const Shot47: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <SpaceBg>
      <div style={{ scale: String(1 + f * 0.0004), position: "absolute", inset: 0 }}>
        <PhotoPrint src="orbit/photos/iss-2010.jpg" x={960} y={570} w={940} h={600} credit="International Space Station, 2010 · NASA · public domain" />
      </div>
      <Center y={160}>
        <Tag from={at(47, "S74:hours") - 10} size={44} color={colors.alert}>
          NOV 2021: CREW SHELTERS IN THEIR SPACECRAFT
        </Tag>
      </Center>
    </SpaceBg>
  );
};

/** 48: back in the scenario: four clouds; target markers. */
const Shot48: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(48);
  const b = beatAt(48, 0);
  const { hitLow } = attackTimes();
  const g0 = hitLow + 200;
  const from = { position: [32, 22, 40] as [number, number, number], target: [1, 1, 0] as [number, number, number], fov: 42 };
  const to = { position: [36, 24, 46] as [number, number, number], target: [1, 1, 0] as [number, number, number], fov: 42 };
  const cam = camAt(from, to, d, f);
  const { hit } = attackTimes();
  return (
    <AbsoluteFill>
      <OrbitView d={d} f0={0} t0={100} from={from} to={to} sats={{ oldDead: 0.8 }}>
        {(t, _c, ff) => <AttackLayer g={g0 + ff} t={t} />}
      </OrbitView>
      <TopTag from={4} size={44}>
        IN THE SCENARIO: FOUR AT ONCE
      </TopTag>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        {HITS.map((c, i) => {
          const [x, y] = toScreen(cam, cloudCenter(c, (hit[i] / 30) * DRIFT));
          const p = ramp(f, b + i * 5, b + i * 5 + 10);
          return (
            <g key={i} opacity={p}>
              <circle cx={x} cy={y} r={60 - 20 * p} fill="none" stroke={colors.alert} strokeWidth={5} />
              <line x1={x - 80} y1={y} x2={x - 50} y2={y} stroke={colors.alert} strokeWidth={5} />
              <line x1={x + 50} y1={y} x2={x + 80} y2={y} stroke={colors.alert} strokeWidth={5} />
              <line x1={x} y1={y - 80} x2={x} y2={y - 50} stroke={colors.alert} strokeWidth={5} />
              <line x1={x} y1={y + 50} x2={x} y2={y + 80} stroke={colors.alert} strokeWidth={5} />
            </g>
          );
        })}
      </svg>
      <Center y={790}>
        <Tag from={b + 6} size={46} color={colors.alert}>
          CHOSEN FOR MAXIMUM DAMAGE
        </Tag>
      </Center>
    </AbsoluteFill>
  );
};

export const CH3: Record<number, React.FC> = { 34: Shot34, 35: Shot35, 36: Shot36, 37: Shot37, 38: Shot38, 39: Shot39, 40: Shot40, 41: Shot41, 42: Shot42, 43: Shot43, 44: Shot44, 45: Shot45, 46: Shot46, 47: Shot47, 48: Shot48 };
