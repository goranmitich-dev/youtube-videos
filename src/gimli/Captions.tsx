import type { Caption } from "@remotion/captions";
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { sentences, shotByNumber } from "./data";
import { REMIND, REMIND_VO_DELAY, REMIND_WORDS } from "./shots/Chapter4";
import { END_VO_DELAY, END_WORDS, endReminderStart } from "./shots/Chapter9";
import { fonts } from "./theme";

type Page = { words: Caption[]; startMs: number; endMs: number };

const MAX_WORDS = 7;
const MAX_CHARS = 42;

/** Split each sentence into short caption pages (≤7 words, ≤42 characters). */
const buildPages = (): Page[] => {
  const pages: Page[] = [];
  for (const s of sentences) {
    // Balance the split: decide how many pages the sentence needs, then fill evenly.
    const chars = s.reduce((n, w) => n + w.text.length, 0);
    const count = Math.max(Math.ceil(s.length / MAX_WORDS), Math.ceil(chars / MAX_CHARS));
    const per = Math.ceil(s.length / count);
    for (let i = 0; i < s.length; i += per) {
      const words = s.slice(i, i + per);
      pages.push({ words, startMs: words[0].startMs, endMs: words[words.length - 1].endMs });
    }
  }
  // the like-and-subscribe line (a separate clip in shot 56), one page per sentence
  const t0 = ((shotByNumber(56).from + REMIND + REMIND_VO_DELAY) / 30) * 1000;
  const words: Caption[] = REMIND_WORDS.map(([w, a, b], i) => ({ text: (i ? " " : "") + w, startMs: t0 + a * 1000, endMs: t0 + b * 1000, timestampMs: null, confidence: 1 }));
  for (const part of [words.slice(0, 10), words.slice(10)]) pages.push({ words: part, startMs: part[0].startMs, endMs: part[part.length - 1].endMs });
  // the end reminder (remind-end.mp3 in shot 120)
  const t1 = ((shotByNumber(120).from + endReminderStart() + END_VO_DELAY) / 30) * 1000;
  const endWords: Caption[] = END_WORDS.map(([w, a, b], i) => ({ text: (i ? " " : "") + w, startMs: t1 + a * 1000, endMs: t1 + b * 1000, timestampMs: null, confidence: 1 }));
  for (const part of [endWords.slice(0, 9), endWords.slice(9)]) pages.push({ words: part, startMs: part[0].startMs, endMs: part[part.length - 1].endMs });
  pages.sort((a, b) => a.startMs - b.startMs);
  return pages;
};

export const GimliCaptions: React.FC = () => {
  const frame = useCurrentFrame();
  const pages = useMemo(buildPages, []);
  const ms = (frame / 30) * 1000;
  // Show a page from its first word until the next page starts (max 0.8 s after its last word).
  const idx = pages.findIndex((p, i) => {
    const next = pages[i + 1];
    const until = Math.min(next ? next.startMs : Infinity, p.endMs + 800);
    return ms >= p.startMs - 60 && ms < until;
  });
  if (idx === -1) return null;
  const page = pages[idx];
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", pointerEvents: "none" }}>
      <div
        style={{
          marginBottom: 78,
          padding: "10px 26px 12px",
          background: "rgba(8, 10, 18, 0.72)",
          borderRadius: 6,
          fontFamily: fonts.sans,
          fontWeight: 600,
          fontSize: 46,
          lineHeight: 1.2,
          color: "#f4efe2",
          maxWidth: 1500,
          textAlign: "center",
          whiteSpace: "pre",
        }}
      >
        {page.words.map((w, i) => {
          const active = ms >= w.startMs && ms < w.endMs + 120;
          const text = i === 0 ? w.text.trimStart() : w.text;
          return (
            <span key={i} style={{ color: active ? "#f2c230" : undefined }}>
              {text}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
