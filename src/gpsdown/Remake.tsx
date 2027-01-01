import React from "react";
import { AbsoluteFill, Composition, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";
import { GpsCaptions } from "./Captions";
import { FPS, shotByNumber, timeline } from "./data";
import { GpsSound } from "./GpsDownVideo";
import { COMMENT_END_FROM, COMMENT_MID_FROM, REMIND_FROM, remindClicks } from "./remind";
import { Shot11Lettering } from "./shots/ChA";
import { Shot189Lettering } from "./shots/ChG";
import { at, ramp, shotLen } from "./shots/common";
import { C, CommentCard, LikeSubscribe } from "./shots/kit";

/**
 * What If GPS Went Down for a Week?, the photoreal remake (2026-12-31). The picture is twelve chapter clips rendered in
 * Blender (public/gpsdown/r3d/chNN.mp4, or previs-chNN.mp4 for the small previs renders), each starting on its
 * chapter's first video frame. Everything else is the approved video's own: the timeline and its cuts, the captions,
 * the narration, the sound effects, the music (GpsSound) and the 2D cards (the title, like and subscribe, the comment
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
export const chapterClip = (i: number, clips: Clips) => staticFile(`gpsdown/r3d/${clips === "previs" ? "previs-" : ""}${chId(i)}.mp4`);

const fill: React.CSSProperties = { width: "100%", height: "100%" };
const sh = shotByNumber;
/** Frames from shot n to the next shot, as the flat video holds it (can be a frame longer than shotLen). */
const held = (n: number) => (timeline.shots[n] ? timeline.shots[n].from : timeline.durationInFrames) - sh(n).from;

/** Darkens the 3D picture under a 2D card. */
const Scrim: React.FC<{ o: number; strength?: number }> = ({ o, strength = 0.78 }) => (
  <AbsoluteFill style={{ background: "#070b17", opacity: o * strength }} />
);

/** Shot 11: the title over the Earth and its satellites, with the old card's lettering, timing and soft center scrim. */
const Title: React.FC = () => {
  const f = useCurrentFrame();
  const a = ramp(f, 6, 26);
  const b = ramp(f, 20, 40);
  const out = 1 - ramp(f, shotLen(11) - 12, shotLen(11) - 1);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 46%, rgba(4,8,20,0.72) 0%, rgba(4,8,20,0.3) 55%, rgba(4,8,20,0) 80%)", opacity: Math.max(a, b) * out }} />
      <Shot11Lettering f={f} />
    </AbsoluteFill>
  );
};

/** Shot 73 (the music-only hold): the picture holds a moment, then like and subscribe, then the comment card. */
const MidCards: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + sh(73).from - REMIND_FROM;
  const d = shotLen(73);
  const hold = 8;
  const cm = COMMENT_MID_FROM - sh(73).from;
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

/** Shots 187 and 188: like and subscribe, then the comment card. */
const EndCards: React.FC = () => {
  const f = useCurrentFrame();
  const d187 = shotLen(187);
  const d188 = shotLen(188);
  const d = held(187) + d188;
  const k = f - held(187);
  const sub = at(187, "S284:subscribe");
  return (
    <>
      <Scrim o={interpolate(f, [0, 6, d - 10, d], [0, 1, 1, 0], C)} />
      <AbsoluteFill style={{ opacity: interpolate(f, [0, 6, d187 - 8, d187], [0, 1, 1, 0], C) }}>
        <LikeSubscribe g={f + 14} clicks={[at(187, "S284:like") + 14, sub + 14, sub + 30]} title="WAS THIS USEFUL?" />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: interpolate(k, [0, 6, d188 - 10, d188], [0, 1, 1, 0], C) }}>
        <CommentCard g={k - (COMMENT_END_FROM - sh(188).from)} />
      </AbsoluteFill>
    </>
  );
};

/**
 * Shot 189, the end card: the old lettering and timing over the picture, then about 20 s of end-screen space. The scrim
 * lightens once the lettering has gone, and the picture fades to dark at the very end, as the old card did.
 */
const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const end = shotLen(189);
  const shade = ramp(f, 0, 8) * interpolate(f, [40, 80], [0.48, 0.15], C);
  return (
    <>
      <Scrim o={shade} strength={1} />
      <Shot189Lettering f={f} />
      <AbsoluteFill style={{ background: "#05070f", opacity: ramp(f, end - 80, end - 14) }} />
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
    <Sequence name="Title card" from={sh(11).from} durationInFrames={held(11)}>
      <Title />
    </Sequence>
    <Sequence name="Like and subscribe, comment (mid)" from={sh(73).from} durationInFrames={held(73)}>
      <MidCards />
    </Sequence>
    <Sequence name="Like and subscribe, comment (end)" from={sh(187).from} durationInFrames={held(187) + held(188)}>
      <EndCards />
    </Sequence>
    <Sequence name="End card" from={sh(189).from} durationInFrames={held(189)}>
      <EndCard />
    </Sequence>
  </>
);

export const GpsRemake: React.FC<{ clips: Clips; from?: number; only?: number; noCaptions?: boolean; mark?: string }> = ({ clips, from = 0, only, noCaptions, mark }) => (
  <AbsoluteFill style={{ background: "#000" }}>
    <Sequence from={-from}>
      <Picture clips={clips} only={only} />
    </Sequence>
    <Sequence from={-from} layout="none">
      {noCaptions ? null : <GpsCaptions />}
      <GpsSound endFrame={timeline.durationInFrames} />
    </Sequence>
    {mark ? (
      <div style={{ position: "absolute", top: 28, right: 36, fontFamily: "Arial, sans-serif", fontWeight: 700, fontSize: 26, letterSpacing: 2, color: "rgba(244,239,226,0.7)" }}>{mark}</div>
    ) : null}
  </AbsoluteFill>
);

export const GpsRemakeCompositions: React.FC = () => (
  <>
    <Composition id="GpsRemake" component={GpsRemake} durationInFrames={timeline.durationInFrames} fps={FPS} width={1920} height={1080} defaultProps={{ clips: "final" as Clips }} />
    <Composition id="GpsRemakePrevis" component={GpsRemake} durationInFrames={timeline.durationInFrames} fps={FPS} width={1920} height={1080} defaultProps={{ clips: "previs" as Clips, mark: "PREVIS" }} />
    {chapters.map((c, i) => (
      <Composition
        key={c.from}
        id={`GpsRemakePrevis-${chId(i)}`}
        component={GpsRemake}
        durationInFrames={c.frames}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ clips: "previs" as Clips, from: c.from, only: i, mark: `PREVIS · CHAPTER ${i + 1}` }}
      />
    ))}
  </>
);
