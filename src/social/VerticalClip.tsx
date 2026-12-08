// Vertical (1080×1920) clips for YouTube Shorts, Instagram Reels and TikTok.
// Each clip plays a stretch of a finished video (its own picture, voice, sound
// and music), letterboxed under a hook title, with large word-by-word captions
// below and a short end card pointing to the full video.
//
// SOUND: a clip that starts partway into a video renders WITHOUT its
// voiceover (the voice segments start before the clip's first frame and are
// dropped). Always replace each clip's sound with the finished video's:
//   scripts/clip-audio-from-master.sh out/social/raw/<Clip>.mp4 out/<video>-full.mp4 <start> <end> out/social/<Clip>.mp4
// where <start> <end> are clipRange(clip) in video frames.
import type { Caption } from "@remotion/captions";
import React, { useMemo } from "react";
import { AbsoluteFill, Audio, Composition, Easing, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { fonts } from "../vasa/theme";
import { VasaVideo } from "../vasa/VasaVideo";
import { GimliVideo } from "../gimli/GimliVideo";
import { GridVideo } from "../grid/GridVideo";
import { HyattVideo } from "../hyatt/HyattVideo";
import { OrbitVideo } from "../orbit/OrbitVideo";
import * as vasa from "../vasa/data";
import * as gimli from "../gimli/data";
import * as grid from "../grid/data";
import * as hyatt from "../hyatt/data";
import * as orbit from "../orbit/data";
import * as gridRemind from "../grid/remind";
import * as hyattRemind from "../hyatt/remind";
import * as orbitRemind from "../orbit/remind";

const FPS = 30;
const W = 1080;
const H = 1920;
const END_CARD = 75; // 2.5 s
const LEAD_IN = 9; // frames before the first word
const TAIL = 18; // frames after the last word

type VideoKey = "vasa" | "gimli" | "grid" | "hyatt" | "orbit";

const VIDEOS: Record<
  VideoKey,
  {
    Component: React.FC<{ endFrame: number; noCaptions?: boolean; noScenarioTag?: boolean }>;
    data: typeof vasa;
    remindAt?: number; // video frame where a like-and-subscribe line starts
    scenario: boolean;
  }
> = {
  vasa: { Component: VasaVideo, data: vasa, scenario: false },
  gimli: { Component: GimliVideo, data: gimli, scenario: false },
  grid: { Component: GridVideo, data: grid, scenario: true, remindAt: gridRemind.REMIND_FROM + gridRemind.REMIND_VO_DELAY },
  hyatt: { Component: HyattVideo, data: hyatt, scenario: false, remindAt: hyattRemind.REMIND_FROM + hyattRemind.REMIND_VO_DELAY },
  orbit: { Component: OrbitVideo, data: orbit, scenario: true, remindAt: orbitRemind.REMIND_FROM + orbitRemind.REMIND_VO_DELAY },
};

export type ClipDef = {
  id: string;
  video: VideoKey;
  from: number; // first sentence
  to: number; // last sentence
  hook: string[]; // hook title lines; the last line gets the red underline
  focusX?: number; // horizontal crop position, 0 = left edge, 0.5 = center, 1 = right edge
  fit?: [number, number][]; // sentence ranges where the picture zooms out to show the full width (wide on-screen text)
};

/** The first round of clips (see narration/social/posts.md for the post copy). */
export const CLIPS: ClipDef[] = [
  { id: "ClipVasaColdOpen", video: "vasa", from: 1, to: 10, hook: ["64 CANNONS.", "SANK IN", "20 MINUTES."], fit: [[6, 6]] },
  { id: "ClipVasaFailedTest", video: "vasa", from: 66, to: 79, hook: ["THE TEST FAILED.", "THEY LAUNCHED", "ANYWAY."], fit: [[69, 72]] },
  { id: "ClipGimliBadMath", video: "gimli", from: 55, to: 74, hook: ["ONE WRONG NUMBER.", "BOTH ENGINES", "STOPPED."], fit: [[55, 55], [68, 68]] },
  { id: "ClipGimliLanding", video: "gimli", from: 126, to: 141, hook: ["NO FUEL.", "NO ENGINES.", "ONE TRICK LEFT."] },
  { id: "ClipGridColdOpen", video: "grid", from: 1, to: 17, hook: ["WHAT IF HALF", "OF AMERICA", "WENT DARK?"], fit: [[1, 2], [9, 12]] },
  { id: "ClipGridCascade", video: "grid", from: 88, to: 110, hook: ["HOW A POWER GRID", "COLLAPSES IN", "SECONDS"], fit: [[94, 96], [105, 106]] },
  { id: "ClipHyattOneChange", video: "hyatt", from: 50, to: 63, hook: ["ONE SMALL CHANGE", "DOUBLED", "THE LOAD"], fit: [[50, 61]] },
  { id: "ClipHyattNobodyOwned", video: "hyatt", from: 127, to: 146, hook: ["EVERYONE THOUGHT", "SOMEONE ELSE", "DID THE MATH"] },
  { id: "ClipOrbitColdOpen", video: "orbit", from: 1, to: 20, hook: ["WHAT IF SOMEONE", "BROKE ORBIT", "ON PURPOSE?"], fit: [[11, 15]] },
  { id: "ClipOrbitFingernail", video: "orbit", from: 21, to: 35, hook: ["A FINGERNAIL", "HITS LIKE", "A CAR"], fit: [[26, 28], [30, 33]] },
  { id: "ClipOrbitChainReaction", video: "orbit", from: 95, to: 108, hook: ["ONE HIT BECOMES", "A CHAIN", "REACTION"], fit: [[103, 106]] },
];

/** Video frames a clip covers: [start, end). */
export const clipRange = (c: ClipDef): [number, number] => {
  const v = VIDEOS[c.video];
  const start = Math.max(0, v.data.cueFrame(`S${c.from}`) - LEAD_IN);
  let end = v.data.sentenceEndFrame(c.to) + TAIL;
  if (v.remindAt !== undefined && v.remindAt > start && v.remindAt < end + 6) end = Math.min(end, v.remindAt - 3);
  return [start, end];
};

// ---------- captions ----------

type Page = { words: Caption[]; startMs: number; endMs: number };
const MAX_WORDS = 4;
const MAX_CHARS = 20;

const buildPages = (sents: Caption[][]): Page[] => {
  const pages: Page[] = [];
  for (const s of sents) {
    const chars = s.reduce((n, w) => n + w.text.trim().length + 1, 0);
    const count = Math.max(Math.ceil(s.length / MAX_WORDS), Math.ceil(chars / MAX_CHARS));
    const per = Math.ceil(s.length / count);
    for (let i = 0; i < s.length; i += per) {
      const words = s.slice(i, i + per);
      pages.push({ words, startMs: words[0].startMs, endMs: words[words.length - 1].endMs });
    }
  }
  return pages;
};

const BigCaptions: React.FC<{ pages: Page[]; offsetMs: number }> = ({ pages, offsetMs }) => {
  const frame = useCurrentFrame();
  const ms = (frame / FPS) * 1000 + offsetMs;
  const idx = pages.findIndex((p, i) => {
    const next = pages[i + 1];
    const until = Math.min(next ? next.startMs : Infinity, p.endMs + 700);
    return ms >= p.startMs - 60 && ms < until;
  });
  if (idx < 0) return null;
  const page = pages[idx];
  return (
    <div
      style={{
        position: "absolute",
        left: 70,
        right: 110,
        top: 1375,
        height: 190,
        display: "flex",
        flexWrap: "wrap",
        justifyContent: "center",
        alignContent: "flex-start",
        columnGap: 22,
        rowGap: 4,
        fontFamily: fonts.sans,
        fontWeight: 700,
        fontSize: 76,
        lineHeight: 1.12,
        textTransform: "uppercase",
        textAlign: "center",
      }}
    >
      {page.words.map((w, i) => {
        const active = ms >= w.startMs - 40;
        const current = active && (i === page.words.length - 1 || ms < page.words[i + 1].startMs - 40);
        return (
          <span
            key={i}
            style={{
              color: current ? "#ffcc00" : "#ffffff",
              opacity: active ? 1 : 0.55,
              WebkitTextStroke: "10px #000",
              paintOrder: "stroke fill",
              textShadow: "0 6px 18px rgba(0,0,0,0.6)",
            }}
          >
            {w.text.trim()}
          </span>
        );
      })}
    </div>
  );
};

// ---------- layout pieces ----------

const Background: React.FC = () => (
  <AbsoluteFill
    style={{
      background: "radial-gradient(ellipse at 50% 45%, #1b2a52 0%, #0b1329 55%, #060a17 100%)",
    }}
  >
    <AbsoluteFill
      style={{
        backgroundImage:
          "linear-gradient(rgba(150,170,220,0.06) 2px, transparent 2px), linear-gradient(90deg, rgba(150,170,220,0.06) 2px, transparent 2px)",
        backgroundSize: "90px 90px",
      }}
    />
  </AbsoluteFill>
);

const Brand: React.FC<{ top: number }> = ({ top }) => (
  <div
    style={{
      position: "absolute",
      top,
      left: 0,
      right: 0,
      textAlign: "center",
      fontFamily: fonts.mono,
      fontWeight: 600,
      fontSize: 34,
      letterSpacing: 8,
      color: "rgba(255,255,255,0.8)",
    }}
  >
    ENGINEERED TO FAIL
  </div>
);

const Hook: React.FC<{ lines: string[] }> = ({ lines }) => {
  const size = Math.min(96, Math.floor(1480 / Math.max(...lines.map((l) => l.length))));
  return (
    <div style={{ position: "absolute", top: 250, left: 50, right: 50, height: 280, display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center" }}>
      {lines.map((l, i) => (
        <div key={i} style={{ position: "relative", fontFamily: fonts.sans, fontWeight: 700, fontSize: size, lineHeight: 1.02, color: "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill", textAlign: "center", whiteSpace: "nowrap" }}>
          {l}
          {i === lines.length - 1 ? (
            <div style={{ position: "absolute", left: "4%", right: "4%", bottom: -12, height: 12, background: "#e02020", borderRadius: 6, border: "3px solid #000" }} />
          ) : null}
        </div>
      ))}
    </div>
  );
};

const VIDEO_TOP = 560;
const VIDEO_H = 800; // the 16:9 picture scaled to 800 tall and cropped to the full width
const VIDEO_SCALE = VIDEO_H / 1080;

const ScenarioBadge: React.FC = () => (
  <div
    style={{
      position: "absolute",
      top: VIDEO_TOP + 18,
      left: 22,
      padding: "6px 16px",
      background: "#e02020",
      color: "#fff",
      fontFamily: fonts.mono,
      fontWeight: 600,
      fontSize: 30,
      letterSpacing: 4,
      borderRadius: 4,
    }}
  >
    SCENARIO
  </div>
);

const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 8], [0, 1], { extrapolateRight: "clamp" });
  const pulse = 1 + 0.04 * Math.sin((f / FPS) * Math.PI * 2);
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <Background />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column", gap: 40, paddingBottom: 200 }}>
        <div style={{ fontFamily: fonts.sans, fontWeight: 700, fontSize: 92, color: "#fff", WebkitTextStroke: "10px #000", paintOrder: "stroke fill", textAlign: "center", lineHeight: 1.1 }}>
          FULL STORY
          <br />
          ON YOUTUBE
        </div>
        <div style={{ transform: `scale(${pulse})`, width: 200, height: 140, borderRadius: 36, background: "#e02020", display: "flex", justifyContent: "center", alignItems: "center", boxShadow: "0 10px 40px rgba(0,0,0,0.5)" }}>
          <div style={{ width: 0, height: 0, borderTop: "34px solid transparent", borderBottom: "34px solid transparent", borderLeft: "58px solid #fff", marginLeft: 12 }} />
        </div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 50, letterSpacing: 6, color: "#fff" }}>ENGINEERED TO FAIL</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------- the clip ----------

export const VerticalClip: React.FC<{ clip: string }> = ({ clip }) => {
  const c = CLIPS.find((x) => x.id === clip)!;
  const v = VIDEOS[c.video];
  const [start, end] = clipRange(c);
  const len = end - start;
  const pages = useMemo(() => buildPages(v.data.sentences.slice(c.from - 1, c.to)), [v, c]);
  const { Component } = v;
  const frame = useCurrentFrame();
  const vf = start + frame;
  const fitT = Math.max(
    0,
    ...(c.fit ?? []).map(([a, b]) => {
      const fa = v.data.cueFrame(`S${a}`) - 6;
      const fb = v.data.sentenceEndFrame(b) + 6;
      return interpolate(vf, [fa - 12, fa, fb, fb + 12], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
    }),
  );
  const scale = VIDEO_SCALE + (W / 1920 - VIDEO_SCALE) * fitT;
  const tx = -(1920 * scale - W) * (c.focusX ?? 0.5);
  const ty = (VIDEO_H - 1080 * scale) / 2;
  return (
    <AbsoluteFill style={{ background: "#060a17" }}>
      <Background />
      <Sequence name="Clip" durationInFrames={len} layout="none">
        <Brand top={200} />
        <Hook lines={c.hook} />
        <div style={{ position: "absolute", top: VIDEO_TOP, left: 0, width: W, height: VIDEO_H, overflow: "hidden" }}>
          <div style={{ position: "relative", width: 1920, height: 1080, transform: `translate(${tx}px, ${ty}px) scale(${scale})`, transformOrigin: "0 0" }}>
            <Sequence from={-start} width={1920} height={1080} layout="none">
              <Component endFrame={v.data.timeline.durationInFrames} noCaptions noScenarioTag />
            </Sequence>
          </div>
        </div>
        {v.scenario ? <ScenarioBadge /> : null}
        <BigCaptions pages={pages} offsetMs={(start / FPS) * 1000} />
      </Sequence>
      <Sequence name="End card" from={len} durationInFrames={END_CARD}>
        <EndCard />
        <Audio
          src={staticFile("music/echoes-of-time-v2.mp3")}
          trimBefore={30 * FPS}
          volume={(f) => 0.35 * Math.min(1, f / 8) * Math.min(1, (END_CARD - f) / 20)}
        />
      </Sequence>
    </AbsoluteFill>
  );
};

export const SocialCompositions: React.FC = () => (
  <>
    {CLIPS.map((c) => {
      const [s, e] = clipRange(c);
      return (
        <Composition key={c.id} id={c.id} component={VerticalClip} durationInFrames={e - s + END_CARD} fps={FPS} width={W} height={H} defaultProps={{ clip: c.id }} />
      );
    })}
  </>
);
