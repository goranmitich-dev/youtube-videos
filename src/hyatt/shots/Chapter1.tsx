import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import { GridBackground, lerp, SlowZoom, useEnter } from "../../grid/ui";
import { RodDiagram } from "../diagrams";
import { AtriumShot } from "../three/AtriumScene";
import { colors, fonts } from "../theme";
import { at, beatAt, Blueprint, PlaceTag, ramp, shotLen, Statement, Tag, TopTag } from "./common";

/** 1: fade up on the empty atrium at golden hour; slow push-in. */
const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(1);
  return (
    <AbsoluteFill style={{ opacity: ramp(f, 0, 24) }}>
      <AtriumShot d={d} mood="evening" from={{ position: [20, 3, 15], target: [-4, 9, -4], fov: 55 }} to={{ position: [16, 3.6, 11], target: [-4, 9.5, -4], fov: 55 }} />
      <PlaceTag text="KANSAS CITY · JULY 17, 1981" from={20} />
    </AbsoluteFill>
  );
};

/** 2: the tea dance: band on its riser, silhouettes dancing; slow orbit. */
const Shot2: React.FC = () => {
  const d = shotLen(2);
  return (
    <AbsoluteFill>
      <AtriumShot d={d} mood="evening" dancers={70} band onWalkways={26} from={{ position: [-19, 4.5, -12], target: [1, 3, 3], fov: 55 }} to={{ position: [-21, 5.5, -5], target: [1, 3.5, 3], fov: 55 }} />
      <TopTag from={10}>~1,600 PEOPLE</TopTag>
    </AbsoluteFill>
  );
};

/** 3: low angle up at the second- and fourth-floor walkways, people at the rails. */
const Shot3: React.FC = () => {
  const d = shotLen(3);
  return (
    <AbsoluteFill>
      <AtriumShot d={d} mood="evening" onWalkways={40} rodsBright from={{ position: [3, 1.6, -9], target: [-5, 10, 1], fov: 62 }} to={{ position: [3, 1.7, -6.5], target: [-5, 10.5, 2], fov: 60 }} />
    </AbsoluteFill>
  );
};

/** 4: push toward the stacked walkways; on "fall" the picture dims to near-black (no collapse shown). */
const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(4);
  const fall = at(4, "S5:fall");
  return (
    <AbsoluteFill>
      <AtriumShot d={d} mood="evening" onWalkways={30} dancers={40} from={{ position: [13, 6, 11], target: [-5, 8.5, -2], fov: 50 }} to={{ position: [8, 7.4, 6], target: [-5, 8.5, -2], fov: 48 }} />
      <TopTag from={8} color={colors.warm}>
        7:05 P.M.
      </TopTag>
      <AbsoluteFill style={{ background: "#04060c", opacity: ramp(f, fall - 4, fall + 26, 0, 0.94) }} />
    </AbsoluteFill>
  );
};

/** 5: dark card: 114 KILLED, then 200+ INJURED. Quiet, slow drift. */
const Shot5: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(5);
  const b = beatAt(5, 0);
  const line = (text: string, from: number, size: number, color: string) => {
    const p = ramp(f, from, from + 18);
    return <div style={{ fontFamily: fonts.serif, fontWeight: 600, fontSize: size, color, opacity: p, letterSpacing: 6, translate: `0 ${lerp(14, 0, p)}px` }}>{text}</div>;
  };
  return (
    <AbsoluteFill style={{ background: "#05070d" }}>
      <SlowZoom durationInFrames={d} to={1.04}>
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", gap: 26, paddingBottom: 80 }}>
          {line("114 KILLED", 6, 120, colors.white)}
          {line("200+ INJURED", b, 70, "#b9c0cc")}
        </AbsoluteFill>
      </SlowZoom>
    </AbsoluteFill>
  );
};

/** 6: the atrium empty and cool-lit; slow pull back; the name of the event. */
const Shot6: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(6);
  return (
    <AbsoluteFill style={{ opacity: ramp(f, 0, 12) }}>
      <AtriumShot d={d} mood="after" from={{ position: [13, 5.5, 9], target: [-4, 8, -3], fov: 52 }} to={{ position: [17, 6.2, 13], target: [-4, 8, -3], fov: 52 }} />
      <TopTag from={6} size={46}>
        THE HYATT REGENCY WALKWAY COLLAPSE
      </TopTag>
    </AbsoluteFill>
  );
};

/** A projector slide with the one-rod and two-rod drawings side by side. */
export const LectureSlide: React.FC<{ d: number; caption?: React.ReactNode; captionFrom?: number }> = ({ d, caption, captionFrom = 0 }) => {
  const f = useCurrentFrame();
  const flicker = 0.97 + 0.03 * Math.sin(f / 3.1) * Math.sin(f / 7.3);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 40%, #1d2436 0%, #07090f 70%)" }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.08} origin="50% 42%">
        {/* screen */}
        <div style={{ position: "absolute", left: 180, top: 170, width: 1560, height: 600, background: colors.blue, boxShadow: "0 0 120px rgba(120,160,255,0.25)", opacity: flicker, overflow: "hidden" }}>
          <div style={{ position: "absolute", left: -55, top: 0, width: 1920, height: 1080, scale: "0.5556", transformOrigin: "0 0" }}>
            <Blueprint>
              <RodDiagram mode="original" labels={1} />
            </Blueprint>
          </div>
          <div style={{ position: "absolute", left: 725, top: 0, width: 1920, height: 1080, scale: "0.5556", transformOrigin: "0 0" }}>
            <Blueprint>
              <RodDiagram mode="asbuilt" labels={1} double={1} load4={1} />
            </Blueprint>
          </div>
          <div style={{ position: "absolute", left: 778, top: 0, width: 4, height: 600, background: colors.line, opacity: 0.5 }} />
          {(["ORIGINAL", "AS BUILT"] as const).map((t, i) => (
            <div key={t} style={{ position: "absolute", left: 20 + i * 780, top: 520, width: 740, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, letterSpacing: 6, color: i ? colors.overload : colors.line }}>
              {t}
            </div>
          ))}
          {caption ? (
            <div style={{ position: "absolute", left: 0, right: 0, bottom: 30, textAlign: "center" }}>
              <Tag from={captionFrom} size={40}>
                {caption}
              </Tag>
            </div>
          ) : null}
        </div>
        {/* rows of empty lecture seats, silhouetted */}
        {[0, 1, 2].map((r) => (
          <div key={r} style={{ position: "absolute", left: -40, right: -40, top: 880 + r * 70, height: 90, background: `repeating-linear-gradient(90deg, #0b0e16 0 90px, #121725 90px 104px)`, borderRadius: "40px 40px 0 0", opacity: 0.95 }} />
        ))}
      </SlowZoom>
    </AbsoluteFill>
  );
};

/** 7: the drawing every engineering student sees. */
const Shot7: React.FC = () => <LectureSlide d={shotLen(7)} />;

/** 8: blueprint close-up: one rod, one nut, one change. */
const Shot8: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(8);
  const rod = at(8, "S10:rod");
  const nut = at(8, "S10:nut");
  const change = at(8, "S10:change");
  const word = (text: string, from: number, color: string = colors.white) => {
    const p = useEnter(from, 14, 14);
    return (
      <span style={{ opacity: p, display: "inline-block", translate: `0 ${lerp(20, 0, p)}px`, color }}>
        {text}
      </span>
    );
  };
  return (
    <Blueprint>
      <SlowZoom durationInFrames={d} from={1.25} to={1.4} origin="50% 52%">
        <RodDiagram mode="asbuilt" rodGlow={ramp(f, rod, rod + 10) * (1 - ramp(f, nut, nut + 10))} focus4={ramp(f, nut, nut + 10)} load4={ramp(f, change, change + 12)} double={ramp(f, change + 6, change + 24)} labels={0.6} />
      </SlowZoom>
      <div style={{ position: "absolute", top: 96, width: "100%", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 52, letterSpacing: 5, color: colors.white, textShadow: "0 3px 12px rgba(0,0,0,0.6)" }}>
        {word("ONE ROD", rod)} {word(" · ONE NUT", nut)} {word(" · ONE CHANGE", change, colors.overload)}
      </div>
    </Blueprint>
  );
};

/** 9: a post-mortem report: cover, then it opens; "CAREFULLY." */
const Shot9: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(9);
  const open = beatAt(9, 0);
  const care = beatAt(9, 1);
  const flip = ramp(f, open, open + 24, 0, 1, Easing.inOut(Easing.cubic));
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, #3a2c22 0%, #1a130e 75%)" }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.08} origin="50% 45%">
        {/* the page under the cover */}
        <div style={{ position: "absolute", left: 610, top: 150, width: 700, height: 760, background: "#efe9da", boxShadow: "8px 12px 0 rgba(0,0,0,0.35)", padding: 60, fontFamily: fonts.mono, color: "#2a2a2a" }}>
          <div style={{ fontSize: 34, fontWeight: 600, letterSpacing: 3 }}>1. SUMMARY</div>
          {[0, 1, 2, 3, 4, 5, 6].map((i) => (
            <div key={i} style={{ height: 14, background: "#cfc7b4", marginTop: 34, width: `${[92, 80, 88, 60, 85, 70, 40][i]}%`, opacity: ramp(f, open + 12 + i * 3, open + 20 + i * 3) }} />
          ))}
        </div>
        {/* cover, hinged on the left */}
        <div
          style={{
            position: "absolute",
            left: 610,
            top: 150,
            width: 700,
            height: 760,
            background: "#22324f",
            border: "3px solid #0e1526",
            boxShadow: "8px 12px 0 rgba(0,0,0,0.35)",
            transformOrigin: "0% 50%",
            transform: flip > 0 ? `perspective(2200px) rotateY(${-flip * 105}deg)` : undefined,
            opacity: flip > 0.85 ? 0 : 1,
            backfaceVisibility: "hidden",
            display: "flex",
            flexDirection: "column",
            justifyContent: "center",
            alignItems: "center",
            gap: 30,
          }}
        >
          <div style={{ position: "absolute", right: -3, top: 90, width: 46, height: 120, background: colors.overload }} />
          <div style={{ fontFamily: fonts.mono, color: colors.line, fontSize: 30, letterSpacing: 6, opacity: 0.7 }}>PROJECT FILE · 1981</div>
          <div style={{ fontFamily: fonts.serif, color: colors.white, fontWeight: 700, fontSize: 72, textAlign: "center", lineHeight: 1.1 }}>
            Project
            <br />
            Post-Mortem
          </div>
          <div style={{ fontFamily: fonts.mono, color: colors.line, fontSize: 28, letterSpacing: 4, opacity: 0.7 }}>HYATT REGENCY · KANSAS CITY</div>
        </div>
      </SlowZoom>
      {f >= care - 2 ? <Statement text="CAREFULLY." size={92} from={care} color={colors.warm} style={{ marginTop: 760, textShadow: "0 4px 20px rgba(0,0,0,0.8)" }} /> : null}
    </AbsoluteFill>
  );
};

/** 10: title card over the empty atrium, rods catching the last light. */
const Shot10: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(10);
  const p = ramp(f, 6, 28);
  return (
    <AbsoluteFill>
      <AtriumShot d={d} mood="evening" rodsBright from={{ position: [16, 2.5, 13], target: [-5, 11, -3], fov: 55 }} to={{ position: [14, 2.8, 11], target: [-5, 11.5, -3], fov: 55 }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(10,12,20,0.15) 0%, rgba(10,12,20,0.55) 100%)" }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", gap: 18, paddingBottom: 60 }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 150, color: colors.white, letterSpacing: 6, opacity: p, scale: String(lerp(0.95, 1, p)), textShadow: "0 6px 30px rgba(0,0,0,0.7)" }}>One Changed Rod</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, letterSpacing: 8, color: colors.warm, opacity: ramp(f, 22, 40), textShadow: "0 3px 14px rgba(0,0,0,0.8)" }}>
          THE HYATT REGENCY WALKWAY COLLAPSE · 1981
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "#000", opacity: ramp(f, d - 10, d, 0, 0.0) }} />
    </AbsoluteFill>
  );
};

export const CH1: Record<number, React.FC> = { 1: Shot1, 2: Shot2, 3: Shot3, 4: Shot4, 5: Shot5, 6: Shot6, 7: Shot7, 8: Shot8, 9: Shot9, 10: Shot10 };

/** Shared with later chapters. */
export { GridBackground };
