import { Audio } from "@remotion/media";
import React from "react";
import { AbsoluteFill, Composition, Freeze, OffthreadVideo, Sequence, staticFile } from "remotion";
import { NewGlennCaptions } from "./Captions";
import { chapters, DURATION, FPS } from "./data";
import { Voiceover } from "./Previs";
import { NewGlennCardAudio, NewGlennCards } from "./shots/Cards";
import { NewGlennTitle } from "./shots/Title";
import { cueVolume, MUSIC_FILE, MUSIC_FRAMES, musicPasses, musicPassVolume, SFX_DIR, sfxCues } from "./sound";

/**
 * Video 18 (New Glenn): the whole video. The ten chapter clips (Blender renders) play back to back, each
 * from its chapter's first frame, under the 2D cards, the title, the captions, the narration, the sound
 * effects and the music (src/newglenn/sound.ts). The layers are the ones Previs.tsx plays per chapter.
 */

/**
 * WHICH CLIPS PLAY. "previs": the quarter-size previs clips (public/newglenn/r3d/previs-chNN.mp4).
 * "final": the full-size GPU renders (public/newglenn/r3d/chNN.mp4). Switch to "final" when all ten exist.
 */
export const CLIPS = "final" as "previs" | "final";
/** While the full-size clips arrive: the chapters whose final clip is already in place (used when CLIPS is "previs"). */
const FINAL_SO_FAR: readonly number[] = [3];

/** The clip of a chapter (1–10). Frame 0 of the clip is the chapter's first video frame. */
export const chapterClip = (chapter: number): string => {
  const id = `ch${String(chapter).padStart(2, "0")}`;
  return staticFile(`newglenn/r3d/${CLIPS === "final" || FINAL_SO_FAR.includes(chapter) ? id : `previs-${id}`}.mp4`);
};

/** Index of the chapter a video frame belongs to. */
const chapterAt = (frame: number) => Math.max(0, chapters.findIndex((c) => frame >= c.from && frame < c.from + c.frames));

const fill: React.CSSProperties = { width: "100%", height: "100%" };

/** One frame of the video's 3D picture, held: the backdrop of a 2D card. */
const HeldFrame: React.FC<{ frame: number }> = ({ frame }) => {
  const i = chapterAt(frame);
  return (
    <Freeze frame={frame - chapters[i].from}>
      <OffthreadVideo src={chapterClip(i + 1)} muted style={fill} />
    </Freeze>
  );
};

/** The picture: the chapter clips, then the 2D cards over a held frame, then the title lettering. */
export const Picture: React.FC = () => (
  <>
    {chapters.map((c, i) => (
      <Sequence key={c.from} name={`Chapter ${i + 1}: ${c.name}`} from={c.from} durationInFrames={c.frames} premountFor={2 * FPS}>
        <OffthreadVideo src={chapterClip(i + 1)} muted style={fill} />
      </Sequence>
    ))}
    <NewGlennCards backdrop={(holdFrame) => <HeldFrame frame={holdFrame} />} />
    <NewGlennTitle />
  </>
);

/** The sound-effect cue list (sound.ts), one sequence per cue. */
const SoundEffects: React.FC = () => (
  <>
    {sfxCues().map((q, i) => (
      <Sequence key={i} name={`SFX: ${q.name}`} from={q.from} durationInFrames={q.dur} layout="none">
        <Audio src={staticFile(`${SFX_DIR}/${q.file}.mp3`)} loop={q.loop} loopVolumeCurveBehavior="extend" volume={(f) => cueVolume(q, f)} />
      </Sequence>
    ))}
  </>
);

/** The music: the track looped with a crossfade, leveled, low under narration and up in the music-only pauses. */
const Music: React.FC = () => (
  <>
    {musicPasses().map((p, k) => (
      <Sequence key={k} name={`Music: Echoes of Time v2 (Kevin MacLeod) #${k + 1}`} from={p.from} durationInFrames={Math.min(p.frames, MUSIC_FRAMES)} layout="none">
        <Audio src={staticFile(MUSIC_FILE)} volume={(f) => musicPassVolume(p, f)} />
      </Sequence>
    ))}
  </>
);

/** For sound checks: render one layer alone (`--props='{"only":"sfx"}'`). The narration layer includes the card lines and clicks. */
export type SoundLayer = "narration" | "sfx" | "music";

export const NewGlennVideo: React.FC<{ only?: SoundLayer }> = ({ only }) => {
  const on = (layer: SoundLayer) => !only || only === layer;
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <Picture />
      <Sequence name="Captions" layout="none">
        <NewGlennCaptions />
      </Sequence>
      {on("narration") ? (
        <>
          <Voiceover />
          <NewGlennCardAudio />
        </>
      ) : null}
      {on("sfx") ? <SoundEffects /> : null}
      {on("music") ? <Music /> : null}
    </AbsoluteFill>
  );
};

export const NewGlennVideoComposition: React.FC = () => (
  <Composition id="NewGlennVideo" component={NewGlennVideo} durationInFrames={DURATION} fps={FPS} width={1920} height={1080} defaultProps={{}} />
);
