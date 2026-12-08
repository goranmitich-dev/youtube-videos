import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { SlowZoom } from "../../grid/ui";
import { HotelExterior } from "../scenes";
import { colors, fonts } from "../theme";
import { beatAt, Blueprint, ramp, shotLen, TopTag } from "./common";

/** 71: outside at night, emergency lights on the glass, empty street. */
const Shot71: React.FC = () => {
  const d = shotLen(71);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.03} to={1.07} origin="52% 60%">
        <HotelExterior time="night" emergency={1} />
      </SlowZoom>
      <TopTag from={6}>THROUGH THE NIGHT</TopTag>
    </AbsoluteFill>
  );
};

/** 72: crane silhouettes above the atrium roof, slowly lifting. */
const Shot72: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(72);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.08} to={1.14} origin="52% 50%">
        <HotelExterior time="night" emergency={0.8} cranes={ramp(f, 0, d, 0.35, 1)} />
      </SlowZoom>
      <TopTag from={10}>CRANES</TopTag>
    </AbsoluteFill>
  );
};

/** 73: tents and lights on the drive. */
const Shot73: React.FC = () => {
  const d = shotLen(73);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.25} to={1.32} origin="78% 82%">
        <HotelExterior time="night" emergency={0.8} cranes={1} tents={1} />
      </SlowZoom>
      <TopTag from={6}>TRIAGE OUTSIDE</TopTag>
    </AbsoluteFill>
  );
};

/** 74: dawn over the hotel; the emergency lights still on. */
const Shot74: React.FC = () => {
  const d = shotLen(74);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.04} to={1.0} origin="50% 55%">
        <HotelExterior time="dawn" emergency={0.6} cranes={1} tents={1} />
      </SlowZoom>
      <TopTag from={6}>THE NEXT MORNING</TopTag>
    </AbsoluteFill>
  );
};

/** 75: quiet dark card: 114 died; second line 200+ injured. */
const Shot75: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(75, 0);
  const line = (text: string, from: number, size: number, color: string) => (
    <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: size, letterSpacing: 4, color, opacity: ramp(f, from, from + 22), translate: `0px ${(1 - ramp(f, from, from + 22)) * 16}px` }}>{text}</div>
  );
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, ${colors.blueDeep} 0%, #0a1424 80%)`, justifyContent: "center", alignItems: "center", gap: 20, paddingBottom: 80 }}>
      {line("114 DIED", 8, 150, colors.white)}
      {line("200+ INJURED", b, 76, colors.steelLight)}
    </AbsoluteFill>
  );
};

/** 76: one of the deadliest accidental structural collapses in U.S. history. */
const Shot76: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(76);
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06}>
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
          <div style={{ fontFamily: fonts.mono, fontSize: 36, letterSpacing: 6, color: colors.load, opacity: ramp(f, 4, 20) }}>FOR DECADES</div>
          <div style={{ marginTop: 30, maxWidth: 1400, textAlign: "center", fontFamily: fonts.serif, fontWeight: 700, fontSize: 84, lineHeight: 1.15, letterSpacing: 2, color: colors.white, opacity: ramp(f, 12, 32) }}>
            One of the deadliest accidental structural collapses in U.S. history
          </div>
        </AbsoluteFill>
      </SlowZoom>
    </Blueprint>
  );
};

export const CH7: Record<number, React.FC> = { 71: Shot71, 72: Shot72, 73: Shot73, 74: Shot74, 75: Shot75, 76: Shot76 };
