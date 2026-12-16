import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { EvidenceCard, Stamp } from "../../aiteam/ui";
import { BalanceScale } from "../../grid/shots/common";
import { colors, fonts, LAB } from "../theme";
import { CAMPUS, FAULT_POINT, PLANTS, RCAM, RegionShot, toScreen } from "../three/Region";
import { TCAM, TrackShot } from "../three/Track";
import { beatAt, ramp, shotLen, Statement, TopTag } from "./common";
import { ChapterOpen } from "./kit";
import { Bg, Doc, Gauge, Icon, LabPlate, Line1, Pop, SourceTag } from "./parts";

const useF = () => useCurrentFrame();

/** Small clock chip, top center under the time tag line. */
const Clock: React.FC<{ text: string; from?: number; red?: boolean }> = ({ text, from = 0, red }) => {
  const f = useF();
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 110, textAlign: "center", opacity: ramp(f, from, from + 8) }}>
      <span style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 54, letterSpacing: 4, color: red ? colors.redBright : colors.white, background: "rgba(5,8,18,0.8)", padding: "6px 22px", border: `3px solid ${red ? colors.redBright : "rgba(255,255,255,0.4)"}` }}>{text}</span>
    </div>
  );
};

const ALL_ON = { A: { grow: 1.5 }, B: { grow: 1.5 }, C: { grow: 1.5 } };

/** 81: AUGUST · 2028 card; a heat wave. */
const Shot81: React.FC = () => {
  const f = useF();
  const b = beatAt(81, 0);
  const heat = ramp(f, b, b + 20);
  return (
    <ChapterOpen title="AUGUST · 2028" sub="THE CHAIN REACTION" until={b}>
      <AbsoluteFill>
        <RegionShot d={shotLen(81) - b + 10} from={RCAM.wider} to={RCAM.wide} lineFlow={1} units={1} at={() => ({ campus: ALL_ON })} />
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(255,120,30,0.35), rgba(255,80,0,0) 70%)", opacity: heat }} />
        <TopTag from={b + 4} size={50} color={colors.gold}>
          HEAT WAVE · 104°F
        </TopTag>
      </AbsoluteFill>
    </ChapterOpen>
  );
};

/** 82: air conditioners everywhere run flat out. */
const Shot82: React.FC = () => (
  <AbsoluteFill>
    <RegionShot d={shotLen(82)} from={RCAM.rooftops} to={{ ...RCAM.rooftops, position: [16, 30, 32] }} lineFlow={1} units={1} at={() => ({ campus: ALL_ON })} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(255,120,30,0.25), rgba(255,80,0,0) 60%)" }} />
    <TopTag from={6} size={44}>
      EVERY AIR CONDITIONER: FLAT OUT
    </TopTag>
  </AbsoluteFill>
);

/** 83: the grid is close to its record. */
const Shot83: React.FC = () => {
  const f = useF();
  return (
    <Bg>
      <Gauge v={interpolate(f, [0, 50], [0.6, 0.94], { extrapolateRight: "clamp" })} label="DEMAND" ticks={["", "RECORD"]} red={0.9} y={440} />
      <Line1 text="CLOSE TO THE RECORD" y={760 - 20} from={20} color={colors.gold} size={46} />
    </Bg>
  );
};

/** 84: the control room's AI forecast: peak at 5 p.m.; trained on a world before these data centers. */
const Shot84: React.FC = () => {
  const f = useF();
  const b = beatAt(84, 0);
  const W = 1300;
  const H = 360;
  const hours = ["NOON", "1", "2", "3", "4", "5 PM", "6", "7"];
  const fc = (t: number) => 0.45 + 0.45 * Math.exp(-Math.pow((t - 0.71) / 0.28, 2));
  const p = ramp(f, 8, 80);
  const pts = Array.from({ length: 61 }, (_, k) => k / 60)
    .filter((t) => t <= p)
    .map((t) => `${t * W},${H - fc(t) * H}`)
    .join(" ");
  return (
    <Bg tint="#0a1226">
      <TopTag from={2} size={40}>
        CONTROL ROOM · AI DEMAND FORECAST
      </TopTag>
      <svg width={W} height={H + 60} style={{ position: "absolute", left: 310, top: 300, overflow: "visible", opacity: 1 - 0.5 * ramp(f, b, b + 10) }}>
        <line x1={0} y1={H} x2={W} y2={H} stroke={colors.frost} strokeWidth={4} />
        {hours.map((h, i) => (
          <text key={h} x={(i / (hours.length - 1)) * W} y={H + 44} fill={colors.frost} fontFamily="IBM Plex Mono" fontSize={26} textAnchor="middle">
            {h}
          </text>
        ))}
        <polyline points={pts} fill="none" stroke="#5fd4ff" strokeWidth={8} strokeLinecap="round" />
        {p > 0.72 ? (
          <g>
            <circle cx={0.714 * W} cy={H - fc(0.714) * H} r={14} fill={colors.gold} stroke="#000" strokeWidth={3} />
            <text x={0.714 * W} y={H - fc(0.714) * H - 30} fill={colors.gold} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34} textAnchor="middle">
              PEAK 5 P.M.
            </text>
          </g>
        ) : null}
      </svg>
      {f >= b ? (
        <Doc source="FORECAST MODEL · TRAINING DATA" date="PRE-2027" from={b} y={600} w={1100} rot={-1}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 48 }}>Trained on a world before most of these data centers existed.</div>
        </Doc>
      ) : null}
    </Bg>
  );
};

/** 85: 4:42 p.m.: a high-voltage line faults. A tree, a bird, a bad insulator. */
const Shot85: React.FC = () => {
  const f = useF();
  const b = beatAt(85, 0);
  const hit = 20;
  return (
    <AbsoluteFill>
      <RegionShot
        d={shotLen(85)}
        from={RCAM.fault}
        to={{ ...RCAM.fault, position: [-46, 22, 54] }}
        lineFlow={1}
        units={1}
        at={(g) => ({ campus: ALL_ON, fault: g >= hit ? Math.max(0, 1 - (g - hit) / 14) : 0 })}
      />
      <Clock text="4:42 P.M." from={2} red />
      {f >= b ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: 700 - 60, display: "flex", justifyContent: "center", gap: 70 }}>
          {(["tree", "bird", "insulator"] as const).map((k, i) => (
            <div key={k} style={{ opacity: ramp(f, b + i * 14, b + i * 14 + 8), textAlign: "center", background: "rgba(5,8,18,0.75)", padding: "10px 24px", border: "3px solid rgba(255,255,255,0.3)" }}>
              <Icon kind={k} size={100} color="#cfd6e4" />
              <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 28, color: colors.white }}>{["A TREE", "A BIRD", "A BAD INSULATOR"][i]}</div>
            </div>
          ))}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/** 86: it happens every week; the grid clears it in a fraction of a second. */
const Shot86: React.FC = () => {
  const f = useF();
  const W = 1300;
  const H = 260;
  const p = ramp(f, 4, 60);
  const v = (t: number) => (t > 0.4 && t < 0.47 ? 0.45 : 0.85);
  const pts = Array.from({ length: 201 }, (_, k) => k / 200)
    .filter((t) => t <= p)
    .map((t) => `${t * W},${H - v(t) * H}`)
    .join(" ");
  return (
    <Bg>
      <svg width={W} height={H} style={{ position: "absolute", left: 310, top: 260, overflow: "visible" }}>
        <polyline points={pts} fill="none" stroke="#5fd4ff" strokeWidth={8} strokeLinejoin="round" />
        <text x={0} y={-20} fill={colors.frost} fontFamily="IBM Plex Mono" fontSize={30}>
          VOLTAGE
        </text>
        {p > 0.48 ? (
          <text x={0.435 * W} y={H + 60} fill={colors.ok} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34} textAnchor="middle">
            ↑ CLEARED IN ~0.1 S
          </text>
        ) : null}
      </svg>
      <Line1 text="HAPPENS EVERY WEEK" y={720} from={40} color={colors.frost} size={44} />
    </Bg>
  );
};

/** 87: Lab A's data center sees the dip and protects itself. */
const Shot87: React.FC = () => (
  <RegionShot
    d={shotLen(87)}
    from={RCAM.campus("A", -20, 64, 30)}
    to={RCAM.campus("A", 0, 52, 24)}
    lineFlow={1}
    units={1}
    at={(g) => ({ campus: { ...ALL_ON, A: { grow: 1.5, grid: g > 40 ? 0.2 : 1 } } })}
    overlay={() => (
      <>
        <div style={{ position: "absolute", top: 170, left: 0, right: 0, textAlign: "center" }}>
          <LabPlate lab="A" text="LAB A · SEES THE DIP · PROTECTS ITSELF" size={40} from={6} />
        </div>
      </>
    )}
  />
);

/** 88: switches to its own backup power; exactly what it's designed to do. */
const Shot88: React.FC = () => {
  const f = useF();
  const b = beatAt(88, 0);
  return (
    <AbsoluteFill>
      <RegionShot
        d={shotLen(88)}
        from={RCAM.campus("A", 0, 52, 24)}
        to={RCAM.campus("A", 20, 44, 20)}
        lineFlow={1}
        units={1}
        at={(g) => ({ campus: { ...ALL_ON, A: { grow: 1.5, grid: 0, backup: ramp(g, 4, 20) } } })}
      />
      <div style={{ position: "absolute", top: 170, left: 0, right: 0, textAlign: "center" }}>
        <LabPlate lab="A" text="LAB A · BACKUP POWER" size={40} from={4} />
      </div>
      {f >= b ? <Stamp text="AS DESIGNED" at={b} x={1400} y={640} size={70} rot={-8} color={colors.ok} /> : null}
    </AbsoluteFill>
  );
};

/** 89: so does Lab B's; so does Lab C's, whose energy system is run by an AI. */
const Shot89: React.FC = () => {
  const f = useF();
  const b = beatAt(89, 0);
  return (
    <RegionShot
      d={shotLen(89)}
      from={RCAM.campuses}
      to={{ ...RCAM.campuses, position: [0, 80, 60] }}
      lineFlow={1}
      units={1}
      at={(g) => ({
        campus: {
          A: { grow: 1.5, grid: 0, backup: 1 },
          B: { grow: 1.5, grid: g > 10 ? 0 : 1, backup: ramp(g, 10, 24) },
          C: { grow: 1.5, grid: g > b + 10 ? 0 : 1, backup: ramp(g, b + 10, b + 24) },
        },
      })}
      overlay={(cam) => {
        const put = (l: "A" | "B" | "C", from: number, text?: string) => {
          const [x, y] = toScreen(cam, [CAMPUS[l][0], 16, CAMPUS[l][2]]);
          return (
            <Pop x={Math.min(1480, Math.max(440, x))} y={Math.max(240, y - 130)} from={from}>
              <LabPlate lab={l} text={text} size={34} />
            </Pop>
          );
        };
        return (
          <>
            {put("A", 0, "LAB A · BACKUP")}
            {put("B", 8, "LAB B · BACKUP")}
            {f >= b ? put("C", b + 8, "LAB C · AI-RUN ENERGY SYSTEM") : null}
          </>
        );
      }}
    />
  );
};

/** 90: several gigawatts of demand vanish, without warning. */
const Shot90: React.FC = () => {
  const f = useF();
  const drop = ramp(f, 14, 24);
  return (
    <Bg>
      <div style={{ position: "absolute", left: 960, top: 560, translate: "-50% -100%", width: 300, height: 480 * (1 - 0.45 * drop), background: colors.gold, border: "5px solid #0c0f18" }} />
      <div style={{ position: "absolute", left: 960, top: 560 - 480, translate: "-50% 0", width: 300, height: 480 * 0.45 * drop, border: "5px dashed rgba(255,255,255,0.5)", opacity: drop }} />
      <div style={{ position: "absolute", left: 960, top: 600, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: colors.frost }}>DEMAND</div>
      <Line1 text="SEVERAL GIGAWATTS · GONE · NO WARNING" y={760 - 20} from={24} color={colors.gold} size={44} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 820, textAlign: "center", opacity: ramp(f, 40, 50) }}>
        <SourceTag kind="happened" text="VIRGINIA: ~1.5 GW (2024) · ~4 GW (2026)" />
      </div>
    </Bg>
  );
};

/** 91: like a city switching itself off. */
const Shot91: React.FC = () => (
  <RegionShot d={shotLen(91)} from={RCAM.wide} to={RCAM.wider} lineFlow={1} units={1} at={(g) => ({ campus: { A: { grow: 1.5, grid: 0, backup: 1 }, B: { grow: 1.5, grid: 0, backup: 1 }, C: { grow: 1.5, grid: 0, backup: 1 } } })} />
);

/** 92: a grid must balance every second; now far too much power with nowhere to go. */
const Shot92: React.FC = () => {
  const f = useF();
  const b = beatAt(92, 0);
  const tilt = interpolate(f, [b, b + 30], [0, -14], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) + (f < b ? Math.sin(f / 10) * 1.5 : 0);
  return (
    <Bg>
      <BalanceScale tilt={tilt} supply={1} demand={f < b ? 1 : 0.55} y={460} />
      <Line1 text="SUPPLY = DEMAND · EVERY SECOND" y={150} from={4} color={colors.white} size={42} out={b} />
      {f >= b ? <Line1 text="TOO MUCH POWER · NOWHERE TO GO" y={160} from={b + 6} color={colors.gold} size={46} /> : null}
    </Bg>
  );
};

/** 93: voltage climbs; more data centers drop off; a second wave. */
const Shot93: React.FC = () => {
  const f = useF();
  const [b1, b2] = [beatAt(93, 0), beatAt(93, 1)];
  const v = interpolate(f, [0, 60, b1 + 20, b2 + 20], [0.55, 0.78, 0.82, 0.95], { extrapolateRight: "clamp" });
  return (
    <Bg>
      <Gauge v={v} label="VOLTAGE" red={0.85} ticks={["", "LIMIT"]} x={620} y={440} size={520} />
      {f >= b1 ? (
        <div style={{ position: "absolute", left: 1350, top: 420, translate: "-50% -50%", display: "grid", gridTemplateColumns: "repeat(3, 150px)", gap: 24 }}>
          {Array.from({ length: 9 }, (_, k) => {
            const off = ramp(f, b1 + 8 + k * 5, b1 + 12 + k * 5);
            return (
              <div key={k} style={{ opacity: 1 - 0.75 * off, filter: off > 0.5 ? "grayscale(1)" : undefined }}>
                <Icon kind="dc" size={130} />
              </div>
            );
          })}
        </div>
      ) : null}
      {f >= b2 ? <Line1 text="A SECOND WAVE" y={760 - 20} from={b2} color={colors.redBright} size={56} /> : null}
    </Bg>
  );
};

/** 94: this time there's no margin. */
const Shot94: React.FC = () => (
  <Bg tint="#160a0c">
    <Statement text="No margin." size={140} color={colors.redBright} from={2} />
  </Bg>
);

/** 95: power plants see the spike and protect themselves; they trip offline. */
const Shot95: React.FC = () => {
  const b = beatAt(95, 0);
  return (
    <RegionShot
      d={shotLen(95)}
      from={RCAM.plants}
      to={{ ...RCAM.plants, position: [-50, 50, 100] }}
      lineFlow={1}
      at={(g) => ({ campus: { A: { grow: 1.5, grid: 0, backup: 1 }, B: { grow: 1.5, grid: 0, backup: 1 }, C: { grow: 1.5, grid: 0, backup: 1 } }, plants: [g > b + 6 ? 0 : 1, g > b + 20 ? 0 : 1] })}
      overlay={(cam, g) => {
        const [x, y] = toScreen(cam, [PLANTS[0][0], 30, PLANTS[0][2]]);
        return g >= b ? (
          <Pop x={Math.min(1600, Math.max(320, x))} y={Math.max(220, y - 80)} from={b}>
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: colors.redBright, background: "rgba(5,8,18,0.8)", padding: "8px 22px", border: `3px solid ${colors.redBright}` }}>PLANTS TRIP OFFLINE</div>
          </Pop>
        ) : (
          <TopTag from={6} size={42}>
            POWER PLANTS SEE THE SPIKE
          </TopTag>
        );
      }}
    />
  );
};

/** 96: that's not fiction either: Spain and Portugal, April 28, 2025. */
const Shot96: React.FC = () => {
  const f = useF();
  const [b1, b2] = [beatAt(96, 0), beatAt(96, 1)];
  return (
    <Bg>
      <div style={{ opacity: 1 - ramp(f, b1 - 4, b1 + 6) }}>
        <Statement text="That's not fiction either." size={96} color={colors.frost} />
      </div>
      {f >= b1 - 4 ? (
        <AbsoluteFill style={{ opacity: ramp(f, b1 - 4, b1 + 6) }}>
          <EvidenceCard year="2025" title="Spain and Portugal blackout" detail="APRIL 28 · AN UNCONTROLLED RISE IN VOLTAGE CASCADED" from={b1} y={260} w={1300} />
          <svg width={600} height={420} viewBox="0 0 300 210" style={{ position: "absolute", left: 660, top: 400 }}>
            <path
              d="M40 40 L120 20 L200 30 L260 50 L270 90 L240 130 L230 170 L170 190 L100 180 L60 160 L30 120 L20 80 Z"
              fill={f >= b2 ? "#1a1f2b" : "#e9d9a0"}
              stroke="#cfd6e4"
              strokeWidth={4}
            />
            <path d="M40 40 L60 60 L55 100 L50 150 L60 160" fill="none" stroke="#cfd6e4" strokeWidth={3} strokeDasharray="6 5" />
            <text x={38} y={110} fill={f >= b2 ? "#cfd6e4" : "#1a1f2b"} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={11} textAnchor="middle" transform="rotate(-80 38 110)">PORTUGAL</text>
            <text x={160} y={110} fill={f >= b2 ? "#cfd6e4" : "#1a1f2b"} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={18} textAnchor="middle">SPAIN</text>
          </svg>
          {f >= b2 ? <Line1 text="TWO COUNTRIES DARK" y={850 - 40} from={b2} color={colors.gold} size={48} /> : null}
        </AbsoluteFill>
      ) : null}
    </Bg>
  );
};

/** 97: investigators found no single cause. */
const Shot97: React.FC = () => (
  <Bg>
    <Doc source="ENTSO-E · FINAL REPORT" date="MAR 2026" tag="happened" from={2} y={400} w={1200}>
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 64 }}>No single cause.</div>
      <div style={{ fontFamily: fonts.mono, fontSize: 30, color: "#555", marginTop: 12 }}>SEVERAL FACTORS · VOLTAGE CONTROL FAILED</div>
    </Doc>
  </Bg>
);

/** 98: 4:44 p.m.: a whole region goes dark in the middle of a heat wave. */
const Shot98: React.FC = () => (
  <AbsoluteFill>
    <RegionShot
      d={shotLen(98)}
      from={RCAM.wide}
      to={RCAM.wider}
      mood="night"
      at={(g) => ({ campus: { A: { grow: 1.5, grid: 0, backup: 1 }, B: { grow: 1.5, grid: 0, backup: 1 }, C: { grow: 1.5, grid: 0, backup: 1 } }, plants: [0, 0], dark: ramp(g, 4, 80), lineFlow: 0 })}
    />
    <Clock text="4:44 P.M." from={2} red />
  </AbsoluteFill>
);

/** 99: except for three buildings, still lit on their own generators. */
const Shot99: React.FC = () => {
  const b = beatAt(99, 0);
  return (
    <RegionShot
      d={shotLen(99)}
      from={RCAM.wider}
      to={RCAM.campuses}
      mood="night"
      at={() => ({ campus: { A: { grow: 1.5, grid: 0, backup: 1 }, B: { grow: 1.5, grid: 0, backup: 1 }, C: { grow: 1.5, grid: 0, backup: 1 } }, plants: [0, 0], dark: 1, lineFlow: 0 })}
      overlay={(cam, g) => (
        <>
          {(["A", "B", "C"] as const).map((l, i) => {
            const [x, y] = toScreen(cam, [CAMPUS[l][0], 16, CAMPUS[l][2]]);
            return (
              <Pop key={l} x={Math.min(1480, Math.max(440, x))} y={Math.max(240, y - 120)} from={10 + i * 8}>
                <LabPlate lab={l} text={`LAB ${l} · LIT`} size={32} />
              </Pop>
            );
          })}
          {g >= b ? (
            <TopTag from={b} size={42} color={colors.gold} top={760 - 60}>
              ON THEIR OWN GENERATORS
            </TopTag>
          ) : null}
        </>
      )}
    />
  );
};

/** 100 (music only): hold on the three lit campuses in the dark region. */
const Shot100: React.FC = () => (
  <RegionShot
    d={shotLen(100)}
    from={RCAM.campuses}
    to={{ ...RCAM.campuses, position: [0, 90, 80] }}
    mood="night"
    at={() => ({ campus: { A: { grow: 1.5, grid: 0, backup: 1 }, B: { grow: 1.5, grid: 0, backup: 1 }, C: { grow: 1.5, grid: 0, backup: 1 } }, plants: [0, 0], dark: 1, lineFlow: 0 })}
  />
);

/** 101: no lab broke a rule; every protection worked exactly as designed. */
const Shot101: React.FC = () => {
  const f = useF();
  const b = beatAt(101, 0);
  return (
    <Bg>
      <Line1 text="NO LAB BROKE A RULE" y={260} from={4} color={colors.white} size={56} />
      {f >= b ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: 470, display: "flex", justifyContent: "center", gap: 50 }}>
          {["LAB A", "LAB B", "LAB C", "PLANTS"].map((t, i) => (
            <div key={t} style={{ opacity: ramp(f, b + i * 8, b + i * 8 + 8), fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: [LAB.A, LAB.B, LAB.C, colors.frost][i], border: "3px solid currentColor", padding: "12px 22px" }}>
              ✓ {t}
            </div>
          ))}
        </div>
      ) : null}
      {f >= b ? <Line1 text="EVERY PROTECTION WORKED AS DESIGNED" y={700} from={b + 40} color={colors.ok} size={40} /> : null}
    </Bg>
  );
};

/** 102: that's the problem: no rule for all of them together. */
const Shot102: React.FC = () => {
  const f = useF();
  const b = beatAt(102, 0);
  return (
    <Bg>
      <div style={{ opacity: 1 - ramp(f, b - 4, b + 6) }}>
        <Statement text="That's the problem." size={120} color={colors.gold} />
      </div>
      {f >= b - 4 ? (
        <AbsoluteFill style={{ opacity: ramp(f, b - 4, b + 6) }}>
          <div style={{ position: "absolute", left: 960, top: 400, translate: "-50% -50%", width: 1000, height: 340, border: "6px dashed rgba(255,255,255,0.45)", display: "grid", placeItems: "center" }}>
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, letterSpacing: 4, color: colors.frost }}>RULE FOR ALL OF THEM TOGETHER</div>
          </div>
          <Stamp text="NONE" at={b + 20} y={660} size={110} rot={-8} />
        </AbsoluteFill>
      ) : null}
    </Bg>
  );
};

/** 103 (music only): back on the track at night: three cars, no brake lights. */
const Shot103: React.FC = () => (
  <TrackShot d={shotLen(103)} from={TCAM.rear} to={TCAM.rearHigh} speed={40} cars={() => ({ A: {}, B: {}, C: {} })} cables={{ draw: 1, lit: 0.3 }} mood="night" />
);

export const CH5: Record<number, React.FC> = {
  81: Shot81, 82: Shot82, 83: Shot83, 84: Shot84, 85: Shot85, 86: Shot86, 87: Shot87, 88: Shot88, 89: Shot89, 90: Shot90, 91: Shot91, 92: Shot92,
  93: Shot93, 94: Shot94, 95: Shot95, 96: Shot96, 97: Shot97, 98: Shot98, 99: Shot99, 100: Shot100, 101: Shot101, 102: Shot102, 103: Shot103,
};
export const _fp = FAULT_POINT;
