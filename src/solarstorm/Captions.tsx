import type { Caption } from "@remotion/captions";
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { FPS, sentences } from "./data";
import { COMMENT_STARTS, COMMENT_WORDS, REMIND_FROM, REMIND_VO_DELAY, REMIND_WORDS } from "./remind";
import { fonts } from "./theme";

type Page = { words: Caption[]; startMs: number; endMs: number };

const MAX_WORDS = 7;
const MAX_CHARS = 42;

/** Split each sentence into short caption pages (≤7 words, ≤42 characters). */
const buildPages = (): Page[] => {
  const pages: Page[] = [];
  // "St." ends a sentence for the caption regex (S129); show "St. John's." together (S129 + S130).
  const joined: (typeof sentences)[number][] = [];
  for (const s of sentences) {
    const prev = joined[joined.length - 1];
    if (prev && /\bSt\.$/.test(prev[prev.length - 1].text.trim())) joined[joined.length - 1] = [...prev, ...s];
    else joined.push(s);
  }
  // S67: the recording says "It's three forty in the morning" (0.12 s of speech before "Three", heard by whisperX): show the word.
  const s67 = joined.findIndex((s) => s === sentences[66]);
  if (s67 >= 0) {
    const [first, ...rest] = joined[s67];
    joined[s67] = [{ ...first, text: " It's", endMs: first.startMs - 10, startMs: first.startMs - 130 }, { ...first, text: " three" }, ...rest];
  }
  for (const s of joined) {
    const chars = s.reduce((n, w) => n + w.text.length, 0);
    const count = Math.max(Math.ceil(s.length / MAX_WORDS), Math.ceil(chars / MAX_CHARS));
    const per = Math.ceil(s.length / count);
    for (let i = 0; i < s.length; i += per) {
      const words = s.slice(i, i + per);
      pages.push({ words, startMs: words[0].startMs, endMs: words[words.length - 1].endMs });
    }
  }
  // the like-and-subscribe line (a separate clip in the hold after S66)
  const t0 = ((REMIND_FROM + REMIND_VO_DELAY) / FPS) * 1000;
  const words: Caption[] = REMIND_WORDS.map(([w, a, b], i) => ({ text: (i ? " " : "") + w, startMs: t0 + a * 1000, endMs: t0 + b * 1000, timestampMs: null, confidence: 1 }));
  for (const part of [words.slice(0, 10), words.slice(10)]) pages.push({ words: part, startMs: part[0].startMs, endMs: part[part.length - 1].endMs });
  // the comment line (a separate clip, played after the reminder and again before "Thanks for watching")
  for (const from of COMMENT_STARTS) {
    const c0 = (from / FPS) * 1000;
    const cw: Caption[] = COMMENT_WORDS.map(([w, a, b], i) => ({ text: (i ? " " : "") + w, startMs: c0 + a * 1000, endMs: c0 + b * 1000, timestampMs: null, confidence: 1 }));
    for (const part of [cw.slice(0, 6), cw.slice(6, 13), cw.slice(13, 17), cw.slice(17)]) pages.push({ words: part, startMs: part[0].startMs, endMs: part[part.length - 1].endMs });
  }
  pages.sort((a, b) => a.startMs - b.startMs);
  return pages;
};

export const SolarCaptions: React.FC<{ size?: number; maxWidth?: number; marginBottom?: number; align?: "flex-end" | "flex-start" | "center" }> = ({ size = 46, maxWidth = 1500, marginBottom = 78, align = "flex-end" }) => {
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
          maxWidth,
          textAlign: "center",
          whiteSpace: size > 50 ? "pre-wrap" : "pre",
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
