import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { CheckRow, CountUp, EvidenceCard, Stamp } from "../../aiteam/ui";
import { shotByNumber } from "../data";
import { REMIND_FROM, REMIND_VO_DELAY, REMIND_WORDS } from "../remind";
import { colors, fonts, LAB } from "../theme";
import { CAMPUS, RCAM, RegionShot, toScreen } from "../three/Region";
import { at, beatAt, ramp, shotLen, TopTag } from "./common";
import { ChapterOpen } from "./kit";
import { Bg, CarIcon, Doc, Icon, LabPlate, Line1, Pop, SourceTag, VBar } from "./parts";

const useF = () => useCurrentFrame();

/** A campus camera move with a label. */
const campusShot = (n: number, lab: "A" | "B" | "C", extra: Parameters<typeof RegionShot>[0]["at"] = undefined, label?: React.ReactNode) => {
  const C: React.FC = () => (
    <RegionShot
      d={shotLen(n)}
      from={RCAM.campus(lab, -30, 70, 34)}
      to={RCAM.campus(lab, 20, 56, 26)}
      lineFlow={1}
      at={extra}
      overlay={() => (label ? <div style={{ position: "absolute", top: 110, left: 0, right: 0, textAlign: "center" }}>{label}</div> : null)}
    />
  );
  return C;
};

/** 42: Q1 · 2027 card, then Lab A's campus. */
const Shot42: React.FC = () => {
  const C = campusShot(43, "A");
  return (
    <ChapterOpen title="Q1 · 2027" sub="THE FIRST EXCEPTION" until={shotLen(42) - 8}>
      <C />
    </ChapterOpen>
  );
};

/** 43: Lab A's new model is ready; the safety tests are half done. */
const Shot43: React.FC = () => {
  const f = useF();
  const b = beatAt(43, 0);
  const p = ramp(f, b, b + 30) * 0.5;
  return (
    <AbsoluteFill>
      <RegionShot d={shotLen(43)} from={RCAM.campus("A", 20, 56, 26)} to={RCAM.campus("A", 40, 44, 20)} lineFlow={1} />
      <div style={{ position: "absolute", top: 110, left: 0, right: 0, textAlign: "center" }}>
        <LabPlate lab="A" from={4} text="LAB A · NEW MODEL READY" size={46} />
      </div>
      {f >= b - 4 ? (
        <div style={{ position: "absolute", left: 960, top: 640, translate: "-50% -50%", width: 900, opacity: ramp(f, b - 4, b + 6), background: "rgba(8,12,26,0.85)", border: "3px solid rgba(255,255,255,0.3)", padding: "24px 30px" }}>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, letterSpacing: 3, color: colors.white, display: "flex", justifyContent: "space-between" }}>
            <span>SAFETY TESTS</span>
            <span>{Math.round(p * 100)}%</span>
          </div>
          <div style={{ height: 30, marginTop: 14, background: "#1d2740", border: "3px solid #0c0f18" }}>
            <div style={{ height: "100%", width: `${p * 100}%`, background: colors.gold }} />
          </div>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/** 44: a rumor: a rival ships next month. */
const Shot44: React.FC = () => {
  const f = useF();
  const p = ramp(f, 4, 22);
  return (
    <Bg>
      <div style={{ position: "absolute", left: interpolate(p, [0, 1], [2100, 960]), top: 400, translate: "-50% -50%", rotate: "-2deg" }}>
        <div style={{ background: "#fffbe6", border: "5px solid #0c0f18", padding: "30px 46px", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", maxWidth: 1100 }}>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 26, color: "#8a6a20", letterSpacing: 3 }}>UNCONFIRMED · INDUSTRY CHAT</div>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 70, color: colors.ink, marginTop: 10 }}>"A rival is shipping next month."</div>
        </div>
      </div>
      <Line1 text="RUMOR" y={170} from={14} color={colors.gold} size={48} />
    </Bg>
  );
};

/** 45: nobody at Lab A is reckless; their argument. */
const Shot45: React.FC = () => {
  const f = useF();
  const b = beatAt(45, 0);
  const t = ramp(f, b, b + 10);
  const go = ramp(f, b + 20, b + 110);
  return (
    <Bg>
      <div style={{ opacity: 1 - t }}>
        <svg width={1000} height={520} viewBox="0 0 500 260" style={{ position: "absolute", left: 460, top: 160 }}>
          <ellipse cx={250} cy={190} rx={200} ry={46} fill="#6b4a2c" stroke="#000" strokeWidth={4} />
          {[60, 140, 250, 360, 440].map((x, i) => (
            <g key={x} transform={`translate(${x}, ${i % 2 ? 110 : 100})`}>
              <circle cx={0} cy={0} r={22} fill="#c9a27a" stroke="#000" strokeWidth={3} />
              <rect x={-22} y={24} width={44} height={60} rx={10} fill={LAB.A} stroke="#000" strokeWidth={3} />
              <path d="M-8 4 Q0 -2 8 4" stroke="#000" strokeWidth={3} fill="none" />
            </g>
          ))}
        </svg>
        <Line1 text="NOBODY AT LAB A IS RECKLESS" y={130} from={6} color={LAB.A} size={46} />
      </div>
      {f >= b ? (
        <AbsoluteFill style={{ opacity: t }}>
          <div style={{ position: "absolute", left: 520 - 60 * go, top: 330, translate: "-50% -50%" }}>
            <CarIcon lab="A" size={260} />
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: LAB.A, textAlign: "center" }}>CAREFUL</div>
          </div>
          <div style={{ position: "absolute", left: 640 + 860 * go, top: 500, translate: "-50% -50%" }}>
            <CarIcon color="#9aa3ad" size={260} />
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: colors.frost, textAlign: "center" }}>LESS CAREFUL</div>
          </div>
          <Line1 text="IF THE CAREFUL FALL BEHIND, THE LESS CAREFUL SET THE PACE" y={720} from={b + 30} color={colors.gold} size={36} />
        </AbsoluteFill>
      ) : null}
    </Bg>
  );
};

/** 46: Lab A ships, with "additional monitoring." */
const Shot46: React.FC = () => {
  const f = useF();
  const press = ramp(f, 10, 14) * (1 - ramp(f, 16, 22));
  const ship = at(46, "S72:monitoring");
  return (
    <Bg>
      <div style={{ position: "absolute", left: 960, top: 380, translate: "-50% -50%", scale: String(1 - 0.08 * press) }}>
        <div style={{ background: LAB.A, color: "#0c0f18", fontFamily: fonts.mono, fontWeight: 600, fontSize: 110, letterSpacing: 10, padding: "40px 110px", border: "8px solid #0c0f18", borderRadius: 24, boxShadow: `0 ${18 - 14 * press}px 0 #0c0f18` }}>SHIP</div>
      </div>
      {f >= ship - 10 ? (
        <Pop x={1280} y={530} from={ship - 10}>
          <div style={{ background: "#ffe066", color: "#0c0f18", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, padding: "14px 26px", rotate: "6deg", border: "4px solid #0c0f18", boxShadow: "8px 8px 0 rgba(0,0,0,0.4)" }}>+ "ADDITIONAL MONITORING"</div>
        </Pop>
      ) : null}
    </Bg>
  );
};

/** 47: Lab A announces a new data center: as much power as a city. */
const Shot47: React.FC = () => {
  const f = useF();
  const b = beatAt(47, 0);
  return (
    <AbsoluteFill>
      <RegionShot
        d={shotLen(47)}
        from={RCAM.campuses}
        to={{ ...RCAM.campuses, position: [-30, 64, 30] }}
        at={(g) => ({ campus: { A: { grow: 1 + 0.5 * ramp(g, 20, 40), grid: 0.4 + 0.6 * ramp(g, b, b + 30) } }, lineFlow: ramp(g, b, b + 10), win: 0.7 - 0.4 * ramp(g, b, b + 30) })}
        overlay={(cam) => {
          const [x, y] = toScreen(cam, [CAMPUS.A[0], 14, CAMPUS.A[2]]);
          return (
            <Pop x={Math.min(1500, Math.max(420, x))} y={Math.max(260, y - 120)} from={14}>
              <LabPlate lab="A" text="LAB A · NEW DATA CENTER" size={38} />
            </Pop>
          );
        }}
      />
      <TopTag from={b} size={46} color={colors.gold} top={680}>
        AS MUCH POWER AS A CITY
      </TopTag>
      {f < 0 ? null : null}
    </AbsoluteFill>
  );
};

/** 48: that part isn't fiction: the $500 billion announcement. */
const Shot48: React.FC = () => {
  const f = useF();
  const b = beatAt(48, 0);
  return (
    <Bg>
      <div style={{ opacity: 1 - ramp(f, b - 4, b + 6) }}>
        <Line1 text="THAT PART ISN'T FICTION" y={400} from={2} color={colors.frost} size={56} />
      </div>
      {f >= b - 4 ? (
        <Doc source="JOINT ANNOUNCEMENT · “STARGATE”" date="JAN 21, 2025" tag="happened" from={b} y={380} w={1300}>
          <div style={{ display: "flex", alignItems: "baseline", gap: 30 }}>
            <CountUp to={500} a={b + 10} b={b + 70} prefix="$" suffix=" BILLION" style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 100, color: colors.redBright }} />
          </div>
          <div style={{ fontFamily: fonts.serif, fontSize: 46, marginTop: 10 }}>for AI data centers in America, over the next four years</div>
        </Doc>
      ) : null}
    </Bg>
  );
};

/** 49: single sites in gigawatts; one gigawatt is roughly a nuclear reactor. */
const Shot49: React.FC = () => {
  const f = useF();
  const b = beatAt(49, 0);
  const s = ramp(f, 6, 50);
  return (
    <Bg>
      <div style={{ position: "absolute", left: 260, right: 260, top: 300 }}>
        <div style={{ height: 24, background: "#1d2740", border: "3px solid #0c0f18" }}>
          <div style={{ height: "100%", width: `${8 + 92 * s}%`, background: colors.gold }} />
        </div>
        <div style={{ display: "flex", justifyContent: "space-between", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.frost, marginTop: 14 }}>
          <span>MEGAWATTS</span>
          <span style={{ color: colors.gold, opacity: s }}>GIGAWATTS</span>
        </div>
      </div>
      <Line1 text="SINGLE SITES" y={200} from={4} color={colors.white} size={46} />
      {f >= b ? (
        <>
          <Pop x={760} y={620} from={b}>
            <Icon kind="dc" size={200} />
          </Pop>
          <Pop x={960} y={620} from={b + 6}>
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 70, color: colors.white }}>≈</div>
          </Pop>
          <Pop x={1160} y={620} from={b + 10}>
            <Icon kind="reactor" size={200} color="#c9ced8" />
          </Pop>
          <Line1 text="1 GW ≈ 1 NUCLEAR REACTOR" y={780 - 40} from={b + 14} color={colors.gold} size={40} />
        </>
      ) : null}
    </Bg>
  );
};

/** 50: nothing illegal; nothing to break. */
const Shot50: React.FC = () => {
  const b = beatAt(50, 0);
  return (
    <Bg>
      <div style={{ position: "absolute", left: 960, top: 400, translate: "-50% -50%", width: 700, height: 500, background: "#fff59d", border: "5px solid #0c0f18", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", padding: "30px 40px", backgroundImage: "repeating-linear-gradient(180deg, transparent 0 46px, #9ab 46px 48px)" }}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.ink, borderBottom: "4px solid #c0392b", paddingBottom: 10 }}>ILLEGAL ACTS · Q1</div>
        <div style={{ fontFamily: fonts.serif, fontStyle: "italic", fontSize: 50, color: "#777", marginTop: 90, textAlign: "center" }}>(none)</div>
      </div>
      <Stamp text="NOTHING TO BREAK" at={b} y={420} size={74} rot={-7} color={colors.gold} />
    </Bg>
  );
};

/** 51: Q2 · 2027; Lab B opens its own policy and finds the clause. */
const Shot51: React.FC = () => {
  const f = useF();
  const b = beatAt(51, 0);
  const hl = ramp(f, at(51, "S82:clause"), at(51, "S82:clause") + 12);
  return (
    <ChapterOpen title="Q2 · 2027" sub="THE RIVAL CLAUSE" until={b}>
      <Bg>
        <div style={{ position: "absolute", top: 110, left: 0, right: 0, textAlign: "center" }}>
          <LabPlate lab="B" from={b} size={44} />
        </div>
        <Doc source="LAB B · SAFETY POLICY" date="§ 4" from={b} y={470} w={1300}>
          {[0, 1].map((k) => (
            <div key={k} style={{ height: 14, background: "#c6c0b0", marginTop: 18, width: `${88 - k * 10}%` }} />
          ))}
          <div style={{ marginTop: 22, padding: "10px 14px", background: `rgba(240,168,48,${0.55 * hl})`, fontFamily: fonts.serif, fontWeight: 700, fontSize: 46, lineHeight: 1.2 }}>
            If a rival releases a high-risk system first, we may adjust our requirements.
          </div>
          {[0, 1].map((k) => (
            <div key={k} style={{ height: 14, background: "#c6c0b0", marginTop: 18, width: `${80 - k * 14}%` }} />
          ))}
        </Doc>
      </Bg>
    </ChapterOpen>
  );
};

/** 52: every condition, one by one. */
const Shot52: React.FC = () => {
  const bs = [0, 1, 2, 3].map((i) => beatAt(52, i));
  const f = useF();
  const sh = ramp(f, bs[3], bs[3] + 14);
  return (
    <Bg>
      <TopTag from={2} size={40} color={LAB.B}>
        LAB B · A RIVAL RELEASED A HIGH-RISK SYSTEM
      </TopTag>
      {["RISK REALLY CHANGED", "ANNOUNCED PUBLICLY", "EXTRA RISK ACCEPTABLE", "STILL STRONGER THAN LAB A"].map((t, i) => (
        <CheckRow key={t} text={t} from={bs[i] - 6} tick={bs[i] + 8} y={330 + i * 105} x={360} size={48} />
      ))}
      <div style={{ position: "absolute", left: 1500, top: 660, translate: "-50% -50%", opacity: sh, display: "flex", alignItems: "flex-end", gap: 20 }}>
        <Icon kind="shield" size={150} color={LAB.A} />
        <Icon kind="shield" size={180} color={LAB.B} />
      </div>
    </Bg>
  );
};

/** 53: every condition met; every box ticked. */
const Shot53: React.FC = () => {
  const b = beatAt(53, 0);
  return (
    <Bg>
      {[0, 1, 2, 3].map((i) => (
        <CheckRow key={i} text={["RISK REALLY CHANGED", "ANNOUNCED PUBLICLY", "EXTRA RISK ACCEPTABLE", "STILL STRONGER THAN LAB A"][i]} from={-20} tick={-10} y={330 + i * 105} x={360} size={48} />
      ))}
      <Stamp text="APPROVED" at={b + 4} x={1350} y={520} size={90} rot={-10} color={colors.ok} />
    </Bg>
  );
};

/** 54: the compute keeps growing; Lab B runs gas turbines before the permits. */
const Shot54: React.FC = () => {
  const f = useF();
  const b = beatAt(54, 0);
  return (
    <AbsoluteFill>
      <RegionShot
        d={shotLen(54)}
        from={RCAM.campuses}
        to={RCAM.campus("B", 30, 52, 24)}
        lineFlow={1}
        at={(g) => ({ campus: { A: { grow: 1.5 }, B: { grow: 1 + 0.5 * ramp(g, 10, 40), backup: ramp(g, b + 10, b + 30) }, C: { grow: 1 + 0.5 * ramp(g, 30, 60) } } })}
      />
      {f >= b ? (
        <EvidenceCard year="2025" title="Gas turbines before permits" detail="MEMPHIS-AREA AI DATA CENTERS · AS REPORTED" from={b + 30} y={300} w={1200} />
      ) : null}
      <div style={{ position: "absolute", left: 0, right: 0, top: 640, textAlign: "center", opacity: ramp(f, b, b + 10) * (1 - ramp(f, b + 26, b + 34)) }}>
        <LabPlate lab="B" text="LAB B · TURBINES BEFORE PERMITS" size={40} />
      </div>
    </AbsoluteFill>
  );
};

/** 55: a closed nuclear reactor gets a restart deal. */
const Shot55: React.FC = () => (
  <Bg>
    <Pop x={560} y={420} from={2}>
      <Icon kind="reactor" size={360} color="#c9ced8" />
    </Pop>
    <EvidenceCard year="2024" title="Closed reactor: restart deal" detail="THREE MILE ISLAND UNIT 1 · 20-YEAR DEAL" from={10} x={1220} y={420} w={1050} />
  </Bg>
);

/** 56: a dry county argues about water. */
const Shot56: React.FC = () => (
  <Bg>
    <Pop x={480} y={400} from={2}>
      <Icon kind="tap" size={300} color="#c9ced8" />
    </Pop>
    <Pop x={760} y={430} from={8}>
      <Icon kind="meter" size={220} color="#cfe2ff" />
    </Pop>
    <EvidenceCard year="AZ" title="Data-center water limits" detail="CHANDLER CAPS USE · MARANA: NO DRINKING WATER" from={14} x={1300} y={420} w={1000} />
  </Bg>
);

const remindClicks = (): [number, number, number] => {
  const words = REMIND_WORDS.map((w) => w[0].toLowerCase().replace(/[^a-z]/g, ""));
  const clickAt = (w: string) => REMIND_VO_DELAY + Math.round(REMIND_WORDS[words.indexOf(w)][1] * 30);
  return [clickAt("like"), clickAt("subscribe"), clickAt("support")];
};

/** 57: 177 GW asked for, 91 GW record; then the like-and-subscribe reminder in the hold. */
const Shot57: React.FC = () => {
  const f = useF();
  const s = shotByNumber(57);
  const b = beatAt(57, 0);
  const remind = REMIND_FROM - s.from;
  const away = ramp(f, remind, remind + 12);
  return (
    <AbsoluteFill>
      <Bg>
        <TopTag from={2} size={40}>
          TEXAS GRID (ERCOT) · DEC 10, 2026
        </TopTag>
        <VBar x={600} h={1} color={colors.redBright} value={<CountUp to={177} a={10} b={70} suffix=" GW" />} label="REQUESTED BY DEVELOPERS" p={ramp(f, 10, 70)} base={820} maxH={460} />
        {f >= b ? <VBar x={1240} h={91.1 / 177.4} color={colors.frost} value="91 GW" label="RECORD PEAK · JULY 22, 2026" p={ramp(f, b, b + 30)} base={820} maxH={460} /> : null}
        <div style={{ position: "absolute", right: 120, top: 220, opacity: ramp(f, 40, 52) }}>
          <SourceTag kind="happened" />
        </div>
        <div style={{ position: "absolute", left: 1500, top: 420, width: 330, fontFamily: fonts.mono, fontSize: 26, color: colors.frost, letterSpacing: 1, opacity: ramp(f, 60, 72) }}>
          DEVELOPERS' REQUESTS, NOT INDEPENDENTLY VERIFIED
        </div>
      </Bg>
      {f >= remind ? (
        <AbsoluteFill style={{ opacity: away }}>
          <Bg tint="#070b18">
            <LikeSubscribe g={f - remind} clicks={remindClicks()} title="ENJOYING THE STORY?" />
          </Bg>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** 58 (music only): a short beat on the reminder card, then the next chapter. */
const Shot58: React.FC = () => {
  const f = useF();
  const s = shotByNumber(58);
  return (
    <Bg tint="#070b18">
      <LikeSubscribe g={f + s.from - REMIND_FROM} clicks={remindClicks()} title="ENJOYING THE STORY?" />
    </Bg>
  );
};

export const CH3: Record<number, React.FC> = {
  42: Shot42, 43: Shot43, 44: Shot44, 45: Shot45, 46: Shot46, 47: Shot47, 48: Shot48, 49: Shot49, 50: Shot50, 51: Shot51, 52: Shot52, 53: Shot53, 54: Shot54, 55: Shot55, 56: Shot56, 57: Shot57, 58: Shot58,
};
