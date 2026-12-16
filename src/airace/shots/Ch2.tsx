import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Stamp } from "../../aiteam/ui";
import { colors, fonts } from "../theme";
import { TCAM, TrackShot } from "../three/Track";
import { at, beatAt, ramp, shotLen, Statement, TopTag } from "./common";
import { Bg, Doc, Icon, Line1, Pop, Quote, SourceTag } from "./parts";

const useF = () => useCurrentFrame();

/** A hearing room, in silhouette: a long dais, a microphone. No names, no faces, no parties. */
const Hearing: React.FC<{ children?: React.ReactNode; plate?: string; mic?: number }> = ({ children, plate = "SENATOR", mic = 1 }) => (
  <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 35%, #2a2440 0%, #0d0b18 75%)" }}>
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      <rect x={0} y={700} width={1920} height={380} fill="#3a2a22" />
      <rect x={0} y={690} width={1920} height={24} fill="#5a4030" />
      {Array.from({ length: 9 }, (_, i) => (
        <rect key={i} x={60 + i * 210} y={740} width={170} height={300} fill="#33251e" stroke="#241912" strokeWidth={4} />
      ))}
      <g opacity={mic}>
        <rect x={1360} y={560} width={14} height={140} fill="#1a1a1a" />
        <rect x={1340} y={520} width={54} height={60} rx={26} fill="#2a2a2a" stroke="#000" strokeWidth={4} />
        <rect x={1300} y={690} width={150} height={16} fill="#1a1a1a" />
      </g>
      <rect x={1160} y={630} width={180} height={60} fill="#f4f1e8" stroke="#000" strokeWidth={4} />
      <text x={1250} y={672} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={28} fill="#1a1a1a">
        {plate}
      </text>
    </svg>
    {children}
  </AbsoluteFill>
);

/** The question card: year and role, then the words. */
const QCard: React.FC<{ year: string; who: string; text: string; a: number; b: number; hi?: string[]; color?: string; from?: number }> = ({ year, who, text, a, b, hi, color = colors.ink, from = 2 }) => (
  <Doc source={`${year} · ${who}`} date="HEARING RECORD" tag="happened" from={from} y={330} w={1320}>
    <Quote text={text} a={a} b={b} hi={hi} size={58} color={color} />
  </Doc>
);

/** 26: rules that bind everyone. */
const Shot26: React.FC = () => (
  <Bg>
    <Pop x={960} y={420} from={2}>
      <div style={{ position: "relative" }}>
        <Icon kind="book" size={460} color="#8b2a2a" />
        <div style={{ position: "absolute", left: 140, width: 220, top: 170, textAlign: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 40, color: "#f4e9c8", lineHeight: 1.15, borderTop: "3px solid #f4e9c8", borderBottom: "3px solid #f4e9c8", padding: "14px 0" }}>BINDS<br />EVERYONE</div>
      </div>
    </Pop>
    <Line1 text="THE LABS HAVE ASKED FOR IT" y={130} from={10} color={colors.frost} size={40} />
  </Bg>
);

/** 27: what the labs asked for, on the record. */
const Shot27: React.FC = () => {
  const f = useF();
  const b = beatAt(27, 0);
  const out = ramp(f, b - 4, b + 8);
  return (
    <Bg>
      <div style={{ opacity: 1 - 0.55 * out, translate: `${-260 * out}px ${-60 * out}px`, scale: String(1 - 0.15 * out) }}>
        <Doc source="U.S. SENATE · TESTIMONY" date="MAY 2023" tag="happened" from={2} y={360} w={1200}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 56, lineHeight: 1.15 }}>An AI company CEO asks for licenses for the most powerful models</div>
        </Doc>
      </div>
      {f >= b - 4 ? (
        <Doc source="MICROSOFT" date="DEC 8, 2026" tag="words" from={b} y={560} x={1120} w={1150} rot={1}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 54, lineHeight: 1.15 }}>Asks Congress for legal limits on the most dangerous AI capabilities</div>
        </Doc>
      ) : null}
    </Bg>
  );
};

/** 28: the federal law that would do it: none. */
const Shot28: React.FC = () => {
  const f = useF();
  return (
    <Bg>
      <Pop x={960} y={380} from={2}>
        <div style={{ display: "flex", gap: 0, alignItems: "center" }}>
          <div style={{ width: 380, height: 300, background: "#f4f1e8", border: "5px solid #0c0f18", boxShadow: "10px 12px 0 rgba(0,0,0,0.4)", padding: 30 }}>
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 26, color: "#555", borderBottom: "3px solid #1a1a1a" }}>FEDERAL AI SAFETY LAW</div>
            <div style={{ fontFamily: fonts.serif, fontStyle: "italic", fontSize: 40, color: "#999", marginTop: 70, textAlign: "center", opacity: ramp(f, 20, 30) }}>(blank)</div>
          </div>
          <div style={{ width: 380, height: 300, background: "#efebe0", border: "5px solid #0c0f18", boxShadow: "10px 12px 0 rgba(0,0,0,0.4)" }} />
        </div>
      </Pop>
      <Line1 text="SO FAR: NONE" y={640} from={16} color={colors.gold} size={60} />
      <Line1 text="(ONE STATE TRANSPARENCY LAW: CALIFORNIA SB 53, 2025)" y={720} from={30} color={colors.frost} size={28} />
    </Bg>
  );
};

/** 29: to be fair: the people who'd write the rules. */
const Shot29: React.FC = () => (
  <Hearing>
    <TopTag from={10} size={42} color={colors.frost}>
      THE PEOPLE WHO'D WRITE THE RULES
    </TopTag>
  </Hearing>
);

/** 30: 2018, a senator's question. Then a long pause. */
const Shot30: React.FC = () => {
  const f = useF();
  const b = beatAt(30, 0);
  const blink = f >= b && Math.floor((f - b) / 10) % 2 === 0;
  return (
    <Hearing>
      <QCard year="2018" who="A U.S. SENATOR" text={"“How do you sustain a business model in which users do not pay for your service?”"} a={at(30, "S48:how") - 4} b={at(30, "S48:pay") + 10} />
      {f >= b ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: 590, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 56, color: colors.white, letterSpacing: 6 }}>
          <span style={{ opacity: blink ? 1 : 0.15 }}>▌</span>
        </div>
      ) : null}
    </Hearing>
  );
};

/** 31: the answer. */
const Shot31: React.FC = () => (
  <Hearing plate="WITNESS">
    <div style={{ position: "absolute", left: 220, right: 220, top: 330, translate: "0 -50%", textAlign: "center" }}>
      <Quote text={"“Senator, we run ads.”"} a={4} b={40} size={110} color={colors.white} />
    </div>
  </Hearing>
);

/** 32: 2021, a different senator: "Will you commit to ending Finsta?" */
const Shot32: React.FC = () => (
  <Hearing>
    <QCard year="2021" who="A DIFFERENT U.S. SENATOR" text={"“Will you commit to ending Finsta?”"} a={at(32, "S51:commit") - 8} b={at(32, "S51:finsta") + 8} hi={["finsta"]} />
  </Hearing>
);

/** A phone with two profiles: the tidy public one and the finsta. */
const Phone: React.FC<{ finsta?: number; copies?: number; end?: number }> = ({ finsta = 1, copies = 1, end = 0 }) => (
  <div style={{ position: "absolute", left: 960, top: 420, translate: "-50% -50%", width: 420, height: 720, borderRadius: 50, background: "#11151f", border: "8px solid #0c0f18", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)" }}>
    <div style={{ position: "absolute", inset: 22, borderRadius: 34, background: "#e8ecf3", overflow: "hidden" }}>
      <div style={{ margin: 22, padding: 18, background: "#fff", borderRadius: 14, border: "3px solid #c9d0dc", display: "flex", alignItems: "center", gap: 16 }}>
        <div style={{ width: 70, height: 70, borderRadius: 35, background: "#8fb6e8" }} />
        <div style={{ fontFamily: fonts.mono, fontSize: 26, color: "#333" }}>@real.name ✓</div>
      </div>
      {Array.from({ length: copies }, (_, k) => (
        <div key={k} style={{ margin: "0 22px 16px", padding: 18, background: "#ffe9c2", borderRadius: 14, border: "3px dashed #d08a2a", display: "flex", alignItems: "center", gap: 16, opacity: k === 0 ? finsta : Math.min(1, copies - k) }}>
          <div style={{ width: 70, height: 70, borderRadius: 35, background: "#d08a2a" }} />
          <div style={{ fontFamily: fonts.mono, fontSize: 26, color: "#333" }}>@not.me{k ? `.${k + 1}` : ""} 🔒</div>
        </div>
      ))}
    </div>
    {end > 0 ? (
      <div style={{ position: "absolute", left: "50%", bottom: -60, translate: "-50% 0", background: colors.redBright, color: "#fff", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, padding: "14px 40px", border: "5px solid #0c0f18", scale: String(1 - 0.12 * end) }}>END FINSTA</div>
    ) : null}
  </div>
);

/** 33: a finsta is a teenager's private second account; not a product. */
const Shot33: React.FC = () => {
  const b = beatAt(33, 0);
  return (
    <Bg>
      <Phone />
      <Pop x={1480} y={300} from={10}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.gold, letterSpacing: 2, textAlign: "center", lineHeight: 1.3 }}>
          FINSTA =<br />A TEEN'S PRIVATE
          <br />
          SECOND ACCOUNT
        </div>
      </Pop>
      <Stamp text="NOT A PRODUCT" at={b} x={500} y={420} size={70} rot={-8} />
    </Bg>
  );
};

/** 34: you can't end it: press END and it multiplies. Parents have tried. */
const Shot34: React.FC = () => {
  const f = useF();
  const b = beatAt(34, 0);
  const press = ramp(f, 6, 12) * (1 - ramp(f, 14, 20));
  const copies = 1 + 2 * ramp(f, 18, 50);
  return (
    <Bg>
      <Phone copies={copies} end={press + 0.01} />
      {f >= b ? (
        <Pop x={1480} y={420} from={b}>
          <div style={{ textAlign: "center" }}>
            <svg width={200} height={240} viewBox="0 0 100 120">
              <circle cx={50} cy={30} r={20} fill="#c9a27a" stroke="#000" strokeWidth={3} />
              <rect x={28} y={52} width={44} height={56} rx={10} fill="#5a6b8a" stroke="#000" strokeWidth={3} />
              <path d="M28 64 L8 40 M72 64 L92 40" stroke="#5a6b8a" strokeWidth={10} strokeLinecap="round" />
            </svg>
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: colors.frost, whiteSpace: "nowrap" }}>PARENTS: 0 · FINSTA: 3</div>
          </div>
        </Pop>
      ) : null}
    </Bg>
  );
};

/** 35: another hearing: a congressman asks about his granddaughter's phone. */
const Shot35: React.FC = () => (
  <Hearing plate="CONGRESSMAN">
    <Doc source="2018 · A CONGRESSMAN" date="HEARING RECORD" tag="happened" from={2} y={330} w={1300}>
      <div style={{ display: "flex", alignItems: "center", gap: 40 }}>
        <Icon kind="phone" size={170} color="#cfd6e4" />
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 54, lineHeight: 1.15 }}>Asks the head of Google about a problem with his granddaughter's iPhone</div>
      </div>
    </Doc>
  </Hearing>
);

/** 36: the answer. */
const Shot36: React.FC = () => (
  <Hearing plate="WITNESS">
    <div style={{ position: "absolute", left: 200, right: 200, top: 330, translate: "0 -50%", textAlign: "center" }}>
      <Quote text={"“Congressman, iPhone is made by a different company.”"} a={4} b={50} size={84} color={colors.white} hi={["different"]} hiColor={colors.gold} />
    </div>
  </Hearing>
);

/** 37: the part that isn't funny: Congress's own technology office, closed in 1995 to save money. */
const Shot37: React.FC = () => {
  const f = useF();
  const [b1, b2, b3] = [beatAt(37, 0), beatAt(37, 1), beatAt(37, 2)];
  const dim = ramp(f, b2 + 6, b2 + 30);
  return (
    <Bg>
      <div style={{ opacity: 1 - ramp(f, b1 - 6, b1 + 4) }}>
        <Statement text="The part that isn't funny." size={96} color={colors.frost} from={4} />
      </div>
      {f >= b1 - 6 ? (
        <AbsoluteFill style={{ opacity: ramp(f, b1 - 6, b1 + 6) }}>
          <div style={{ position: "absolute", left: 520, top: 390, translate: "-50% -50%", textAlign: "center", filter: `grayscale(${dim})`, opacity: 1 - 0.4 * dim }}>
            <Icon kind="office" size={380} color="#cfc4a8" />
            <div style={{ display: "flex", gap: 18, justifyContent: "center", marginTop: -20, opacity: 1 - dim }}>
              {[0, 1, 2, 3, 4].map((k) => (
                <svg key={k} width={60} height={90} viewBox="0 0 40 60">
                  <circle cx={20} cy={12} r={9} fill="#c9a27a" stroke="#000" strokeWidth={2} />
                  <rect x={8} y={22} width={24} height={34} rx={5} fill="#f4f4f4" stroke="#000" strokeWidth={2} />
                </svg>
              ))}
            </div>
          </div>
          <div style={{ position: "absolute", left: 1270, top: 300, translate: "-50% -50%", textAlign: "center", width: 820 }}>
            <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 58, color: colors.white, lineHeight: 1.1 }}>Office of Technology Assessment</div>
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 28, letterSpacing: 2, color: colors.frost, marginTop: 16, whiteSpace: "nowrap" }}>CONGRESS'S OWN SCIENCE ADVISERS · 1972–1995</div>
            <div style={{ marginTop: 24 }}>
              <SourceTag kind="happened" from={b1 + 10} />
            </div>
          </div>
          <Stamp text="CLOSED 1995" at={b2 - 2} x={520} y={380} size={78} rot={-9} />
          {f >= b3 ? (
            <Pop x={1270} y={600} from={b3}>
              <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
                <Icon kind="jar" size={150} color="#cfe2ff" />
                <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 46, color: colors.gold, letterSpacing: 3 }}>TO SAVE MONEY</div>
              </div>
            </Pop>
          ) : null}
        </AbsoluteFill>
      ) : null}
    </Bg>
  );
};

/** 38: more than twenty years to rebuild part of it (GAO's science and technology team, 2019). */
const Shot38: React.FC = () => {
  const f = useF();
  const p = ramp(f, 6, 60);
  return (
    <Bg>
      <svg width={1500} height={200} style={{ position: "absolute", left: 210, top: 330, overflow: "visible" }}>
        <line x1={20} y1={100} x2={20 + 1440 * p} y2={100} stroke={colors.frost} strokeWidth={8} />
        <circle cx={20} cy={100} r={20} fill={colors.redBright} stroke="#000" strokeWidth={4} />
        <text x={20} y={50} fill={colors.redBright} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={36} textAnchor="middle">
          1995
        </text>
        {p > 0.98 ? (
          <g>
            <circle cx={1460} cy={100} r={20} fill={colors.ok} stroke="#000" strokeWidth={4} />
            <text x={1460} y={50} fill={colors.ok} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={36} textAnchor="middle">
              2019
            </text>
          </g>
        ) : null}
      </svg>
      <Line1 text="24 YEARS" y={570} from={30} color={colors.gold} size={70} />
      <Line1 text="THEN A PARTIAL REBUILD: A SCIENCE AND TECHNOLOGY TEAM AT GAO" y={670} from={50} color={colors.frost} size={30} />
    </Bg>
  );
};

/** 39: two clocks: rules on a two-year cycle, technology every quarter. */
const Shot39: React.FC = () => {
  const f = useF();
  const b = beatAt(39, 0);
  const clock = (x: number, label: string, speed: number, color: string, from: number) => {
    const p = ramp(f, from, from + 12);
    const a = (f - from) * speed;
    return (
      <div style={{ position: "absolute", left: x, top: 400, translate: "-50% -50%", textAlign: "center", opacity: p }}>
        <svg width={320} height={320} viewBox="0 0 200 200">
          <circle cx={100} cy={100} r={88} fill="#f4f1e8" stroke="#0c0f18" strokeWidth={8} />
          {Array.from({ length: 12 }, (_, k) => (
            <rect key={k} x={97} y={18} width={6} height={14} fill="#0c0f18" transform={`rotate(${k * 30} 100 100)`} />
          ))}
          <rect x={96} y={34} width={8} height={70} fill={color} transform={`rotate(${a} 100 100)`} />
          <circle cx={100} cy={100} r={9} fill="#0c0f18" />
        </svg>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, letterSpacing: 3, color, marginTop: 16 }}>{label}</div>
      </div>
    );
  };
  return (
    <Bg>
      {clock(620, "RULES: 2-YEAR CYCLE", 0.4, colors.frost, 2)}
      {clock(1300, "TECHNOLOGY: EVERY QUARTER", 9, colors.gold, b)}
    </Bg>
  );
};

/** 40: back at the track: the brakes never arrive; the brake lights go dark one by one. */
const Shot40: React.FC = () => (
  <TrackShot
    d={shotLen(40)}
    from={TCAM.rear}
    to={{ ...TCAM.rear, position: [-13, 3.6, -9] }}
    speed={3}
    cars={(f) => ({ A: { brake: 1 - ramp(f, 20, 24) }, B: { brake: 1 - ramp(f, 36, 40) }, C: { brake: 1 - ramp(f, 52, 56) } })}
    cables={{ draw: 1, lit: 0.6 }}
  />
);

/** 41 (music only): this hasn't happened; every link in it already has. */
const Shot41: React.FC = () => {
  const f = useF();
  return (
    <Bg tint="#070b18">
      <div style={{ position: "absolute", left: 0, right: 0, top: 380, translate: "0 -50%", textAlign: "center" }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 80, color: colors.white, opacity: ramp(f, 4, 18) }}>This hasn't happened.</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 64, color: colors.gold, marginTop: 20, opacity: ramp(f, 26, 40) }}>Every link in it already has.</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 620, textAlign: "center", opacity: ramp(f, 40, 54), translate: `0 ${interpolate(ramp(f, 40, 54), [0, 1], [10, 0])}px` }}>
        <span style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, letterSpacing: 8, color: colors.frost, border: `2px solid ${colors.frost}`, padding: "6px 18px" }}>SCENARIO · 2027–2028</span>
      </div>
    </Bg>
  );
};

export const CH2: Record<number, React.FC> = {
  26: Shot26, 27: Shot27, 28: Shot28, 29: Shot29, 30: Shot30, 31: Shot31, 32: Shot32, 33: Shot33, 34: Shot34, 35: Shot35, 36: Shot36, 37: Shot37, 38: Shot38, 39: Shot39, 40: Shot40, 41: Shot41,
};
