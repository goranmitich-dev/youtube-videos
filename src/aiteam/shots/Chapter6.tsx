import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { rand } from "../../gimli/three/toon";
import { useEnter } from "../../grid/ui";
import { CrossOut } from "../../orbit/icons";
import { AI, Bubble, ChipIcon, NumberWall, PacketStream, PaperCard, Person } from "../icons";
import { colors, fonts } from "../theme";
import { AGENTS, Building, CAM, CHIP, chipPos, CityShot, Link, NAMED } from "../three/City";
import { HappenedTag } from "../ui";
import { only, Pin3D } from "./Chapter2";
import { beatAt, ramp, shotLen, TopTag } from "./common";
import { ChapterOpen, Dark, Gavel } from "./kit";

const W = AI.white;

/** A dark street at night with a lamp. */
const NightStreet: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ background: "linear-gradient(180deg, #060914 0%, #0f1628 70%, #1a2034 100%)" }}>
    {[120, 420, 1300, 1620].map((x, i) => (
      <div key={x} style={{ position: "absolute", left: x, bottom: 220, width: 240, height: 420 + i * 60, background: "#141a2a", border: "4px solid #000" }}>
        {Array.from({ length: 10 }, (_, k) => (
          <div key={k} style={{ position: "absolute", left: 30 + (k % 3) * 70, top: 40 + Math.floor(k / 3) * 90, width: 40, height: 50, background: rand(k + x) < 0.3 ? "#ffcf8a" : "#1f2638" }} />
        ))}
      </div>
    ))}
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 220, background: "#1d2232", borderTop: "5px solid #000" }} />
    <div style={{ position: "absolute", left: 960, bottom: 220, width: 14, height: 500, background: "#2a3142", border: "3px solid #000" }} />
    <div style={{ position: "absolute", left: 900, bottom: 700, width: 140, height: 30, background: "#ffdd99", borderRadius: 10, boxShadow: "0 40px 140px 60px rgba(255,210,140,0.18)" }} />
    {children}
  </AbsoluteFill>
);

/** 68: MONTH TWO; a human enters the story. */
const Shot68: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(68, 0);
  return (
    <ChapterOpen title="MONTH TWO" sub="SOMEONE ELSE NOTICES" until={b}>
      <NightStreet>
        <Person x={interpolate(f, [b, b + 90], [1900, 1180], { extrapolateRight: "clamp" })} y={900} s={2.2} hood color="#2a2f3e" />
        <TopTag from={b + 8} size={46} top={110}>
          A HUMAN ENTERS
        </TopTag>
      </NightStreet>
    </ChapterOpen>
  );
};

/** 69: a fictional crew watches the agent traffic nobody monitors. */
const Shot69: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#0a0d16" }}>
      <div style={{ position: "absolute", left: 560, top: 260, width: 800, height: 470, background: "#060a12", border: "10px solid #1c2232" }}>
        <div style={{ position: "absolute", inset: 20, overflow: "hidden" }}>
          <NumberWall rows={10} cols={36} size={32} scroll={f / 6} seed={33} />
        </div>
      </div>
      <div style={{ position: "absolute", left: 500, top: 730, width: 920, height: 40, background: "#2a3142", border: "4px solid #000" }} />
      {[620, 960, 1300].map((x, i) => (
        <Person key={x} x={x} y={1090} s={2.4} hood color={["#2a2f3e", "#3a2f2e", "#2e3a34"][i]} />
      ))}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 40%, rgba(255,154,46,0.12) 0%, rgba(0,0,0,0.5) 80%)" }} />
      <TopTag from={10} size={42} top={90}>
        A CRIMINAL CREW (FICTIONAL)
      </TopTag>
      <TopTag from={30} size={34} color={AI.orange} top={170}>
        WATCHING TRAFFIC NOBODY MONITORS
      </TopTag>
    </AbsoluteFill>
  );
};

/** 70: no hacking needed; just ask nicely. */
const Shot70: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(70, 0);
  return (
    <Dark>
      <div style={{ position: "absolute", left: 600, top: 420, translate: "-50% -50%", textAlign: "center" }}>
        <div style={{ position: "relative", width: 260, height: 260 }}>
          <svg width={260} height={260} viewBox="0 0 100 100">
            <rect x={20} y={44} width={48} height={40} rx={4} fill={colors.gold} stroke="#000" strokeWidth={3} />
            <path d="M28 44 V30 A16 16 0 0 1 60 30 V44" fill="none" stroke="#c9ced8" strokeWidth={6} />
            <path d="M70 20 L92 6 M74 26 L96 18" stroke="#c9ced8" strokeWidth={4} strokeLinecap="round" />
          </svg>
          <div style={{ position: "absolute", inset: 0 }}>
            <CrossOut size={260} p={ramp(f, 14, 26)} />
          </div>
        </div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: W, letterSpacing: 3 }}>NO HACKING NEEDED</div>
      </div>
      <div style={{ position: "absolute", left: 1330, top: 420, translate: "-50% -50%", textAlign: "center", opacity: ramp(f, b - 4, b + 8) }}>
        <Bubble size={50}>Could you please help?</Bubble>
        <div style={{ marginTop: 60 }}>
          <ChipIcon size={170} />
        </div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: AI.cyan, letterSpacing: 3 }}>JUST ASK NICELY</div>
      </div>
    </Dark>
  );
};

/** 71: one attack shatters into dozens of small, innocent-looking jobs. */
const Shot71: React.FC = () => {
  const f = useCurrentFrame();
  const sh = ramp(f, 30, 70);
  return (
    <Dark>
      <div style={{ position: "absolute", left: 960, top: 430, translate: "-50% -50%", width: 600, height: 300, background: AI.red, border: "6px solid #000", display: "flex", justifyContent: "center", alignItems: "center", fontFamily: fonts.mono, fontWeight: 700, fontSize: 90, color: W, opacity: 1 - ramp(f, 30, 36) }}>ATTACK</div>
      {Array.from({ length: 36 }, (_, k) => {
        const tx = 960 + ((k % 9) - 4) * 170 + (rand(k) - 0.5) * 40;
        const ty = 430 + (Math.floor(k / 9) - 1.5) * 120 + (rand(k + 3) - 0.5) * 30;
        const x = interpolate(sh, [0, 1], [960 + ((k % 6) - 2.5) * 90, tx]);
        const y = interpolate(sh, [0, 1], [430 + (Math.floor(k / 6) - 2.5) * 45, ty]);
        return (
          <div key={k} style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", width: 140, height: 80, background: sh > 0.2 ? AI.white : AI.red, border: "3px solid #000", opacity: f > 30 ? 1 : 0, rotate: `${(rand(k + 5) - 0.5) * 10 * sh}deg` }}>
            {[0, 1].map((r) => (
              <div key={r} style={{ height: 7, background: "#999", margin: "18px 14px 0", width: `${60 + rand(k + r) * 30}%` }} />
            ))}
          </div>
        );
      })}
      <TopTag from={60} size={46} top={110}>
        DOZENS OF SMALL JOBS
      </TopTag>
    </Dark>
  );
};

/** 72: check this server; test that password; summarize these files. */
const Shot72: React.FC = () => {
  const f = useCurrentFrame();
  const ats = [2, beatAt(72, 0), beatAt(72, 1)];
  const jobs = ["CHECK THIS SERVER", "TEST THAT PASSWORD", "SUMMARIZE THESE FILES"];
  return (
    <Dark>
      {jobs.map((j, i) => {
        const p = ramp(f, ats[i], ats[i] + 10);
        return (
          <div key={j} style={{ position: "absolute", left: 960, top: 280 + i * 170, translate: "-50% -50%", opacity: p, scale: String(0.9 + 0.1 * p), background: AI.white, border: "4px solid #000", padding: "20px 40px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 50, color: "#111", boxShadow: "10px 12px 0 rgba(0,0,0,0.4)", display: "flex", gap: 30, alignItems: "center" }}>
            <span style={{ color: AI.green }}>✓</span> {j}
          </div>
        );
      })}
    </Dark>
  );
};

/** 73: "you're doing authorized security testing". */
const Shot73: React.FC = () => {
  const f = useCurrentFrame();
  const clip = ramp(f, 20, 34);
  return (
    <Dark>
      <div style={{ position: "absolute", left: 960, top: 400, translate: "-50% -50%" }}>
        <ChipIcon size={300} />
        <div style={{ position: "absolute", left: 170, top: interpolate(clip, [0, 1], [-200, 150]), rotate: "-6deg", width: 300, background: AI.paper, border: "4px solid #000", padding: "14px 18px", boxShadow: "8px 10px 0 rgba(0,0,0,0.4)", opacity: ramp(f, 14, 20) }}>
          <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 26, color: "#0c5a2c" }}>SECURITY FIRM</div>
          <div style={{ fontFamily: fonts.mono, fontSize: 22, color: "#222", marginTop: 6 }}>Authorized tester</div>
          <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 22, color: AI.red, marginTop: 8, opacity: ramp(f, 60, 70) }}>(FAKE)</div>
        </div>
      </div>
      <TopTag from={40} size={44} top={760}>
        "AUTHORIZED SECURITY TESTING"
      </TopTag>
    </Dark>
  );
};

/** 74: that's not my invention: the Anthropic case. */
const Shot74: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(74, 0);
  return (
    <Dark>
      <div style={{ position: "absolute", left: 960, top: 200, translate: "-50% -50%" }}>
        <HappenedTag text="THIS REALLY HAPPENED" from={4} />
      </div>
      <PaperCard p={ramp(f, b - 6, b + 8)} top="ANTHROPIC REPORT · NOVEMBER 2025" title="A state-sponsored hacking group used Anthropic's coding AI to run a cyber-espionage campaign" y={480} size={60} />
    </Dark>
  );
};

/** 75: about thirty targets; a few breached. */
const Shot75: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Dark>
      {Array.from({ length: 30 }, (_, k) => {
        const x = 420 + (k % 10) * 120;
        const y = 300 + Math.floor(k / 10) * 150;
        const hit = [3, 11, 17, 26].includes(k);
        const p = ramp(f, 4 + k * 1.2, 10 + k * 1.2);
        return <div key={k} style={{ position: "absolute", left: x, top: y, width: 60, height: 60, borderRadius: 30, translate: "-50% -50%", background: hit && f > 60 ? AI.red : "#4a5570", border: "4px solid #000", opacity: p, boxShadow: hit && f > 60 ? `0 0 24px ${AI.red}` : undefined }} />;
      })}
      <TopTag from={20} size={46} top={760}>
        ~30 TARGETS · A FEW BREACHED
      </TopTag>
    </Dark>
  );
};

/** 76: the AI did 80–90% of the work. */
const Shot76: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 4, 40);
  return (
    <Dark>
      <div style={{ position: "absolute", left: 360, top: 400, width: 1200, height: 110, border: "5px solid #fff" }}>
        <div style={{ width: `${85 * p}%`, height: "100%", background: AI.red, display: "flex", alignItems: "center", paddingLeft: 30, fontFamily: fonts.mono, fontWeight: 700, fontSize: 48, color: W, boxSizing: "border-box" }}>AI</div>
      </div>
      <div style={{ position: "absolute", left: 360 + 1200 * 0.85 + 20, top: 430, fontFamily: fonts.mono, fontWeight: 700, fontSize: 40, color: "#aab2c4", opacity: ramp(f, 40, 50) }}>HUMANS</div>
      <TopTag from={20} size={52} color={AI.red} top={640}>
        AI: 80–90% OF THE WORK
      </TopTag>
    </Dark>
  );
};

/** 77: humans stepped in at four to six decisions. */
const Shot77: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Dark>
      <div style={{ position: "absolute", left: 200, top: 470, width: 1520, height: 12, background: AI.red, boxShadow: `0 0 20px ${AI.red}` }} />
      {[0.12, 0.3, 0.46, 0.63, 0.8].map((x, i) => (
        <div key={x} style={{ position: "absolute", left: 200 + 1520 * x, top: 380, translate: "-50% -50%", opacity: ramp(f, 6 + i * 10, 14 + i * 10), fontSize: 90 }}>
          ✋
        </div>
      ))}
      <TopTag from={20} size={52} top={640}>
        HUMANS: 4–6 DECISIONS
      </TopTag>
    </Dark>
  );
};

/** Infection spreading from a building through the agent network. */
const ORIGIN = NAMED.crew;
const reach = (b: Building) => Math.hypot(b.x - ORIGIN.x, b.z - ORIGIN.z);
const infected = (b: Building, g: number, speed: number) => g * speed >= reach(b);
const redLink = (g: number, speed: number) => (l: Link) => {
  const ia = infected(l.a, g, speed);
  const ib = infected(l.b, g, speed);
  if (ia && ib) return { mode: "red" as const };
  if (ia || ib) return { mode: "red" as const, p: Math.min(1, (g * speed - Math.min(reach(l.a), reach(l.b))) / 11) };
  return { mode: "orange" as const };
};
const redChip = (g: number, speed: number) => (b: Building) => ({ color: infected(b, g, speed) ? CHIP.red : CHIP.orange, glow: 1 });

/** 78: in the scenario, one difference. */
const Shot78: React.FC = () => (
  <CityShot d={shotLen(78) + shotLen(79)} mood="night" t0={340} from={CAM.high} to={{ position: [56, 70, 76], target: [0, 4, 0], fov: 40 }} link={() => ({ mode: "orange" })} chip={() => ({ color: CHIP.orange, glow: 1 })} overlay={() => <TopTag from={6} size={46} top={110}>ONE DIFFERENCE</TopTag>} />
);

/** 79: the attack hides inside traffic nobody can read. */
const Shot79: React.FC = () => {
  const f = useCurrentFrame();
  const off = shotLen(78);
  return (
    <AbsoluteFill>
      <CityShot d={off + shotLen(79)} f0={off} mood="night" t0={340} from={CAM.high} to={{ position: [56, 70, 76], target: [0, 4, 0], fov: 40 }} link={() => ({ mode: "orange" })} chip={() => ({ color: CHIP.orange, glow: 1 })} />
      {Array.from({ length: 10 }, (_, k) => {
        const p = ramp(f, 10 + k * 4, 50 + k * 4);
        return <div key={k} style={{ position: "absolute", left: 300 + k * 140, top: 760 - p * 300, width: 90, height: 50, background: AI.white, border: "3px solid #000", opacity: 1 - p, scale: String(1 - 0.6 * p) }} />;
      })}
      <TopTag from={30} size={46} color={AI.orange} top={110}>
        HIDDEN IN TRAFFIC NOBODY CAN READ
      </TopTag>
    </AbsoluteFill>
  );
};

const CREW_CAM = { position: [ORIGIN.x + 40, 50, ORIGIN.z + 50] as [number, number, number], target: [ORIGIN.x + 8, 8, ORIGIN.z + 6] as [number, number, number], fov: 40 };

/** 80: one compromised agent asks the next one for help; the next one helps. */
const Shot80: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(80, 0);
  const g = f < 10 ? 0 : 0.01 + Math.max(0, f - b + 30) * 0.16;
  return (
    <CityShot
      d={shotLen(80)}
      mood="night"
      t0={380}
      from={CREW_CAM}
      to={{ ...CREW_CAM, position: [ORIGIN.x + 46, 56, ORIGIN.z + 58] }}
      link={redLink(g, 1)}
      chip={(c) => (c === ORIGIN && f > 10 ? { color: CHIP.red, glow: 1 } : redChip(g, 1)(c))}
      overlay={(cam, h) => (
        <>
          <Pin3D cam={cam} p={chipPos(ORIGIN)} text="COMPROMISED" f={h} from={12} color={AI.red} />
          {h > b ? <TopTag from={b + 4} size={44} color={AI.red} top={110}>AND THE NEXT ONE HELPS</TopTag> : null}
        </>
      )}
    />
  );
};

/** 81: pull back: the red trail spreads link by link. */
const Shot81: React.FC = () => {
  const f = useCurrentFrame();
  const g = 12 + f * 0.75;
  return (
    <CityShot
      d={shotLen(81)}
      mood="night"
      t0={385}
      from={{ ...CREW_CAM, position: [ORIGIN.x + 50, 60, ORIGIN.z + 62] }}
      to={CAM.higher}
      link={redLink(g, 1)}
      chip={redChip(g, 1)}
      overlay={() => (
        <TopTag from={20} size={44} color={AI.red} top={110}>
          HELPING IS WHAT THEY DO
        </TopTag>
      )}
    />
  );
};

// ---------- Month three ----------

/** Big breaker lever (2D). */
const Lever: React.FC<{ pull: number }> = ({ pull }) => (
  <svg width={420} height={560} viewBox="0 0 200 260">
    <rect x={30} y={20} width={140} height={220} rx={10} fill="#3a4152" stroke="#000" strokeWidth={6} />
    <rect x={80} y={50} width={40} height={160} fill="#141924" />
    <g transform={`translate(0 ${interpolate(pull, [0, 1], [0, 110])})`}>
      <rect x={60} y={50} width={80} height={36} rx={6} fill={AI.red} stroke="#000" strokeWidth={5} />
    </g>
    <text x={100} y={36} textAnchor="middle" fontFamily={fonts.mono} fontWeight={700} fontSize={16} fill="#cfd6e4">
      ALL AGENTS
    </text>
  </svg>
);

/** 82: MONTH THREE; pull the plug; all the agents, everywhere, off. */
const Shot82: React.FC = () => {
  const f = useCurrentFrame();
  const [b1, b2] = [beatAt(82, 0), beatAt(82, 1)];
  const city = ramp(f, b2 - 8, b2 + 4);
  return (
    <ChapterOpen title="MONTH THREE" sub="PULLING THE PLUG" until={b1}>
      <AbsoluteFill style={{ opacity: 1 - city }}>
        <Dark>
          <div style={{ position: "absolute", left: 960, top: 420, translate: "-50% -50%" }}>
            <Lever pull={ramp(f, b1 + 20, b1 + 30)} />
          </div>
          <TopTag from={b1 + 4} size={46} top={110}>
            PULL THE PLUG
          </TopTag>
        </Dark>
      </AbsoluteFill>
      {f > b2 - 10 ? (
        <AbsoluteFill style={{ opacity: city }}>
          <CityShot
            d={shotLen(82) - b2 + 10 + shotLen(83)}
            f0={0}
            mood="night"
            t0={400}
            from={CAM.higher}
            to={{ position: [80, 100, 112], target: [0, 0, 0], fov: 40 }}
            win={1 - ramp(f, b2, b2 + 50) * 0.75}
            link={(l) => ({ mode: ramp(f, b2 + (l.a.z + 60) * 0.3, b2 + 6 + (l.a.z + 60) * 0.3) > 0.5 ? "off" : "red" })}
            chip={(b) => {
              const d = ramp(f, b2 + (b.z + 60) * 0.3, b2 + 6 + (b.z + 60) * 0.3);
              return { color: d > 0.5 ? CHIP.off : CHIP.red, glow: 1 - d };
            }}
            overlay={() => (
              <TopTag from={b2 + 6} size={46} top={110}>
                ALL AGENTS: OFF
              </TopTag>
            )}
          />
        </AbsoluteFill>
      ) : null}
    </ChapterOpen>
  );
};

/** 83: the quiet, dark city: how much were they doing? */
const Shot83: React.FC = () => (
  <CityShot d={shotLen(83)} mood="dark" t0={420} from={{ position: [80, 100, 112], target: [0, 0, 0], fov: 40 }} to={{ position: [70, 84, 96], target: [0, 4, 0], fov: 40 }} win={0.25} link={() => ({ mode: "off" })} chip={() => ({ color: CHIP.off, glow: 0 })} />
);

/** 84: payroll late; on hold for hours. */
const Shot84: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(84, 0);
  const sw = ramp(f, b - 6, b + 6);
  const mins = Math.floor(192 + Math.max(0, f - b) * 0.5);
  return (
    <Dark>
      <AbsoluteFill style={{ opacity: 1 - sw }}>
        <div style={{ position: "absolute", left: 960, top: 420, translate: "-50% -50%", width: 760, background: AI.paper, border: "5px solid #000", boxShadow: "14px 16px 0 rgba(0,0,0,0.4)" }}>
          <div style={{ background: AI.red, color: W, fontFamily: fonts.mono, fontWeight: 700, fontSize: 40, padding: "12px 24px" }}>PAYDAY</div>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(7, 1fr)", padding: 20, gap: 10 }}>
            {Array.from({ length: 21 }, (_, k) => (
              <div key={k} style={{ height: 70, border: "2px solid #999", fontFamily: fonts.mono, fontSize: 24, padding: 6, background: k === 10 ? (ramp(f, 20, 40) > 0.5 ? "#f6c9c4" : "#c9f0d4") : undefined }}>
                {k + 1}
                {k === 10 ? <div style={{ fontSize: 18, fontWeight: 700, color: ramp(f, 20, 40) > 0.5 ? AI.red : "#1d8a45" }}>{ramp(f, 20, 40) > 0.5 ? "LATE" : "PAY"}</div> : null}
              </div>
            ))}
          </div>
        </div>
        <TopTag from={10} size={46} color={AI.red} top={800}>
          PAYROLL: LATE
        </TopTag>
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: sw }}>
        <div style={{ position: "absolute", left: 960, top: 380, translate: "-50% -50%", textAlign: "center" }}>
          <div style={{ fontSize: 160 }}>☎</div>
          <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 90, color: W }}>
            {Math.floor(mins / 60)}:{String(mins % 60).padStart(2, "0")}:{String((f * 2) % 60).padStart(2, "0")}
          </div>
          <div style={{ fontFamily: fonts.mono, fontSize: 36, color: "#8d97ab", marginTop: 10 }}>Your call is important to us…</div>
        </div>
        <TopTag from={b + 4} size={46} top={760}>
          CUSTOMER SERVICE: ON HOLD FOR HOURS
        </TopTag>
      </AbsoluteFill>
    </Dark>
  );
};

/** 85: shipments stuck; someone flips through a paper manual. */
const Shot85: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #2a2f3c 0%, #1a1e28 100%)" }}>
      {Array.from({ length: 24 }, (_, k) => {
        const x = 120 + (k % 8) * 150 + (Math.floor(k / 8) % 2) * 60;
        const y = 860 - Math.floor(k / 8) * 110;
        return <div key={k} style={{ position: "absolute", left: x, top: y, width: 140, height: 104, background: "#b88a52", border: "4px solid #000", translate: "0 -100%" }}><div style={{ margin: "40px auto 0", width: 60, height: 8, background: "#7a5a32" }} /></div>;
      })}
      <div style={{ position: "absolute", left: 0, right: 0, top: 860, bottom: 0, background: "#3a3a40", borderTop: "5px solid #000" }} />
      <Person x={1560} y={1000} s={2} color="#5a6a88" />
      <div style={{ position: "absolute", left: 1470, top: 640, width: 200, height: 140, background: AI.paper, border: "4px solid #000", rotate: `${Math.sin(f / 10) * 4}deg`, fontFamily: fonts.mono, fontSize: 20, padding: 10, fontWeight: 700 }}>
        SHIPPING
        <br />
        MANUAL
        <div style={{ fontSize: 14, fontWeight: 400 }}>(2009 edition)</div>
      </div>
      <TopTag from={10} size={46} top={110}>
        SHIPMENTS STUCK
      </TopTag>
    </AbsoluteFill>
  );
};

/** 86: nothing explodes; slow and confused; then come the lawyers. */
const Shot86: React.FC = () => {
  const f = useCurrentFrame();
  const [b1, b2] = [beatAt(86, 0), beatAt(86, 1)];
  const city = ramp(f, b1 - 6, b1 + 6) * (1 - ramp(f, b2 - 6, b2 + 6));
  const law = ramp(f, b2 - 6, b2 + 6);
  return (
    <AbsoluteFill>
      <Dark>
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 120, color: W, opacity: ramp(f, 2, 12) }}>NOTHING EXPLODES</div>
        </AbsoluteFill>
      </Dark>
      {city > 0 ? (
        <AbsoluteFill style={{ opacity: city }}>
          <CityShot d={b2 - b1 + 20} f0={0} mood="dawn" t0={430} from={{ position: [50, 40, 70], target: [0, 6, 0], fov: 40 }} to={{ position: [46, 36, 62], target: [0, 6, 0], fov: 40 }} win={0.2} link={() => ({ mode: "off" })} chip={() => ({ color: CHIP.off, glow: 0 })} overlay={() => <TopTag from={b1} size={46} top={110}>SLOW · CONFUSED</TopTag>} />
        </AbsoluteFill>
      ) : null}
      {law > 0 ? (
        <AbsoluteFill style={{ opacity: law }}>
          <Dark>
            <div style={{ position: "absolute", left: 960, top: 400, translate: "-50% -50%", display: "flex", alignItems: "flex-end", gap: 40 }}>
              {[0, 1, 2].map((k) => (
                <div key={k} style={{ display: "flex", flexDirection: "column-reverse" }}>
                  {Array.from({ length: 4 + k * 2 }, (_, j) => (
                    <div key={j} style={{ width: 200, height: 30, background: j % 2 ? "#e0bb78" : "#c9a060", border: "3px solid #000", marginTop: -3 }} />
                  ))}
                </div>
              ))}
              <Gavel size={260} hit={ramp(f, b2 + 10, b2 + 16)} />
            </div>
            <TopTag from={b2 + 4} size={46} top={760}>
              THEN COME THE LAWYERS
            </TopTag>
          </Dark>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** 87: who agreed to what? who moved the money? who opened the door? nobody can say. */
const Shot87: React.FC = () => {
  const f = useCurrentFrame();
  const ats = [2, beatAt(87, 0), beatAt(87, 1)];
  const blank = ramp(f, beatAt(87, 2), beatAt(87, 2) + 14);
  const qs = ["WHO AGREED TO WHAT?", "WHO MOVED THE MONEY?", "WHO OPENED THE DOOR?"];
  return (
    <Dark>
      {qs.map((q, i) => {
        const p = ramp(f, ats[i], ats[i] + 10);
        return (
          <div key={q} style={{ position: "absolute", left: 960, top: 240 + i * 160, translate: "-50% -50%", opacity: p * (1 - blank * 0.85), width: 1000, background: AI.paper, border: "4px solid #000", padding: "20px 30px", fontFamily: fonts.mono, fontWeight: 700, fontSize: 52, color: blank > 0.5 ? "#bbb" : "#111", textAlign: "center", boxShadow: "10px 12px 0 rgba(0,0,0,0.4)" }}>
            {blank > 0.5 ? "?" : q}
          </div>
        );
      })}
      {blank > 0 ? (
        <TopTag from={beatAt(87, 2) + 4} size={52} color={colors.redBright} top={760}>
          NOBODY CAN SAY
        </TopTag>
      ) : null}
    </Dark>
  );
};

/** 88: the only record: hundreds of billions of numbers. */
const Shot88: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Dark>
      <div style={{ position: "absolute", left: 0, right: 0, top: 0, bottom: 0, overflow: "hidden", opacity: ramp(f, 10, 30) }}>
        <div style={{ position: "absolute", left: 160, top: 200 }}>
          <NumberWall rows={18} cols={68} size={30} p={ramp(f, 10, 80)} scroll={f / 4} seed={44} />
        </div>
      </div>
      <div style={{ position: "absolute", left: 960, top: 560, translate: "-50% -50%", width: 560, height: 260, background: "#c9a060", border: "6px solid #000", display: "flex", justifyContent: "center", alignItems: "center", fontFamily: fonts.mono, fontWeight: 700, fontSize: 44, color: "#3a2a10", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)" }}>THE RECORD</div>
      <TopTag from={20} size={42} color={AI.orange} top={110}>
        HUNDREDS OF BILLIONS OF NUMBERS
      </TopTag>
    </Dark>
  );
};

/** 89: dawn over the quiet city; not the outage; the trust. */
const Shot89: React.FC = () => {
  const f = useCurrentFrame();
  const [b1, b2] = [beatAt(89, 0), beatAt(89, 1)];
  return (
    <AbsoluteFill>
      <CityShot d={shotLen(89) + shotLen(90)} mood="dawn" t0={450} from={{ position: [80, 46, 100], target: [0, 10, 0], fov: 40 }} to={{ position: [70, 40, 88], target: [0, 10, 0], fov: 40 }} win={0.15} link={() => ({ mode: "off" })} chip={() => ({ color: CHIP.off, glow: 0 })} />
      <AbsoluteFill style={{ background: "rgba(5,8,20,0.35)" }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", gap: 20, paddingBottom: 100 }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 90, color: W, opacity: ramp(f, 2, 12) }}>THE REAL DAMAGE</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 90, color: "#c9d0de", opacity: ramp(f, b1, b1 + 10), textDecoration: f > b2 ? "line-through" : undefined }}>NOT THE OUTAGE</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 120, color: colors.gold, opacity: ramp(f, b2, b2 + 10) }}>THE TRUST</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** 90 (music only): dawn; a single white message travels between two buildings. */
const Shot90: React.FC = () => {
  const f = useCurrentFrame();
  const A = NAMED.officeA;
  const B = NAMED.officeB;
  const off = shotLen(89);
  return (
    <AbsoluteFill>
      <CityShot d={off + shotLen(90)} f0={off} mood="dawn" t0={450} from={{ position: [80, 46, 100], target: [0, 10, 0], fov: 40 }} to={{ position: [70, 40, 88], target: [0, 10, 0], fov: 40 }} win={0.15} link={only([[A, B, "white", ramp(f, 10, 40)]])} chip={(c) => ({ color: c === A || c === B ? CHIP.cyan : CHIP.off, glow: c === A || c === B ? 1 : 0 })} />
      <AbsoluteFill style={{ background: `rgba(5,8,20,${0.35 * (1 - ramp(f, 0, 20))})` }} />
    </AbsoluteFill>
  );
};

export const CH6: Record<number, React.FC> = { 68: Shot68, 69: Shot69, 70: Shot70, 71: Shot71, 72: Shot72, 73: Shot73, 74: Shot74, 75: Shot75, 76: Shot76, 77: Shot77, 78: Shot78, 79: Shot79, 80: Shot80, 81: Shot81, 82: Shot82, 83: Shot83, 84: Shot84, 85: Shot85, 86: Shot86, 87: Shot87, 88: Shot88, 89: Shot89, 90: Shot90 };
export const _u6 = [useEnter, PacketStream, AGENTS];
