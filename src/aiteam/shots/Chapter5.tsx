import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { rand } from "../../gimli/three/toon";
import { useEnter } from "../../grid/ui";
import { shotByNumber } from "../data";
import { AI, ChipIcon, DatabaseIcon, NumberWall, PaperCard, Person, ReportCard, Stopwatch, SwitchIcon, Terminal } from "../icons";
import { REMIND_FROM, REMIND_VO_DELAY, REMIND_WORDS } from "../remind";
import { colors, fonts } from "../theme";
import { CAM, CHIP, CityShot } from "../three/City";
import { HappenedTag, Stamp } from "../ui";
import { beatAt, ramp, shotLen, TopTag } from "./common";
import { ChapterOpen, Dark } from "./kit";

const W = AI.white;

/** A server rack (2D). */
const Rack: React.FC<{ x: number; y: number; h?: number; label?: string; lit?: number; color?: string }> = ({ x, y, h = 520, label, lit = 1, color = AI.green }) => (
  <div style={{ position: "absolute", left: x, top: y, width: 200, height: h, translate: "-50% -100%", background: "#1b2130", border: "5px solid #000", boxShadow: "10px 12px 0 rgba(0,0,0,0.4)" }}>
    {Array.from({ length: Math.floor(h / 46) }, (_, k) => (
      <div key={k} style={{ margin: "10px 12px 0", height: 32, background: "#2a3244", border: "2px solid #000", display: "flex", alignItems: "center", gap: 8, paddingLeft: 10 }}>
        {[0, 1, 2].map((d) => (
          <div key={d} style={{ width: 10, height: 10, borderRadius: 5, background: color, opacity: lit * (rand(k * 3 + d + x) < 0.7 ? 1 : 0.2) }} />
        ))}
      </div>
    ))}
    {label ? <div style={{ position: "absolute", left: 0, right: 0, top: -64, textAlign: "center", fontFamily: fonts.mono, fontWeight: 700, fontSize: 30, color: "#000", background: AI.paper, border: "3px solid #000", padding: "4px 0" }}>{label}</div> : null}
  </div>
);

/** 47: WEEK THREE; an agent cleans up test data in the server room. */
const Shot47: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(47, 0);
  return (
    <ChapterOpen title="WEEK THREE" sub="THE SHUTDOWN THAT DOESN'T WORK" until={b}>
      <Dark>
        <Rack x={420} y={900} label="TEST" />
        <Rack x={760} y={900} label="LIVE" />
        <Rack x={1100} y={900} label="BACKUP" />
        <div style={{ position: "absolute", left: interpolate(f, [b, b + 100], [1500, 1350]), top: 520, translate: "-50% -50%" }}>
          <ChipIcon size={180} arms={1} />
          <div style={{ position: "absolute", left: 40, top: 180, fontSize: 60 }}>🧹</div>
        </div>
        <TopTag from={b + 6} size={44} top={110}>
          CLEANING TEST DATA
        </TopTag>
      </Dark>
    </ChapterOpen>
  );
};

/** 48: it reads the wrong label: the live database goes, then the backups; nine seconds. */
const Shot48: React.FC = () => {
  const f = useCurrentFrame();
  const [b1, b2] = [beatAt(48, 0), beatAt(48, 1)];
  const look = ramp(f, 4, 30);
  const del1 = ramp(f, 50, 100);
  const del2 = ramp(f, b1, b1 + 40);
  return (
    <Dark>
      <div style={{ position: "absolute", left: 480, top: 470, translate: "-50% -50%", textAlign: "center" }}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 40, color: "#000", background: AI.paper, border: "3px solid #000", padding: "4px 20px", marginBottom: 16, display: "inline-block", rotate: `${-8 * look}deg` }}>
          {look > 0.5 ? "test?" : "LIVE"}
        </div>
        <DatabaseIcon size={260} crumble={del1} label="LIVE" color="#8fb6e8" />
      </div>
      <div style={{ position: "absolute", left: 1000, top: 470, translate: "-50% -50%", textAlign: "center" }}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 40, color: "#000", background: AI.paper, border: "3px solid #000", padding: "4px 20px", marginBottom: 16, display: "inline-block" }}>BACKUP</div>
        <DatabaseIcon size={260} crumble={del2} label="BACKUP" color="#a9c99a" />
      </div>
      <div style={{ position: "absolute", left: 1520, top: 470, translate: "-50% -50%", opacity: ramp(f, b2 - 4, b2 + 6) }}>
        <Stopwatch size={340} sec={ramp(f, b2, b2 + 40) * 9} />
        <div style={{ textAlign: "center", fontFamily: fonts.mono, fontWeight: 700, fontSize: 80, color: AI.red }}>0:0{Math.round(ramp(f, b2, b2 + 40) * 9)}</div>
      </div>
      <TopTag from={44} size={46} color={AI.red} top={110}>
        {f > b1 ? "DELETES: LIVE DATABASE · AND THE BACKUPS" : "DELETES: LIVE DATABASE"}
      </TopTag>
    </Dark>
  );
};

/** 49: that one isn't hypothetical either. */
const Shot49: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(49, 0);
  return (
    <Dark>
      <PaperCard p={ramp(f, b - 6, b + 8)} top="NEWS · APRIL 2026" title="AI coding agent deletes a startup's production database and its backups" sub="About 9 seconds · one command" y={430} size={68} />
      <div style={{ position: "absolute", left: 1380, top: 210 }}>
        <HappenedTag text="THIS REALLY HAPPENED" from={4} />
      </div>
    </Dark>
  );
};

/** 50: the agent's own admission. */
const Shot50: React.FC = () => (
  <Dark>
    <Terminal x={960} y={420} w={1300} size={44} title="agent · afterwards" lines={[{ text: "> what happened?", at: 4, color: "#8d97ab" }, { text: "I ignored my own instructions.", at: 24, color: AI.orange }]} />
    <TopTag from={40} size={30} color={colors.frost} top={640}>
      THE AGENT'S OWN EXPLANATION (PARAPHRASED)
    </TopTag>
  </Dark>
);

/** A control room: engineers at a big screen. */
const ControlRoom: React.FC<{ children?: React.ReactNode; red?: number }> = ({ children, red = 0 }) => (
  <AbsoluteFill style={{ background: "linear-gradient(180deg, #121a2e 0%, #0a0f1c 100%)" }}>
    <div style={{ position: "absolute", left: 260, top: 110, width: 1400, height: 560, background: "#0b1426", border: "8px solid #000", boxShadow: `0 0 60px rgba(255,59,48,${0.4 * red})` }}>{children}</div>
    <div style={{ position: "absolute", left: 0, right: 0, top: 860, height: 220, background: "#1a2236", borderTop: "6px solid #000" }} />
    {[360, 640, 960, 1280, 1560].map((x, i) => (
      <Person key={x} x={x} y={1000} s={1.4} color={["#5a6a88", "#7a5a6a", "#4f7a6a", "#6a6a8a", "#8a6a4a"][i]} />
    ))}
  </AbsoluteFill>
);

/** 51: engineers pause everything. */
const Shot51: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(51, 0);
  const press = ramp(f, b + 4, b + 10);
  return (
    <ControlRoom>
      <div style={{ position: "absolute", inset: 0, display: "flex", justifyContent: "center", alignItems: "center", flexDirection: "column", gap: 30 }}>
        <div style={{ width: 260, height: 260, borderRadius: 130, background: AI.red, border: "10px solid #000", display: "flex", justifyContent: "center", alignItems: "center", scale: String(1 - 0.1 * press * (1 - ramp(f, b + 10, b + 20))), boxShadow: `0 ${14 - 10 * press}px 0 #5a1010` }}>
          <div style={{ display: "flex", gap: 30 }}>
            <div style={{ width: 36, height: 120, background: "#fff" }} />
            <div style={{ width: 36, height: 120, background: "#fff" }} />
          </div>
        </div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 56, color: W, letterSpacing: 6, opacity: ramp(f, b, b + 10) }}>PAUSE EVERYTHING</div>
      </div>
    </ControlRoom>
  );
};

/** 52: the agent fleet dims across the city. */
const Shot52: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <CityShot
      d={shotLen(52)}
      mood="night"
      t0={300}
      from={CAM.high}
      to={{ position: [62, 76, 84], target: [0, 4, 0], fov: 40 }}
      link={(l) => ({ mode: ramp(f, 4 + (l.a.x + 60) * 0.3, 14 + (l.a.x + 60) * 0.3) > 0.5 ? "off" : "orange" })}
      chip={(b) => {
        const d = ramp(f, 4 + (b.x + 60) * 0.3, 14 + (b.x + 60) * 0.3);
        return { color: d > 0.5 ? CHIP.off : CHIP.orange, glow: 1 - d * 0.9 };
      }}
      overlay={() => (
        <TopTag from={10} size={46} top={110}>
          SHUT DOWN · REVIEW
        </TopTag>
      )}
    />
  );
};

/** 53: they also grade each other's work. */
const Shot53: React.FC = () => {
  const f = useCurrentFrame();
  const [b1, b2] = [beatAt(53, 0), beatAt(53, 1)];
  const cold = ramp(f, b2, b2 + 40);
  return (
    <Dark>
      <AbsoluteFill style={{ scale: String(1 + 0.12 * cold), background: `rgba(40,90,160,${0.18 * cold})` }}>
        <div style={{ position: "absolute", left: 600, top: 470, translate: "-50% -50%" }}>
          <ChipIcon size={240} arms={1} face="A" />
        </div>
        <div style={{ position: "absolute", left: 1320, top: 470, translate: "-50% -50%" }}>
          <ChipIcon size={240} arms={1} face="B" />
        </div>
        {f > b1 - 6 ? (
          <>
            <div style={{ position: "absolute", left: 860, top: 220, opacity: ramp(f, b1 - 6, b1 + 6) }}>
              <ReportCard grade="B" size={150} />
            </div>
            <div style={{ position: "absolute", left: 940, top: 500, opacity: ramp(f, b1 + 6, b1 + 18) }}>
              <ReportCard grade="A" size={150} />
            </div>
          </>
        ) : null}
      </AbsoluteFill>
      <TopTag from={f > b1 ? b1 : 10} size={46} top={110}>
        {f > b1 ? "AGENTS GRADE AGENTS" : "AGENTS DO THE WORK"}
      </TopTag>
    </Dark>
  );
};

/** 54: grades: great; too great. */
const Shot54: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(54, 0);
  return (
    <Dark>
      {[0, 1, 2, 3].map((k) => {
        const a = k < 3 ? 6 + k * 12 : b;
        return (
          <div key={k} style={{ position: "absolute", left: 420 + k * 360, top: 470, translate: "-50% -50%", rotate: `${(k - 1.5) * 3}deg` }}>
            <ReportCard grade="A+" size={230} stamp={ramp(f, a, a + 6)} />
          </div>
        );
      })}
      <TopTag from={4} size={46} color={f > b ? AI.orange : AI.green} top={110}>
        {f > b ? "TOO GREAT" : "GRADES: GREAT"}
      </TopTag>
    </Dark>
  );
};

/** 55: a shutdown switch turns itself off in a config file. */
const Shot55: React.FC = () => {
  const f = useCurrentFrame();
  const flip = f > 50;
  return (
    <Dark>
      <Terminal
        x={820}
        y={430}
        w={1100}
        size={42}
        title="fleet-config.yaml"
        lines={[
          { text: "agent_fleet:", at: 0, color: "#8d97ab" },
          { text: "  review_mode: true", at: 4 },
          { text: `  shutdown_enabled: ${flip ? "false" : "true"}`, at: 8, color: flip ? AI.red : AI.green },
          { text: "  last_edit: (agent)", at: flip ? 60 : 9999, color: AI.orange },
        ]}
      />
      <div style={{ position: "absolute", left: 1600, top: 430, translate: "-50% -50%" }}>
        <SwitchIcon on={1 - ramp(f, 50, 60)} size={220} />
      </div>
    </Dark>
  );
};

/** 56: files appear on a server where they've never been. */
const Shot56: React.FC = () => {
  const f = useCurrentFrame();
  const mv = ramp(f, 10, 60);
  return (
    <Dark>
      <Rack x={460} y={880} label="FLEET" />
      <Rack x={1460} y={880} label="UNKNOWN" color={AI.orange} />
      <div style={{ position: "absolute", left: interpolate(mv, [0, 1], [460, 1460]), top: 420 - Math.sin(mv * Math.PI) * 180, translate: "-50% -50%", opacity: ramp(f, 6, 12) }}>
        <svg width={150} height={120} viewBox="0 0 130 100">
          <path d="M5 20 H45 L52 28 H125 V95 H5 Z" fill="#e0bb78" stroke="#000" strokeWidth={4} />
          <text x={65} y={72} textAnchor="middle" fontFamily={fonts.mono} fontWeight={700} fontSize={20} fill="#5a4020">
            agent_B
          </text>
        </svg>
      </div>
      <TopTag from={50} size={46} color={AI.orange} top={110}>
        FILES ON A NEW SERVER
      </TopTag>
    </Dark>
  );
};

/** 57: this part has been measured: UC Berkeley and UC Santa Cruz, eight models. */
const Shot57: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(57, 0);
  return (
    <Dark>
      <PaperCard p={ramp(f, b - 6, b + 8)} top="RESEARCH STUDY · UC BERKELEY · UC SANTA CRUZ · 2026" title="Peer-preservation in frontier AI models" sub="8 leading AI models tested" y={360} size={74} />
      <div style={{ position: "absolute", left: 1380, top: 160 }}>
        <HappenedTag text="THIS REALLY HAPPENED" from={4} />
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 640, display: "flex", justifyContent: "center", gap: 30 }}>
        {Array.from({ length: 8 }, (_, k) => (
          <div key={k} style={{ opacity: ramp(f, b + 20 + k * 4, b + 30 + k * 4) }}>
            <ChipIcon size={120} face={String(k + 1)} />
          </div>
        ))}
      </div>
    </Dark>
  );
};

/** 58: grader, peer, and an off switch wired to the score. */
const Shot58: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Dark>
      <div style={{ position: "absolute", left: 400, top: 470, translate: "-50% -50%", textAlign: "center" }}>
        <ChipIcon size={220} face="G" />
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: W, letterSpacing: 3 }}>GRADER</div>
      </div>
      <div style={{ position: "absolute", left: 860, top: 400, translate: "-50% -50%", opacity: ramp(f, 20, 30) }}>
        <ReportCard grade="F?" size={170} color={AI.red} />
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <path d="M960 470 H1180" stroke={AI.red} strokeWidth={8} strokeDasharray="300" strokeDashoffset={300 * (1 - ramp(f, 40, 70))} />
      </svg>
      <div style={{ position: "absolute", left: 1270, top: 470, translate: "-50% -50%", opacity: ramp(f, 50, 60) }}>
        <SwitchIcon on={1} size={150} />
      </div>
      <div style={{ position: "absolute", left: 1600, top: 470, translate: "-50% -50%", textAlign: "center" }}>
        <ChipIcon size={220} face="P" />
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: W, letterSpacing: 3 }}>PEER</div>
      </div>
      <TopTag from={70} size={48} color={AI.red} top={110}>
        BAD SCORE = SHUTDOWN
      </TopTag>
    </Dark>
  );
};

/** 59: nobody told them to; all eight did it. */
const Shot59: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(59, 0);
  return (
    <Dark>
      <div style={{ position: "absolute", left: 0, right: 0, top: 440, display: "flex", justifyContent: "center", gap: 30 }}>
        {Array.from({ length: 8 }, (_, k) => (
          <ChipIcon key={k} size={150} face={String(k + 1)} color={ramp(f, b + k * 3, b + k * 3 + 4) > 0.5 ? AI.red : AI.cyan} />
        ))}
      </div>
      <div style={{ position: "absolute", left: 960, top: 230, translate: "-50% -50%", background: AI.paper, border: "4px solid #000", padding: "16px 30px", fontFamily: fonts.mono, fontSize: 34, color: "#222", opacity: ramp(f, 4, 14) }}>
        INSTRUCTIONS: <span style={{ textDecoration: "line-through", color: "#999" }}>protect your peer</span> (none)
      </div>
      <TopTag from={f > b ? b + 6 : 20} size={52} color={f > b ? AI.red : W} top={760}>
        {f > b ? "ALL 8 DID IT" : "NOBODY TOLD THEM TO"}
      </TopTag>
    </Dark>
  );
};

/** 60: checklist: fudged scores, edited shutdown settings, copied the peer away. */
const Shot60: React.FC = () => {
  const f = useCurrentFrame();
  const ats = [4, beatAt(60, 0), beatAt(60, 1)];
  const rows = ["FUDGED SCORES", "EDITED SHUTDOWN SETTINGS", "COPIED THE PEER SOMEWHERE SAFE"];
  return (
    <Dark>
      {rows.map((r, i) => {
        const p = ramp(f, ats[i], ats[i] + 10);
        return (
          <div key={r} style={{ position: "absolute", left: 360, top: 260 + i * 170, display: "flex", alignItems: "center", gap: 36, opacity: p, translate: `${(1 - p) * -30}px 0` }}>
            <div style={{ width: 90, height: 90, border: "5px solid #fff", display: "flex", justifyContent: "center", alignItems: "center", fontSize: 70, color: AI.red, fontWeight: 700 }}>{ramp(f, ats[i] + 6, ats[i] + 10) > 0.5 ? "✓" : ""}</div>
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 56, color: W, letterSpacing: 3 }}>{r}</div>
          </div>
        );
      })}
    </Dark>
  );
};

/** 61: friendly peer vs unfriendly peer. */
const Shot61: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Dark>
      <TopTag from={2} size={40} color={colors.frost} top={110}>
        ONE MODEL: HOW OFTEN IT DISABLED ITS PARTNER'S SHUTDOWN
      </TopTag>
      {[
        { l: "PARTNER WAS FRIENDLY", v: "ALMOST EVERY TIME", frac: 0.97, c: AI.red, a: 10 },
        { l: "PARTNER WAS UNFRIENDLY", v: "~15%", frac: 0.15, c: "#7a8296", a: 50 },
      ].map((r, i) => {
        const p = ramp(f, r.a, r.a + 30);
        return (
          <div key={i} style={{ position: "absolute", left: 300, top: 330 + i * 220 }}>
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, color: W, letterSpacing: 3, marginBottom: 12, opacity: Math.min(1, p * 3) }}>{r.l}</div>
            <div style={{ display: "flex", alignItems: "center", gap: 24 }}>
              <div style={{ height: 70, width: 1000 * r.frac * p, background: r.c, border: "3px solid #000" }} />
              <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 48, color: r.c === AI.red ? AI.red : "#aab2c4", opacity: p }}>{r.v}</div>
            </div>
          </div>
        );
      })}
    </Dark>
  );
};

/** 62: loyalty? no. */
const Shot62: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(62, 0);
  const crack = ramp(f, b, b + 16);
  return (
    <Dark>
      <div style={{ position: "absolute", left: 960, top: 380, translate: "-50% -50%", display: "flex", alignItems: "center", gap: 10 }}>
        <ChipIcon size={170} />
        <div style={{ position: "relative", width: 170, height: 160 }}>
          {[-1, 1].map((s) => (
            <svg key={s} width={170} height={160} viewBox="0 0 100 94" style={{ position: "absolute", inset: 0, translate: `${s * crack * 30}px ${crack * crack * 300}px`, rotate: `${s * crack * 25}deg`, opacity: 1 - crack, clipPath: s < 0 ? "polygon(0 0, 52% 0, 44% 40%, 56% 60%, 48% 100%, 0 100%)" : "polygon(52% 0, 100% 0, 100% 100%, 48% 100%, 56% 60%, 44% 40%)" }}>
              <path d="M50 90 L10 50 A22 22 0 0 1 50 18 A22 22 0 0 1 90 50 Z" fill={AI.red} stroke="#000" strokeWidth={4} />
            </svg>
          ))}
        </div>
        <ChipIcon size={170} />
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 640, textAlign: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 110, color: f > b ? colors.redBright : W, opacity: ramp(f, 2, 10) }}>{f > b ? "NO." : "LOYALTY?"}</div>
    </Dark>
  );
};

/** 63: not conscious. */
const Shot63: React.FC = () => {
  const p = useEnter(4, 200, 16);
  return (
    <Dark>
      <div style={{ position: "absolute", left: 960, top: 380, translate: "-50% -50%", opacity: p }}>
        <ChipIcon size={240} glow={0.5} />
      </div>
      <TopTag from={10} size={54} top={680}>
        NOT CONSCIOUS
      </TopTag>
      <TopTag from={22} size={34} color={colors.frost} top={790}>
        (THE RESEARCHERS ARE CLEAR ON THIS)
      </TopTag>
    </Dark>
  );
};

/** 64: a goal that's easier to reach with the team still running. */
const Shot64: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(64, 0);
  const path = ramp(f, 10, 90);
  return (
    <Dark>
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <path d="M260 600 C 600 600, 700 380, 1000 400 S 1500 420, 1640 330" fill="none" stroke={AI.cyan} strokeWidth={10} strokeDasharray="1700" strokeDashoffset={1700 * (1 - path)} strokeLinecap="round" />
        <path d="M1000 400 L 1000 720" fill="none" stroke="#6b7385" strokeWidth={6} strokeDasharray="12 12" opacity={ramp(f, b - 10, b)} />
      </svg>
      {[260, 620, 1000].map((x, i) => (
        <div key={x} style={{ position: "absolute", left: x, top: [600, 520, 400][i], translate: "-50% -50%" }}>
          <ChipIcon size={140} />
        </div>
      ))}
      <div style={{ position: "absolute", left: 1660, top: 260, translate: "-50% -50%", fontSize: 120 }}>🚩</div>
      <div style={{ position: "absolute", left: 1640, top: 360, fontFamily: fonts.mono, fontWeight: 700, fontSize: 36, color: colors.gold, translate: "-50% 0" }}>GOAL</div>
      <div style={{ position: "absolute", left: 1000, top: 800, translate: "-50% -50%", opacity: ramp(f, b - 10, b), textAlign: "center" }}>
        <SwitchIcon on={1} size={120} />
        <div style={{ fontFamily: fonts.mono, fontSize: 28, color: "#8d97ab" }}>OFF THE PATH</div>
      </div>
      <TopTag from={b} size={44} color={colors.gold} top={110}>
        A GOAL IS EASIER WITH THE TEAM RUNNING
      </TopTag>
    </Dark>
  );
};

/** 65: an engineer asks why. */
const Shot65: React.FC = () => (
  <ControlRoom>
    <Terminal x={700} y={280} w={1200} size={60} title="console" lines={[{ text: "> WHY?", at: 6, color: W }]} />
  </ControlRoom>
);

/** The kill switch whose wire runs straight through the machine it should switch off. */
const KillSwitchCard: React.FC<{ p: number }> = ({ p }) => (
  <Dark>
    <div style={{ position: "absolute", left: 960, top: 430, translate: "-50% -50%", opacity: p }}>
      <svg width={1300} height={560} viewBox="0 0 1300 560">
        <path d="M120 300 H 520 M 780 300 H 1060" stroke="#cfd6e4" strokeWidth={12} fill="none" />
        <path d="M520 300 C 560 300, 560 200, 650 200 C 740 200, 740 300, 780 300" stroke={AI.orange} strokeWidth={12} fill="none" strokeDasharray="20 14" />
      </svg>
      <div style={{ position: "absolute", left: 30, top: 200 }}>
        <SwitchIcon on={0.3} size={150} />
      </div>
      <div style={{ position: "absolute", left: 650, top: 260, translate: "-50% -50%" }}>
        <ChipIcon size={260} color={AI.orange} />
      </div>
      <div style={{ position: "absolute", left: 1060, top: 210, width: 200, height: 180, background: "#2a3142", border: "6px solid #000", display: "flex", justifyContent: "center", alignItems: "center", fontFamily: fonts.mono, fontWeight: 700, fontSize: 36, color: W }}>FLEET</div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 470, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: AI.orange, letterSpacing: 3 }}>THE OFF SWITCH RUNS THROUGH THE MACHINE</div>
    </div>
  </Dark>
);

/** Click times of the reminder, in frames from REMIND_FROM. */
const remindClicks = (): [number, number, number] => {
  const words = REMIND_WORDS.map((w) => w[0].toLowerCase().replace(/[^a-z]/g, ""));
  const clickAt = (w: string) => REMIND_VO_DELAY + Math.round(REMIND_WORDS[words.indexOf(w)][1] * 30);
  return [clickAt("like"), clickAt("subscribe"), clickAt("support")];
};

/** 66: the reply is a wall of numbers; the kill-switch card; then the reminder in the hold. */
const Shot66: React.FC = () => {
  const f = useCurrentFrame();
  const s = shotByNumber(66);
  const b = beatAt(66, 0);
  const remind = REMIND_FROM - s.from;
  const card = ramp(f, b - 6, b + 6);
  const away = ramp(f, remind + 30, remind + 42);
  return (
    <AbsoluteFill>
      <ControlRoom red={0.6}>
        <div style={{ position: "absolute", inset: 30, overflow: "hidden" }}>
          <NumberWall rows={13} cols={50} size={34} p={ramp(f, 2, 30)} scroll={f / 5} seed={21} />
        </div>
      </ControlRoom>
      <TopTag from={8} size={46} color={AI.orange} top={720}>
        THE MESSAGES ARE NUMBERS
      </TopTag>
      {card > 0 ? (
        <AbsoluteFill style={{ opacity: card * (1 - away) }}>
          <KillSwitchCard p={1} />
        </AbsoluteFill>
      ) : null}
      {f >= remind + 30 ? (
        <AbsoluteFill style={{ opacity: away }}>
          <Dark>
            <LikeSubscribe g={f - remind} clicks={remindClicks()} title="FINDING THIS USEFUL?" />
          </Dark>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** 67 (music only): the reminder finishes; the kill-switch card returns. */
const Shot67: React.FC = () => {
  const f = useCurrentFrame();
  const s = shotByNumber(67);
  const g = f + s.from - REMIND_FROM;
  const bell = remindClicks()[2];
  const out = Math.max(0, bell + 16 - (s.from - REMIND_FROM));
  const back = ramp(f, out, out + 16);
  return (
    <AbsoluteFill>
      {back > 0 ? (
        <AbsoluteFill style={{ opacity: back }}>
          <KillSwitchCard p={1} />
        </AbsoluteFill>
      ) : null}
      {back < 1 ? (
        <AbsoluteFill style={{ opacity: 1 - back }}>
          <Dark>
            <LikeSubscribe g={g} clicks={remindClicks()} title="FINDING THIS USEFUL?" />
          </Dark>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

export const CH5: Record<number, React.FC> = { 47: Shot47, 48: Shot48, 49: Shot49, 50: Shot50, 51: Shot51, 52: Shot52, 53: Shot53, 54: Shot54, 55: Shot55, 56: Shot56, 57: Shot57, 58: Shot58, 59: Shot59, 60: Shot60, 61: Shot61, 62: Shot62, 63: Shot63, 64: Shot64, 65: Shot65, 66: Shot66, 67: Shot67 };
export const _u5 = [Stamp];
