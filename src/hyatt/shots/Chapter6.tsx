import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { SlowZoom } from "../../grid/ui";
import { B4_Y, BoxBeam, ROD1_X, RodDiagram } from "../diagrams";
import { colors } from "../theme";
import { AtriumShot } from "../three/AtriumScene";
import { at, Blueprint, PlaceTag, ramp, shotLen, TopTag } from "./common";

type V3 = [number, number, number];
const cam = (position: V3, target: V3, fov = 55) => ({ position, target, fov });

/** 62: the tea dance, early evening; the band on its riser. */
const Shot62: React.FC = () => {
  const d = shotLen(62);
  return (
    <AbsoluteFill>
      <AtriumShot d={d} mood="evening" dancers={34} band from={cam([16, 4.5, -12], [-2, 3, 6], 58)} to={cam([11, 3.2, -2], [-1, 2.2, 10], 54)} />
      <PlaceTag text="KANSAS CITY · JULY 17, 1981 · TEA DANCE" from={6} />
    </AbsoluteFill>
  );
};

/** 63: dancers on the floor; the camera rises to people on the walkways looking down. */
const Shot63: React.FC = () => {
  const d = shotLen(63);
  return <AtriumShot d={d} mood="evening" dancers={44} band onWalkways={36} from={cam([13, 1.8, 2], [-3, 2.2, 4], 58)} to={cam([18, 6.5, 12], [-5, 6.5, -2], 56)} />;
};

/** 64: side view of the 2nd-floor walkway, people along the rail. */
const Shot64: React.FC = () => {
  const d = shotLen(64);
  return (
    <AbsoluteFill>
      <AtriumShot d={d} mood="evening" dancers={44} onWalkways={60} hideThird from={cam([9, 4.2, 9], [-5, 5.4, -3], 52)} to={cam([8, 4.4, 7], [-5, 5.5, -4], 50)} />
      <TopTag from={10} color={colors.warm}>
        2ND FLOOR: ~40
      </TopTag>
    </AbsoluteFill>
  );
};

/** 65: tilt up to the 4th-floor walkway directly above. */
const Shot65: React.FC = () => {
  const d = shotLen(65);
  return (
    <AbsoluteFill>
      <AtriumShot d={d} mood="evening" dancers={44} onWalkways={60} hideThird from={cam([8, 4.4, 7], [-5, 5.5, -4], 50)} to={cam([8, 4.6, 6], [-5, 12.5, -4], 50)} />
      <TopTag from={20} color={colors.warm} top={100}>
        4TH FLOOR: ~16–20
      </TopTag>
    </AbsoluteFill>
  );
};

/** Small crack marks around the 4th-floor nut (drawn in diagram coordinates). */
const Cracks: React.FC<{ p: number }> = ({ p }) => {
  const x = ROD1_X;
  const y = B4_Y + 64;
  const lines = [
    `M${x - 40},${y - 4} l-18,-14 l-10,10 l-16,-8`,
    `M${x + 40},${y - 4} l20,-12 l8,12 l18,-6`,
    `M${x - 34},${y + 30} l-22,14 l-6,-10`,
    `M${x + 34},${y + 30} l20,16 l10,-8`,
  ];
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
      {lines.map((l, i) => (
        <path key={i} d={l} stroke={colors.overload} strokeWidth={4} fill="none" strokeLinecap="round" strokeDasharray={120} strokeDashoffset={120 * (1 - ramp(p, i * 0.2, i * 0.2 + 0.3))} />
      ))}
    </svg>
  );
};

/** Sound-wave icon. */
const Wave: React.FC<{ from: number }> = ({ from }) => {
  const f = useCurrentFrame();
  const g = f - from;
  return (
    <div style={{ position: "absolute", left: 1380, top: 470, display: "flex", gap: 10, alignItems: "center", opacity: ramp(f, from, from + 8) }}>
      {Array.from({ length: 9 }, (_, i) => {
        const h = 16 + 70 * Math.abs(Math.sin(g / 5 + i * 1.3)) * Math.exp(-Math.abs(i - 4) / 3);
        return <div key={i} style={{ width: 12, height: h, borderRadius: 6, background: colors.load }} />;
      })}
    </div>
  );
};

/** 66: close-up of the 4th-floor connection; popping sounds. */
const Shot66: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(66);
  const pop = at(66, "S90:popping");
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.7} to={1.85} origin={`${(ROD1_X / 1920) * 100}% ${((B4_Y + 64) / 1080) * 100}%`}>
        <RodDiagram mode="asbuilt" load4={1} double={1} focus4={0.6} labels={0} />
        <Cracks p={ramp(f, pop - 4, pop + 40, 0, 1, Easing.linear)} />
      </SlowZoom>
      <Wave from={pop - 4} />
      <TopTag from={pop} size={52}>
        "POPPING SOUNDS"
      </TopTag>
    </Blueprint>
  );
};

/** 67: the 4th-floor beam drops a step at the connection. */
const Shot67: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(67);
  const drop = at(67, "S91:dropped");
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.25} to={1.32} origin="48% 50%">
        <RodDiagram mode="asbuilt" labels={0.6} fail={ramp(f, drop - 3, drop + 5, 0, 1, Easing.in(Easing.quad))} />
      </SlowZoom>
    </Blueprint>
  );
};

/** 68: cutaway: the nut pulls through the box beam. */
const Shot68: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(68);
  const c = at(68, "S92:connections");
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06}>
        <BoxBeam load={1} labels={0} tear={ramp(f, c, d - 30, 0, 1, Easing.inOut(Easing.quad))} />
      </SlowZoom>
      <TopTag from={c + 20} color={colors.overload} size={54}>
        CONNECTIONS FAILED
      </TopTag>
    </Blueprint>
  );
};

/** 69: the 4th-floor walkway drops onto the 2nd, both drop to the floor line; the drawing fades to dark. */
const Shot69: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(69);
  const keys = [at(69, "S93:came"), at(69, "S93:walkway#2"), at(69, "S93:both"), at(69, "S93:crowded")];
  const fall = interpolate(f, keys, [0, 0.45, 0.5, 0.9], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.quad) });
  const dark = ramp(f, d - 40, d - 4);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ opacity: 1 - dark }}>
        <Blueprint>
          <AbsoluteFill style={{ scale: "0.85", transformOrigin: "50% 20%" }}>
            <SlowZoom durationInFrames={d} from={1.0} to={1.04} origin="50% 40%">
              <RodDiagram mode="asbuilt" labels={0.6 * (1 - ramp(fall, 0.15, 0.35))} fail={1} fall={fall} />
            </SlowZoom>
          </AbsoluteFill>
        </Blueprint>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** 70: dark, then the empty atrium in cool dim light; music only. */
const Shot70: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(70);
  return (
    <AbsoluteFill style={{ background: "#05070b" }}>
      <AbsoluteFill style={{ opacity: ramp(f, 24, 70) }}>
        <AtriumShot d={d} mood="after" from={cam([14, 2.4, 14], [-4, 6, -3], 60)} to={cam([11, 2.6, 10], [-4, 6.6, -4], 58)} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const CH6: Record<number, React.FC> = { 62: Shot62, 63: Shot63, 64: Shot64, 65: Shot65, 66: Shot66, 67: Shot67, 68: Shot68, 69: Shot69, 70: Shot70 };
