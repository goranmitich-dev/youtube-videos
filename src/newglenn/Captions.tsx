import type { Caption } from "@remotion/captions";
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { fonts } from "../grid/theme";
import { FPS, sentences } from "./data";
import { COMMENT_STARTS, COMMENT_WORDS, REMIND_FROM, REMIND_VO_DELAY, REMIND_WORDS } from "./remind";

type Page = { words: Caption[]; startMs: number; endMs: number };

const MAX_WORDS = 7;
const MAX_CHARS = 42;

type ClipWords = [string, number, number][];

/** The recorded clips (the mid-video reminder, and the comment line both times) as sentences on the video's clock. */
const clipSentences = (): Caption[][] => {
  const clips: [number, ClipWords][] = [[REMIND_FROM + REMIND_VO_DELAY, REMIND_WORDS], ...COMMENT_STARTS.map((k): [number, ClipWords] => [k, COMMENT_WORDS])];
  const out: Caption[][] = [];
  for (const [from, words] of clips) {
    const t0 = (from / FPS) * 1000;
    let s: Caption[] = [];
    for (const [w, a, b] of words) {
      s.push({ text: " " + w, startMs: t0 + a * 1000, endMs: t0 + b * 1000, timestampMs: null, confidence: null });
      if (/[.?!]$/.test(w)) {
        out.push(s);
        s = [];
      }
    }
    if (s.length) out.push(s);
  }
  return out;
};

/** Split each sentence into short caption pages (≤7 words, ≤42 characters). */
const buildPages = (): Page[] => {
  const pages: Page[] = [];
  for (const s of [...sentences, ...clipSentences()].sort((a, b) => a[0].startMs - b[0].startMs)) {
    const chars = s.reduce((n, w) => n + w.text.length, 0);
    const count = Math.max(Math.ceil(s.length / MAX_WORDS), Math.ceil(chars / MAX_CHARS));
    const per = Math.ceil(s.length / count);
    for (let i = 0; i < s.length; i += per) {
      const words = s.slice(i, i + per);
      pages.push({ words, startMs: words[0].startMs, endMs: words[words.length - 1].endMs });
    }
  }
  return pages;
};

/** `maxWidth` and `align` are for the vertical Shorts (the words wrap inside a narrow box, from its top); the video uses the defaults. */
export const NewGlennCaptions: React.FC<{ size?: number; marginBottom?: number; maxWidth?: number; align?: "flex-end" | "flex-start" }> = ({
  size = 46,
  marginBottom = 78,
  maxWidth,
  align = "flex-end",
}) => {
  const frame = useCurrentFrame();
  const pages = useMemo(buildPages, []);
  const ms = (frame / FPS) * 1000;
  const idx = pages.findIndex((p, i) => {
    const next = pages[i + 1];
    const until = Math.min(next ? next.startMs : Infinity, p.endMs + 800);
    return ms >= p.startMs - 60 && ms < until;
  });
  if (idx === -1) return null;
  const page = pages[idx];
  return (
    <AbsoluteFill style={{ justifyContent: align, alignItems: "center", pointerEvents: "none" }}>
      <div
        style={{
          marginBottom,
          padding: "10px 26px 12px",
          background: "rgba(8, 10, 18, 0.72)",
          borderRadius: 6,
          fontFamily: fonts.sans,
          fontWeight: 600,
          fontSize: size,
          lineHeight: 1.2,
          color: "#f4efe2",
          maxWidth: maxWidth ?? 1500,
          textAlign: "center",
          whiteSpace: maxWidth ? "pre-wrap" : "pre",
        }}
      >
        {page.words.map((w, i) => {
          const active = ms >= w.startMs && ms < w.endMs + 120;
          return (
            <span key={i} style={{ color: active ? "#f2c230" : undefined }}>
              {i === 0 ? w.text.trimStart() : w.text}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
