import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { rand } from "../../gimli/three/toon";
import { AI, CircuitBg, EyeIcon, PacketStream } from "../icons";
import { colors, fonts } from "../theme";
import { Building, CAM, CHIP, chipPos, CityShot, LINKS, NAMED } from "../three/City";
import { BigStat } from "../ui";
import { Pin3D } from "./Chapter2";
import { beatAt, ramp, shotLen, TopTag } from "./common";
import { ChapterOpen, Dark, LineChart, Panel, Toggle } from "./kit";

const W = AI.white;

/** 29: MONTH ZERO; a platform adds latent mode; the toggle flips on. */
const Shot29: React.FC = () => {
  const f = useCurrentFrame();
  const [b1, b2] = [beatAt(29, 0), beatAt(29, 1)];
  const on = ramp(f, b2, b2 + 10);
  return (
    <ChapterOpen title="MONTH ZERO" sub="THE SWITCH" until={b1}>
      <Dark>
        <Panel title="AgentHub · Business settings" y={430} h={560}>
          <div style={{ position: "absolute", left: 60, top: 50, fontFamily: fonts.mono, fontSize: 34, color: "#55607a" }}>Agent-to-agent messaging</div>
          <div style={{ position: "absolute", left: 60, top: 120, display: "flex", alignItems: "center", gap: 30 }}>
            <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 64, color: "#0c0f18" }}>Latent mode</div>
            <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 28, color: "#fff", background: AI.orange, padding: "4px 14px", borderRadius: 6 }}>NEW</div>
          </div>
          <div style={{ position: "absolute", left: 60, top: 230, fontFamily: fonts.mono, fontSize: 30, color: "#333", lineHeight: 1.5 }}>
            Agents exchange internal states directly.
            <br />
            ~4× faster · a fraction of the cost.
            <br />
            <span style={{ color: "#8a93a6" }}>Message content is not stored as text.</span>
          </div>
          <div style={{ position: "absolute", right: 70, top: 110 }}>
            <Toggle on={on} />
          </div>
          <div style={{ position: "absolute", right: 70, top: 250, fontFamily: fonts.mono, fontWeight: 700, fontSize: 34, color: on > 0.5 ? AI.orange : "#8a93a6" }}>{on > 0.5 ? "ON" : "OFF"}</div>
        </Panel>
        {f > b2 ? (
          <TopTag from={b2 + 8} size={44} color={AI.orange} top={780}>
            AGENT-TO-AGENT, NO TEXT
          </TopTag>
        ) : null}
      </Dark>
    </ChapterOpen>
  );
};

/** 30: 4× faster, fraction of the cost. */
const Shot30: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Dark>
      <div style={{ position: "absolute", left: 560, top: 420, translate: "-50% -50%", textAlign: "center", opacity: ramp(f, 2, 12) }}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 200, color: AI.orange }}>4×</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 46, color: W, letterSpacing: 4 }}>FASTER</div>
      </div>
      <div style={{ position: "absolute", left: 1360, top: 420, translate: "-50% -50%", textAlign: "center", opacity: ramp(f, 30, 40) }}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 200, color: AI.green }}>$↓</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 46, color: W, letterSpacing: 4 }}>FRACTION OF THE COST</div>
      </div>
    </Dark>
  );
};

/** Links within `r` of a switched building go orange, by switch time. */
const switchLinks = (f: number, sw: [Building, number][]) => (l: (typeof LINKS)[number]) => {
  let best = 0;
  for (const [b, at] of sw) {
    const d = Math.min(Math.hypot(l.a.x - b.x, l.a.z - b.z), Math.hypot(l.b.x - b.x, l.b.z - b.z));
    const p = ramp(f, at + d * 0.9, at + d * 0.9 + 8);
    best = Math.max(best, p);
  }
  return { mode: best > 0.5 ? ("orange" as const) : ("white" as const) };
};

/** 31: the banks, logistics, insurers switch. */
const Shot31: React.FC = () => {
  const f = useCurrentFrame();
  const [b1, b2] = [beatAt(31, 0), beatAt(31, 1)];
  const sw: [Building, number][] = [
    [NAMED.bank, 4],
    [NAMED.logistics, b1],
    [NAMED.insurer, b2],
  ];
  const all = ramp(f, b2 + 10, b2 + 40);
  return (
    <CityShot
      d={shotLen(31)}
      mood="dusk"
      t0={150}
      from={{ position: [60, 70, 80], target: [0, 6, 0], fov: 40 }}
      to={{ position: [70, 82, 92], target: [0, 4, 0], fov: 40 }}
      link={(l) => {
        const s = switchLinks(f, sw)(l);
        return rand(l.k + 3) < all * 0.8 ? { mode: "orange" } : s;
      }}
      chip={(b) => {
        const d = Math.min(...sw.map(([s, at]) => (f > at ? Math.hypot(b.x - s.x, b.z - s.z) - (f - at) * 1.1 : 999)));
        return { color: d < 0 || rand(b.i + 1) < all * 0.8 ? CHIP.orange : CHIP.cyan, glow: 1 };
      }}
      overlay={(cam, g) => (
        <>
          <Pin3D cam={cam} p={chipPos(NAMED.bank)} text="BANKS ✓" f={g} from={6} color={AI.orange} />
          <Pin3D cam={cam} p={chipPos(NAMED.logistics)} text="LOGISTICS ✓" f={g} from={b1 + 4} color={AI.orange} />
          <Pin3D cam={cam} p={chipPos(NAMED.insurer)} text="INSURERS ✓" f={g} from={b2 + 4} color={AI.orange} />
        </>
      )}
    />
  );
};

/** 32: the earnings call slide; costs down, speed up. */
const Shot32: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(32, 0);
  return (
    <Dark>
      <Panel title="Q3 EARNINGS CALL · slide 4 of 31" y={420} h={600} w={1300}>
        <div style={{ position: "absolute", left: 50, top: 30, fontFamily: fonts.serif, fontWeight: 700, fontSize: 56, color: "#0c0f18" }}>AI agent efficiency</div>
        <LineChart dark={false} x={640} y={330} w={1100} h={380} p={ramp(f, 6, 60)} series={[{ color: AI.green, fn: (t) => 0.1 + 0.85 * t * t }]} />
        <div style={{ position: "absolute", right: 60, top: 40, display: "flex", gap: 30, opacity: ramp(f, b, b + 10) }}>
          <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 48, color: AI.green }}>COSTS ↓</div>
          <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 48, color: AI.orange }}>SPEED ↑</div>
        </div>
      </Panel>
    </Dark>
  );
};

/** 33: the monitoring dashboard stays green; it only counts what it can read. */
const Shot33: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(33, 1);
  const z = ramp(f, b, b + 24);
  const t = f / 30;
  return (
    <Dark>
      <div style={{ position: "absolute", inset: 0, scale: String(1 + z * 0.9), transformOrigin: "30% 40%" }}>
        <Panel title="Agent monitoring · all regions" y={420} h={580} w={1300}>
          {Array.from({ length: 8 }, (_, i) => (
            <div key={i} style={{ position: "absolute", left: 50 + (i % 4) * 300, top: 40 + Math.floor(i / 4) * 220, width: 270, height: 190, background: "#dff5e6", border: `4px solid ${AI.green}`, borderRadius: 10, padding: 16 }}>
              <div style={{ fontFamily: fonts.mono, fontSize: 24, color: "#2a5a3a" }}>REGION {i + 1}</div>
              <div style={{ fontFamily: fonts.mono, fontWeight: 700, fontSize: 42, color: "#1d8a45", marginTop: 14 }}>● OK</div>
              <div style={{ fontFamily: fonts.mono, fontSize: 22, color: "#2a5a3a", marginTop: 10 }}>text msgs: {Math.max(0, 140 - Math.floor(f * 0.8) - i * 9)}</div>
            </div>
          ))}
        </Panel>
      </div>
      {z > 0 ? (
        <AbsoluteFill style={{ opacity: z }}>
          <div style={{ position: "absolute", left: 300, top: 300 }}>
            <EyeIcon size={180} scan={f / 40} />
          </div>
          <PacketStream x1={-100} y1={760} x2={2020} y2={700} mode="orange" t={t} n={14} lift={40} size={1.3} />
          <PacketStream x1={-100} y1={560} x2={700} y2={430} mode="white" t={t} n={1} lift={30} />
          <TopTag from={b + 10} size={44} color={AI.orange} top={160}>
            CHECKING ONLY WHAT THEY CAN READ
          </TopTag>
        </AbsoluteFill>
      ) : (
        <TopTag from={8} size={46} color={AI.green} top={790}>
          ALL SYSTEMS NORMAL
        </TopTag>
      )}
    </Dark>
  );
};

/** 34 (music only): the city at night, orange links pulsing quietly. */
const Shot34: React.FC = () => (
  <CityShot d={shotLen(34)} mood="night" t0={200} from={CAM.higher} to={{ position: [84, 112, 120], target: [0, 0, 0], fov: 40 }} link={() => ({ mode: "orange", speed: 0.6 })} chip={() => ({ color: CHIP.orange, glow: 0.9 })} />
);

export const CH3: Record<number, React.FC> = { 29: Shot29, 30: Shot30, 31: Shot31, 32: Shot32, 33: Shot33, 34: Shot34 };
export const _u3 = [BigStat, CircuitBg, colors];
