import React from "react";
import { AbsoluteFill, Composition, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../gimli/shots/Chapter4";
import { ParchmentCard } from "../grid/ui";
import { TitanCaptions } from "./Captions";
import { FPS, shotByNumber, timeline } from "./data";
import { COMMENT_END_FROM, COMMENT_MID_FROM, REMIND_FROM, remindClicks } from "./remind";
import { CommentCard } from "./shots/bits";
import { at, ramp, shotLen } from "./shots/common";
import { C } from "./shots/kit";
import { colors, fonts } from "./theme";
import { TitanSound } from "./TitanVideo";

/**
 * Titan, the photoreal remake (2026-12-30). The picture is thirteen chapter clips rendered in Blender
 * (blender/titan/chNN.py; public/titan/r3d/chNN.mp4, or previs-chNN.mp4 for the small previs renders), each
 * starting on its chapter's first video frame. Everything else is the approved video's own: the timeline
 * and its cuts, the captions, the narration, the sound effects, the music (TitanSound) and the 2D cards
 * (the title, like and subscribe, the comment card), which are drawn here over the dimmed 3D picture.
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
export const chapterClip = (i: number, clips: Clips) => staticFile(`titan/r3d/${clips === "previs" ? "previs-" : ""}${chId(i)}.mp4`);

const fill: React.CSSProperties = { width: "100%", height: "100%" };
const sh = shotByNumber;

/** Darkens the 3D picture under a 2D card. */
const Scrim: React.FC<{ o: number; strength?: number }> = ({ o, strength = 0.78 }) => (
  <AbsoluteFill style={{ background: "#070b17", opacity: o * strength }} />
);

/** Shot 10: the approved parchment title card, over the dimmed picture. */
const Title: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(10);
  const o = interpolate(f, [0, 8, d - 8, d], [0, 1, 1, 0], C);
  return (
    <>
      <Scrim o={o} strength={0.6} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 60, opacity: o }}>
        <ParchmentCard from={2} style={{ padding: "34px 80px", textAlign: "center" }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 92, color: colors.ink, letterSpacing: 3, lineHeight: 1.05 }}>EVERY WARNING WAS IN WRITING</div>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: "#5a4a30", letterSpacing: 6, marginTop: 10 }}>THE TITAN SUBMERSIBLE</div>
        </ParchmentCard>
      </AbsoluteFill>
    </>
  );
};

/** Shot 64 (starts just after "one point one" ends): the picture holds a moment, then like and subscribe, then the comment card. */
const MidCards: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + sh(64).from - REMIND_FROM;
  const d = shotLen(64);
  const hold = 8;
  const cm = COMMENT_MID_FROM - sh(64).from;
  const out = interpolate(f, [d - 10, d], [1, 0], C);
  return (
    <>
      <Scrim o={ramp(f, hold - 6, hold + 4) * out} />
      <AbsoluteFill style={{ opacity: ramp(f, hold - 2, hold + 6) * (1 - ramp(f, cm - 12, cm - 4)) }}>
        <LikeSubscribe g={g} clicks={remindClicks()} title="LIKING THIS VIDEO?" />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: ramp(f, cm - 6, cm) * out }}>
        <CommentCard g={f - cm} />
      </AbsoluteFill>
    </>
  );
};

/** Shots 150 and 151: like and subscribe, then the comment card, over the dusk sea. */
const EndCards: React.FC = () => {
  const f = useCurrentFrame();
  const d150 = shotLen(150);
  const d = d150 + shotLen(151);
  const sub = at(150, "S197:subscribe");
  const k = f - d150;
  return (
    <>
      <Scrim o={interpolate(f, [0, 6, d - 10, d], [0, 1, 1, 0], C)} />
      <AbsoluteFill style={{ opacity: interpolate(f, [0, 6, d150 - 8, d150], [0, 1, 1, 0], C) }}>
        <LikeSubscribe g={f + 14} clicks={[at(150, "S197:like") + 14, sub + 14, sub + 30]} title="WORTH YOUR TIME?" />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: interpolate(k, [0, 6, shotLen(151) - 10, shotLen(151)], [0, 1, 1, 0], C) }}>
        <CommentCard g={k - (COMMENT_END_FROM - sh(151).from)} />
      </AbsoluteFill>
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
    <Sequence name="Title card" from={sh(10).from} durationInFrames={shotLen(10)}>
      <Title />
    </Sequence>
    <Sequence name="Like and subscribe, comment (mid)" from={sh(64).from} durationInFrames={shotLen(64)}>
      <MidCards />
    </Sequence>
    <Sequence name="Like and subscribe, comment (end)" from={sh(150).from} durationInFrames={shotLen(150) + shotLen(151)}>
      <EndCards />
    </Sequence>
  </>
);

export const TitanRemake: React.FC<{ clips: Clips; from?: number; only?: number; noCaptions?: boolean; mark?: string }> = ({ clips, from = 0, only, noCaptions, mark }) => (
  <AbsoluteFill style={{ background: "#000" }}>
    <Sequence from={-from}>
      <Picture clips={clips} only={only} />
    </Sequence>
    <Sequence from={-from} layout="none">
      {noCaptions ? null : <TitanCaptions />}
      <TitanSound endFrame={timeline.durationInFrames} />
    </Sequence>
    {mark ? (
      <div style={{ position: "absolute", top: 28, right: 36, fontFamily: "Arial, sans-serif", fontWeight: 700, fontSize: 26, letterSpacing: 2, color: "rgba(244,239,226,0.7)" }}>{mark}</div>
    ) : null}
  </AbsoluteFill>
);

export const TitanRemakeCompositions: React.FC = () => (
  <>
    <Composition id="TitanRemake" component={TitanRemake} durationInFrames={timeline.durationInFrames} fps={FPS} width={1920} height={1080} defaultProps={{ clips: "final" as Clips }} />
    <Composition id="TitanRemakePrevis" component={TitanRemake} durationInFrames={timeline.durationInFrames} fps={FPS} width={1920} height={1080} defaultProps={{ clips: "previs" as Clips, mark: "PREVIS" }} />
    {chapters.map((c, i) => (
      <Composition
        key={c.from}
        id={`TitanRemakePrevis-${chId(i)}`}
        component={TitanRemake}
        durationInFrames={c.frames}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ clips: "previs" as Clips, from: c.from, only: i, mark: `PREVIS · CHAPTER ${i + 1}` }}
      />
    ))}
  </>
);
