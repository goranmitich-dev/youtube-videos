import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import type { CameraSpec } from "../../gimli/three/World";
import { toScreen } from "../../gimli/three/World";
import { SlowZoom } from "../../grid/ui";
import { Memorial } from "../scenes";
import { colors, fonts } from "../theme";
import { camAt, AtriumShot } from "../three/AtriumScene";
import { Y2 } from "../three/Atrium";
import { LectureSlide } from "./Chapter1";
import { at, beatAt, PhotoPrint, ramp, shotLen, Tag, TopTag } from "./common";

/** 115: the hotel today; then the rebuilt atrium: one walkway, on columns. */
const Shot115: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(115);
  const b = beatAt(115, 0);
  const x = ramp(f, b - 10, b + 10);
  const from: CameraSpec = { position: [12, 3, 13], target: [-5, 3.2, -2], fov: 56 };
  const to: CameraSpec = { position: [10, 3.2, 10], target: [-5, 3.4, -3], fov: 54 };
  const g = d - b;
  const cam = camAt(from, to, g, f - b);
  const [cx, cy] = toScreen(cam, [-3.8, Y2 / 2, 0]);
  return (
    <AbsoluteFill>
      {x < 1 ? (
        <AbsoluteFill>
          <Img src={staticFile("hyatt/photos/hotel-today.jpg")} style={{ position: "absolute", inset: 0, width: 1920, height: 1080, objectFit: "cover", filter: "blur(28px) brightness(0.55)", scale: "1.1" }} />
          <SlowZoom durationInFrames={b + 10} from={1.0} to={1.05} origin="50% 50%">
            <PhotoPrint src="hyatt/photos/hotel-today.jpg" x={960} y={555} w={400} h={581} credit="Photo: Charvex, 2008 · public domain" />
          </SlowZoom>
          <TopTag from={6}>STILL THERE</TopTag>
        </AbsoluteFill>
      ) : null}
      {x > 0 ? (
        <AbsoluteFill style={{ opacity: x }}>
          <AtriumShot d={g} mood="rebuilt" rebuilt from={from} to={to} />
          <div style={{ position: "absolute", left: cx, top: cy, translate: "-50% -50%" }}>
            <Tag from={b + 14} size={36} color={colors.load}>
              ↓ COLUMNS
            </Tag>
          </div>
          <TopTag from={b + 6} size={46}>
            ONE WALKWAY · ON COLUMNS
          </TopTag>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** 116: the Skywalk Memorial across the street at dusk. */
const Shot116: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(116);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.0} to={1.1} origin="50% 58%">
        <Memorial glow={ramp(f, 10, 80, 0.4, 1)} />
      </SlowZoom>
      <TopTag from={10} color={colors.warm}>
        SKYWALK MEMORIAL · 2015
      </TopTag>
    </AbsoluteFill>
  );
};

/** 117: the lecture slide. */
const Shot117: React.FC = () => (
  <AbsoluteFill>
    <LectureSlide d={shotLen(117)} />
    <TopTag from={at(117, "S161:slide") - 8} top={60} size={44}>
      STILL ON THE SLIDE
    </TopTag>
  </AbsoluteFill>
);

/** 118: the slide's caption. */
const Shot118: React.FC = () => (
  <AbsoluteFill>
    <LectureSlide d={shotLen(118)} />
    <div style={{ position: "absolute", left: 0, right: 0, top: 830, display: "flex", justifyContent: "center" }}>
      <Tag from={at(118, "S162:small") - 4} size={46} color={colors.load}>
        A SMALL CHANGE CAN DOUBLE A LOAD
      </Tag>
    </div>
  </AbsoluteFill>
);

/** The end-card background: memorial at dusk with one continuous slow zoom across shots 119 and 120. */
const EndBg: React.FC<{ g: number }> = ({ g }) => {
  const total = shotLen(119) + shotLen(120);
  const s = 1.04 + 0.1 * Math.min(1, Math.max(0, g / total));
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ scale: String(s), transformOrigin: "50% 58%" }}>
        <Memorial />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "rgba(8,10,22,0.35)" }} />
    </AbsoluteFill>
  );
};

/** 119: the memorial at dusk; the title and date. */
const Shot119: React.FC = () => {
  const f = useCurrentFrame();
  const date = beatAt(119, 0);
  return (
    <AbsoluteFill>
      <EndBg g={f} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "flex-start", flexDirection: "column", gap: 26, paddingTop: 150 }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 92, letterSpacing: 3, color: colors.white, textShadow: "0 4px 30px rgba(0,0,0,0.7)", opacity: ramp(f, 4, 24) }}>The Hyatt Regency, Kansas City</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 46, letterSpacing: 8, color: colors.warm, textShadow: "0 4px 24px rgba(0,0,0,0.7)", opacity: ramp(f, date, date + 20) }}>JULY 17, 1981</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** 120: like-and-subscribe demo on the spoken words, then 20 s of end-screen space. */
const Shot120: React.FC = () => {
  const f = useCurrentFrame();
  const prev = shotLen(119);
  const b = at(120, "S165") - 10;
  const clickAt = (cue: string) => at(120, cue) - b;
  const outAt = at(120, "S167") + 40;
  const demo = f >= b - 6 && f < outAt + 12;
  const demoOp = ramp(f, b - 6, b + 4) * (1 - ramp(f, outAt, outAt + 12));
  const titleOp = 1 - ramp(f, b - 10, b + 4);
  return (
    <AbsoluteFill>
      <EndBg g={f + prev} />
      <AbsoluteFill style={{ background: "rgba(8,10,22,0.3)", opacity: ramp(f, b - 6, b + 6) }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "flex-start", flexDirection: "column", gap: 26, paddingTop: 150, opacity: titleOp }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 92, letterSpacing: 3, color: colors.white, textShadow: "0 4px 30px rgba(0,0,0,0.7)" }}>The Hyatt Regency, Kansas City</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 46, letterSpacing: 8, color: colors.warm, textShadow: "0 4px 24px rgba(0,0,0,0.7)" }}>JULY 17, 1981</div>
      </AbsoluteFill>
      {demo ? (
        <AbsoluteFill style={{ opacity: demoOp }}>
          <LikeSubscribe g={f - b} clicks={[clickAt("S165:like"), clickAt("S165:subscribe"), clickAt("S166:help")]} title="THANKS FOR WATCHING" />
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

export const CH11: Record<number, React.FC> = { 115: Shot115, 116: Shot116, 117: Shot117, 118: Shot118, 119: Shot119, 120: Shot120 };
