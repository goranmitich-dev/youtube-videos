import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { rand } from "../../gimli/three/toon";
import { useEnter } from "../../grid/ui";
import { AI, ChipIcon, CircuitBg, DatabaseIcon, EyeIcon, PaperCard, Stopwatch, SwitchIcon } from "../icons";
import { colors, fonts } from "../theme";
import { CAM, CHIP, CityShot, LINKS } from "../three/City";
import { HappenedTag } from "../ui";
import { sentences, shotByNumber } from "../data";
import { beatAt, ramp, shotLen, TopTag } from "./common";

const W = AI.white;

/** Highlight a phrase with a red underline that draws on at frame `a`. */
const U: React.FC<{ a: number; children: React.ReactNode; color?: string }> = ({ a, children, color = colors.redBright }) => {
  const f = useCurrentFrame();
  const p = ramp(f, a, a + 12);
  return (
    <span style={{ position: "relative", whiteSpace: "nowrap" }}>
      {children}
      <span style={{ position: "absolute", left: 0, bottom: -4, height: 7, width: `${p * 100}%`, background: color }} />
    </span>
  );
};

/** Quote words appearing one by one, timed to the spoken words of sentence `s`. */
const QuoteWords: React.FC<{ n: number; s: number; words: string[]; underline?: Record<number, number>; color?: string }> = ({ n, s, words, underline = {}, color = W }) => {
  const f = useCurrentFrame();
  return (
    <>
      {words.map((w, i) => {
        const c = sentences[s - 1][i];
        const a = Math.round((c.startMs / 1000) * 30) - shotByNumber(n).from;
        const p = ramp(f, a - 3, a + 5);
        const ul = underline[i];
        return (
          <span key={i} style={{ opacity: 0.15 + 0.85 * p, color }}>
            {ul !== undefined ? <U a={a + ul}>{w}</U> : w}{" "}
          </span>
        );
      })}
    </>
  );
};

/** 1: the blog post card. */
const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const p = useEnter(8, 200, 18);
  const fade = ramp(f, 0, 14);
  return (
    <AbsoluteFill style={{ opacity: fade }}>
      <CircuitBg>
        <PaperCard p={p} top="BLOG POST · DECEMBER 8, 2026" title="AI safety can't wait" sub="Brad Smith, Vice Chair & President, Microsoft" y={430} w={1180} size={92} />
        <TopTag from={30} size={44} color={colors.frost} top={800}>
          YESTERDAY
        </TopTag>
      </CircuitBg>
    </AbsoluteFill>
  );
};

/** 2: the quote, word by word; then NEURALESE stamps and dissolves into digits. */
const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  const n = 2;
  const neu = beatAt(n, 1);
  const out = ramp(f, neu - 6, neu + 4);
  const l1 = "“AI agents are beginning to seek out other agents unexpectedly to coordinate opportunistically.".split(" ");
  const l2 = "And they are beginning to communicate with one another in language that humans don't understand.".split(" ");
  const stamp = ramp(f, neu, neu + 8);
  const dissolve = ramp(f, neu + 26, neu + 56);
  return (
    <CircuitBg>
      <div style={{ position: "absolute", left: 200, right: 200, top: 230, fontFamily: fonts.serif, fontSize: 66, lineHeight: 1.3, color: W, opacity: 1 - out * 0.8 }}>
        <QuoteWords n={n} s={2} words={l1} underline={{ 5: 8, 6: 8, 7: 8, 8: 8, 11: 8 }} />
        <div style={{ height: 24 }} />
        <QuoteWords n={n} s={3} words={l2} underline={{ 12: 8, 13: 8, 14: 8 }} />
        <div style={{ fontFamily: fonts.mono, fontSize: 30, color: colors.frost, marginTop: 30, letterSpacing: 2 }}>BRAD SMITH · MICROSOFT · DEC 8, 2026</div>
      </div>
      {f >= neu ? (
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
          <div style={{ position: "relative" }}>
            <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 190, letterSpacing: 18, color: AI.orange, textShadow: `0 0 30px ${AI.orange}`, scale: String(1.5 - 0.5 * stamp), opacity: stamp * (1 - dissolve) }}>NEURALESE</div>
            <div style={{ position: "absolute", inset: 0, display: "flex", justifyContent: "center", alignItems: "center", fontFamily: fonts.mono, fontWeight: 700, fontSize: 120, color: AI.orange, opacity: dissolve, letterSpacing: 6 }}>
              {Array.from({ length: 9 }, (_, i) => (
                <span key={i} style={{ translate: `${(rand(i) - 0.5) * 80 * dissolve}px ${(rand(i + 4) - 0.5) * 140 * dissolve}px`, opacity: 1 - dissolve * rand(i + 9) * 0.6 }}>
                  {Math.floor(rand(i + 2) * 10)}
                </span>
              ))}
            </div>
          </div>
        </AbsoluteFill>
      ) : null}
    </CircuitBg>
  );
};

/** 3: three unanswered questions. */
const Shot3: React.FC = () => {
  const f = useCurrentFrame();
  const n = 3;
  const qs = ["WHICH AGENTS?", "HOW MANY?", "AN EXAMPLE?"];
  const ats = [8, beatAt(n, 0), beatAt(n, 1)];
  return (
    <CircuitBg>
      <div style={{ position: "absolute", top: 150, left: 0, right: 0, textAlign: "center", fontFamily: fonts.serif, fontSize: 56, color: colors.frost, opacity: 0.7 }}>{"“…language that humans don't understand.”"}</div>
      {qs.map((q, i) => {
        const p = ramp(f, ats[i], ats[i] + 10);
        return (
          <div key={q} style={{ position: "absolute", top: 300 + i * 150, left: 0, right: 0, display: "flex", justifyContent: "center", gap: 40, alignItems: "center", opacity: p, translate: `${(1 - p) * -40}px 0` }}>
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 64, color: W, letterSpacing: 4, width: 640, textAlign: "right" }}>{q}</div>
            <div style={{ width: 120, height: 110, border: `4px dashed ${colors.redBright}`, display: "flex", justifyContent: "center", alignItems: "center", fontFamily: fonts.mono, fontWeight: 700, fontSize: 80, color: colors.redBright }}>?</div>
          </div>
        );
      })}
    </CircuitBg>
  );
};

/** 4: night city, orange lights flickering between rooftops. */
const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <CityShot
      d={shotLen(4)}
      mood="night"
      t0={20}
      from={{ position: [40, 120, 90], target: [0, 0, 0], fov: 40 }}
      to={{ position: [32, 100, 72], target: [0, 4, 0], fov: 40 }}
      link={(l) => ({ mode: rand(l.k * 3 + Math.floor((f + l.k * 7) / 9)) < 0.55 ? "orange" : "off" })}
      chip={() => ({ color: CHIP.orange, glow: 0.8 })}
    />
  );
};

/** 5: THIS HASN'T HAPPENED / NOT YET. */
const Shot5: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(5, 0);
  return (
    <CircuitBg>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", paddingBottom: 80, gap: 30 }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 110, color: W, opacity: ramp(f, 2, 14) }}>THIS HASN'T HAPPENED</div>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 110, color: colors.redBright, opacity: ramp(f, b - 2, b + 8) }}>NOT YET.</div>
      </AbsoluteFill>
    </CircuitBg>
  );
};

const SLOT_W = 330;
const slotX = (i: number) => 960 + (i - 2) * (SLOT_W + 26);

/** The five evidence slots with their small pictures. */
const SlotArt: React.FC<{ i: number; g: number }> = ({ i, g }) => {
  const s = 0.62;
  if (i === 0)
    return (
      <div style={{ position: "relative", width: 260, height: 170 }}>
        <ChipIcon size={130 * s * 1.6} color={AI.cyan} style={{ position: "absolute", left: 0, top: 10 }} />
        <ChipIcon size={130 * s * 1.6} color={AI.cyan} style={{ position: "absolute", left: 70, top: 20 }} />
        <SwitchIcon on={1} size={70} label={false} style={{ position: "absolute", right: 0, top: 30 }} />
      </div>
    );
  if (i === 1)
    return (
      <div style={{ position: "relative", width: 260, height: 170 }}>
        <ChipIcon size={110} style={{ position: "absolute", left: 0, top: 50 }} />
        <ChipIcon size={110} style={{ position: "absolute", right: 0, top: 50 }} />
        <EyeIcon size={90} scan={g / 60} style={{ position: "absolute", left: 85, top: 0 }} />
        <div style={{ position: "absolute", left: 105 + ((g * 2) % 40), top: 110, width: 30, height: 20, background: AI.paper, border: "2px solid #000", rotate: "-8deg" }} />
      </div>
    );
  if (i === 2)
    return (
      <div style={{ position: "relative", width: 260, height: 170, display: "flex", alignItems: "flex-end", justifyContent: "space-around" }}>
        {[0, 1, 2].map((k) => (
          <div key={k} style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 30, color: colors.navy, background: colors.gold, padding: "6px 8px", border: "3px solid #000", translate: `0 ${-ramp(g, 10, 50) * 70}px` }}>
            $$
          </div>
        ))}
      </div>
    );
  if (i === 3)
    return (
      <div style={{ position: "relative", width: 260, height: 170 }}>
        <ChipIcon size={110} color={AI.red} style={{ position: "absolute", left: 10, top: 10 }} />
        <div style={{ position: "absolute", left: 20, bottom: 14, width: 220, height: 26, border: "3px solid #fff" }}>
          <div style={{ width: `${ramp(g, 6, 40) * 85}%`, height: "100%", background: AI.red }} />
        </div>
      </div>
    );
  return (
    <div style={{ position: "relative", width: 260, height: 170 }}>
      <DatabaseIcon size={100} crumble={ramp(g, 10, 50)} style={{ position: "absolute", left: 10, top: 0 }} />
      <Stopwatch size={110} sec={Math.min(9, g / 6)} style={{ position: "absolute", right: 0, top: 30 }} />
    </div>
  );
};

const SLOTS = ["AI PROTECTS AI FROM SHUTDOWN", "HIDDEN SIGNALS", "BOT CARTEL", "AI-RUN HACKING CAMPAIGN", "DATABASE GONE IN 9 SECONDS"];
const YEARS = ["2026", "2026", "2025", "2025", "2026"];

const Slots: React.FC<{ fills: number[]; f: number; join?: number }> = ({ fills, f, join = 0 }) => (
  <>
    {SLOTS.map((t, i) => {
      const a = fills[i];
      const p = ramp(f, a, a + 10);
      const x = interpolate(join, [0, 1], [slotX(i), 960 + (i - 2) * (SLOT_W - 10)]);
      return (
        <div key={t} style={{ position: "absolute", left: x, top: 470, width: SLOT_W, height: 400, translate: "-50% -50%", border: `3px ${p > 0.5 ? "solid" : "dashed"} rgba(255,255,255,${0.3 + 0.5 * p})`, background: `rgba(10,16,34,${0.4 + 0.5 * p})`, display: "flex", flexDirection: "column", alignItems: "center", paddingTop: 60 }}>
          <div style={{ opacity: p, scale: String(0.8 + 0.2 * p) }}>
            <SlotArt i={i} g={f - a} />
          </div>
          <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 40, color: colors.gold, marginTop: 10, opacity: p }}>{YEARS[i]}</div>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 25, color: W, textAlign: "center", padding: "6px 18px", letterSpacing: 1, opacity: p }}>{t}</div>
          <div style={{ position: "absolute", top: -26, left: 0, right: 0, display: "flex", justifyContent: "center", opacity: p }}>{p > 0 ? <HappenedTag text="REAL" from={a + 4} style={{ fontSize: 24 }} /> : null}</div>
          {join > 0 && i < 4 ? <div style={{ position: "absolute", right: -40, top: 190, width: 60, height: 16, borderRadius: 8, border: `5px solid ${colors.gold}`, opacity: join }} /> : null}
        </div>
      );
    })}
  </>
);

/** 6: every step already has; five slots fill. */
const Shot6: React.FC = () => {
  const f = useCurrentFrame();
  const fills = [0, 1, 2, 3, 4].map((i) => beatAt(6, i));
  return (
    <CircuitBg>
      <TopTag from={6} size={54}>
        EVERY STEP ALREADY HAS
      </TopTag>
      <Slots fills={fills} f={f} />
    </CircuitBg>
  );
};

/** 7: all at once? the slots lock into one chain. */
const Shot7: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <CircuitBg>
      <TopTag from={4} size={64} color={colors.redBright}>
        ALL AT ONCE?
      </TopTag>
      <Slots fills={[-30, -30, -30, -30, -30]} f={f} join={ramp(f, 6, 40)} />
    </CircuitBg>
  );
};

/** Links light up orange from the center out over frames [a, b]. */
const spread = (f: number, a: number, b: number) => (l: (typeof LINKS)[number]) => {
  const d = Math.hypot((l.a.x + l.b.x) / 2, (l.a.z + l.b.z) / 2) / 60;
  const p = ramp(f, a + (b - a) * d, a + (b - a) * d + 18);
  return { mode: p > 0 ? ("orange" as const) : ("off" as const), p };
};

/** 8: chips turn toward each other; orange links light up; pull back. */
const Shot8: React.FC = () => {
  const f = useCurrentFrame();
  const n = 8;
  return (
    <CityShot
      d={shotLen(n) + shotLen(9)}
      mood="dusk"
      t0={40}
      from={{ position: [26, 46, 52], target: [0, 10, 0], fov: 40 }}
      to={CAM.high}
      link={spread(f, 6, 90)}
      chip={(b) => ({ color: interpolate(ramp(f, 10 + rand(b.i) * 60, 30 + rand(b.i) * 60), [0, 1], [0, 1]) > 0.5 ? CHIP.orange : CHIP.cyan, glow: 1 })}
    />
  );
};

/** 9 (music-only pause): title over the linked city. */
const Shot9: React.FC = () => {
  const f = useCurrentFrame();
  const len = shotLen(9);
  const p = useEnter(4, 200, 18);
  const g = f + shotLen(8);
  return (
    <AbsoluteFill>
      <CityShot d={shotLen(8) + len} f0={shotLen(8)} mood="dusk" t0={40} from={{ position: [26, 46, 52], target: [0, 10, 0], fov: 40 }} to={CAM.high} link={spread(g, 6, 90)} chip={() => ({ color: CHIP.orange, glow: 1 })} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(5,8,20,0.55) 0%, rgba(5,8,20,0.2) 70%)" }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 60 }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 130, color: W, letterSpacing: 4, opacity: p, scale: String(0.94 + 0.06 * p), textShadow: "0 6px 24px rgba(0,0,0,0.7)" }}>WHAT IF AI TEAMED UP?</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const CH1: Record<number, React.FC> = { 1: Shot1, 2: Shot2, 3: Shot3, 4: Shot4, 5: Shot5, 6: Shot6, 7: Shot7, 8: Shot8, 9: Shot9 };
export { spread, U };
