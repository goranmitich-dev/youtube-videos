import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { useEnter } from "../../grid/ui";
import { shotByNumber } from "../data";
import { ChainDiagram } from "../diagrams";
import { CrossOut, SatIcon } from "../icons";
import { WarningList } from "../ops";
import { REMIND_FROM, REMIND_VO_DELAY, REMIND_WORDS } from "../remind";
import { colors, fonts } from "../theme";
import { CLOUDS, CloseUp, ShardField } from "../three/scenes";
import { OrbitView } from "../three/OrbitView";
import { DebrisCloud, Flash, SATS, SatModel, satPos } from "../three/Space";
import { EvidenceCard, SpaceBg, TimeTag } from "../ui";
import { at, beatAt, ramp, shotLen, Tag, TopTag } from "./common";

const Center: React.FC<{ y: number; children: React.ReactNode }> = ({ y, children }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: y, display: "flex", justifyContent: "center" }}>{children}</div>
);

/** Satellites (by index) that break up during day one, with their times (frames). */
const BYSTANDERS = [600, 133, 911, 1500, 260, 1720, 75, 1188, 432, 1650, 990, 310];

/** 59: day one: the first bystander is lost; by evening, dozens. */
const Shot59: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(59);
  const [b0, b1, b2] = [0, 1, 2].map((i) => beatAt(59, i));
  const t0 = 300;
  const first = SATS[BYSTANDERS[0]];
  return (
    <AbsoluteFill>
      <OrbitView d={d} t0={t0} from={{ position: [-20, 12, 34], target: [0, 0, 0], fov: 40 }} to={{ position: [-26, 14, 30], target: [0, 0, 0], fov: 40 }} sats={{ oldDead: 0.8, dead: ramp(f, b2, d, 0, 0.04) }}>
        {(t) => (
          <>
            {CLOUDS.map((c, i) => (
              <DebrisCloud key={i} c={c} t={t} spread={0.6} heat={0.7} size={2.6} />
            ))}
            <Flash at={satPos(first, t0 + 10 / 30)} p={(f - 10) / 26} scale={2.4} color="#ffb27a" />
            {BYSTANDERS.slice(1).map((k, i) => {
              const when = b2 + i * 6;
              return <Flash key={k} at={satPos(SATS[k], t0 + when / 30)} p={(f - when) / 22} scale={1.8} color="#ffb27a" />;
            })}
          </>
        )}
      </OrbitView>
      <TimeTag text="DAY 1" from={2} />
      <TopTag from={b0} size={44}>
        FIRST BYSTANDER LOST
      </TopTag>
      <Center y={180}>
        <Tag from={b1} size={36} color={colors.frost}>
          CAUSE: UNKNOWN
        </Tag>
      </Center>
      <Center y={790}>
        <Tag from={b2} size={52} color={colors.dead}>
          BY EVENING: DOZENS
        </Tag>
      </Center>
    </AbsoluteFill>
  );
};

/** Debris dots bursting from a point (2D). */
const Burst: React.FC<{ x: number; y: number; p: number; n?: number; seed?: number; r?: number }> = ({ x, y, p, n = 60, seed = 1, r = 260 }) => {
  const pts = React.useMemo(() => Array.from({ length: n }, (_, i) => ({ a: ((i * 137.5 + seed * 11) % 360) * (Math.PI / 180), d: 0.3 + ((i * 53) % 70) / 100 })), [n, seed]);
  if (p <= 0) return null;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      {pts.map((q, i) => (
        <circle key={i} cx={x + Math.cos(q.a) * q.d * r * p} cy={y + Math.sin(q.a) * q.d * r * p * 0.7} r={5} fill={i % 2 ? colors.dead : colors.hot} />
      ))}
    </svg>
  );
};

/** 60: a satellite that's hit doesn't just die: it becomes another cloud. */
const Shot60: React.FC = () => {
  const f = useCurrentFrame();
  const [b0, b1] = [beatAt(60, 0), beatAt(60, 1)];
  return (
    <SpaceBg>
      <div style={{ position: "absolute", left: 760, top: 340, opacity: 1 - ramp(f, b1 - 10, b1 + 10) }}>
        <SatIcon size={400} broken={ramp(f, b0, b0 + 16)} />
      </div>
      <Burst x={960} y={540} p={ramp(f, b0 + 6, b1 + 30)} n={90} />
      <TopTag from={4} size={44}>
        HERE’S THE PROBLEM
      </TopTag>
      <Center y={820}>
        <Tag from={b1} size={52} color={colors.dead}>
          IT BECOMES A NEW CLOUD
        </Tag>
      </Center>
    </SpaceBg>
  );
};

/** 61: dead satellites can't dodge. */
const Shot61: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <SpaceBg>
      <div style={{ position: "absolute", left: 760, top: 300 }}>
        <SatIcon size={400} dim={0.7} />
      </div>
      <div style={{ position: "absolute", left: 1210, top: 390, width: 200, height: 200 }}>
        <svg width={200} height={200} viewBox="0 0 200 200">
          <path d="M40 80 L110 80 L130 60 L130 140 L110 120 L40 120 Z" fill="#9aa3ad" stroke={colors.white} strokeWidth={6} />
          <path d="M140 90 L190 70 M140 110 L190 130 M140 100 L195 100" stroke="#9fd8ff" strokeWidth={6} strokeLinecap="round" opacity={0.5} />
        </svg>
        <CrossOut size={200} p={ramp(f, 10, 26)} />
      </div>
      <Center y={790}>
        <Tag from={6} size={52} color={colors.alert}>
          DEAD = CAN’T DODGE
        </Tag>
      </Center>
    </SpaceBg>
  );
};

/** 62: every lost satellite becomes a new hazard: the Kessler chain. */
const Shot62: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(62, 0);
  return (
    <SpaceBg>
      <ChainDiagram p={ramp(f, 4, b)} zoom={1 + 0.1 * ramp(f, b, shotLen(62))} />
      <Center y={150}>
        <Tag from={b} size={56} color={colors.dead}>
          THE CHAIN REACTION KESSLER WARNED ABOUT
        </Tag>
      </Center>
    </SpaceBg>
  );
};

/** 63: designed for a few warnings a day; now nonstop. */
const Shot63: React.FC = () => {
  const f = useCurrentFrame();
  const fast = at(63, "S105:nonstop");
  const rows = f < fast ? interpolate(f, [0, fast], [1, 3]) : 3 + (f - fast) * 0.6;
  return (
    <SpaceBg>
      <WarningList rows={rows} x={360} y={250} w={1200} h={600} seed={9} />
      <Center y={140}>
        <div style={{ display: "flex", gap: 20, alignItems: "center" }}>
          <Tag from={4} size={42}>
            DESIGNED FOR: A FEW A DAY
          </Tag>
          <Tag from={fast - 4} size={42} color={colors.alert}>
            NOW: NONSTOP
          </Tag>
        </div>
      </Center>
    </SpaceBg>
  );
};

/** 64: every move costs fuel and puts the satellite near something else. */
const Shot64: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(64);
  const steps = 5;
  const k = Math.min(steps, Math.floor((f / d) * (steps + 1)));
  const level = 0.9 - k * 0.15;
  const near = at(64, "S106:near");
  return (
    <SpaceBg>
      <div style={{ position: "absolute", left: 420, top: 280, width: 150, height: 460, border: `6px solid ${colors.white}`, borderRadius: 14, overflow: "hidden" }}>
        <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: `${level * 100}%`, background: level > 0.35 ? colors.ok : colors.alert, transition: "none" }} />
      </div>
      <div style={{ position: "absolute", left: 380, top: 760, width: 230, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: colors.white }}>FUEL</div>
      {Array.from({ length: k + 1 }, (_, i) => (
        <div key={i} style={{ position: "absolute", left: 760 + i * 170, top: 520 - (i % 2 ? 90 : 0), opacity: i === k ? 1 : 0.35 }}>
          <SatIcon size={150} />
        </div>
      ))}
      <TopTag from={4} size={46}>
        EVERY MOVE COSTS FUEL
      </TopTag>
      <Center y={790}>
        <Tag from={near} size={42} color={colors.gold}>
          …AND PUTS IT NEAR SOMETHING ELSE
        </Tag>
      </Center>
    </SpaceBg>
  );
};

/** 65: the constellations lower their satellites to get under the debris. */
const Shot65: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(65);
  return (
    <AbsoluteFill>
      <OrbitView d={d} t0={400} from={{ position: [24, 6, 26], target: [0, 0, 0], fov: 38 }} to={{ position: [26, 7, 22], target: [0, 0, 0], fov: 38 }} sats={{ oldDead: 0.8, lower: ramp(f, 10, d, 0, 0.75), dead: 0.04 }}>
        {(t) => (
          <>
            {CLOUDS.map((c, i) => (
              <DebrisCloud key={i} c={c} t={t} spread={0.9} heat={0.5} size={2.6} />
            ))}
          </>
        )}
      </OrbitView>
      <TopTag from={4} size={46}>
        LOWERING TO GET UNDER THE DEBRIS
      </TopTag>
    </AbsoluteFill>
  );
};

/** 66: like changing lanes in a hailstorm. */
const Shot66: React.FC = () => {
  const d = shotLen(66);
  return (
    <CloseUp d={d} from={[0.2, 0.3, 0.55]} to={[0.16, 0.28, 0.5]} look={[0, -0.06, -0.1]} fov={50}>
      {(A, f) => (
        <>
          <SatModel position={A([0.02 * Math.sin(f / 10), 0.03 * Math.sin(f / 7), 0])} rotation={[0.2, 0.4 + 0.1 * Math.sin(f / 12), 0]} scale={0.032} />
          <ShardField at={A} f={f} seed={14} n={70} center={[0, 0, -0.1]} speed={0.006} scale={0.006} />
        </>
      )}
    </CloseUp>
  );
};

/** The 2009 collision card (shots 67–68). */
const Collision2009: React.FC<{ g: number }> = ({ g }) => {
  const meet = 70;
  const m = Math.min(1, Math.max(0, g / meet));
  return (
    <EvidenceCard year="2009" title="Two satellites collide over Siberia" detail="IRIDIUM 33 (WORKING) × COSMOS 2251 (DEAD)" from={2 - Math.min(0, 0)} detailFrom={40}>
      <div style={{ position: "relative", height: 220 }}>
        <div style={{ position: "absolute", left: 120 + 320 * m, top: 10 }}>
          <SatIcon size={190} broken={g > meet ? Math.min(1, (g - meet) / 12) : 0} />
        </div>
        <div style={{ position: "absolute", left: 820 - 320 * m, top: 10 }}>
          <SatIcon size={190} accent="#8a96a3" dim={0.4} broken={g > meet ? Math.min(1, (g - meet) / 12) : 0} />
        </div>
        {g > meet ? <div style={{ position: "absolute", left: 470, top: 30, width: 150, height: 150, borderRadius: 75, background: "#ffd9a0", opacity: Math.max(0, 0.8 - (g - meet) / 18) }} /> : null}
      </div>
    </EvidenceCard>
  );
};

/** 67: accidental collisions have already happened. */
const Shot67: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <SpaceBg>
      <Collision2009 g={f} />
    </SpaceBg>
  );
};

/** 68: 2009, Iridium 33 and Cosmos 2251; more than 2,000 pieces. */
const Shot68: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(68, 0);
  return (
    <SpaceBg>
      <Collision2009 g={f + shotLen(67)} />
      <Center y={790}>
        <Tag from={b} size={52} color={colors.dead}>
          2 SATELLITES → 2,000+ PIECES
        </Tag>
      </Center>
    </SpaceBg>
  );
};

/** Click times of the reminder, in frames from REMIND_FROM. */
const remindClicks = (): [number, number, number] => {
  const words = REMIND_WORDS.map((w) => w[0].toLowerCase().replace(/[^a-z]/g, ""));
  const clickAt = (w: string) => REMIND_VO_DELAY + Math.round(REMIND_WORDS[words.indexOf(w)][1] * 30);
  return [clickAt("like"), clickAt("subscribe"), clickAt("support")];
};

/** The ring with collision flashes popping around it. */
const RingFlashes: React.FC<{ d: number; f0?: number; flashes?: boolean }> = ({ d, f0 = 0, flashes = true }) => (
  <OrbitView d={d} f0={f0} t0={500} from={{ position: [14, 20, 40], target: [0, 0, 0], fov: 40 }} to={{ position: [6, 24, 48], target: [0, 0, 0], fov: 40 }} sats={{ oldDead: 0.8, dead: 0.08 }}>
    {(t, _c, g) => (
      <>
        {CLOUDS.map((c, i) => (
          <DebrisCloud key={i} c={c} t={t} spread={0.95} heat={0.5} size={2.6} />
        ))}
        {flashes
          ? BYSTANDERS.map((k, i) => {
              const when = 8 + i * 9;
              return <Flash key={k} at={satPos(SATS[k], 500 + when / 30)} p={(g - when) / 22} scale={2.2} color="#ffb27a" />;
            })
          : null}
      </>
    )}
  </OrbitView>
);

/** 69: again and again; then the reminder in the music-only hold. */
const Shot69: React.FC = () => {
  const f = useCurrentFrame();
  const s = shotByNumber(69);
  const remind = REMIND_FROM - s.from;
  const away = ramp(f, remind - 6, remind + 6);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ opacity: 1 - away }}>
        <RingFlashes d={shotLen(69) + shotLen(70)} />
        <TopTag from={6} size={50} color={colors.dead}>
          AGAIN AND AGAIN
        </TopTag>
      </AbsoluteFill>
      {f >= remind - 6 ? (
        <AbsoluteFill style={{ opacity: away }}>
          <SpaceBg>
            <LikeSubscribe g={f - remind} clicks={remindClicks()} title="FINDING THIS USEFUL?" />
          </SpaceBg>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** 70: the reminder finishes, then the quiet ring (music only). */
const Shot70: React.FC = () => {
  const f = useCurrentFrame();
  const s = shotByNumber(70);
  const g = f + s.from - REMIND_FROM;
  const bell = remindClicks()[2];
  const out = Math.max(0, bell + 16 - (s.from - REMIND_FROM));
  const ring = ramp(f, out, out + 16);
  return (
    <AbsoluteFill>
      <SpaceBg />
      {ring > 0 ? (
        <AbsoluteFill style={{ opacity: ring }}>
          <RingFlashes d={shotLen(70) + 200} f0={300} flashes={false} />
        </AbsoluteFill>
      ) : null}
      {ring < 1 ? (
        <AbsoluteFill style={{ opacity: 1 - ring }}>
          <SpaceBg>
            <LikeSubscribe g={g} clicks={remindClicks()} title="FINDING THIS USEFUL?" />
          </SpaceBg>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

export const CH5: Record<number, React.FC> = { 59: Shot59, 60: Shot60, 61: Shot61, 62: Shot62, 63: Shot63, 64: Shot64, 65: Shot65, 66: Shot66, 67: Shot67, 68: Shot68, 69: Shot69, 70: Shot70 };
export const _u = useEnter;
