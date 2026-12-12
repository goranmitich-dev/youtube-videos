import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { BeachScene, camAt, CRACK_PLANTER, GATE } from "../three/Beach";
import { colors, fonts } from "../theme";
import { Calendar, Ticket } from "./cards";
import { at, beatAt, Blueprint, ramp, shotLen, TopTag } from "./common";
import { GateDiagram, MarginBars, SL, SlabSection } from "./diagrams";
import { ChapterOpen } from "./kit";

const OUT = "#14161c";

// ---------- The garage under the deck (2D, sodium light) ----------

/** Garage section: ceiling slab, three columns, sodium lamps; water down the middle column, a drip or stream. */
export const Garage: React.FC<{ pour?: number; drip?: number; stream?: number; crack?: number }> = ({ pour = 0, drip = 0, stream = 0, crack = 0 }) => {
  const f = useCurrentFrame();
  const cols = [380, 960, 1540];
  const top = 300;
  const floor = 880;
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #0d1428 0%, #19213a 60%, #2a2a2e 100%)" }}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {/* light pools */}
        {[670, 1250].map((x) => (
          <ellipse key={x} cx={x} cy={floor - 10} rx={300} ry={40} fill={colors.garage} opacity={0.18} />
        ))}
        <rect x={0} y={floor} width={1920} height={200} fill="#3a3a3e" />
        <rect x={0} y={top - 70} width={1920} height={70} fill="#7d786d" stroke={OUT} strokeWidth={4} />
        {cols.map((x) => (
          <rect key={x} x={x - 45} y={top} width={90} height={floor - top} fill="#8f8a80" stroke={OUT} strokeWidth={4} />
        ))}
        {/* sodium lamps */}
        {[670, 1250].map((x) => (
          <g key={x}>
            <rect x={x - 60} y={top} width={120} height={16} fill="#f4c46a" />
            <path d={`M ${x - 60} ${top + 16} L ${x - 260} ${floor} L ${x + 260} ${floor} L ${x + 60} ${top + 16} Z`} fill={colors.garage} opacity={0.07} />
          </g>
        ))}
        {/* water pouring down all four sides of the middle column */}
        {pour > 0 ? (
          <g opacity={pour}>
            {[-46, -18, 18, 46].map((dx, i) => (
              <line key={dx} x1={960 + dx} y1={top} x2={960 + dx} y2={top + (floor - top) * Math.min(1, pour * 1.4)} stroke={colors.water} strokeWidth={i === 0 || i === 3 ? 10 : 6} strokeDasharray="30 14" strokeDashoffset={-f * 6} opacity={0.9} />
            ))}
            <ellipse cx={960} cy={floor + 6} rx={180 * pour} ry={20 * pour} fill={colors.water} opacity={0.6} />
          </g>
        ) : null}
        {/* a new crack in the ceiling with a drip, then a stream */}
        {crack > 0 ? <path d={`M ${1250 - 120 * crack} ${top} l 60 -20 l 50 14 l ${60 * crack} -16`} stroke={OUT} strokeWidth={5} fill="none" transform={`translate(0 0)`} /> : null}
        {drip > 0 && stream < 0.05
          ? [0, 1, 2].map((k) => {
              const ph = ((f / 30) * 0.9 + k / 3) % 1;
              return <ellipse key={k} cx={1250} cy={top + 10 + ph * (floor - top - 20)} rx={7} ry={11} fill={colors.water} opacity={drip} />;
            })
          : null}
        {stream > 0 ? (
          <g>
            <line x1={1250} y1={top} x2={1250} y2={floor} stroke={colors.water} strokeWidth={6 + 10 * stream} strokeDasharray="34 10" strokeDashoffset={-f * 9} opacity={0.9} />
            <ellipse cx={1250} cy={floor + 6} rx={60 + 120 * stream} ry={14 + 8 * stream} fill={colors.water} opacity={0.6} />
          </g>
        ) : null}
        <text x={80} y={top - 90} fontFamily={fonts.mono} fontWeight={600} fontSize={26} fill={colors.white} letterSpacing={3} opacity={0.7}>
          POOL DECK SLAB (ABOVE)
        </text>
      </svg>
    </AbsoluteFill>
  );
};

// ---------- Three columns under one slab ----------

/** A long slab on three columns: `punch` drops the slab at the middle connection; `second` at the left one; arrows send load to the neighbors. */
const ThreeColumns: React.FC<{ punch?: number; second?: number; arrows?: number; bars?: number; barsLoad?: number }> = ({ punch = 0, second = 0, arrows = 0, bars = 0, barsLoad = 0 }) => {
  const xs = [400, 960, 1520];
  const top = 470;
  const th = 90;
  const d1 = punch * 22;
  const d2 = second * 22;
  const slab = `M 120 ${top + d2 * 0.6} L ${xs[0]} ${top + d2} L ${xs[1]} ${top + d1} L 1800 ${top} L 1800 ${top + th} L ${xs[1]} ${top + th + d1} L ${xs[0]} ${top + th + d2} L 120 ${top + th + d2 * 0.6} Z`;
  return (
    <AbsoluteFill>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {xs.map((x) => (
          <rect key={x} x={x - 45} y={top + th - 4} width={90} height={360} fill={colors.concrete} stroke={OUT} strokeWidth={5} />
        ))}
        <path d={slab} fill={colors.concreteOld} stroke={OUT} strokeWidth={5} strokeLinejoin="round" />
        {/* punching cones */}
        {[
          [xs[1], punch, d1],
          [xs[0], second, d2],
        ].map(([x, p, d], i) =>
          p > 0 ? (
            <g key={i} stroke={OUT} strokeWidth={5} opacity={Math.min(1, p * 2)}>
              <line x1={x - 45} y1={top + th + d} x2={x - 120} y2={top + d} />
              <line x1={x + 45} y1={top + th + d} x2={x + 120} y2={top + d} />
              <circle cx={x} cy={top + th + d + 20} r={70} fill="none" stroke={colors.redBright} strokeWidth={6} />
            </g>
          ) : null,
        )}
        {/* load moving to the neighbors */}
        {arrows > 0
          ? [-1, 1].map((s) => {
              const q = arrows;
              const x0 = xs[1] + s * 90;
              const x1 = xs[1] + s * (90 + 380 * q);
              return (
                <g key={s} opacity={Math.min(1, q * 3)}>
                  <line x1={x0} y1={top - 60} x2={x1} y2={top - 60} stroke={colors.demand} strokeWidth={10} />
                  <path d={`M ${x1} ${top - 80} L ${x1 + s * 30} ${top - 60} L ${x1} ${top - 40} Z`} fill={colors.demand} />
                </g>
              );
            })
          : null}
      </svg>
      {bars > 0
        ? [xs[0], xs[2]].map((x) => (
            <div key={x} style={{ position: "absolute", inset: 0, opacity: bars }}>
              <MarginBars demand={0.5 + 0.3 * barsLoad} capacity={0.84} x={x} base={340} height={300} scale={0.55} labels={["", ""]} />
            </div>
          ))
        : null}
    </AbsoluteFill>
  );
};

/** 61: chapter card, then June 2021. */
const Shot61: React.FC = () => {
  const f = useCurrentFrame();
  const until = 50;
  return (
    <ChapterOpen title="THREE WEEKS" sub="JUNE 2021" until={until}>
      <Blueprint>
        <Calendar p={ramp(f, until, until + 14)} ring={24} ringP={ramp(f, until + 14, until + 26)} scale={0.86} y={520} />
      </Blueprint>
    </ChapterOpen>
  );
};

/** 62: the calendar; signs that didn't look like signs. */
const Shot62: React.FC = () => {
  return (
    <Blueprint>
      <Calendar ring={24} scale={0.86} y={540} />
      <TopTag from={at(62, "S86") - 4} size={42} top={30}>
        SIGNS THAT DIDN'T LOOK LIKE SIGNS
      </TopTag>
    </Blueprint>
  );
};

/** 63: early June, a planter on the deck cracks. */
const Shot63: React.FC = () => {
  const f = useCurrentFrame();
  const c = at(63, "S87:cracked");
  const cam = camAt({ position: [CRACK_PLANTER[0] + 8, 5, CRACK_PLANTER[2] + 16], target: CRACK_PLANTER, fov: 40 }, { position: [CRACK_PLANTER[0] + 5, 3.5, CRACK_PLANTER[2] + 11], target: CRACK_PLANTER, fov: 40 }, shotLen(63), f);
  return (
    <AbsoluteFill>
      <BeachScene camera={cam} deck={{ crack: ramp(f, c - 6, c + 20) }} />
      <TopTag from={8} size={46}>
        EARLY JUNE · PLANTER CRACKED
      </TopTag>
    </AbsoluteFill>
  );
};

/** 64: the gate between the deck and the parking area jams; one side has dropped. */
const Shot64: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(64, 0);
  const cam = camAt({ position: [GATE[0] - 10, 3.2, GATE[2] + 7], target: GATE, fov: 40 }, { position: [GATE[0] - 8, 2.8, GATE[2] + 5], target: GATE, fov: 40 }, b, f);
  const sw = ramp(f, b - 8, b + 4);
  return (
    <AbsoluteFill>
      {sw < 1 ? (
        <AbsoluteFill style={{ opacity: 1 - sw }}>
          <BeachScene camera={cam} />
          <TopTag from={8} size={50}>
            GATE JAMMED
          </TopTag>
        </AbsoluteFill>
      ) : null}
      {sw > 0 ? (
        <AbsoluteFill style={{ opacity: sw }}>
          <Blueprint>
            <GateDiagram drop={ramp(f, b + 6, b + 36, 0, 14)} label="< 1/2 IN (1 CM)" labelP={ramp(f, b + 30, b + 42)} />
            <TopTag from={b + 2} size={46}>
              ONE SIDE HAD DROPPED
            </TopTag>
          </Blueprint>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** 65: NIST: the first failure, under the deck at one column. */
const Shot65: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <SlabSection aged={0.8} rust={0.6} layers={3} crack={ramp(f, 20, 70)} ring={ramp(f, 0, 14)} />
      <TopTag from={6} size={44}>
        FIRST FAILURE (NIST: MOST LIKELY)
      </TopTag>
    </Blueprint>
  );
};

/** 66: one column had punched through the slab. */
const Shot66: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <SlabSection aged={0.8} rust={0.6} layers={3} crack={1} drop={ramp(f, 4, 40, 0, 26)} />
      <TopTag from={6} size={46}>
        ONE COLUMN PUNCHED THROUGH
      </TopTag>
      <div style={{ position: "absolute", left: SL.colX1 + 200, top: SL.top + 220, fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: colors.gold, opacity: ramp(f, 40, 52) }}>~1 IN</div>
    </Blueprint>
  );
};

/** 67: the slab held; the neighbors carry the load. */
const Shot67: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(67, 0);
  return (
    <Blueprint>
      <ThreeColumns punch={1} arrows={ramp(f, at(67, "S93") - 4, at(67, "S93") + 30)} bars={ramp(f, b - 6, b + 6)} barsLoad={ramp(f, b + 6, b + 50)} />
      <TopTag from={4} size={46}>
        {f < b ? "THE SLAB HELD" : "NEIGHBORS CARRY MORE"}
      </TopTag>
    </Blueprint>
  );
};

/** 68: a week before: the gate jams again, about an inch out. */
const Shot68: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <GateDiagram drop={ramp(f, 10, 50, 14, 30)} label="~1 IN (2.5 CM)" labelP={ramp(f, 40, 52)} />
      <TopTag from={4} size={46}>
        ~1 WEEK BEFORE · GATE JAMMED AGAIN
      </TopTag>
    </Blueprint>
  );
};

/** 69: water pours down all four sides of one column. */
const Shot69: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Garage pour={ramp(f, at(69, "S96:pouring") - 6, at(69, "S96:pouring") + 40)} />
      <TopTag from={8} size={44}>
        WATER POURING DOWN ONE COLUMN
      </TopTag>
    </AbsoluteFill>
  );
};

/** 70: a second connection failed. */
const Shot70: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <ThreeColumns punch={1} second={ramp(f, 10, 40)} />
      <TopTag from={4} size={46}>
        SECOND FAILURE (NIST)
      </TopTag>
    </Blueprint>
  );
};

/** 71: the day before, a planter pulled away from the deck. */
const Shot71: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <SlabSection aged={0.8} rust={0.6} layers={3} planter={1} planterShift={ramp(f, 10, 50, 0, 44)} />
      <TopTag from={4} size={44}>
        DAY BEFORE · PLANTER SEPARATED
      </TopTag>
    </Blueprint>
  );
};

/** 72: nine hours before, a new leak; a few hours before, "a faucet". */
const Shot72: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(72, 0);
  return (
    <AbsoluteFill>
      <Garage crack={ramp(f, 4, 24)} drip={ramp(f, 20, 30)} stream={ramp(f, b, b + 30)} />
      <TopTag from={6} size={44}>
        {f < b ? "9 HOURS BEFORE · NEW LEAK" : "A FEW HOURS BEFORE: “A FAUCET”"}
      </TopTag>
    </AbsoluteFill>
  );
};

const TICKETS = [
  { title: "GATE JAMMED", no: "0614", note: "Deck gate sticks; latch side low", x: 620, y: 440, rot: -4 },
  { title: "PLANTER CRACKED", no: "0618", note: "Pool deck planter, long crack", x: 960, y: 500, rot: 3 },
  { title: "LEAK", no: "0623", note: "Garage ceiling, new leak", x: 1300, y: 460, rot: -2 },
];

/** 73: three work orders land on the desk. */
const Shot73: React.FC = () => {
  const f = useCurrentFrame();
  const t = [0, beatAt(73, 0), beatAt(73, 1)];
  return (
    <Blueprint>
      {TICKETS.map((k, i) => (
        <Ticket key={k.no} {...k} p={ramp(f, t[i] + 2, t[i] + 12)} />
      ))}
    </Blueprint>
  );
};

/** 74: together: a structure running out of strength. */
const Shot74: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 30);
  return (
    <Blueprint>
      {TICKETS.map((k, i) => (
        <div key={k.no} style={{ position: "absolute", inset: 0, scale: String(interpolate(p, [0, 1], [1, 0.55])), transformOrigin: `${interpolate(p, [0, 1], [k.x, 420 + i * 540])}px ${interpolate(p, [0, 1], [k.y, 170])}px` }}>
          <Ticket {...k} x={interpolate(p, [0, 1], [k.x, 420 + i * 540])} y={interpolate(p, [0, 1], [k.y, 170])} rot={k.rot * (1 - p)} />
        </div>
      ))}
      <AbsoluteFill style={{ opacity: ramp(f, 20, 36) }}>
        <MarginBars demand={ramp(f, 30, 80, 0.78, 0.84)} capacity={0.84} base={820} height={440} />
      </AbsoluteFill>
      <TopTag from={40} size={42} top={330}>
        A STRUCTURE RUNNING OUT OF STRENGTH
      </TopTag>
    </Blueprint>
  );
};

export const CH6: Record<number, React.FC> = {
  61: Shot61, 62: Shot62, 63: Shot63, 64: Shot64, 65: Shot65, 66: Shot66, 67: Shot67, 68: Shot68, 69: Shot69, 70: Shot70,
  71: Shot71, 72: Shot72, 73: Shot73, 74: Shot74,
};

