import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { toScreen } from "../../gimli/three/World";
import { clamp, lerp, SlowZoom, useEnter } from "../../grid/ui";
import { LoadArrow, RodDiagram, ROOF_Y } from "../diagrams";
import { CityMap, HotelExterior } from "../scenes";
import { STACK_X, THIRD_X, Y2, Y3, Y4 } from "../three/Atrium";
import { AtriumShot, camAt } from "../three/AtriumScene";
import { colors, fonts } from "../theme";
import { at, beatAt, Blueprint, ramp, shotLen, Tag, TopTag } from "./common";
import type { CameraSpec } from "../../gimli/three/World";

/** A label pinned to a 3D point, following the camera. */
const Pin3D: React.FC<{ cam: CameraSpec; p: [number, number, number]; from: number; children: React.ReactNode; color?: string; dy?: number }> = ({ cam, p, from, children, color, dy = -60 }) => {
  const [x, y] = toScreen(cam, p);
  return (
    <div style={{ position: "absolute", left: x, top: y + dy, translate: "-50% -50%" }}>
      <Tag from={from} size={38} color={color}>
        {children}
      </Tag>
    </div>
  );
};

/** 11: the new hotel on opening day. */
const Shot11: React.FC = () => {
  const d = shotLen(11);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06} origin="50% 60%">
        <HotelExterior time="day" flags />
      </SlowZoom>
      <TopTag from={6}>OPENED JULY 1980</TopTag>
    </AbsoluteFill>
  );
};

/** 12: Kansas City map, Crown Center highlighted, pin on the hotel. */
const Shot12: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(12);
  const cc = at(12, "S15:Crown");
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.0} to={1.18} origin="53% 57%">
        <CityMap highlight={ramp(f, cc, cc + 14)} pin={ramp(f, cc + 20, cc + 30)} />
      </SlowZoom>
      <TopTag from={4}>KANSAS CITY</TopTag>
    </AbsoluteFill>
  );
};

/** 13: rise from the lobby floor up through the atrium to the glass roof. */
const Shot13: React.FC = () => {
  const d = shotLen(13);
  const at3 = at(13, "S16:three");
  return (
    <AbsoluteFill>
      <AtriumShot d={d} mood="day" from={{ position: [8, 1.7, 12], target: [-2, 5, -4], fov: 60 }} to={{ position: [10, 15, 13], target: [-1, 11, -6], fov: 60 }} />
      <TopTag from={at3}>THE ATRIUM · 3 WALKWAYS</TopTag>
    </AbsoluteFill>
  );
};

const SIDE_FROM: CameraSpec = { position: [-23, 8, 0], target: [4, 8, 0], fov: 62 };
const SIDE_TO: CameraSpec = { position: [-22, 8.4, 3], target: [4, 8, 0], fov: 60 };

/** 14: the walkways link the tower and the function block; floors labeled. */
const Shot14: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(14);
  const cam = camAt(SIDE_FROM, SIDE_TO, d, f);
  const second = at(14, "S17:second");
  const third = at(14, "S17:third");
  const fourth = at(14, "S17:fourth");
  return (
    <AbsoluteFill>
      <AtriumShot d={d} mood="day" from={SIDE_FROM} to={SIDE_TO} />
      <Pin3D cam={cam} p={[STACK_X, Y2, -4]} from={second} dy={60}>
        2ND FLOOR
      </Pin3D>
      <Pin3D cam={cam} p={[THIRD_X, Y3, 6]} from={third}>
        3RD FLOOR
      </Pin3D>
      <Pin3D cam={cam} p={[STACK_X, Y4, -4]} from={fourth} dy={-70}>
        4TH FLOOR
      </Pin3D>
    </AbsoluteFill>
  );
};

/** 15: from above: the third-floor walkway runs off to one side. */
const Shot15: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(15);
  return (
    <AbsoluteFill>
      <AtriumShot d={d} mood="day" glow3={ramp(f, 8, 20)} from={{ position: [22, 16, 15], target: [1, 6, -3], fov: 55 }} to={{ position: [21, 16.5, 12], target: [1, 6, -3], fov: 55 }} />
      <TopTag from={10} color={colors.warm}>
        3RD FLOOR: OFFSET
      </TopTag>
    </AbsoluteFill>
  );
};

/** 16: side view: the fourth-floor walkway directly above the second. */
const Shot16: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(16);
  const from: CameraSpec = { position: [12, 7, 10], target: [-5, 8, -2], fov: 50 };
  const to: CameraSpec = { position: [10, 7.4, 8], target: [-5, 8, -2], fov: 50 };
  const cam = camAt(from, to, d, f);
  const a = toScreen(cam, [STACK_X, Y4 - 0.6, 0]);
  const b = toScreen(cam, [STACK_X, Y2 + 0.4, 0]);
  const g = ramp(f, 6, 18);
  const dash = ramp(f, 20, 40);
  return (
    <AbsoluteFill>
      <AtriumShot d={d} mood="day" hideThird glow4={g} glow2={g} from={from} to={to} />
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <line x1={a[0]} y1={a[1]} x2={lerp(a[0], b[0], dash)} y2={lerp(a[1], b[1], dash)} stroke={colors.warm} strokeWidth={6} strokeDasharray="18 12" />
      </svg>
      <TopTag from={10} color={colors.warm}>
        4TH DIRECTLY ABOVE 2ND
      </TopTag>
    </AbsoluteFill>
  );
};

/** A walkway sketched on columns, crossed out. */
const ColumnsSketch: React.FC<{ p: number; cross: number }> = ({ p, cross }) => (
  <div style={{ position: "absolute", left: 1180, top: 600, width: 620, height: 340, background: "#efe9da", border: "3px solid #1a1a1a", boxShadow: "8px 10px 0 rgba(0,0,0,0.35)", opacity: p, scale: String(lerp(0.9, 1, p)) }}>
    <svg width={620} height={340} viewBox="0 0 620 340">
      <rect x={60} y={110} width={500} height={26} fill="none" stroke="#1a1a1a" strokeWidth={5} />
      {[110, 310, 510].map((x) => (
        <rect key={x} x={x - 12} y={136} width={24} height={160} fill="none" stroke="#1a1a1a" strokeWidth={5} />
      ))}
      <line x1={30} y1={300} x2={590} y2={300} stroke="#1a1a1a" strokeWidth={4} />
      <g stroke={colors.overload} strokeWidth={16} strokeLinecap="round" opacity={cross}>
        <line x1={80} y1={60} x2={80 + 460 * clamp(cross * 2)} y2={60 + 250 * clamp(cross * 2)} />
        <line x1={540} y1={60} x2={540 - 460 * clamp(cross * 2 - 1)} y2={60 + 250 * clamp(cross * 2 - 1)} />
      </g>
    </svg>
  </div>
);

/** 17: camera tilts up from the walkways to the roof; beat: no columns. */
const Shot17: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(17);
  const b = beatAt(17, 0);
  return (
    <AbsoluteFill>
      <AtriumShot d={d} mood="day" from={{ position: [10, 3, 10], target: [-5, 7, -2], fov: 55 }} to={{ position: [10, 3, 10], target: [-5, 16, -2], fov: 55 }} />
      <ColumnsSketch p={ramp(f, b - 4, b + 8)} cross={ramp(f, b + 8, b + 30)} />
      {f >= b ? (
        <TopTag from={b + 10} color={colors.overload}>
          NO COLUMNS
        </TopTag>
      ) : null}
    </AbsoluteFill>
  );
};

/** 18: close-up of the hanger rods; slow pan along them. */
const Shot18: React.FC = () => {
  const d = shotLen(18);
  return (
    <AbsoluteFill>
      <AtriumShot d={d} mood="day" rodsBright hideThird from={{ position: [1, 9, 12], target: [-5, 13, -2], fov: 45 }} to={{ position: [1, 9.5, 3], target: [-5, 13.5, -9], fov: 45 }} />
      <TopTag from={10}>HUNG FROM THE ROOF</TopTag>
    </AbsoluteFill>
  );
};

/** 19: an architect's doodle of a floating bridge; then an engineer's calculator. */
const Shot19: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(19);
  const b = beatAt(19, 0);
  const draw = ramp(f, 2, 30);
  const calc = useEnter(b, 16, 16);
  return (
    <AbsoluteFill style={{ background: "#e9e2cf" }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
          {/* notebook lines */}
          {Array.from({ length: 16 }, (_, i) => (
            <line key={i} x1={0} y1={120 + i * 62} x2={1920} y2={120 + i * 62} stroke="#a9c3d9" strokeWidth={2} />
          ))}
          <line x1={180} y1={0} x2={180} y2={1080} stroke="#d98b8b" strokeWidth={3} />
          {/* floating bridge */}
          <path d="M360,560 C560,540 900,540 1100,560" stroke="#2a2a2a" strokeWidth={8} fill="none" strokeDasharray={900} strokeDashoffset={900 * (1 - draw)} strokeLinecap="round" />
          <path d="M360,590 C560,570 900,570 1100,590" stroke="#2a2a2a" strokeWidth={5} fill="none" strokeDasharray={900} strokeDashoffset={900 * (1 - draw)} strokeLinecap="round" />
          {[460, 730, 1000].map((x, i) => (
            <line key={x} x1={x} y1={240} x2={x} y2={548} stroke="#2a2a2a" strokeWidth={3} strokeDasharray="10 12" opacity={ramp(f, 14 + i * 4, 24 + i * 4)} />
          ))}
          {/* sparkles */}
          {[
            [420, 470],
            [1060, 480],
            [760, 650],
          ].map(([x, y], i) => {
            const s = ramp(f, 24 + i * 5, 34 + i * 5) * (1 + 0.15 * Math.sin(f / 5 + i));
            return <path key={i} d={`M${x},${y - 30 * s} L${x + 8 * s},${y - 8 * s} L${x + 30 * s},${y} L${x + 8 * s},${y + 8 * s} L${x},${y + 30 * s} L${x - 8 * s},${y + 8 * s} L${x - 30 * s},${y} L${x - 8 * s},${y - 8 * s}Z`} fill={colors.gold} />;
          })}
          <path d="M600,780 c-40,-60 60,-90 60,-20 c0,-70 100,-40 60,20 l-60,60z" fill={colors.overload} opacity={ramp(f, 30, 40)} />
        </svg>
        {/* calculator */}
        <div style={{ position: "absolute", left: 1300, top: 330, width: 330, height: 470, background: "#2b2f38", borderRadius: 24, border: "4px solid #111", opacity: calc, translate: `${lerp(80, 0, calc)}px 0`, rotate: "6deg", padding: 26 }}>
          <div style={{ height: 90, background: "#a9c39a", borderRadius: 8, fontFamily: fonts.mono, fontSize: 52, textAlign: "right", padding: "12px 16px", color: "#1a2a1a" }}>OK ✓</div>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 14, marginTop: 24 }}>
            {Array.from({ length: 16 }, (_, i) => (
              <div key={i} style={{ height: 56, background: i % 4 === 3 ? colors.orange : "#4a505c", borderRadius: 8 }} />
            ))}
          </div>
        </div>
      </SlowZoom>
      <div style={{ position: "absolute", top: 110, left: 0, right: 0, display: "flex", justifyContent: "center", gap: 60 }}>
        <Tag from={8} size={46} color={colors.white}>
          ARCHITECTS: ♥
        </Tag>
        {f >= b ? (
          <Tag from={b + 4} size={46} color={colors.white}>
            ENGINEERS: ✓
          </Tag>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

/** 20: the load path: walkway → rod → roof → walls; the roof connection glows. */
const Shot20: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(20);
  const g = beatAt(20, 0);
  const up = ramp(f, 20, 90);
  const down = ramp(f, 95, 140);
  const wall = (x: number) => (
    <g>
      <rect x={x - 18} y={ROOF_Y} width={36} height={880} fill="rgba(233,241,251,0.12)" stroke={colors.line} strokeWidth={3} />
    </g>
  );
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={0.86} to={0.9} origin="50% 96%">
        <RodDiagram mode="original" up={up < 1 ? up : 1.01} labels={0.8} rodGlow={ramp(f, 20, 40)} load4={ramp(f, 6, 16) * (1 - ramp(f, 30, 40))} load2={ramp(f, 6, 16) * (1 - ramp(f, 30, 40))} />
        <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
          {wall(300)}
          {wall(1620)}
          <LoadArrow x={300} y={ROOF_Y + 40} len={700 * down} opacity={down > 0 ? 1 : 0} />
          <LoadArrow x={1620} y={ROOF_Y + 40} len={700 * down} opacity={down > 0 ? 1 : 0} />
          <circle cx={960} cy={ROOF_Y} r={60} fill="none" stroke={colors.gold} strokeWidth={8} opacity={ramp(f, g, g + 10) * (0.7 + 0.3 * Math.sin(f / 6))} />
        </svg>
      </SlowZoom>
      <TopTag from={8} size={46}>
        EVERYTHING HANGS FROM SOMETHING
      </TopTag>
    </Blueprint>
  );
};

export const CH2: Record<number, React.FC> = { 11: Shot11, 12: Shot12, 13: Shot13, 14: Shot14, 15: Shot15, 16: Shot16, 17: Shot17, 18: Shot18, 19: Shot19, 20: Shot20 };
