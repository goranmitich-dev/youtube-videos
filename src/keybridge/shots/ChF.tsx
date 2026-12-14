import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { toScreen } from "../../gimli/three/World";
import { ParchmentCard } from "../../grid/ui";
import { camAt, HarborScene } from "../three/Harbor";
import { colors, fonts } from "../theme";
import { at, beatAt, ramp, shotLen, TopTag } from "./common";
import {
  CarIcon,
  DataTag,
  Draw,
  FuelDiagram,
  laneY,
  Navy,
  NoSign,
  PinLabel,
  PoliceIcon,
  ShipSide,
  Stamp,
  Svg,
  T,
  TerminalBlock,
  Timer,
  TopDown,
  TruckIcon,
  tx,
  USBridges,
  Waves,
  type Live,
} from "./kb";

/*
 * Group F: shots 132–159. "The grandfather-clause syndrome" (diagnosis form, five symptoms, summary),
 * "What changed" (salvage photo, settlements, court, new bridge, NTSB, 68 bridges) and "End".
 */

const OUT = "#14161c";
const INK = "#e9f1fb";
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const mono = { fontFamily: fonts.mono, fontWeight: 600 } as const;
const serif = { fontFamily: fonts.serif, fontWeight: 700 } as const;

// =====================================================================
// Symptom header: a big number tag opens each symptom, then shrinks to a parchment strip with five progress dots.
// =====================================================================

const SYMPTOMS = ["THE LOAD CHANGED, THE DESIGN DIDN'T", "THE RULE ONLY LOOKS FORWARD", "THE TEMPORARY FIX BECAME THE SETUP", "NOBODY CHECKS THE TINY STUFF", "THE WARNING REACHED THE CARS, NOT THE PEOPLE"];

/** `open`: local frame where the number tag turns into the strip (tag shots). Without it the strip is simply there (continuing shots). */
const Symptom: React.FC<{ n: number; open?: number }> = ({ n, open }) => {
  const f = useCurrentFrame();
  const tagIn = open === undefined ? 0 : ramp(f, 0, 10);
  const tagOut = open === undefined ? 1 : ramp(f, open - 4, open + 10);
  const strip = open === undefined ? 1 : ramp(f, open, open + 14);
  const tag = tagIn * (1 - tagOut);
  return (
    <>
      {tag > 0.001 ? (
        <div style={{ position: "absolute", left: 960, top: 470, translate: "-50% -50%", opacity: tag, scale: String(0.85 + 0.15 * tagIn - 0.25 * tagOut), display: "flex", flexDirection: "column", alignItems: "center" }}>
          <div style={{ ...mono, fontSize: 40, letterSpacing: 12, color: colors.gold, marginBottom: 18 }}>SYMPTOM</div>
          <div style={{ width: 300, height: 300, borderRadius: 150, background: colors.parchment, border: `8px solid ${colors.redBright}`, boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", display: "flex", alignItems: "center", justifyContent: "center", ...serif, fontSize: 230, color: colors.redBright, lineHeight: 1 }}>{n}</div>
        </div>
      ) : null}
      <div style={{ position: "absolute", left: 960, top: 140, translate: `-50% ${-50 + (1 - strip) * -30}%`, opacity: strip, background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", padding: "14px 44px", whiteSpace: "nowrap", ...serif, fontSize: 54, color: colors.ink }}>
        <span style={{ color: colors.redBright }}>{n}.</span> {SYMPTOMS[n - 1]}
      </div>
      <div style={{ position: "absolute", left: 960, top: 222, translate: "-50% 0", display: "flex", gap: 18, opacity: strip }}>
        {SYMPTOMS.map((_, i) => (
          <div key={i} style={{ width: 18, height: 18, borderRadius: 9, background: i < n ? colors.gold : "rgba(255,255,255,0.25)" }} />
        ))}
      </div>
    </>
  );
};

/** Parchment label at a screen point (centered). */
const Note: React.FC<{ x: number; y: number; text: React.ReactNode; p: number; size?: number; color?: string; bg?: string }> = ({ x, y, text, p, size = 36, color = colors.ink, bg = colors.parchment }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: `-50% ${-50 + (1 - p) * 20}%`, opacity: p, background: bg, border: `2px solid ${OUT}`, boxShadow: "8px 9px 0 rgba(0,0,0,0.4)", padding: "8px 22px", ...mono, fontSize: size, letterSpacing: 3, color, whiteSpace: "nowrap" }}>{text}</div>
);

// =====================================================================
// 132: the diagnosis form
// =====================================================================

const Shot132: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(132, 0);
  const b2 = beatAt(132, 1);
  const p = ramp(f, 0, 14);
  const write = ramp(f, b1 + 2, b1 + 32);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: p }}>
        <div style={{ position: "absolute", left: 960, top: 470, width: 1300, translate: `-50% ${-50 + (1 - p) * 4}%`, rotate: "-0.8deg", background: colors.parchment, color: colors.ink, padding: "30px 56px 36px", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", border: "2px solid #b8ab84" }}>
          <div style={{ position: "relative", ...serif, fontSize: 60, lineHeight: 1.1, display: "inline-block" }}>
            PROJECT POST-MORTEM
            <div style={{ position: "absolute", left: 0, bottom: -8, height: 7, width: `${ramp(f, 6, 26) * 100}%`, background: colors.redBright, borderRadius: 4 }} />
          </div>
          <div style={{ display: "flex", alignItems: "baseline", gap: 24, borderBottom: "2px solid rgba(26,26,26,0.35)", padding: "22px 0 10px", opacity: ramp(f, at(132, "S151:diagnosis") - 4, at(132, "S151:diagnosis") + 8) }}>
            <div style={{ ...mono, fontSize: 28, letterSpacing: 3, color: "#5a4a30", width: 260, flexShrink: 0 }}>DIAGNOSIS</div>
            <div style={{ ...serif, fontStyle: "italic", fontSize: 54, color: colors.redBright, whiteSpace: "nowrap", overflow: "hidden", clipPath: `inset(0 ${(1 - write) * 100}% 0 0)`, minHeight: 64 }}>Grandfather-clause syndrome</div>
          </div>
          <div style={{ ...mono, fontSize: 26, letterSpacing: 3, color: "#5a4a30", marginTop: 18, opacity: ramp(f, b2 - 6, b2 + 6) }}>
            SYMPTOMS <span style={{ color: colors.redBright }}>(5)</span>
          </div>
          {[1, 2, 3, 4, 5].map((i) => {
            const q = ramp(f, b2 - 10 + i * 3, b2 + 2 + i * 3);
            return (
              <div key={i} style={{ display: "flex", alignItems: "flex-end", gap: 20, height: 54, opacity: q }}>
                <div style={{ ...mono, fontSize: 32, color: colors.ink, width: 50 }}>{i}.</div>
                <div style={{ flex: 1, height: 2, background: "rgba(26,26,26,0.45)", marginBottom: 10, transformOrigin: "left", scale: `${q} 1` }} />
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </Navy>
  );
};

// =====================================================================
// Symptom 1: the load changed, the design didn't (133–136)
// =====================================================================

const Shot133: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(133, 0);
  const x0 = 440;
  const x1 = 1480;
  const yb = 800;
  const load = ramp(f, at(133, "S155:load"), at(133, "S155:load") + 40);
  const design = ramp(f, at(133, "S155:design"), at(133, "S155:design") + 26);
  const axes = ramp(f, b + 2, b + 16);
  return (
    <Navy>
      <Svg>
        <g opacity={axes}>
          <line x1={x0} y1={yb} x2={x1 + 40} y2={yb} stroke={INK} strokeWidth={3} opacity={0.6} />
          <line x1={x0} y1={yb} x2={x0} y2={340} stroke={INK} strokeWidth={3} opacity={0.6} />
          <T x={x0} y={yb + 44} size={28} opacity={0.8}>
            1977
          </T>
          <T x={x1} y={yb + 44} size={28} opacity={0.8}>
            2024
          </T>
        </g>
        <Draw d={`M ${x0} 700 L ${x1} 700`} p={design} color={INK} w={8} />
        <Draw d={`M ${x0} 700 C ${x0 + 400} 690 ${x0 + 650} 560 ${x1} 380`} p={load} color={colors.redBright} w={10} />
        <T x={x1 + 30} y={392} size={34} anchor="start" color="#ff8a7a" opacity={ramp(f, at(133, "S155:changed"), at(133, "S155:changed") + 10)}>
          LOAD
        </T>
        <T x={x1 + 30} y={712} size={34} anchor="start" opacity={ramp(f, at(133, "S155:design") + 14, at(133, "S155:design") + 24)}>
          DESIGN
        </T>
      </Svg>
      <Symptom n={1} open={b} />
    </Navy>
  );
};

const SMALL_SHIP = { x: 960, y: 760, len: 290 };
const SMALL_SHIP_2 = { x: 390, y: 760, len: 320 };

const Shot134: React.FC = () => {
  const f = useCurrentFrame();
  const ship = ramp(f, at(134, "S156:ships") - 6, at(134, "S156:ships") + 10);
  return (
    <Navy>
      <Svg>
        <OldTrussIcon cx={960} cy={628} s={1.1} p={0.6 * ramp(f, 0, 16)} />
        <g transform={`translate(0 ${(1 - ship) * 30})`}>
          <ShipSide x={SMALL_SHIP.x} y={SMALL_SHIP.y} len={SMALL_SHIP.len} kind="1970s" p={ship} label="2–3K" />
        </g>
        <line x1={300} y1={SMALL_SHIP.y + 2} x2={1620} y2={SMALL_SHIP.y + 2} stroke={INK} strokeWidth={3} strokeDasharray="24 16" opacity={0.35} />
      </Svg>
      <Note x={960} y={380} text="BUILT FOR 2–3K CONTAINERS" p={ramp(f, at(134, "S156:two") - 4, at(134, "S156:two") + 10)} size={44} />
      <Symptom n={1} />
    </Navy>
  );
};

const Coin: React.FC<{ x: number; y: number; p: number }> = ({ x, y, p }) => (
  <g opacity={p} transform={`translate(${x} ${y - (1 - p) * 30}) scale(${0.7 + 0.3 * p})`}>
    <circle r={34} fill={colors.gold} stroke={OUT} strokeWidth={4} />
    <circle r={25} fill="none" stroke={OUT} strokeWidth={2} opacity={0.5} />
    <T x={0} y={13} size={38} color={OUT}>
      $
    </T>
  </g>
);

const Shot135: React.FC = () => {
  const f = useCurrentFrame();
  const move = ramp(f, 0, 30);
  const sx = interpolate(move, [0, 1], [SMALL_SHIP.x, SMALL_SHIP_2.x]);
  const sl = interpolate(move, [0, 1], [SMALL_SHIP.len, SMALL_SHIP_2.len]);
  const money = at(135, "S157:money");
  const ships = at(135, "S157:ships");
  const big = ramp(f, ships - 10, ships + 18);
  const bx = interpolate(big, [0, 1], [2300, 1220]);
  return (
    <Navy>
      <Svg>
        <OldTrussIcon cx={960} cy={628} s={1.1} p={0.6 * (1 - ramp(f, 0, 20))} />
        <line x1={120} y1={762} x2={1800} y2={762} stroke={INK} strokeWidth={3} strokeDasharray="24 16" opacity={0.35} />
        <ShipSide x={sx} y={SMALL_SHIP.y} len={sl} kind="1970s" label="2–3K" />
        <ShipSide x={bx} y={760} len={1080} kind="dali" label="~10K" p={0.3 + 0.7 * big} />
        {[1060, 1220, 1380].map((x, i) => (
          <Coin key={x} x={x} y={450} p={ramp(f, money + i * 5, money + i * 5 + 10)} />
        ))}
      </Svg>
      <Note x={1220} y={350} text="PORT BROUGHT IN ~10K" p={ramp(f, at(135, "S157:ten") - 4, at(135, "S157:ten") + 10)} size={40} />
      <Note x={390} y={560} text="DESIGN SHIP (1977)" p={ramp(f, 10, 24)} size={30} bg="rgba(220,211,184,0.9)" />
      <Symptom n={1} />
    </Navy>
  );
};

const Folder: React.FC<{ x: number; y: number; title: string; sub: string; p: number }> = ({ x, y, title, sub, p }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: `-50% ${-50 + (1 - p) * 10}%`, opacity: p, width: 560 }}>
    <div style={{ width: 200, height: 40, background: "#c9b67e", border: `3px solid ${OUT}`, borderBottom: "none", borderRadius: "10px 10px 0 0" }} />
    <div style={{ background: "#e2cf94", border: `3px solid ${OUT}`, boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", padding: "40px 30px", textAlign: "center" }}>
      <div style={{ ...mono, fontSize: 24, letterSpacing: 4, color: "#5a4a30" }}>PROJECT</div>
      <div style={{ ...serif, fontSize: 52, color: colors.ink, marginTop: 6 }}>{title}</div>
      <div style={{ ...mono, fontSize: 26, letterSpacing: 2, color: "#5a4a30", marginTop: 12 }}>{sub}</div>
    </div>
  </div>
);

const Shot136: React.FC = () => {
  const f = useCurrentFrame();
  const line = ramp(f, 12, 34);
  return (
    <Navy>
      <Folder x={520} y={520} title="THE BRIDGE" sub="1977 · FOR 2–3K SHIPS" p={ramp(f, 0, 12)} />
      <Folder x={1400} y={520} title="THE PORT" sub="BIGGER SHIPS · ~10K" p={ramp(f, 4, 16)} />
      <Svg>
        <Draw d="M 810 540 L 920 540" p={line} color={INK} w={5} />
        <Draw d="M 1110 540 L 1000 540" p={line} color={INK} w={5} />
        <g opacity={ramp(f, 30, 38)}>
          <T x={960} y={556} size={56} color="#ff8a7a">
            ?
          </T>
        </g>
      </Svg>
      <Note x={960} y={790} text="NOBODY CONNECTED THEM" p={ramp(f, at(136, "S158:connected") - 4, at(136, "S158:connected") + 8)} size={44} color={colors.white} bg="rgba(0,0,0,0.8)" />
      <Symptom n={1} />
    </Navy>
  );
};

// =====================================================================
// Symptom 2: the rule only looks forward (137–141)
// =====================================================================

const Shot137: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(137, 0);
  const page = ramp(f, b, b + 14);
  const arrow = ramp(f, at(137, "S160:only"), at(137, "S160:forward") + 10);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 560, width: 1200, height: 470, translate: `-50% ${-50 + (1 - page) * 6}%`, rotate: "0.6deg", opacity: page, background: "#efe8d2", border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "30px 50px" }}>
        <div style={{ ...serif, fontSize: 50, color: colors.ink, borderBottom: "3px solid #1a1a1a", paddingBottom: 8 }}>SHIP-COLLISION DESIGN RULE · 1991</div>
        <div style={{ ...mono, fontSize: 26, color: "#5a4a30", letterSpacing: 2, marginTop: 16 }}>APPLIES TO: NEW BRIDGES</div>
      </div>
      <Svg opacity={page}>
        <line x1={420} y1={650} x2={1500} y2={650} stroke={OUT} strokeWidth={3} opacity={0.4} />
        <line x1={760} y1={610} x2={760} y2={690} stroke={OUT} strokeWidth={5} />
        <T x={760} y={730} size={30} color={OUT}>
          1991
        </T>
        <T x={560} y={630} size={26} color="#8a7f62">
          EXISTING
        </T>
        <T x={560} y={662} size={26} color="#8a7f62">
          BRIDGES
        </T>
        <Draw d="M 770 600 L 1440 600" p={arrow} color={colors.redBright} w={18} />
        <path d="M 1490 600 L 1430 566 L 1430 634 Z" fill={colors.redBright} opacity={ramp(f, at(137, "S160:forward") + 4, at(137, "S160:forward") + 10)} />
        <T x={1110} y={570} size={30} color={colors.redBright} opacity={arrow}>
          NEW BRIDGES →
        </T>
      </Svg>
      <Symptom n={2} open={b} />
    </Navy>
  );
};

/** Line drawing of a modern cable-stayed bridge with protection islands. */
const NewBridgeIcon: React.FC<{ cx: number; cy: number; s?: number; p?: number; color?: string }> = ({ cx, cy, s = 1, p = 1, color = INK }) => {
  const k = (v: number) => v * s;
  const cables: string[] = [];
  for (const t of [-1, 1]) for (let i = 1; i <= 5; i++) for (const d of [-1, 1]) cables.push(`M ${cx + k(t * 150)} ${cy - k(150 - i * 12)} L ${cx + k(t * 150 + d * i * 28)} ${cy}`);
  return (
    <g opacity={p} fill="none" stroke={color} strokeLinecap="round">
      <line x1={cx - k(330)} y1={cy} x2={cx + k(330)} y2={cy} strokeWidth={6} />
      {[-150, 150].map((x) => (
        <g key={x}>
          <line x1={cx + k(x)} y1={cy - k(170)} x2={cx + k(x)} y2={cy + k(120)} strokeWidth={8} />
          <ellipse cx={cx + k(x)} cy={cy + k(120)} rx={k(56)} ry={k(14)} strokeWidth={4} fill="rgba(233,241,251,0.08)" />
        </g>
      ))}
      <path d={cables.join(" ")} strokeWidth={2} opacity={0.8} />
      <line x1={cx - k(400)} y1={cy + k(120)} x2={cx + k(400)} y2={cy + k(120)} strokeWidth={3} strokeDasharray="24 16" opacity={0.4} />
    </g>
  );
};

/** Line drawing of an old steel truss bridge (no vehicles). */
const OldTrussIcon: React.FC<{ cx: number; cy: number; s?: number; p?: number; color?: string }> = ({ cx, cy, s = 1, p = 1, color = INK }) => {
  const k = (v: number) => v * s;
  const n = 12;
  let d = `M ${cx - k(300)} ${cy} L ${cx + k(300)} ${cy} `;
  const top = (i: number) => {
    const u = i / n - 0.5;
    return cy - k(40 + 90 * (1 - 4 * u * u));
  };
  for (let i = 0; i <= n; i++) {
    const x = cx - k(300) + (k(600) * i) / n;
    d += `${i === 0 ? "M" : "L"} ${x} ${top(i)} `;
  }
  for (let i = 0; i <= n; i++) {
    const x = cx - k(300) + (k(600) * i) / n;
    d += `M ${x} ${cy} L ${x} ${top(i)} `;
    if (i < n) {
      const x2 = cx - k(300) + (k(600) * (i + 1)) / n;
      d += i % 2 ? `M ${x} ${cy} L ${x2} ${top(i + 1)} ` : `M ${x} ${top(i)} L ${x2} ${cy} `;
    }
  }
  return (
    <g opacity={p} fill="none" stroke={color} strokeLinecap="round" strokeLinejoin="round">
      <path d={d} strokeWidth={3.5} />
      {[-150, 150].map((x) => (
        <rect key={x} x={cx + k(x) - k(12)} y={cy + 4} width={k(24)} height={k(116)} strokeWidth={4} fill="rgba(233,241,251,0.08)" />
      ))}
      <line x1={cx - k(400)} y1={cy + k(120)} x2={cx + k(400)} y2={cy + k(120)} strokeWidth={3} strokeDasharray="24 16" opacity={0.4} />
    </g>
  );
};

const Shield: React.FC<{ x: number; y: number; p: number }> = ({ x, y, p }) => (
  <g opacity={p} transform={`translate(${x} ${y}) scale(${0.7 + 0.3 * p})`}>
    <path d="M 0 -56 L 46 -40 L 46 6 C 46 34 24 52 0 62 C -24 52 -46 34 -46 6 L -46 -40 Z" fill={colors.ok} stroke={OUT} strokeWidth={5} />
    <path d="M -20 2 L -5 18 L 22 -14" fill="none" stroke={OUT} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" />
  </g>
);

const Shot138: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(138, 0);
  const left = ramp(f, 0, 18);
  const right = ramp(f, b, b + 16);
  return (
    <Navy>
      <Svg>
        <NewBridgeIcon cx={520} cy={560} s={0.82} p={left} />
        <Shield x={520} y={350} p={ramp(f, at(138, "S161:survive"), at(138, "S161:survive") + 12)} />
        <OldTrussIcon cx={1400} cy={560} s={0.82} p={right} />
      </Svg>
      <Note x={520} y={760} text="NEW BRIDGES: DESIGNED FOR IT" p={ramp(f, at(138, "S161:survive"), at(138, "S161:survive") + 12)} size={34} />
      <Note x={1400} y={760} text="OLD BRIDGES: GRANDFATHERED" p={right} size={34} />
      <Stamp text="GRANDFATHERED" at={at(138, "S162:grandfathered")} x={1400} y={470} size={52} rot={-8} color={colors.redBright} />
      <Symptom n={2} />
    </Navy>
  );
};

/** The southwest pier and its fender, seen from above. */
const FenderTop: React.FC<{ cx: number; cy: number; p: number; damage?: number; color?: string }> = ({ cx, cy, p, damage = 0, color = colors.gold }) => (
  <g opacity={p}>
    <rect x={cx - 150} y={cy - 95} width={300} height={190} rx={60} fill="rgba(212,162,58,0.08)" stroke={color} strokeWidth={10} />
    {Array.from({ length: 9 }, (_, i) => (
      <line key={i} x1={cx - 100 + i * 25} y1={cy - 95} x2={cx - 100 + i * 25} y2={cy - 82} stroke={color} strokeWidth={4} />
    ))}
    <rect x={cx - 70} y={cy - 38} width={140} height={76} fill="rgba(233,241,251,0.12)" stroke={INK} strokeWidth={4} />
    <T x={cx} y={cy + 10} size={22} opacity={0.8}>
      PIER
    </T>
    {damage > 0 ? <path d={`M ${cx + 150} ${cy - 50} l -18 16 l 14 12 l -20 18 l 16 14 l -18 20`} fill="none" stroke={colors.redBright} strokeWidth={7} strokeLinejoin="round" opacity={damage} /> : null}
  </g>
);

const Shot139: React.FC = () => {
  const f = useCurrentFrame();
  const hit = at(139, "S163:hit");
  const y1980 = at(139, "S163:1980");
  const rebuilt = at(139, "S163:rebuilt");
  const exactly = at(139, "S163:exactly");
  const ship = ramp(f, at(139, "S163:ship") - 4, hit);
  return (
    <Navy>
      <Svg>
        <FenderTop cx={600} cy={520} p={ramp(f, 0, 14)} damage={ramp(f, hit, hit + 6) * (1 - ramp(f, rebuilt, rebuilt + 14))} />
        {/* small 1980 ship bow nudging the fender from the right */}
        <g opacity={ship * (1 - ramp(f, hit + 20, hit + 34))} transform={`translate(${interpolate(ship, [0, 1], [180, 0])} 0)`}>
          <path d="M 762 470 L 1000 470 L 1000 570 L 762 570 Q 742 520 762 470 Z" fill="rgba(212,162,58,0.12)" stroke={INK} strokeWidth={4} strokeDasharray="10 8" />
          <T x={890} y={530} size={26}>
            SHIP
          </T>
        </g>
        <T x={600} y={400} size={24} color={colors.gold} opacity={ramp(f, 4, 18)}>
          FENDER
        </T>
        <FenderTop cx={1320} cy={520} p={ramp(f, rebuilt, rebuilt + 14)} />
        <g opacity={ramp(f, exactly, exactly + 10)}>
          <rect x={920} y={490} width={80} height={12} fill={INK} />
          <rect x={920} y={530} width={80} height={12} fill={INK} />
        </g>
      </Svg>
      <Note x={600} y={690} text="1980: SHIP HITS THE PIER" p={ramp(f, y1980 - 4, y1980 + 10)} size={30} />
      <Note x={1320} y={690} text="FENDER REBUILT" p={ramp(f, rebuilt, rebuilt + 12)} size={30} />
      <Note x={960} y={810} text="1980 · REBUILT AS IT WAS" p={ramp(f, exactly, exactly + 12)} size={44} color={colors.white} bg="rgba(0,0,0,0.8)" />
      <Stamp text="AS IT WAS" at={at(139, "S163:as")} x={1320} y={400} size={40} rot={-6} color={colors.redBright} />
      <Symptom n={2} />
    </Navy>
  );
};

const MarkIcon: React.FC<{ kind: "check" | "cross"; p: number }> = ({ kind, p }) => (
  <svg width={90} height={90} viewBox="-50 -50 100 100" style={{ flexShrink: 0, overflow: "visible" }}>
    {kind === "check" ? (
      <path d="M -34 0 L -10 24 L 36 -30" fill="none" stroke={colors.ok} strokeWidth={14} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
    ) : (
      <g stroke={colors.redBright} strokeWidth={14} strokeLinecap="round">
        <path d="M -30 -30 L 30 30" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - Math.min(1, p * 2)} />
        <path d="M 30 -30 L -30 30" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - Math.max(0, p * 2 - 1)} />
      </g>
    )}
  </svg>
);

const RuleLine: React.FC<{ y: number; text: string; p: number; mark: "check" | "cross"; markP: number; color?: string }> = ({ y, text, p, mark, markP, color = colors.white }) => (
  <div style={{ position: "absolute", left: 960, top: y, translate: `-50% ${-50 + (1 - p) * 20}%`, opacity: p, display: "flex", alignItems: "center", gap: 30, whiteSpace: "nowrap" }}>
    <MarkIcon kind={mark} p={markP} />
    <div style={{ ...serif, fontSize: 78, color, letterSpacing: 2 }}>{text}</div>
  </div>
);

const Shot140: React.FC = () => {
  const f = useCurrentFrame();
  const s = at(140, "S164:sensible");
  return (
    <Navy>
      <RuleLine y={420} text="A SENSIBLE WAY TO WRITE A RULE" p={ramp(f, 0, 14)} mark="check" markP={ramp(f, s, s + 14)} />
      <Symptom n={2} />
    </Navy>
  );
};

const Shot141: React.FC = () => {
  const f = useCurrentFrame();
  const n = at(141, "S165:not");
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: 1 - 0.55 * ramp(f, 0, 12) }}>
        <RuleLine y={420} text="A SENSIBLE WAY TO WRITE A RULE" p={1} mark="check" markP={1} />
      </AbsoluteFill>
      <RuleLine y={600} text="NOT A WAY TO MAKE A BRIDGE STRONGER" p={ramp(f, n - 4, n + 10)} mark="cross" markP={ramp(f, n + 4, n + 20)} color={colors.gold} />
      <Symptom n={2} />
    </Navy>
  );
};

// =====================================================================
// Symptom 3: the temporary fix became the setup (142–144)
// =====================================================================

/** Hanging tag under the flushing pump, in FuelDiagram coordinates; flips (squash) from `a` to `b` with t. */
const PumpTag: React.FC<{ a: string; b: string; t: number; ca: string; cb: string; p: number }> = ({ a, b, t, ca, cb, p }) => {
  const first = t < 0.5;
  const sy = first ? 1 - t * 2 : t * 2 - 1;
  const text = first ? a : b;
  const c = first ? ca : cb;
  const dark = c === colors.parchment || c === colors.gold;
  return (
    <div style={{ position: "absolute", left: 860, top: 780, translate: "-50% -50%", opacity: p, scale: `1 ${Math.max(0.02, sy)}`, background: c, border: `3px solid ${OUT}`, boxShadow: "8px 9px 0 rgba(0,0,0,0.4)", padding: "8px 26px", ...mono, fontSize: 32, letterSpacing: 3, color: dark ? colors.ink : colors.white, whiteSpace: "nowrap", display: "flex", alignItems: "center", gap: 14 }}>
      <div style={{ width: 14, height: 14, borderRadius: 7, border: `3px solid ${dark ? OUT : colors.white}` }} />
      {text}
    </div>
  );
};

const FuelStage: React.FC<{ s: number; dx: number; dy: number; flushing?: Live; flow?: number; frame: number; p?: number; children?: React.ReactNode }> = ({ s, dx, dy, flushing = "on", flow = 1, frame, p = 1, children }) => (
  <AbsoluteFill style={{ opacity: p, transform: `translate(${dx}px, ${dy}px) scale(${s})`, transformOrigin: "960px 540px" }}>
    <FuelDiagram flushing={flushing} supply="off" flow={flow} frame={frame} />
    {children}
  </AbsoluteFill>
);

const SIDE = { s: 0.7, dx: 250, dy: 50 };

const Shot142: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(142, 0);
  const setup = at(142, "S167:setup");
  return (
    <Navy>
      <FuelStage s={0.8} dx={0} dy={60} frame={f} p={ramp(f, b, b + 14)}>
        <PumpTag a="TEMPORARY" b="STANDARD SETUP" t={ramp(f, setup - 6, setup + 8)} ca={colors.orange} cb={colors.parchment} p={ramp(f, at(142, "S167:temporary"), at(142, "S167:temporary") + 10)} />
      </FuelStage>
      <Symptom n={3} open={b} />
    </Navy>
  );
};

const PAGES = ["MONTH 1", "MONTH 2", "MONTH 3", "MONTH 4", "MONTH 5", "MONTH 6", "7+ MONTHS"];

/** Tear-off calendar pad: page k shows `pages[k]`; t is the fractional page index (pages slide up and fade as they turn). */
const CalPad: React.FC<{ x: number; y: number; pages: { top: string; big: string; ring?: number }[]; t: number; p: number }> = ({ x, y, pages, t, p }) => {
  const k = Math.min(pages.length - 1, Math.floor(t));
  const turn = Math.min(1, (t - k) * 1.0);
  const page = (pg: { top: string; big: string; ring?: number }, style: React.CSSProperties) => (
    <div style={{ position: "absolute", inset: 0, background: colors.parchment, border: `3px solid ${OUT}`, ...style }}>
      <div style={{ background: colors.redBright, color: colors.white, ...mono, fontSize: 30, letterSpacing: 4, textAlign: "center", padding: "10px 0" }}>{pg.top}</div>
      <div style={{ ...serif, fontSize: pg.big.length > 3 ? 70 : 150, color: colors.ink, textAlign: "center", marginTop: pg.big.length > 3 ? 70 : 30, lineHeight: 1 }}>{pg.big}</div>
      {pg.ring ? <div style={{ position: "absolute", left: 30, right: 30, top: 80, bottom: 40, border: `7px solid ${colors.redBright}`, borderRadius: "50%", opacity: pg.ring }} /> : null}
    </div>
  );
  const next = pages[Math.min(pages.length - 1, k + 1)];
  return (
    <div style={{ position: "absolute", left: x, top: y, width: 320, height: 320, translate: "-50% -50%", opacity: p, boxShadow: "14px 16px 0 rgba(0,0,0,0.45)" }}>
      {k < pages.length - 1 ? page(next, {}) : null}
      {page(pages[k], { translate: `0 ${-turn * 120}px`, opacity: 1 - turn, rotate: `${-turn * 8}deg` })}
    </div>
  );
};

const Shot143: React.FC = () => {
  const f = useCurrentFrame();
  const start = 16;
  const per = 16;
  const t = Math.max(0, Math.min(PAGES.length - 1, (f - start) / per));
  // each turn eases: integer part + eased fraction
  const k = Math.floor(t);
  const fr = t - k;
  const te = k + Math.min(1, fr * 2.2);
  return (
    <Navy>
      <FuelStage s={SIDE.s} dx={SIDE.dx} dy={SIDE.dy} frame={f}>
        <PumpTag a="STANDARD SETUP" b="STANDARD SETUP" t={0} ca={colors.parchment} cb={colors.parchment} p={1} />
      </FuelStage>
      <CalPad x={330} y={540} pages={PAGES.map((m) => ({ top: m, big: "✓" }))} t={te} p={ramp(f, 0, 12)} />
      <Note x={330} y={780} text="EVERY DAY, FOR MONTHS" p={ramp(f, at(143, "S168:every") - 4, at(143, "S168:every") + 10)} size={30} />
      <Symptom n={3} />
    </Navy>
  );
};

const Shot144: React.FC = () => {
  const f = useCurrentFrame();
  const one = at(144, "S169:one");
  const restart = at(144, "S169:restart");
  const dead = f >= restart + 4;
  const pages = [
    { top: "7+ MONTHS", big: "✓" },
    { top: "MARCH 2024", big: "26", ring: ramp(f, one + 14, one + 26) },
  ];
  return (
    <Navy>
      <FuelStage s={SIDE.s} dx={SIDE.dx} dy={SIDE.dy} frame={f} flushing={dead ? "red" : "on"} flow={dead ? 0 : 1}>
        <PumpTag a="STANDARD SETUP" b="NO AUTO-RESTART" t={ramp(f, restart - 2, restart + 12)} ca={colors.parchment} cb={colors.redBright} p={1} />
      </FuelStage>
      <CalPad x={330} y={540} pages={pages} t={ramp(f, one - 6, one + 8)} p={1} />
      <AbsoluteFill style={{ opacity: 1 - ramp(f, 0, 10) }}>
        <Note x={330} y={780} text="EVERY DAY, FOR MONTHS" p={1} size={30} />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 330, top: 790, translate: `-50% ${-50 + (1 - ramp(f, restart, restart + 12)) * 20}%`, opacity: ramp(f, restart, restart + 12), background: "rgba(0,0,0,0.82)", border: `2px solid ${colors.redBright}`, padding: "8px 22px", ...mono, fontSize: 28, letterSpacing: 3, color: "#ff8a7a", textAlign: "center", lineHeight: 1.3 }}>
        UNTIL IT HAD TO
        <br />
        RESTART ITSELF
      </div>
      <Symptom n={3} />
    </Navy>
  );
};

// =====================================================================
// Symptom 4: nobody checks the tiny stuff (145–146)
// =====================================================================

const TB_FRAME = { s: 0.82, dy: 40 };

const Shot145: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(145, 0);
  return (
    <Navy>
      <AbsoluteFill style={{ transform: `translate(0px, ${TB_FRAME.dy}px) scale(${TB_FRAME.s})`, transformOrigin: "960px 540px" }}>
        <TerminalBlock p={ramp(f, b, b + 14)} gap={ramp(f, b + 30, b + 44)} />
      </AbsoluteFill>
      <Symptom n={4} open={b} />
    </Navy>
  );
};

const Shot146: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(146, 0);
  const z = ramp(f, 0, 40);
  const s = interpolate(z, [0, 1], [TB_FRAME.s, 0.95]);
  const dy = TB_FRAME.dy;
  const ox = 960;
  const mm = at(146, "S172:millimeters");
  const nine = at(146, "S172:nine");
  const th = ramp(f, b, b + 16);
  const labels = 1 - th;
  return (
    <Navy>
      <AbsoluteFill style={{ transform: `translate(0px, ${dy}px) scale(${s})`, transformOrigin: `${ox}px 540px` }}>
        <TerminalBlock gap={1} ruler={ramp(f, mm - 6, mm + 8)} thermal={th} />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: labels }}>
        <Svg>
          <line x1={860} y1={710} x2={1100} y2={640} stroke={colors.parchment} strokeWidth={4} opacity={ramp(f, mm, mm + 10)} />
        </Svg>
        <Note x={760} y={720} text="A FEW MM" p={ramp(f, mm, mm + 10)} size={40} />
        <DataTag text="9 YEARS" sub="SINCE THE SHIP WAS BUILT" from={nine - 4} x={80} y={300} />
      </AbsoluteFill>
      <Note x={560} y={720} text="A THERMAL SCAN WOULD SHOW IT" p={ramp(f, at(146, "S173:thermal"), at(146, "S173:thermal") + 12)} size={36} color={colors.white} bg="rgba(0,0,0,0.82)" />
      <Symptom n={4} />
    </Navy>
  );
};

// =====================================================================
// Symptom 5: the warning reached the cars, not the people (147–149)
// =====================================================================

const POLICE_X = 330;
const QUEUE: [number, number][] = [
  [-370, 0],
  [-405, 0],
  [-440, 0],
  [-375, 1],
  [-415, 1],
  [370, 2],
  [410, 2],
  [445, 2],
  [380, 3],
  [420, 3],
];
const TRUCKS: [number, number][] = [
  [-40, 1],
  [0, 2],
  [40, 1],
];

const DeckScene: React.FC<{ f: number; arrows?: number; dispatch?: number; checks?: number; mark?: number }> = ({ f, arrows = 0, dispatch = 0, checks = 0, mark = 0 }) => {
  const dX = 960;
  const dY = 720;
  const lx = tx(-400);
  const rx = tx(400);
  return (
    <TopDown>
      {QUEUE.map(([x, l], i) => (
        <CarIcon key={i} x={tx(x)} y={laneY(l)} dir={x < 0 ? 1 : -1} />
      ))}
      <PoliceIcon x={tx(-POLICE_X)} y={laneY(0.5)} frame={f} />
      <PoliceIcon x={tx(POLICE_X)} y={laneY(2.5)} frame={f} />
      {TRUCKS.map(([x, l]) => (
        <TruckIcon key={x} x={tx(x)} y={laneY(l)} frame={f} mark={mark} />
      ))}
      <T x={960} y={378} size={24} color={colors.amber} opacity={mark}>
        ROAD CREW
      </T>
      <g opacity={dispatch}>
        <rect x={dX - 130} y={dY - 34} width={260} height={68} fill="#0b1120" stroke={colors.gold} strokeWidth={4} />
        <T x={dX} y={dY + 10} size={26} color={colors.gold}>
          DISPATCH
        </T>
      </g>
      <Draw d={`M ${dX - 130} ${dY} C ${dX - 500} ${dY} ${lx + 60} 680 ${lx} ${laneY(1) + 40}`} p={arrows} color={colors.gold} w={6} />
      <Draw d={`M ${dX + 130} ${dY} C ${dX + 500} ${dY} ${rx - 60} 680 ${rx} ${laneY(2) + 40}`} p={arrows} color={colors.gold} w={6} />
      <g opacity={ramp(arrows, 0.9, 1, 0, 1)}>
        <path d={`M ${lx} ${laneY(1) + 30} l -14 26 l 28 0 Z`} fill={colors.gold} />
        <path d={`M ${rx} ${laneY(2) + 30} l -14 26 l 28 0 Z`} fill={colors.gold} />
      </g>
      {checks > 0
        ? [lx, rx].map((x) => (
            <g key={x} opacity={checks}>
              <circle cx={x} cy={300} r={30} fill={colors.ok} stroke={OUT} strokeWidth={4} />
              <path d={`M ${x - 13} 300 l 9 10 l 17 -19`} fill="none" stroke={OUT} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" />
            </g>
          ))
        : null}
    </TopDown>
  );
};

const Shot147: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(147, 0);
  const scene = ramp(f, b, b + 14);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: scene }}>
        <DeckScene f={f} dispatch={ramp(f, b + 6, b + 16)} arrows={ramp(f, at(147, "S175:reached") - 6, at(147, "S175:cars") + 4)} mark={ramp(f, at(147, "S175:people") - 6, at(147, "S175:people") + 8)} />
      </AbsoluteFill>
      <Symptom n={5} open={b} />
    </Navy>
  );
};

const Shot148: React.FC = () => {
  const f = useCurrentFrame();
  const stop = at(148, "S176:stopped");
  const sec = at(148, "S176:fortyeight");
  return (
    <Navy>
      <DeckScene f={f} dispatch={1 - ramp(f, 0, 12)} arrows={1} checks={ramp(f, stop, stop + 10)} mark={1} />
      <Timer x={960} y={740} label="EVERY CAR STOPPED" text="48 S TO SPARE" color={colors.ok} size={72} p={ramp(f, sec - 6, sec + 8)} />
      <Symptom n={5} />
    </Navy>
  );
};

const AlarmIcon: React.FC<{ kind: 0 | 1 | 2 }> = ({ kind }) =>
  kind === 0 ? (
    <g fill="none" stroke={INK} strokeWidth={5} strokeLinejoin="round">
      <path d="M -24 14 L -24 -6 C -24 -24 24 -24 24 -6 L 24 14 L 30 20 L -30 20 Z" />
      <circle cx={0} cy={28} r={6} fill={INK} />
    </g>
  ) : kind === 1 ? (
    <g fill="none" stroke={INK} strokeWidth={5} strokeLinejoin="round">
      <rect x={-16} y={-18} width={32} height={48} rx={5} />
      <line x1={8} y1={-18} x2={8} y2={-40} />
      <rect x={-9} y={-10} width={18} height={10} />
    </g>
  ) : (
    <g fill="none" stroke={INK} strokeWidth={5} strokeLinejoin="round">
      <path d="M 0 -28 L 30 24 L -30 24 Z" />
      <line x1={0} y1={-10} x2={0} y2={8} />
      <circle cx={0} cy={16} r={2} fill={INK} />
    </g>
  );

const Shot149: React.FC = () => {
  const f = useCurrentFrame();
  const z = ramp(f, 0, 36);
  const s = interpolate(z, [0, 1], [1, 1.9]);
  const items: { label: string; cue: string; x: number }[] = [
    { label: "NO ALARM", cue: "S177:alarm", x: 600 },
    { label: "NO RADIO CALL", cue: "S177:radio", x: 960 },
    { label: "NOTHING", cue: "S177:nothing", x: 1320 },
  ];
  return (
    <Navy>
      <AbsoluteFill style={{ transform: `scale(${s})`, transformOrigin: "960px 470px" }}>
        <DeckScene f={f} arrows={1 - z} checks={0} mark={1} />
      </AbsoluteFill>
      {items.map((it, i) => {
        const a = at(149, it.cue);
        const p = ramp(f, a - 6, a + 8);
        return (
          <React.Fragment key={i}>
            <Svg>
              <g opacity={p} transform={`translate(${it.x} 700)`}>
                <circle r={62} fill="#0b1120" stroke="rgba(255,255,255,0.3)" strokeWidth={3} />
                <AlarmIcon kind={i as 0 | 1 | 2} />
              </g>
              <NoSign x={it.x} y={700} r={62} p={ramp(f, a + 4, a + 14)} />
            </Svg>
            <Note x={it.x} y={810} text={it.label} p={p} size={30} color={colors.white} bg="rgba(0,0,0,0.82)" />
          </React.Fragment>
        );
      })}
      <Symptom n={5} />
    </Navy>
  );
};

// =====================================================================
// 150: summary strips
// =====================================================================

const WireIcon: React.FC<{ glow: number }> = ({ glow }) => (
  <svg width={180} height={110} viewBox="0 0 180 110">
    <circle cx={128} cy={55} r={40} fill={colors.thermalHot} opacity={0.35 * glow} />
    <line x1={8} y1={55} x2={92} y2={55} stroke="#c08a3a" strokeWidth={18} strokeLinecap="round" />
    <rect x={40} y={41} width={44} height={28} rx={4} fill="#f4f1e6" stroke={OUT} strokeWidth={2} />
    <rect x={92} y={47} width={34} height={16} fill="#d9dde2" stroke={OUT} strokeWidth={2} />
    <rect x={140} y={20} width={30} height={70} fill="#3d4f6a" stroke={OUT} strokeWidth={3} />
    <rect x={126} y={42} width={14} height={26} fill="none" stroke={colors.redBright} strokeWidth={3} strokeDasharray="4 3" />
  </svg>
);

const Strip: React.FC<{ y: number; p: number; icon: React.ReactNode; text: string; color?: string }> = ({ y, p, icon, text, color = colors.white }) => (
  <div style={{ position: "absolute", left: 960, top: y, width: 1320, height: 150, translate: `${(1 - p) * -60 - 50}% -50%`, opacity: p, display: "flex", alignItems: "center", gap: 40, background: "rgba(0,0,0,0.78)", border: "2px solid rgba(212,162,58,0.6)", boxShadow: "12px 14px 0 rgba(0,0,0,0.4)", padding: "0 40px" }}>
    <div style={{ width: 220, display: "flex", justifyContent: "center", flexShrink: 0 }}>{icon}</div>
    <div style={{ ...mono, fontSize: 56, letterSpacing: 3, color, whiteSpace: "nowrap" }}>{text}</div>
  </div>
);

const Shot150: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(150, 0);
  const b2 = beatAt(150, 1);
  return (
    <Navy>
      <Strip
        y={300}
        p={ramp(f, 0, 14)}
        text="47-YEAR-OLD BRIDGE"
        icon={
          <svg width={200} height={110} viewBox="1100 420 600 240">
            <OldTrussIcon cx={1400} cy={540} s={0.9} />
          </svg>
        }
      />
      <Strip
        y={480}
        p={ramp(f, b1 - 4, b1 + 10)}
        text="9-YEAR-OLD SHIP"
        icon={
          <svg width={200} height={110} viewBox="0 0 400 220">
            <ShipSide x={200} y={170} len={360} kind="dali" />
          </svg>
        }
      />
      <Strip y={660} p={ramp(f, b2 - 4, b2 + 10)} text="ONE WIRE, NEVER PUSHED IN" color={colors.gold} icon={<WireIcon glow={0.6 + 0.4 * Math.sin(f * 0.15)} />} />
    </Navy>
  );
};

// =====================================================================
// What changed (151–157)
// =====================================================================

const Shot151: React.FC = () => {
  const f = useCurrentFrame();
  const len = shotLen(151);
  const z = interpolate(f, [0, len], [1.0, 1.08], C);
  const reopen = at(151, "S181:reopened");
  const tons = at(151, "S181:fifty");
  const p = ramp(f, reopen - 4, reopen + 10);
  return (
    <AbsoluteFill style={{ background: "#000", opacity: ramp(f, 0, 12) }}>
      <AbsoluteFill style={{ transform: `scale(${z})`, transformOrigin: "45% 78%" }}>
        <Img src={staticFile("keybridge/photos/salvage.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 72%" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 60%, rgba(0,0,0,0.32) 100%)" }} />
      <div style={{ position: "absolute", left: 80, top: 80, opacity: p, translate: `${(1 - p) * -30}px 0px`, background: "rgba(0,0,0,0.8)", border: "2px solid rgba(255,255,255,0.3)", padding: "14px 28px" }}>
        <div style={{ ...mono, fontSize: 46, color: colors.gold, letterSpacing: 3 }}>CHANNEL REOPENED · JUNE 10</div>
        <div style={{ ...mono, fontSize: 32, color: colors.white, letterSpacing: 3, marginTop: 6, opacity: ramp(f, tons - 4, tons + 10) }}>~50,000 TONS REMOVED</div>
      </div>
      <div style={{ position: "absolute", right: 40, top: 40, ...mono, fontSize: 18, letterSpacing: 1, color: "rgba(255,255,255,0.92)", background: "rgba(0,0,0,0.6)", padding: "4px 10px" }}>SALVAGE CRANES, MARCH 30, 2024 · U.S. COAST GUARD PHOTO · PUBLIC DOMAIN</div>
    </AbsoluteFill>
  );
};

const MoneyCard: React.FC<{ x: number; y: number; value: string; who: string; sub: string; p: number }> = ({ x, y, value, who, sub, p }) => (
  <div style={{ position: "absolute", left: x, top: y, width: 720, translate: `-50% ${-50 + (1 - p) * 8}%`, opacity: p, scale: String(0.94 + 0.06 * p), background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "30px 40px", textAlign: "center" }}>
    <div style={{ ...mono, fontSize: 30, letterSpacing: 5, color: "#5a4a30" }}>{who}</div>
    <div style={{ ...serif, fontSize: 84, color: colors.ink, lineHeight: 1.15, marginTop: 6, whiteSpace: "nowrap" }}>{value}</div>
    <div style={{ ...mono, fontSize: 26, letterSpacing: 3, color: "#5a4a30", marginTop: 6 }}>{sub}</div>
  </div>
);

const Shot152: React.FC = () => {
  const f = useCurrentFrame();
  const a = at(152, "S182:hundred");
  const b = at(152, "S182:maryland");
  return (
    <Navy>
      <TopTag from={at(152, "S182:owner") - 4} size={40} top={150}>
        PAID BY THE SHIP'S OWNER AND MANAGER
      </TopTag>
      <MoneyCard x={540} y={520} who="TO THE U.S." value="~$102 MILLION" sub="SETTLED 2024" p={ramp(f, a - 6, a + 10)} />
      <MoneyCard x={1380} y={520} who="TO MARYLAND" value="$2.25 BILLION" sub="AGREED 2026" p={ramp(f, b - 6, b + 10)} />
    </Navy>
  );
};

const Courthouse: React.FC<{ p: number }> = ({ p }) => {
  const cols = [700, 804, 908, 1012, 1116, 1220];
  const d = [
    "M 620 300 L 960 190 L 1300 300 Z",
    "M 640 300 L 1280 300 L 1280 336 L 640 336 Z",
    ...cols.map((x) => `M ${x} 352 L ${x} 600 M ${x + 30} 352 L ${x + 30} 600 M ${x - 8} 352 L ${x + 38} 352 M ${x - 8} 600 L ${x + 38} 600`),
    "M 620 610 L 1300 610 M 590 640 L 1330 640 M 560 670 L 1360 670",
  ].join(" ");
  return (
    <Svg>
      <path d={d} fill="none" stroke={INK} strokeWidth={5} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
      <circle cx={960} cy={262} r={22} fill="none" stroke={colors.gold} strokeWidth={4} opacity={ramp(p, 0.7, 1, 0, 1)} />
    </Svg>
  );
};

const Shot153: React.FC = () => {
  const f = useCurrentFrame();
  const still = at(153, "S183:still");
  return (
    <Navy>
      <Courthouse p={ramp(f, 0, 40)} />
      <div style={{ position: "absolute", left: 960, top: 780, translate: "-50% -50%", display: "flex", gap: 24, whiteSpace: "nowrap", ...mono, fontSize: 54, letterSpacing: 4 }}>
        <span style={{ color: colors.white, opacity: ramp(f, 2, 14) }}>CRIMINAL CASE:</span>
        <span style={{ color: colors.gold, opacity: ramp(f, still - 4, still + 8) }}>STILL IN COURT</span>
      </div>
    </Navy>
  );
};

const Shot154: React.FC = () => {
  const f = useCurrentFrame();
  const len = shotLen(154);
  const cam = camAt({ position: [-760, 170, -820], target: [0, 70, 0], fov: 40 }, { position: [-600, 140, -700], target: [0, 66, 0], fov: 40 }, len, f);
  const pier = toScreen(cam, [-300, 2, 0]);
  const piers = at(154, "S184:piers");
  return (
    <AbsoluteFill style={{ opacity: ramp(f, 0, 12) }}>
      <HarborScene mood="day" bridge="new" camera={cam} />
      <TopTag from={at(154, "S184:cablestayed") - 4} size={46} top={90}>
        NEW KEY BRIDGE · CABLE-STAYED
      </TopTag>
      <PinLabel at={pier} text="PIERS PROTECTED FROM THE CHANNEL" p={ramp(f, piers - 4, piers + 10)} dx={-60} dy={-170} size={28} />
    </AbsoluteFill>
  );
};

const Shot155: React.FC = () => {
  const f = useCurrentFrame();
  const y2030 = at(155, "S185:2030");
  const four = at(155, "S185:four");
  return (
    <Navy>
      <Svg opacity={0.3 * ramp(f, 0, 20)}>
        <NewBridgeIcon cx={960} cy={800} s={1.25} />
      </Svg>
      <div style={{ position: "absolute", left: 600, top: 400, translate: `-50% ${-50 + (1 - ramp(f, y2030 - 30, y2030)) * 8}%`, opacity: ramp(f, y2030 - 30, y2030), background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", padding: "24px 70px", textAlign: "center" }}>
        <div style={{ ...mono, fontSize: 32, letterSpacing: 6, color: "#5a4a30" }}>PLANNED OPENING</div>
        <div style={{ ...serif, fontSize: 170, color: colors.ink, lineHeight: 1.05 }}>2030</div>
        <div style={{ ...mono, fontSize: 28, letterSpacing: 4, color: "#5a4a30" }}>END OF YEAR</div>
      </div>
      <div style={{ position: "absolute", left: 1340, top: 400, translate: "-50% -50%", opacity: ramp(f, four - 6, four + 8), scale: String(0.92 + 0.08 * ramp(f, four - 6, four + 8)), background: "rgba(0,0,0,0.82)", border: `3px solid ${colors.gold}`, padding: "24px 50px", textAlign: "center" }}>
        <div style={{ ...mono, fontSize: 30, letterSpacing: 5, color: colors.white, opacity: 0.85 }}>ESTIMATED COST</div>
        <div style={{ ...mono, fontSize: 92, color: colors.gold, lineHeight: 1.15, whiteSpace: "nowrap" }}>&gt; $4 BILLION</div>
      </div>
    </Navy>
  );
};

const Shot156: React.FC = () => {
  const f = useCurrentFrame();
  const warn = at(156, "S186:warning");
  const stop = at(156, "S186:stop");
  const crew = at(156, "S186:work");
  const tell = at(156, "S186:tell");
  const fast = at(156, "S186:fast");
  const gate = ramp(f, stop, stop + 24);
  const ang = interpolate(gate, [0, 1], [-80, 0]);
  const lightOn = f >= warn;
  const blink = lightOn && Math.floor((f - warn) / 10) % 2 === 0;
  return (
    <Navy>
      <TopTag from={at(156, "S186:ntsb") - 4} size={42} top={110}>
        NTSB RECOMMENDS
      </TopTag>
      <Svg>
        {/* left: bridge approach, warning signal and gate */}
        <g opacity={ramp(f, 4, 20)}>
          <path d="M 420 820 L 520 420 L 600 420 L 700 820 Z" fill="#222833" stroke={INK} strokeWidth={4} />
          <line x1={560} y1={440} x2={560} y2={800} stroke="#e8c23a" strokeWidth={4} strokeDasharray="22 18" />
          {/* signal */}
          <rect x={300} y={360} width={70} height={150} rx={10} fill="#0b1120" stroke={INK} strokeWidth={4} />
          <line x1={335} y1={510} x2={335} y2={820} stroke={INK} strokeWidth={6} />
          <circle cx={335} cy={400} r={22} fill={blink ? colors.redBright : "#3a2020"} stroke={OUT} strokeWidth={3} />
          <circle cx={335} cy={470} r={22} fill={blink ? "#3a2020" : lightOn ? colors.redBright : "#3a2020"} stroke={OUT} strokeWidth={3} />
          {lightOn ? <circle cx={335} cy={blink ? 400 : 470} r={44} fill={colors.redBright} opacity={0.25} /> : null}
          {/* gate */}
          <rect x={384} y={640} width={34} height={80} fill="#5a5e66" stroke={OUT} strokeWidth={3} />
          <g transform={`rotate(${ang} 401 650)`}>
            <rect x={401} y={642} width={330} height={16} fill={colors.white} stroke={OUT} strokeWidth={3} />
            {[0, 1, 2, 3, 4].map((k) => (
              <rect key={k} x={420 + k * 64} y={642} width={30} height={16} fill={colors.redBright} />
            ))}
          </g>
        </g>
        {/* right: work-crew alert */}
        <g opacity={ramp(f, fast - 6, fast + 10)} transform="translate(1360 600) scale(3.2)">
          <TruckIcon x={0} y={0} frame={f} />
        </g>
        {f >= tell ? <Waves x={1360} y={600} frame={f - tell} color={colors.gold} r={170} p={ramp(f, tell, tell + 10)} /> : null}
        <g opacity={ramp(f, tell - 4, tell + 8)} transform="translate(1600 430)">
          <rect x={-34} y={-54} width={68} height={108} rx={10} fill="#0b1120" stroke={colors.gold} strokeWidth={5} />
          <rect x={-24} y={-40} width={48} height={64} fill={colors.gold} opacity={0.85} />
          <T x={0} y={-2} size={36} color={OUT}>
            !
          </T>
        </g>
      </Svg>
      <Note x={560} y={290} text="BRIDGE WARNING SYSTEMS" p={ramp(f, warn - 4, warn + 10)} size={34} />
      <Note x={1360} y={290} text="CREW ALERTS" p={ramp(f, crew - 4, crew + 10)} size={34} />
    </Navy>
  );
};

const Shot157: React.FC = () => {
  const f = useCurrentFrame();
  const n68 = at(157, "S187:sixtyeight");
  const math = at(157, "S187:math");
  return (
    <Navy>
      <USBridges p={ramp(f, 0, 12)} dots={ramp(f, 4, 24)} calc={ramp(f, math - 6, math + 40)} frame={f} />
      <div style={{ position: "absolute", left: 960, top: 90, translate: "-50% 0", display: "flex", whiteSpace: "nowrap", background: "rgba(0,0,0,0.78)", border: "1px solid rgba(255,255,255,0.22)", padding: "8px 26px", ...mono, fontSize: 46, letterSpacing: 4, opacity: ramp(f, n68 - 4, n68 + 8) }}>
        <span style={{ color: colors.white }}>68 BRIDGES</span>
        <span style={{ color: colors.gold, opacity: ramp(f, math - 4, math + 8) }}>: DO THE MATH</span>
      </div>
    </Navy>
  );
};

// =====================================================================
// End (158–159)
// =====================================================================

const Shot158: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <LikeSubscribe g={f} clicks={[at(158, "S188:like"), at(158, "S188:subscribe"), at(158, "S189:helps")]} title="WORTH YOUR TIME?" />
    </Navy>
  );
};

const Shot159: React.FC = () => {
  const f = useCurrentFrame();
  const end = shotLen(159);
  const thanks = at(159, "S193");
  const out = ramp(f, thanks + 90, thanks + 130);
  const cam = camAt({ position: [-700, 70, -1100], target: [-200, 0, 900], fov: 50 }, { position: [-640, 60, -950], target: [-220, 0, 900], fov: 50 }, end, f);
  const sun = toScreen(cam, [-200 + 600 * 3, 30, 900 + 1400 * 2]);
  const horizon = toScreen(cam, [-200, 0, 6500])[1];
  const years = at(159, "S191");
  const memory = at(159, "S192");
  return (
    <AbsoluteFill style={{ opacity: interpolate(f, [0, 12, end - 70, end - 10], [0, 1, 1, 0], C) }}>
      <HarborScene mood="dawn" bridge={false} camera={cam}>
        <ambientLight intensity={1.1} color="#ffd2b0" />
      </HarborScene>
      <div style={{ position: "absolute", left: 0, right: 0, top: horizon, bottom: 0, background: "linear-gradient(180deg, rgba(240,170,120,0.28) 0%, rgba(50,80,120,0.55) 30%, rgba(24,40,70,0.62) 100%)" }} />
      <div style={{ position: "absolute", left: sun[0] - 220, width: 440, top: horizon, height: 520, background: "radial-gradient(ellipse 50% 100% at 50% 0%, rgba(255,200,140,0.42) 0%, rgba(255,190,130,0.14) 45%, rgba(255,190,130,0) 100%)" }} />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 900px 260px at ${sun[0]}px ${sun[1]}px, rgba(255,200,140,0.55) 0%, rgba(255,170,110,0.18) 45%, rgba(255,170,110,0) 100%)` }} />
      <AbsoluteFill style={{ background: "rgba(5,8,20,0.25)", opacity: out }} />
      <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 130, opacity: 1 - out }}>
        <ParchmentCard from={2} style={{ padding: "26px 80px", textAlign: "center" }}>
          <div style={{ ...serif, fontSize: 80, color: colors.ink, letterSpacing: 3, whiteSpace: "nowrap" }}>FRANCIS SCOTT KEY BRIDGE</div>
          <div style={{ ...mono, fontSize: 40, color: "#5a4a30", letterSpacing: 8, marginTop: 6, opacity: ramp(f, years, years + 12) }}>1977–2024</div>
        </ParchmentCard>
        <div style={{ ...serif, fontSize: 50, color: colors.white, letterSpacing: 3, marginTop: 50, textShadow: "0 4px 18px rgba(0,0,0,0.6)", opacity: ramp(f, memory - 2, memory + 14), whiteSpace: "nowrap" }}>IN MEMORY OF THE SIX MEN OF THE ROAD CREW</div>
        <div style={{ ...serif, fontSize: 52, color: colors.white, marginTop: 50, textShadow: "0 4px 18px rgba(0,0,0,0.6)", opacity: ramp(f, thanks, thanks + 12) }}>THANKS FOR WATCHING</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Shots for this chapter group, by storyboard number. */
export const CHF: Record<number, React.FC> = {
  132: Shot132,
  133: Shot133,
  134: Shot134,
  135: Shot135,
  136: Shot136,
  137: Shot137,
  138: Shot138,
  139: Shot139,
  140: Shot140,
  141: Shot141,
  142: Shot142,
  143: Shot143,
  144: Shot144,
  145: Shot145,
  146: Shot146,
  147: Shot147,
  148: Shot148,
  149: Shot149,
  150: Shot150,
  151: Shot151,
  152: Shot152,
  153: Shot153,
  154: Shot154,
  155: Shot155,
  156: Shot156,
  157: Shot157,
  158: Shot158,
  159: Shot159,
};

