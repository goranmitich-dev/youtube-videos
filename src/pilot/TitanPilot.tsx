import React from "react";
import { AbsoluteFill, Composition, OffthreadVideo, Sequence, staticFile } from "remotion";
import { Audio } from "@remotion/media";
import cues from "../../blender/titan_pilot/cues.json";
import { TitanCaptions } from "../titan/Captions";

/**
 * Pilot of the photoreal look: Titan shots 27-30 rendered in Blender (blender/titan_pilot),
 * played here under the video's own captions and sound. The Blender frames use the same
 * frame numbers as the video, offset by cues.first.
 */
const Pilot: React.FC<{ video: string; silent?: boolean }> = ({ video, silent }) => (
  <AbsoluteFill style={{ backgroundColor: "black" }}>
    <OffthreadVideo src={staticFile(video)} muted style={{ width: "100%", height: "100%" }} />
    <Sequence from={-cues.first} layout="none">
      <TitanCaptions />
    </Sequence>
    {silent ? null : <Audio src={staticFile("titan/r3d/pilot-audio.wav")} />}
  </AbsoluteFill>
);

const W = 944;
const H = 531;
const tag: React.CSSProperties = { fontFamily: "Arial, sans-serif", fontWeight: 700, fontSize: 34, color: "#f4efe2", marginBottom: 18, letterSpacing: 0.5 };

/** Current version on the left, Blender version on the right, in sync, one sound track. */
const Compare: React.FC<{ video: string }> = ({ video }) => (
  <AbsoluteFill style={{ backgroundColor: "#0b0d14", flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 16 }}>
    <div>
      <div style={tag}>Current style</div>
      <OffthreadVideo src={staticFile("titan/r3d/old-clip.mp4")} muted style={{ width: W, height: H, display: "block" }} />
    </div>
    <div>
      <div style={{ ...tag, color: "#f2c230" }}>Photoreal pilot</div>
      <div style={{ width: W, height: H, position: "relative", overflow: "hidden" }}>
        <div style={{ width: 1920, height: 1080, transform: `scale(${W / 1920})`, transformOrigin: "0 0", position: "absolute" }}>
          <Pilot video={video} silent />
        </div>
      </div>
    </div>
    <Audio src={staticFile("titan/r3d/pilot-audio.wav")} />
  </AbsoluteFill>
);

export const PilotCompositions: React.FC = () => (
  <>
    <Composition id="TitanPilot" component={Pilot} durationInFrames={cues.frames} fps={cues.fps} width={1920} height={1080} defaultProps={{ video: "titan/r3d/pilot.mp4" }} />
    <Composition id="TitanPilotPreview" component={Pilot} durationInFrames={cues.frames} fps={cues.fps} width={1920} height={1080} defaultProps={{ video: "titan/r3d/pilot-half.mp4" }} />
    <Composition id="TitanPilotCompare" component={Compare} durationInFrames={cues.frames} fps={cues.fps} width={1920} height={1080} defaultProps={{ video: "titan/r3d/pilot.mp4" }} />
    <Composition id="TitanPilotComparePreview" component={Compare} durationInFrames={cues.frames} fps={cues.fps} width={1920} height={1080} defaultProps={{ video: "titan/r3d/pilot-half.mp4" }} />
  </>
);
