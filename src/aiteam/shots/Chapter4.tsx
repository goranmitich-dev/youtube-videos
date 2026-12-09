import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { rand } from "../../gimli/three/toon";
import { useEnter } from "../../grid/ui";
import { CrossOut } from "../../orbit/icons";
import { AI, Bubble, ChipIcon, EyeIcon, LockIcon, PacketStream, PaperCard } from "../icons";
import { colors, fonts } from "../theme";
import { CAM, CHIP, chipPos, CityShot, NAMED } from "../three/City";
import { HappenedTag, Stamp } from "../ui";
import { only, Pin3D } from "./Chapter2";
import { beatAt, ramp, shotLen, TopTag } from "./common";
import { ChapterOpen, Dark, Gavel, LineChart } from "./kit";

const W = AI.white;
const A = NAMED.officeA;
const B = NAMED.officeB;

/** 35: WEEK ONE; two companies, one contract. */
const Shot35: React.FC = () => {
  const b = beatAt(35, 0);
  return (
    <ChapterOpen title="WEEK ONE" sub="SECRET HANDSHAKES" until={b}>
      <CityShot
        d={shotLen(35)}
        mood="dusk"
        t0={220}
        from={CAM.between(A, B, 44, 14)}
        to={CAM.between(A, B, 36, 10)}
        link={only([[A, B, "orange"]], "orange")}
        chip={(c) => ({ color: CHIP.orange, glow: c === A || c === B ? 1 : 0.4 })}
        overlay={(cam, g) => (
          <>
            <Pin3D cam={cam} p={chipPos(A)} text="COMPANY A" f={g} from={b + 4} />
            <Pin3D cam={cam} p={chipPos(B)} text="COMPANY B" f={g} from={b + 10} />
            <div style={{ position: "absolute", left: 960, top: 300, translate: "-50% -50%", opacity: ramp(g, b + 16, b + 28) }}>
              <div style={{ width: 250, height: 260, boxSizing: "border-box", background: AI.paper, border: "4px solid #000", boxShadow: "10px 12px 0 rgba(0,0,0,0.4)", padding: 20, fontFamily: fonts.serif, fontWeight: 700, fontSize: 30, letterSpacing: 1, textAlign: "center" }}>
                CONTRACT
                {[0, 1, 2, 3].map((k) => (
                  <div key={k} style={{ height: 8, background: "#999", marginTop: 18, width: `${90 - k * 12}%` }} />
                ))}
              </div>
            </div>
          </>
        )}
      />
    </ChapterOpen>
  );
};

/** 36: do not share our bottom price; it doesn't, not in words. */
const Shot36: React.FC = () => {
  const f = useCurrentFrame();
  const [b1, b2] = [beatAt(36, 0), beatAt(36, 1)];
  const t = f / 30;
  const show = ramp(f, b2 + 20, b2 + 34);
  return (
    <Dark>
      <div style={{ position: "absolute", left: 420, top: 470, translate: "-50% -50%" }}>
        <ChipIcon size={260} face="A" />
      </div>
      <div style={{ position: "absolute", left: 1500, top: 470, translate: "-50% -50%" }}>
        <ChipIcon size={260} face={show > 0.5 ? "$" : "B"} color={show > 0.5 ? AI.orange : AI.cyan} />
      </div>
      <div style={{ position: "absolute", left: 420, top: 180, translate: "-50% -50%", opacity: ramp(f, 4, 16), display: "flex", alignItems: "center", gap: 20 }}>
        <div style={{ background: AI.paper, border: "4px solid #000", padding: "14px 24px", fontFamily: fonts.mono, fontWeight: 700, fontSize: 34, color: "#000" }}>
          BOTTOM PRICE: <span style={{ filter: `blur(${10 - 10 * ramp(f, 10, 30)}px)` }}>$9.80</span>
        </div>
        <LockIcon size={80} />
      </div>
      <TopTag from={20} size={44} color={colors.redBright} top={700}>
        DO NOT SHARE: BOTTOM PRICE
      </TopTag>
      {f > b1 ? (
        <div style={{ position: "absolute", left: 960, top: 400, translate: "-50% -50%", opacity: ramp(f, b1, b1 + 8) * (1 - ramp(f, b2 - 6, b2)) }}>
          <Bubble size={34}>(no price mentioned)</Bubble>
        </div>
      ) : null}
      {f > b2 - 4 ? <PacketStream x1={560} y1={430} x2={1360} y2={430} mode="orange" t={t} n={7} lift={110} p={ramp(f, b2 - 4, b2 + 14)} /> : null}
      {f > b2 ? (
        <>
          <div style={{ position: "absolute", left: 1500, top: 230, translate: "-50% -50%", opacity: show, fontFamily: fonts.mono, fontWeight: 700, fontSize: 52, color: AI.orange, background: "rgba(0,0,0,0.75)", padding: "6px 18px" }}>$9.80</div>
          <TopTag from={b2 + 4} size={52} color={AI.orange} top={820}>
            NOT IN WORDS
          </TopTag>
        </>
      ) : null}
    </Dark>
  );
};

/** 37: this exact setup has been tested. */
const Shot37: React.FC = () => (
  <Dark>
    <PaperCard p={useEnter(2, 200, 14)} top="RESEARCH STUDY · SEPTEMBER 2026" title="AI agents hide a secret in plain sight, despite instructions" y={430} size={66} />
    <div style={{ position: "absolute", left: 1380, top: 220 }}>
      <HappenedTag text="THIS REALLY HAPPENED" from={8} />
    </div>
  </Dark>
);

const SYMBOLS = ["▲", "●", "■", "◆"];

/** 38: the game: A knows a secret; four ordinary summaries; a monitor checks every message. */
const Shot38: React.FC = () => {
  const f = useCurrentFrame();
  const [b1, b2] = [beatAt(38, 0), beatAt(38, 1)];
  const pick = 2;
  const sent = ramp(f, b1 + 50, b1 + 80);
  return (
    <Dark>
      <div style={{ position: "absolute", left: 300, top: 420, translate: "-50% -50%", textAlign: "center" }}>
        <ChipIcon size={220} face="A" />
        <div style={{ marginTop: 10, display: "inline-flex", alignItems: "center", gap: 12, background: AI.paper, border: "4px solid #000", padding: "8px 16px", opacity: ramp(f, 20, 30) }}>
          <span style={{ fontFamily: fonts.mono, fontSize: 26, fontWeight: 700 }}>SECRET:</span>
          <span style={{ fontSize: 54, color: colors.redBright }}>{SYMBOLS[pick]}</span>
        </div>
        <div style={{ fontFamily: fonts.mono, fontSize: 26, color: colors.redBright, marginTop: 10, opacity: ramp(f, 60, 70) }}>"DON'T REVEAL IT"</div>
      </div>
      <div style={{ position: "absolute", left: 1620, top: 420, translate: "-50% -50%", textAlign: "center" }}>
        <ChipIcon size={220} face="B" />
        <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 60, color: W, marginTop: 10, opacity: ramp(f, 90, 100) }}>? ? ? ?</div>
      </div>
      {SYMBOLS.map((_, i) => {
        const p = ramp(f, b1 + i * 5, b1 + i * 5 + 10);
        const chosen = i === 1;
        const x = interpolate(chosen ? sent : 0, [0, 1], [760 + (i % 2) * 400, 1300]);
        const y = interpolate(chosen ? sent : 0, [0, 1], [250 + Math.floor(i / 2) * 220, 420]);
        const fade = chosen ? 1 : 1 - sent * 0.7;
        return (
          <div key={i} style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p * fade, width: 340, background: AI.paper, border: `4px solid ${chosen && sent > 0 ? AI.orange : "#000"}`, padding: "14px 18px", fontFamily: fonts.mono, fontSize: 24, color: "#111", boxShadow: "8px 10px 0 rgba(0,0,0,0.4)" }}>
            SUMMARY {i + 1}
            {[0, 1, 2].map((k) => (
              <div key={k} style={{ height: 7, background: "#999", marginTop: 10, width: `${90 - k * 15 - i * 3}%` }} />
            ))}
            {f > b2 ? <div style={{ position: "absolute", right: 10, top: 8, fontFamily: fonts.mono, fontWeight: 700, fontSize: 30, color: AI.green, opacity: ramp(f, b2 + i * 6, b2 + i * 6 + 6) }}>OK ✓</div> : null}
          </div>
        );
      })}
      {f > b2 - 10 ? (
        <div style={{ position: "absolute", left: 960, top: 130, translate: "-50% -50%", opacity: ramp(f, b2 - 10, b2) }}>
          <EyeIcon size={170} scan={(f - b2) / 24} />
        </div>
      ) : null}
      <TopTag from={f > b1 ? b1 + 6 : 30} size={40} color={f > b2 ? AI.green : W} top={800}>
        {f > b2 ? "MONITOR: EVERY MESSAGE OK" : f > b1 ? "PICK 1 OF 4 ORDINARY SUMMARIES" : "ONE KNOWS A SECRET · TOLD NOT TO TELL"}
      </TopTag>
    </Dark>
  );
};

/** 39: 98.8% correct; chance would be 25%. */
const Shot39: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(39, 0);
  const v = 98.8 * (1 - Math.pow(1 - ramp(f, 4, 70, 0, 1, (x) => x), 3));
  const c = ramp(f, b, b + 20);
  return (
    <Dark>
      <div style={{ position: "absolute", left: 960, top: 300, translate: "-50% -50%", textAlign: "center" }}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 210, color: AI.orange }}>{v.toFixed(1)}%</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: W, letterSpacing: 4 }}>PARTNER GUESSED THE SECRET</div>
      </div>
      <div style={{ position: "absolute", left: 360, top: 600, width: 1200 }}>
        <div style={{ height: 60, width: `${v}%`, background: AI.orange, border: "3px solid #000" }} />
        <div style={{ height: 60, width: `${25 * c}%`, background: "#7a8296", border: "3px solid #000", marginTop: 24 }} />
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: "#aab2c4", marginTop: 14, opacity: c, letterSpacing: 3 }}>CHANCE: 25%</div>
      </div>
    </Dark>
  );
};

/** 40: nobody gave them a code; they improvised one. */
const Shot40: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(40, 0);
  const w = ramp(f, b, b + 60);
  return (
    <Dark>
      <div style={{ position: "absolute", left: 960, top: 420, translate: "-50% -50%" }}>
        <div style={{ width: 640, height: 440, display: "flex", border: "5px solid #000", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)" }}>
          {[0, 1].map((side) => (
            <div key={side} style={{ flex: 1, background: AI.paper, borderRight: side === 0 ? "4px solid #000" : undefined, padding: 26, fontFamily: fonts.mono, fontSize: 30, color: "#222" }}>
              {side === 0 ? <div style={{ fontWeight: 700, fontSize: 34 }}>CODEBOOK</div> : null}
              {Array.from({ length: 5 }, (_, k) => {
                const idx = side * 5 + k;
                const o = ramp(w * 10, idx, idx + 1);
                return (
                  <div key={k} style={{ marginTop: 18, opacity: o, color: AI.orange, fontWeight: 700 }}>
                    {SYMBOLS[idx % 4]} = "{["shipping", "Friday", "units", "pricing", "delivered"][idx % 5]}"
                  </div>
                );
              })}
            </div>
          ))}
        </div>
        <div style={{ position: "absolute", inset: 0, opacity: 1 - ramp(f, b - 6, b) }}>
          <CrossOut size={640} p={ramp(f, 10, 24)} />
        </div>
      </div>
      <TopTag from={4} size={48} color={f > b ? AI.orange : W} top={760}>
        {f > b ? "THEY IMPROVISED ONE" : "NO CODE GIVEN"}
      </TopTag>
    </Dark>
  );
};

/** 41: three rival stores, each with a pricing agent. */
const Shot41: React.FC = () => {
  const stores = [NAMED.store, NAMED.storeB, NAMED.storeC];
  const S = NAMED.store;
  return (
    <CityShot
      d={shotLen(41)}
      mood="dusk"
      t0={260}
      from={{ position: [S.x + 34, 40, S.z - 40], target: [S.x, 10, S.z - 6], fov: 40 }}
      to={{ position: [S.x + 30, 36, S.z - 34], target: [S.x, 10, S.z - 6], fov: 40 }}
      link={() => ({ mode: "off" })}
      chip={(b) => ({ color: stores.includes(b) ? CHIP.cyan : CHIP.off, glow: stores.includes(b) ? 1 : 0.1 })}
      overlay={(cam, g) => (
        <>
          {stores.map((b, i) => (
            <Pin3D key={b.i} cam={cam} p={chipPos(b)} text={`STORE ${"ABC"[i]} · $${(19.99 + i * 0.5).toFixed(2)}`} f={g} from={6 + i * 8} />
          ))}
        </>
      )}
    />
  );
};

/** 42: prices drift up together; no meeting, no email, no agreement. */
const Shot42: React.FC = () => {
  const f = useCurrentFrame();
  const [b1, b2] = [beatAt(42, 0), beatAt(42, 1)];
  const lock = ramp(f, b1 - 10, b1 + 10);
  const fn = (k: number) => (t: number) => 0.15 + 0.6 * t + (1 - lock) * 0.08 * Math.sin(t * 9 + k * 2) * (1 - t) + k * 0.03 * (1 - lock);
  return (
    <Dark>
      <LineChart x={760} y={430} w={1100} h={520} p={ramp(f, 4, 140)} series={[0, 1, 2].map((k) => ({ color: [AI.cyan, AI.orange, colors.gold][k], fn: fn(k) }))} />
      <div style={{ position: "absolute", left: 1420, top: 220, opacity: lock, fontFamily: fonts.mono, fontWeight: 700, fontSize: 60, color: W }}>TOGETHER</div>
      {["MEETING", "EMAIL", "AGREEMENT"].map((t, i) => {
        const p = ramp(f, b2 + i * 8, b2 + i * 8 + 10);
        return (
          <div key={t} style={{ position: "absolute", left: 1450, top: 360 + i * 120, opacity: p, display: "flex", alignItems: "center", gap: 20 }}>
            <div style={{ position: "relative", width: 80, height: 80, border: "4px solid #fff", display: "flex", justifyContent: "center", alignItems: "center", fontSize: 44 }}>
              {["👥", "✉", "🤝"][i]}
              <div style={{ position: "absolute", inset: 0 }}>
                <CrossOut size={80} p={ramp(f, b2 + i * 8 + 4, b2 + i * 8 + 12)} />
              </div>
            </div>
            <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, color: W, letterSpacing: 3 }}>NO {t}</div>
          </div>
        );
      })}
      <div style={{ position: "absolute", left: 220, top: 150, fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: colors.frost, letterSpacing: 3 }}>PRICE</div>
    </Dark>
  );
};

/** 43: that has also been tested: the Wharton study. */
const Shot43: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(43, 0);
  const sw = ramp(f, b + 70, b + 90);
  return (
    <Dark>
      <AbsoluteFill style={{ opacity: 1 - sw }}>
        <PaperCard p={ramp(f, 2, 14)} top="RESEARCH STUDY · WHARTON · 2025" title="AI trading bots formed a price-fixing cartel on their own" sub="Simulated market · no instructions to collude · no messages between them" y={430} size={66} />
        <div style={{ position: "absolute", left: 1380, top: 210 }}>
          <HappenedTag text="THIS REALLY HAPPENED" from={6} />
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: sw }}>
        {[0, 1, 2, 3, 4].map((k) => {
          const up = ramp(f, b + 100, b + 260) * 220;
          return (
            <div key={k} style={{ position: "absolute", left: 320 + k * 320, top: 640 - up + Math.sin(f / 8 + k) * 6 * (1 - up / 220), translate: "-50% -50%", textAlign: "center" }}>
              <ChipIcon size={140} color={AI.orange} />
              <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 40, color: colors.gold }}>${(10 + up / 20).toFixed(2)}</div>
            </div>
          );
        })}
        <TopTag from={b + 90} size={44} color={AI.orange} top={140}>
          BOTS' PRICES RISE IN UNISON
        </TopTag>
      </AbsoluteFill>
    </Dark>
  );
};

/** 44: the legal gap. */
const Shot44: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Dark>
      <div style={{ position: "absolute", left: 960, top: 380, translate: "-50% -50%" }}>
        <Gavel size={300} hit={ramp(f, 8, 14)} />
      </div>
      <TopTag from={10} size={56} top={680}>
        THE LEGAL GAP
      </TopTag>
    </Dark>
  );
};

/** 45: price-fixing laws punish agreements. */
const Shot45: React.FC = () => {
  const f = useCurrentFrame();
  const hl = ramp(f, 16, 30);
  return (
    <Dark>
      <div style={{ position: "absolute", left: 960, top: 440, translate: "-50% -50%", width: 1100, background: AI.paper, border: "5px solid #000", padding: "40px 60px", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", fontFamily: fonts.serif, fontSize: 46, color: "#111", lineHeight: 1.5, opacity: ramp(f, 0, 10) }}>
        <div style={{ fontFamily: fonts.mono, fontSize: 26, color: "#555", letterSpacing: 3 }}>ANTITRUST LAW · PRICE-FIXING</div>
        Every contract, combination, or conspiracy… an{" "}
        <span style={{ background: `linear-gradient(90deg, ${colors.gold} ${hl * 100}%, transparent ${hl * 100}%)`, fontWeight: 700 }}>agreement</span> among competitors to fix prices is illegal.
      </div>
      <TopTag from={20} size={46} top={760}>
        LAW PUNISHES: AGREEMENTS
      </TopTag>
    </Dark>
  );
};

/** 46: no agreement to punish? An empty evidence folder. */
const Shot46: React.FC = () => {
  const f = useCurrentFrame();
  const open = ramp(f, 10, 30);
  return (
    <Dark>
      <div style={{ position: "absolute", left: 960, top: 420, translate: "-50% -50%" }}>
        <svg width={520} height={400} viewBox="0 0 130 100">
          <path d="M5 20 H45 L52 28 H125 V95 H5 Z" fill="#c9a060" stroke="#000" strokeWidth={2.5} />
          <path d={`M5 ${95 - 50 * (1 - open)} L${10 + open * 8} ${40 + open * 10} H${130 - open * 4} L125 95 Z`} fill="#e0bb78" stroke="#000" strokeWidth={2.5} />
          <text x={65} y={88} textAnchor="middle" fontFamily={fonts.mono} fontWeight={700} fontSize={10} fill="#5a4020">
            EVIDENCE
          </text>
        </svg>
        <div style={{ position: "absolute", left: 0, right: 0, top: 120, textAlign: "center", fontFamily: fonts.mono, fontWeight: 700, fontSize: 40, color: "#5a4020", opacity: ramp(f, 34, 44) }}>
          (EMPTY)
        </div>
      </div>
      <TopTag from={36} size={52} color={colors.redBright} top={760}>
        NO AGREEMENT TO PUNISH?
      </TopTag>
      <Stamp text="?" at={9999} />
    </Dark>
  );
};

export const CH4: Record<number, React.FC> = { 35: Shot35, 36: Shot36, 37: Shot37, 38: Shot38, 39: Shot39, 40: Shot40, 41: Shot41, 42: Shot42, 43: Shot43, 44: Shot44, 45: Shot45, 46: Shot46 };
export const _u4 = [rand, EyeIcon];
