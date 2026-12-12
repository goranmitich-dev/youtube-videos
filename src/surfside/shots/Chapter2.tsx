import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { DataBox, Label } from "../../grid/ui";
import { toScreen } from "../../gimli/three/World";
import { BeachScene, camAt, orbit } from "../three/Beach";
import { colors, fonts } from "../theme";
import { Bubble, Person } from "./cards";
import { at, beatAt, Blueprint, ramp, shotLen, TopTag } from "./common";
import { SlabSection } from "./diagrams";
import { ChapterOpen } from "./kit";

/** 10: chapter card; then the tower goes up floor by floor. */
const Shot10: React.FC = () => {
  const f = useCurrentFrame();
  const until = 46;
  const built = ramp(f, until, shotLen(10) - 4, 0, 13);
  const cam = orbit([0, 16, 10], 175, 40, 0.62, 0.7, shotLen(10), f, 38);
  return (
    <ChapterOpen title="A BUILDING ON COLUMNS" sub="1981" until={until}>
      <BeachScene camera={cam} tower={{ built }} deck={{ planters: 0 }} />
      <TopTag from={until + 6} size={46}>
        FINISHED 1981
      </TopTag>
    </ChapterOpen>
  );
};

/** 11: the finished tower, with its numbers. */
const Shot11: React.FC = () => {
  const f = useCurrentFrame();
  const cam = orbit([0, 18, 10], 170, 38, 0.7, 0.82, shotLen(11), f, 38);
  return (
    <AbsoluteFill>
      <BeachScene camera={cam} deck={{ planters: 0 }} />
      <DataBox
        from={6}
        rows={[
          { label: "STORIES", value: "12 + PENTHOUSE" },
          { label: "UNITS", value: "136" },
          { label: "FINISHED", value: "1981" },
          { label: "SITE", value: "ON THE ATLANTIC", color: colors.sea },
        ]}
      />
    </AbsoluteFill>
  );
};

/** Beams vs. flat plate, side by side (section). */
const BeamsVsFlat: React.FC<{ p: number; cross: number }> = ({ p, cross }) => (
  <AbsoluteFill style={{ opacity: p }}>
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      <rect x={160} y={300} width={1600} height={500} fill="rgba(8,14,32,0.86)" stroke="rgba(255,255,255,0.3)" strokeWidth={2} />
      {/* left: slab on beams */}
      <g>
        <rect x={250} y={430} width={600} height={34} fill={colors.concrete} stroke="#14161c" strokeWidth={4} />
        {[280, 790].map((x) => (
          <rect key={x} x={x} y={464} width={40} height={180} fill={colors.concrete} stroke="#14161c" strokeWidth={4} />
        ))}
        <rect x={320} y={464} width={470} height={60} fill={colors.concreteShade} stroke="#14161c" strokeWidth={4} />
        <text x={550} y={700} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={34} fill={colors.white} letterSpacing={3}>
          SLAB ON BEAMS
        </text>
        <g opacity={cross}>
          <line x1={300} y1={380} x2={800} y2={620} stroke={colors.redBright} strokeWidth={12} />
          <line x1={800} y1={380} x2={300} y2={620} stroke={colors.redBright} strokeWidth={12} />
        </g>
      </g>
      {/* right: flat plate */}
      <g>
        <rect x={1070} y={430} width={600} height={34} fill={colors.concrete} stroke="#14161c" strokeWidth={4} />
        {[1100, 1610].map((x) => (
          <rect key={x} x={x} y={464} width={40} height={180} fill={colors.concrete} stroke="#14161c" strokeWidth={4} />
        ))}
        <text x={1370} y={700} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={34} fill={colors.capacity} letterSpacing={3}>
          FLAT PLATE
        </text>
      </g>
      <text x={960} y={370} textAnchor="middle" fontFamily={fonts.mono} fontWeight={600} fontSize={44} fill={colors.white} letterSpacing={4} opacity={cross}>
        NO BEAMS
      </text>
    </svg>
  </AbsoluteFill>
);

/** 12: x-ray — the facade fades to show slabs on columns; then beams vs. flat plate. */
const Shot12: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(12, 0);
  const cam = orbit([0, 18, 0], 150, 40, 0.75, 0.86, shotLen(12), f, 38);
  return (
    <AbsoluteFill>
      <BeachScene camera={cam} tower={{ facade: ramp(f, 14, 60, 1, 0) }} deck={false} neighbors={false} />
      <TopTag from={10} size={46}>
        REINFORCED CONCRETE · FLAT PLATE
      </TopTag>
      {f >= b - 8 ? <BeamsVsFlat p={ramp(f, b - 8, b + 6)} cross={ramp(f, b + 10, b + 22)} /> : null}
    </AbsoluteFill>
  );
};

/** 13: one floor isolated, camera low. */
const Shot13: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [40, 9, 44], target: [-6, 10, 0], fov: 44 }, { position: [30, 8, 34], target: [-6, 10, 0], fov: 44 }, shotLen(13), f);
  return (
    <AbsoluteFill>
      <BeachScene camera={cam} tower={{ facade: 0, onlyFloor: 3, floorHighlight: 3 }} deck={false} neighbors={false} />
      <TopTag from={8} size={50}>
        SLAB ON COLUMNS
      </TopTag>
    </AbsoluteFill>
  );
};

/** A small column with a question mark on top (the engineer's worry). */
const ColumnQ: React.FC<{ x: number; y: number; p: number }> = ({ x, y, p }) => (
  <svg width={200} height={260} style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: p }}>
    <rect x={20} y={60} width={160} height={24} fill={colors.concrete} stroke="#14161c" strokeWidth={4} />
    <rect x={80} y={84} width={40} height={160} fill={colors.concrete} stroke="#14161c" strokeWidth={4} />
    <circle cx={100} cy={84} r={34} fill="none" stroke={colors.gold} strokeWidth={6} />
    <text x={100} y={44} textAnchor="middle" fontFamily={fonts.serif} fontWeight={700} fontSize={56} fill={colors.gold}>
      ?
    </text>
  </svg>
);

/** 14: three trades, three bubbles. */
const Shot14: React.FC = () => {
  const f = useCurrentFrame();
  const t = [0, beatAt(14, 0), beatAt(14, 1)];
  const p = t.map((x) => ramp(f, x + 2, x + 12));
  const xs = [380, 960, 1540];
  return (
    <Blueprint>
      {["ARCHITECT", "CONTRACTOR", "ENGINEER"].map((name, i) => (
        <React.Fragment key={name}>
          <Person x={xs[i]} y={820} s={1.6} color={["#5a6a88", "#8a6a48", "#4f7a6a"][i]} opacity={0.35 + 0.65 * p[i]} />
          <div style={{ position: "absolute", left: xs[i], top: 850, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 4, color: colors.white, opacity: 0.5 + 0.5 * p[i] }}>{name}</div>
        </React.Fragment>
      ))}
      <Bubble x={xs[0]} y={430} p={p[0]} size={50}>
        Flat ceilings!
      </Bubble>
      <Bubble x={xs[1]} y={430} p={p[1]} size={50}>
        Goes up fast!
      </Bubble>
      <Bubble x={xs[2] - 80} y={330} p={p[2]} size={40} tail="right">
        If the math at the
        <br />
        columns is right.
      </Bubble>
      <ColumnQ x={xs[2] + 120} y={470} p={ramp(f, t[2] + 20, t[2] + 32)} />
    </Blueprint>
  );
};

const POOL: [number, number, number] = [-9.5, 0.2, 30.5];
const TUB: [number, number, number] = [8.5, 0.2, 29.5];
const PLANTER: [number, number, number] = [-23, 1.2, 43];

/** 15: pull back to the pool deck south of the tower. */
const Shot15: React.FC = () => {
  const f = useCurrentFrame();
  const end = { position: [38, 44, 104] as [number, number, number], target: [-4, 0, 26] as [number, number, number], fov: 42 };
  const cam = camAt({ position: [70, 70, 150], target: [-2, 8, 20], fov: 42 }, end, shotLen(15), f);
  const lab = (p: [number, number, number]) => toScreen(end, p);
  const [px, py] = lab(POOL);
  const [tx, ty] = lab(TUB);
  const [lx, ly] = lab(PLANTER);
  const show = f > 70;
  return (
    <AbsoluteFill>
      <BeachScene camera={cam} />
      <TopTag from={8} size={50}>
        THE POOL DECK
      </TopTag>
      {show ? (
        <>
          <Label text="POOL" x={px - 150} y={py - 150} pinX={px} pinY={py} from={at(15, "S22:pool#2") - 4} fontSize={30} />
          <Label text="HOT TUB" x={tx + 160} y={ty - 160} pinX={tx} pinY={ty} from={at(15, "S22:hot") - 4} fontSize={30} />
          <Label text="PLANTERS" x={lx - 120} y={ly + 120} pinX={lx} pinY={ly} from={at(15, "S22:planters") - 4} fontSize={30} />
        </>
      ) : null}
    </AbsoluteFill>
  );
};

const DECK_CAM = { position: [34, 20, 92] as [number, number, number], target: [-4, -1.5, 28] as [number, number, number], fov: 42 };

/** 16: the deck becomes see-through: the garage below. */
const Shot16: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [38, 30, 100], target: [-4, -0.5, 27], fov: 42 }, DECK_CAM, shotLen(16), f);
  return (
    <AbsoluteFill>
      <BeachScene camera={cam} deck={{ deck: ramp(f, 4, 40, 1, 0.3), cols: 0 }} />
      <TopTag from={6} size={50}>
        PARKING GARAGE BELOW
      </TopTag>
    </AbsoluteFill>
  );
};

/** 17: same system — the deck slab and the garage columns glow. */
const Shot17: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt(DECK_CAM, { position: [28, 14, 80], target: [-4, -1.5, 29], fov: 42 }, shotLen(17), f);
  return (
    <AbsoluteFill>
      <BeachScene camera={cam} deck={{ deck: 0.3, glow: ramp(f, at(17, "S25:slab") - 6, at(17, "S25:slab") + 10), cols: ramp(f, at(17, "S25:columns") - 4, at(17, "S25:columns") + 26) }} />
      <TopTag from={8} size={46}>
        SAME SYSTEM: SLAB ON COLUMNS
      </TopTag>
    </AbsoluteFill>
  );
};

/** 18: push in under the deck to one column top; freeze into a clean section with a gold ring. */
const Shot18: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(18, 0);
  // Push in toward the column, stopping just above the see-through deck (never through the garage wall).
  const cam = camAt({ position: [24, 12, 66], target: [-2, -1, 31], fov: 42 }, { position: [16, 1.8, 49], target: [2, -1.6, 35], fov: 44 }, b, f);
  const sw = ramp(f, b - 8, b + 6);
  return (
    <AbsoluteFill>
      {sw < 1 ? (
        <AbsoluteFill style={{ opacity: 1 - sw }}>
          <BeachScene camera={cam} deck={{ deck: ramp(f, 0, b * 0.6, 0.3, 0.6), glow: ramp(f, 0, 20, 1, 0) }} />
        </AbsoluteFill>
      ) : null}
      {sw > 0 ? (
        <AbsoluteFill style={{ opacity: sw }}>
          <Blueprint>
            <SlabSection ring={ramp(f, b + 10, b + 30)} rebar="none" />
            <TopTag from={b + 24} size={46}>
              WHERE THE SLAB MEETS THE COLUMN
            </TopTag>
          </Blueprint>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

export const CH2: Record<number, React.FC> = { 10: Shot10, 11: Shot11, 12: Shot12, 13: Shot13, 14: Shot14, 15: Shot15, 16: Shot16, 17: Shot17, 18: Shot18 };
