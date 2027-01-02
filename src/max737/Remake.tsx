import React from "react";
import { AbsoluteFill, Composition, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Finish } from "../grid/ui";
import { MaxCaptions } from "./Captions";
import { EndCards, EndLettering, endCardCues, MidCards, TitleLettering } from "./cards";
import { FPS, shotByNumber, timeline } from "./data";
import { MaxSound } from "./Max737Video";
import { SHOTS } from "./shots";
import { ramp, shotLen } from "./shots/common";
import { C } from "./shots/kit";

/**
 * The 737 MAX, the photoreal remake. The picture is eleven chapter clips rendered in Blender
 * (public/max737/r3d/chNN.mp4, or previs-chNN.mp4 for the small previs renders), each starting on its chapter's
 * first video frame. Everything else is the approved video's own: the timeline and its cuts, the captions, the
 * narration, the sound effects, the music (MaxSound) and the 2D cards (the title, like and subscribe, the comment
 * card, the two people cards, the end card), which are drawn here over the 3D picture.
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
export const chapterClip = (i: number, clips: Clips) => staticFile(`max737/r3d/${clips === "previs" ? "previs-" : ""}${chId(i)}.mp4`);

const fill: React.CSSProperties = { width: "100%", height: "100%" };
const sh = shotByNumber;
/** Frames from shot n to the next shot, as the flat video holds it (can be a frame longer than shotLen). */
const held = (n: number) => (timeline.shots[n] ? timeline.shots[n].from : timeline.durationInFrames) - sh(n).from;

/** Darkens the 3D picture under a 2D card. */
const Scrim: React.FC<{ o: number; strength?: number }> = ({ o, strength = 0.78 }) => (
  <AbsoluteFill style={{ background: "#070b17", opacity: o * strength }} />
);

/** Shot 11: the title over the dawn sky, with a soft center scrim. */
const Title: React.FC = () => {
  const f = useCurrentFrame();
  const a = ramp(f, 6, 26);
  const b = ramp(f, 20, 40);
  const out = 1 - ramp(f, shotLen(11) - 12, shotLen(11) - 1);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 43%, rgba(4,8,20,0.72) 0%, rgba(4,8,20,0.3) 55%, rgba(4,8,20,0) 80%)", opacity: Math.max(a, b) * out }} />
      <TitleLettering f={f} />
    </AbsoluteFill>
  );
};

/** Shots 56 and 148: the like-and-subscribe and comment cards over the dimmed picture. */
const Reminder: React.FC<{ n: 56 | 148 }> = ({ n }) => {
  const f = useCurrentFrame();
  const d = shotLen(n);
  const Cards = n === 56 ? MidCards : EndCards;
  return (
    <>
      <Scrim o={interpolate(f, [0, 6, d - 10, d], [0, 1, 1, 0], C)} />
      <Cards f={f} />
    </>
  );
};

/** Shots 87 and 108: the flat video's own card, whole frame; nothing of the 3D picture shows through. */
const People: React.FC<{ n: 87 | 108 }> = ({ n }) => {
  const Card = SHOTS[n];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Card />
      <Finish />
    </AbsoluteFill>
  );
};

/**
 * Shot 149, the end card: the old words and timing in the lower middle of the frame over the sea at dawn, with a soft
 * dark band behind them; then about 20 s of end-screen space, and the fade to black at the very end.
 */
const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const end = shotLen(149);
  const { names, out } = endCardCues();
  const gone = ramp(f, out, out + 40);
  return (
    <>
      <AbsoluteFill
        style={{
          background: "linear-gradient(180deg, rgba(5,9,20,0) 36%, rgba(5,9,20,0.6) 50%, rgba(5,9,20,0.6) 78%, rgba(5,9,20,0) 94%)",
          opacity: ramp(f, names - 10, names + 10) * (1 - gone),
        }}
      />
      <AbsoluteFill style={{ background: "rgba(5,8,20,0.25)", opacity: gone }} />
      <EndLettering f={f} top={530} />
      <AbsoluteFill style={{ background: "#000", opacity: ramp(f, end - 70, end - 10) }} />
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
    <Sequence name="Like and subscribe, comment (mid)" from={sh(56).from} durationInFrames={held(56)}>
      <Reminder n={56} />
    </Sequence>
    <Sequence name="189 people" from={sh(87).from} durationInFrames={held(87)}>
      <People n={87} />
    </Sequence>
    <Sequence name="157 people" from={sh(108).from} durationInFrames={held(108)}>
      <People n={108} />
    </Sequence>
    <Sequence name="Like and subscribe, comment (end)" from={sh(148).from} durationInFrames={held(148)}>
      <Reminder n={148} />
    </Sequence>
    <Sequence name="End card" from={sh(149).from} durationInFrames={held(149)}>
      <EndCard />
    </Sequence>
  </>
);

/** Laid out in 1920×1080; `scale` shrinks the whole frame (the previs compositions are 960×540). */
export const MaxRemake: React.FC<{ clips: Clips; from?: number; only?: number; noCaptions?: boolean; mark?: string; scale?: number }> = ({ clips, from = 0, only, noCaptions, mark, scale = 1 }) => (
  <AbsoluteFill style={{ background: "#000" }}>
    <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, transform: `scale(${scale})`, transformOrigin: "0 0" }}>
      <Sequence from={-from}>
        <Picture clips={clips} only={only} />
      </Sequence>
      <Sequence from={-from} layout="none">
        {noCaptions ? null : <MaxCaptions />}
        <MaxSound endFrame={timeline.durationInFrames} />
      </Sequence>
      {mark ? (
        <div style={{ position: "absolute", top: 28, right: 36, fontFamily: "Arial, sans-serif", fontWeight: 700, fontSize: 26, letterSpacing: 2, color: "rgba(244,239,226,0.7)" }}>{mark}</div>
      ) : null}
    </div>
  </AbsoluteFill>
);

export const MaxRemakeCompositions: React.FC = () => (
  <>
    <Composition id="MaxRemake" component={MaxRemake} durationInFrames={timeline.durationInFrames} fps={FPS} width={1920} height={1080} defaultProps={{ clips: "final" as Clips }} />
    <Composition id="MaxRemakePrevis" component={MaxRemake} durationInFrames={timeline.durationInFrames} fps={FPS} width={960} height={540} defaultProps={{ clips: "previs" as Clips, mark: "PREVIS", scale: 0.5 }} />
    {chapters.map((c, i) => (
      <Composition
        key={c.from}
        id={`MaxRemakePrevis-${chId(i)}`}
        component={MaxRemake}
        durationInFrames={c.frames}
        fps={FPS}
        width={960}
        height={540}
        defaultProps={{ clips: "previs" as Clips, from: c.from, only: i, mark: `PREVIS · CHAPTER ${i + 1}`, scale: 0.5 }}
      />
    ))}
  </>
);
