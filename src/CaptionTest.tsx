import { Audio } from "@remotion/media";
import { AbsoluteFill, Composition, staticFile } from "remotion";
import { BasicCaptions } from "./basic-captions.element";

// Word timings from whisperX (test-audio/sample.json), converted with
// scripts/whisperx-to-captions.mjs. "emotion" was corrected to "Remotion" by hand.
const CaptionTestComponent: React.FC = () => {
  return (
    <>
      <AbsoluteFill
        style={{
          background: "linear-gradient(160deg, #1e293b 0%, #0f172a 100%)",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        <div
          style={{
            color: "#e2e8f0",
            fontFamily: "Arial, Helvetica, sans-serif",
            fontSize: 96,
            fontWeight: 700,
          }}
        >
          Caption test
        </div>
      </AbsoluteFill>
      <Audio name="Voiceover" src={staticFile("sample.wav")} />
      <BasicCaptions
        name="Voiceover captions"
        captions={[
          {
            "text": "Welcome",
            "startMs": 31,
            "endMs": 474,
            "timestampMs": 253,
            "confidence": 0.965
          },
          {
            "text": " back",
            "startMs": 534,
            "endMs": 756,
            "timestampMs": 645,
            "confidence": 0.873
          },
          {
            "text": " to",
            "startMs": 836,
            "endMs": 957,
            "timestampMs": 897,
            "confidence": 0.998
          },
          {
            "text": " the",
            "startMs": 997,
            "endMs": 1118,
            "timestampMs": 1058,
            "confidence": 0.858
          },
          {
            "text": " channel.",
            "startMs": 1159,
            "endMs": 1541,
            "timestampMs": 1350,
            "confidence": 0.892,
            "pageBreakAfter": true
          },
          {
            "text": " Today",
            "startMs": 1984,
            "endMs": 2326,
            "timestampMs": 2155,
            "confidence": 0.768
          },
          {
            "text": " we",
            "startMs": 2367,
            "endMs": 2487,
            "timestampMs": 2427,
            "confidence": 0.79
          },
          {
            "text": " are",
            "startMs": 2528,
            "endMs": 2628,
            "timestampMs": 2578,
            "confidence": 0.833
          },
          {
            "text": " making",
            "startMs": 2669,
            "endMs": 3031,
            "timestampMs": 2850,
            "confidence": 0.908
          },
          {
            "text": " videos",
            "startMs": 3132,
            "endMs": 3595,
            "timestampMs": 3364,
            "confidence": 0.762
          },
          {
            "text": " with",
            "startMs": 3615,
            "endMs": 3796,
            "timestampMs": 3706,
            "confidence": 0.977
          },
          {
            "text": " Remotion.",
            "startMs": 3857,
            "endMs": 4360,
            "timestampMs": 4109,
            "confidence": 0.859,
            "pageBreakAfter": true
          }
        ]}
        combineTokensWithinMilliseconds={3000}
        width={1400}
        durationInFrames={165}
        from={0}
        style={{ position: "absolute", bottom: 120, translate: "260px 0px" }}
      />
    </>
  );
};

export const CaptionTest = () => {
  return (
    <Composition
      id="CaptionTest"
      component={CaptionTestComponent}
      durationInFrames={165}
      fps={30}
      width={1920}
      height={1080}
    />
  );
};
