import React from "react";
import { AbsoluteFill, Composition, Freeze, OffthreadVideo, Sequence, staticFile } from "remotion";
import { Audio } from "@remotion/media";
import { NewGlennCaptions } from "./Captions";
import { chapters, FPS, segments } from "./data";
import { NewGlennCardAudio, NewGlennCards } from "./shots/Cards";
import { NewGlennTitle } from "./shots/Title";

/**
 * Previs of one chapter: the Blender scenes rendered small on the desktop (blender/newglenn/previs.sh chNN),
 * enlarged here and played under the real narration and captions. The clip's frame 0 is the chapter's first
 * video frame. The clips live in public/newglenn/r3d/ (not committed).
 *
 * The 2D card shots (like and subscribe, the comment card) are not in the Blender clips, which are black
 * there: they are drawn here by src/newglenn/shots/Cards.tsx, over the clip's last frame before the card.
 * The title (src/newglenn/shots/Title.tsx) is 2D lettering over the clip's own night-pad shot.
 */
export const Voiceover: React.FC = () => (
  <>
    {segments.map((s, i) => (
      <Sequence key={i} from={s.videoFrom} durationInFrames={s.frames} layout="none">
        <Audio src={staticFile("newglenn/voiceover.mp3")} trimBefore={Math.round(s.voFromSec * FPS)} />
      </Sequence>
    ))}
  </>
);

const Previs: React.FC<{ chapter: number }> = ({ chapter }) => {
  const c = chapters[chapter - 1];
  const id = `ch${String(chapter).padStart(2, "0")}`;
  const clip = staticFile(`newglenn/r3d/previs-${id}.mp4`);
  const to = c.from + c.frames;
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <OffthreadVideo src={clip} muted style={{ width: "100%", height: "100%" }} />
      <Sequence from={-c.from}>
        <NewGlennCards
          from={c.from}
          to={to}
          backdrop={(holdFrame) => (
            <Freeze frame={Math.max(0, holdFrame - c.from)}>
              <OffthreadVideo src={clip} muted style={{ width: "100%", height: "100%" }} />
            </Freeze>
          )}
        />
        <NewGlennTitle from={c.from} to={to} />
      </Sequence>
      <Sequence from={-c.from} layout="none">
        <NewGlennCaptions />
        <Voiceover />
        <NewGlennCardAudio from={c.from} to={to} />
      </Sequence>
      <div style={{ position: "absolute", top: 28, right: 36, fontFamily: "Arial, sans-serif", fontWeight: 700, fontSize: 26, letterSpacing: 2, color: "rgba(244,239,226,0.7)" }}>
        PREVIS · CHAPTER {chapter}
      </div>
    </AbsoluteFill>
  );
};

export const NewGlennPrevisCompositions: React.FC = () => (
  <>
    {chapters.map((c, i) => (
      <Composition
        key={i}
        id={`NewGlennPrevis-ch${String(i + 1).padStart(2, "0")}`}
        component={Previs}
        durationInFrames={c.frames}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ chapter: i + 1 }}
      />
    ))}
  </>
);
