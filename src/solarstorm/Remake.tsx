import React from "react";
import { AbsoluteFill, Composition, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";
import { SolarCaptions } from "./Captions";
import { FPS, shotByNumber, timeline } from "./data";
import { COMMENT_END_FROM, COMMENT_MID_FROM, REMIND_FROM, remindClicks } from "./remind";
import { Shot8Title } from "./shots/ChA";
import { Shot137Lettering } from "./shots/ChF";
import { at, ramp, shotLen } from "./shots/common";
import { C, CommentCard, LikeSubscribe } from "./shots/kit";
import { SolarSound } from "./SolarStormVideo";

/**
 * Solar Superstorm, the photoreal remake (2026-12-30). The picture is thirteen chapter clips rendered in Blender
 * (public/solarstorm/r3d/chNN.mp4, or previs-chNN.mp4 for the small previs renders), each starting on its chapter's
 * first video frame. Everything else is the approved video's own: the timeline and its cuts, the captions, the
 * narration, the sound effects, the music (SolarSound) and the 2D cards (the title, like and subscribe, the comment
 * card, the end card), which are drawn here over the dimmed 3D picture.
 */
export type Clips = "previs" | "final";

export const chapters: { name: string; from: number; frames: number }[] = (() => {
  const out: { name: string; from: number; frames: number }[] = [];
  for (const s of timeline.shots) {
    const last = out[out.length - 1];
    if (!last || last.name !== s.chapter) out.push({ name: s.chapter, from: s.from, frames: 0 });
  }
  out.forEach((c, i) => (c.frames = (i + 1 < out.length ? out[i + 1].from : timeline.durationInFrames) - c.from));
  return out;
})();

const chId = (i: number) => `ch${String(i + 1).padStart(2, "0")}`;
export const chapterClip = (i: number, clips: Clips) => staticFile(`solarstorm/r3d/${clips === "previs" ? "previs-" : ""}${chId(i)}.mp4`);

const fill: React.CSSProperties = { width: "100%", height: "100%" };
const sh = shotByNumber;
/** Frames from shot n to the next shot, as the flat video holds it (can be a frame longer than shotLen). */
const held = (n: number) => (timeline.shots[n] ? timeline.shots[n].from : timeline.durationInFrames) - sh(n).from;

/** Darkens the 3D picture under a 2D card. */
const Scrim: React.FC<{ o: number; strength?: number }> = ({ o, strength = 0.78 }) => (
  <AbsoluteFill style={{ background: "#070b17", opacity: o * strength }} />
);

/** Shot 8: the title over the Sun's limb, with the old card's lettering, timing and light top scrim. */
const Title: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ opacity: ramp(f, 0, 10) }}>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(5,7,15,0.62) 0%, rgba(5,7,15,0.3) 55%, rgba(5,7,15,0) 78%)" }} />
      <Shot8Title f={f} />
    </AbsoluteFill>
  );
};

/** Shot 43 (the music-only hold): the picture holds a moment, then like and subscribe, then the comment card. */
const MidCards: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + sh(43).from - REMIND_FROM;
  const d = shotLen(43);
  const hold = 8;
  const cm = COMMENT_MID_FROM - sh(43).from;
  const out = interpolate(f, [d - 10, d], [1, 0], C);
  return (
    <>
      <Scrim o={ramp(f, hold - 6, hold + 4) * out} />
      <AbsoluteFill style={{ opacity: ramp(f, hold - 2, hold + 6) * (1 - ramp(f, cm - 12, cm - 4)) }}>
        <LikeSubscribe g={g} clicks={remindClicks()} />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: ramp(f, cm - 6, cm) * out }}>
        <CommentCard g={f - cm} />
      </AbsoluteFill>
    </>
  );
};

/** Shots 135 and 136: like and subscribe, then the comment card. */
const EndCards: React.FC = () => {
  const f = useCurrentFrame();
  const d135 = shotLen(135);
  const d136 = shotLen(136);
  const d = held(135) + d136;
  const k = f - held(135);
  const sub = at(135, "S212:subscribe");
  return (
    <>
      <Scrim o={interpolate(f, [0, 6, d - 10, d], [0, 1, 1, 0], C)} />
      <AbsoluteFill style={{ opacity: interpolate(f, [0, 6, d135 - 8, d135], [0, 1, 1, 0], C) }}>
        <LikeSubscribe g={f + 14} clicks={[at(135, "S212:like") + 14, sub + 14, sub + 30]} title="WAS THIS USEFUL?" />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: interpolate(k, [0, 6, d136 - 10, d136], [0, 1, 1, 0], C) }}>
        <CommentCard g={k - (COMMENT_END_FROM - sh(136).from)} />
      </AbsoluteFill>
    </>
  );
};

/**
 * Shot 137, the end card: the old lettering and timing over the aurora, then about 20 s of end-screen space. The scrim
 * lightens once the lettering has gone, and the picture fades to dark at the very end, as the old card did.
 */
const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const end = shotLen(137);
  const thanks = at(137, "S213");
  const shade = ramp(f, 0, 12) * interpolate(f, [thanks + 90, thanks + 130], [0.48, 0.15], C);
  return (
    <>
      <Scrim o={shade} strength={1} />
      <AbsoluteFill style={{ opacity: interpolate(f, [0, 12, end - 70, end - 10], [0, 1, 1, 0], C) }}>
        <Shot137Lettering f={f} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "#05070f", opacity: ramp(f, end - 70, end - 10) }} />
    </>
  );
};

/** The picture: the chapter clips back to back, then the 2D cards over them. `only` limits it to one chapter (0-based). */
export const Picture: React.FC<{ clips: Clips; only?: number }> = ({ clips, only }) => (
  <>
    {chapters.map((c, i) =>
      only !== undefined && only !== i ? null : (
        <Sequence key={c.from} name={`Chapter ${i + 1}: ${c.name}`} from={c.from} durationInFrames={c.frames} premountFor={2 * FPS}>
          <OffthreadVideo src={chapterClip(i, clips)} muted style={fill} />
        </Sequence>
      ),
    )}
    <Sequence name="Title card" from={sh(8).from} durationInFrames={held(8)}>
      <Title />
    </Sequence>
    <Sequence name="Like and subscribe, comment (mid)" from={sh(43).from} durationInFrames={held(43)}>
      <MidCards />
    </Sequence>
    <Sequence name="Like and subscribe, comment (end)" from={sh(135).from} durationInFrames={held(135) + held(136)}>
      <EndCards />
    </Sequence>
    <Sequence name="End card" from={sh(137).from} durationInFrames={held(137)}>
      <EndCard />
    </Sequence>
  </>
);

export const SolarRemake: React.FC<{ clips: Clips; from?: number; only?: number; noCaptions?: boolean; mark?: string }> = ({ clips, from = 0, only, noCaptions, mark }) => (
  <AbsoluteFill style={{ background: "#000" }}>
    <Sequence from={-from}>
      <Picture clips={clips} only={only} />
    </Sequence>
    <Sequence from={-from} layout="none">
      {noCaptions ? null : <SolarCaptions />}
      <SolarSound endFrame={timeline.durationInFrames} />
    </Sequence>
    {mark ? (
      <div style={{ position: "absolute", top: 28, right: 36, fontFamily: "Arial, sans-serif", fontWeight: 700, fontSize: 26, letterSpacing: 2, color: "rgba(244,239,226,0.7)" }}>{mark}</div>
    ) : null}
  </AbsoluteFill>
);

export const SolarRemakeCompositions: React.FC = () => (
  <>
    <Composition id="SolarRemake" component={SolarRemake} durationInFrames={timeline.durationInFrames} fps={FPS} width={1920} height={1080} defaultProps={{ clips: "final" as Clips }} />
    <Composition id="SolarRemakePrevis" component={SolarRemake} durationInFrames={timeline.durationInFrames} fps={FPS} width={1920} height={1080} defaultProps={{ clips: "previs" as Clips, mark: "PREVIS" }} />
    {chapters.map((c, i) => (
      <Composition
        key={c.from}
        id={`SolarRemakePrevis-${chId(i)}`}
        component={SolarRemake}
        durationInFrames={c.frames}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ clips: "previs" as Clips, from: c.from, only: i, mark: `PREVIS · CHAPTER ${i + 1}` }}
      />
    ))}
  </>
);
