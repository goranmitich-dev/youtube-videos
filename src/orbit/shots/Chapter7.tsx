import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { useEnter } from "../../grid/ui";
import { GenericMap, LaunchSite, Skyline } from "../diagrams";
import { ClockIcon, HurricaneIcon, RocketIcon, ShipIcon } from "../icons";
import { colors, fonts } from "../theme";
import { RingedEarth } from "./Chapter1";
import { BigStat, CountUp, SpaceBg, Stamp, TimeTag } from "../ui";
import { at, beatAt, ramp, shotLen, Tag, TopTag } from "./common";

const Center: React.FC<{ y: number; children: React.ReactNode }> = ({ y, children }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: y, display: "flex", justifyContent: "center" }}>{children}</div>
);

/** 82: week two: from orbit down to a city street at dusk. */
const Shot82: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(82, 0);
  const city = ramp(f, b - 12, b + 6);
  return (
    <AbsoluteFill>
      {city < 1 ? <RingedEarth d={b + 10} heat={0.4} from={{ position: [10, 14, 40], target: [0, 0, 0], fov: 40 }} to={{ position: [6, 8, 26], target: [0, -2, 0], fov: 40 }} /> : null}
      {city > 0 ? (
        <AbsoluteFill style={{ opacity: city, scale: String(1.08 - 0.06 * ramp(f, b, shotLen(82))) }}>
          <Skyline />
        </AbsoluteFill>
      ) : null}
      <TimeTag text="WEEK 2" from={2} />
      <TopTag from={b + 4} size={46}>
        NOW IT’S EVERYBODY’S STORY
      </TopTag>
    </AbsoluteFill>
  );
};

/** 83: insurers stop covering low orbit; no insurance, no launch; launches freeze. */
const Shot83: React.FC = () => {
  const f = useCurrentFrame();
  const [b0, b1] = [beatAt(83, 0), beatAt(83, 1)];
  const doc = 1 - ramp(f, b1 - 8, b1 + 6);
  const p = useEnter(2);
  const flights = ["MISSION A", "MISSION B", "MISSION C", "MISSION D", "MISSION E"];
  return (
    <SpaceBg>
      {doc > 0 ? (
        <AbsoluteFill style={{ opacity: doc }}>
          <div style={{ position: "absolute", left: 960, top: 480, translate: "-50% -50%", width: 820, height: 560, background: "#f4f1e8", color: colors.ink, padding: "40px 54px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", opacity: p, rotate: "-1deg" }}>
            <div style={{ fontFamily: fonts.mono, fontSize: 26, letterSpacing: 3, color: "#555" }}>POLICY RENEWAL</div>
            <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 54, marginTop: 14 }}>Satellite launch & in-orbit coverage</div>
            {[0, 1, 2, 3, 4].map((i) => (
              <div key={i} style={{ height: 14, background: "#d8d2c2", marginTop: i ? 16 : 40, width: `${92 - i * 8}%` }} />
            ))}
          </div>
          <Stamp text="NO COVERAGE: LOW ORBIT" at={at(83, "S141:stop") - 2} x={960} y={520} size={64} />
          <Center y={840}>
            <Tag from={b0} size={46} color={colors.alert}>
              NO INSURANCE = NO LAUNCH
            </Tag>
          </Center>
        </AbsoluteFill>
      ) : null}
      {doc < 1 ? (
        <AbsoluteFill style={{ opacity: 1 - doc }}>
          <div style={{ position: "absolute", left: 960, top: 480, translate: "-50% -50%", width: 1100, background: "#0a0d16", border: "3px solid #444", padding: 30, fontFamily: fonts.mono }}>
            <div style={{ fontSize: 34, color: colors.gold, letterSpacing: 4, marginBottom: 20 }}>LAUNCH SCHEDULE</div>
            {flights.map((m, i) => {
              const flip = f > b1 + 6 + i * 6;
              return (
                <div key={m} style={{ display: "flex", justifyContent: "space-between", fontSize: 44, padding: "10px 0", borderBottom: "1px solid #222", color: colors.white }}>
                  <span>{m}</span>
                  <span style={{ color: flip ? colors.alert : colors.ok }}>{flip ? "DELAYED" : "ON TIME"}</span>
                </div>
              );
            })}
          </div>
          <TopTag from={b1 + 4} size={46} color={colors.alert}>
            LAUNCHES FROZEN
          </TopTag>
        </AbsoluteFill>
      ) : null}
    </SpaceBg>
  );
};

/** 84: rockets ready to go stay on the pad. */
const Shot84: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <LaunchSite dawn={0} clouds={1}>
      <div style={{ position: "absolute", left: 1170, top: 420, scale: String(1 + f * 0.0006) }}>
        <RocketIcon size={420} />
      </div>
      <TopTag from={10} size={44}>
        READY TO GO. STAYING PUT.
      </TopTag>
      <Center y={180}>
        <Tag from={at(84, "S144:promise") - 4} size={36} color={colors.frost}>
          NO SAFE PATH THROUGH THE DEBRIS
        </Tag>
      </Center>
    </LaunchSite>
  );
};

/** 85: forecasts get a little worse every week; hurricane warning; frost. */
const Shot85: React.FC = () => {
  const f = useCurrentFrame();
  const [b0, b1] = [beatAt(85, 0), beatAt(85, 1)];
  const step = f < 25 ? 0 : f < 50 ? 1 : 2;
  const blur = [0, 3, 7][step];
  const map = 1 - ramp(f, b0 - 8, b0 + 6);
  const frost = ramp(f, b1 - 8, b1 + 6);
  return (
    <AbsoluteFill>
      {map > 0 ? (
        <AbsoluteFill style={{ opacity: map }}>
          <div style={{ position: "absolute", inset: 0, filter: `blur(${blur}px)` }}>
            <GenericMap land="#3b5a43" ocean="#14365e">
              {Array.from({ length: 7 }, (_, i) => (
                <ellipse key={i} cx={980} cy={520} rx={140 + i * 110} ry={80 + i * 60} fill="none" stroke="#e8eef5" strokeWidth={3} opacity={0.55} />
              ))}
            </GenericMap>
          </div>
          <div style={{ position: "absolute", left: 90, top: 96, fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: colors.white, background: "rgba(0,0,0,0.6)", padding: "6px 16px" }}>FORECAST · WEEK {step + 1}</div>
          <TopTag from={6} size={44}>
            FORECASTS SLIPPING
          </TopTag>
        </AbsoluteFill>
      ) : null}
      {map < 1 && frost < 1 ? (
        <AbsoluteFill style={{ opacity: (1 - map) * (1 - frost) }}>
          <SpaceBg>
            <div style={{ position: "absolute", left: 520, top: 320 }}>
              <HurricaneIcon size={360} spin={f * 4} color={colors.frost} />
            </div>
            <div style={{ position: "absolute", left: 1060, top: 340 }}>
              <ClockIcon size={300} t={-f / 40} />
            </div>
            <Center y={760}>
              <Tag from={b0 + 4} size={48} color={colors.alert}>
                HOURS OF WARNING LOST
              </Tag>
            </Center>
          </SpaceBg>
        </AbsoluteFill>
      ) : null}
      {frost > 0 ? (
        <AbsoluteFill style={{ opacity: frost, background: "linear-gradient(180deg, #8fb3d6 0%, #cfe0ee 45%, #4d6b3a 46%, #3b5a2e 100%)" }}>
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
            {Array.from({ length: 14 }, (_, i) => (
              <path key={i} d={`M ${960 - 40 * i} 500 L ${960 - 400 - 200 * i} 1080`} stroke="#2e4a24" strokeWidth={10} />
            ))}
            {Array.from({ length: 14 }, (_, i) => (
              <path key={`r${i}`} d={`M ${960 + 40 * i} 500 L ${960 + 400 + 200 * i} 1080`} stroke="#2e4a24" strokeWidth={10} />
            ))}
            <rect x={0} y={496} width={1920} height={584} fill="#eef6ff" opacity={0.5 * ramp(f, b1, b1 + 40)} />
          </svg>
          <Center y={160}>
            <Tag from={b1 + 6} size={46} color={colors.frost}>
              A FROST NOBODY SAW COMING
            </Tag>
          </Center>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** 86: shipping slows; harder and more expensive. */
const Shot86: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(86, 0);
  const x = 300 + Math.min(f, 40) * 8 + Math.max(0, f - 40) * 1.5;
  return (
    <AbsoluteFill>
      <GenericMap land="#2f4f3a" ocean="#0f2b4a">
        <path d="M 300 640 C 700 700 1100 560 1620 620" fill="none" stroke={colors.white} strokeWidth={4} strokeDasharray="14 12" opacity={0.6} />
      </GenericMap>
      <div style={{ position: "absolute", left: x - 70, top: 520 }}>
        <ShipIcon size={140} />
      </div>
      <TopTag from={4} size={46}>
        SHIPPING SLOWS
      </TopTag>
      <div style={{ position: "absolute", left: x + 70, top: 430, display: "flex", flexDirection: "column", gap: 10 }}>
        {["TRACKING", "ROUTING", "COMMUNICATIONS"].map((t, i) => (
          <Tag key={t} from={b + i * 10} size={30} color={colors.gold}>
            {t} +$
          </Tag>
        ))}
      </div>
      <Center y={790}>
        <Tag from={b + 30} size={44} color={colors.alert}>
          HARDER · MORE EXPENSIVE
        </Tag>
      </Center>
    </AbsoluteFill>
  );
};

/** 87: the space economy. */
const Shot87: React.FC = () => (
  <SpaceBg>
    <BigStat value={<CountUp to={613} a={4} b={40} prefix="$" suffix=" BILLION" />} caption="THE SPACE ECONOMY, PER YEAR" y={440} size={150} color={colors.gold} />
  </SpaceBg>
);

/** 88: write-offs; stock markets. */
const Shot88: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(88, 0);
  const chart = ramp(f, b - 8, b + 6);
  const pts = Array.from({ length: 60 }, (_, i) => {
    const x = 300 + i * 22;
    const y = 300 + Math.sin(i * 1.3) * 18 + (i > 14 ? (i - 14) * 8 : 0);
    return `${x},${y}`;
  });
  const shown = Math.floor(ramp(f, b - 4, b + 50) * 60);
  return (
    <SpaceBg>
      <AbsoluteFill style={{ opacity: 1 - chart }}>
        <div style={{ position: "absolute", left: 960, top: 480, translate: "-50% -50%", width: 1000, background: "#f4f1e8", color: colors.ink, padding: "34px 50px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", fontFamily: fonts.mono }}>
          <div style={{ fontSize: 28, letterSpacing: 3, color: "#555", marginBottom: 20 }}>QUARTERLY REPORT · ASSETS IN LOW ORBIT</div>
          {["CONSTELLATION A", "CONSTELLATION B", "IMAGING FLEET", "WEATHER FLEET"].map((n, i) => (
            <div key={n} style={{ display: "flex", justifyContent: "space-between", fontSize: 38, padding: "8px 0", borderBottom: "1px solid #ccc" }}>
              <span>{n}</span>
              <span style={{ color: f > 20 + i * 12 ? colors.redBright : colors.ink, fontWeight: 600 }}>{f > 20 + i * 12 ? "WRITTEN OFF" : "ACTIVE"}</span>
            </div>
          ))}
        </div>
        <Center y={820}>
          <Tag from={60} size={44} color={colors.alert}>
            BILLIONS WRITTEN OFF
          </Tag>
        </Center>
      </AbsoluteFill>
      {chart > 0 ? (
        <AbsoluteFill style={{ opacity: chart }}>
          <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
            <rect x={260} y={220} width={1400} height={560} fill="#0a0d16" stroke="#333" strokeWidth={3} />
            {[0, 1, 2, 3].map((i) => (
              <line key={i} x1={260} x2={1660} y1={320 + i * 120} y2={320 + i * 120} stroke="#222" strokeWidth={2} />
            ))}
            <text x={1640} y={270} textAnchor="end" fontFamily="monospace" fontSize={44} fontWeight={700} fill={colors.alert}>▼ {(ramp(f, b, b + 50) * 18.4).toFixed(1)}%</text>
            <polyline points={pts.slice(0, Math.max(2, shown)).join(" ")} fill="none" stroke={colors.alert} strokeWidth={8} />
          </svg>
          <TopTag from={b + 4} size={44} color={colors.alert}>
            MARKETS
          </TopTag>
        </AbsoluteFill>
      ) : null}
    </SpaceBg>
  );
};

/** 89: no bomb on any city. The attacker didn't need one. */
const Shot89: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(89, 0);
  return (
    <AbsoluteFill style={{ scale: String(1 + f * 0.0003) }}>
      <Skyline night={1} />
      <TopTag from={at(89, "S153:single") - 6} size={46}>
        NOT A SINGLE BOMB ON A SINGLE CITY
      </TopTag>
      <Center y={180}>
        <Tag from={b} size={52} color={colors.alert}>
          IT DIDN’T NEED ONE
        </Tag>
      </Center>
    </AbsoluteFill>
  );
};

export const CH7: Record<number, React.FC> = { 82: Shot82, 83: Shot83, 84: Shot84, 85: Shot85, 86: Shot86, 87: Shot87, 88: Shot88, 89: Shot89 };
export const _i = interpolate;
