// Usage: node scripts/whisperx-to-captions.mjs public/voiceover.json > public/voiceover.captions.json
// Converts whisperX word timings into Remotion's Caption[] format (@remotion/captions).
// Each word gets a leading space; a page break is added after sentence-ending words.
import { readFileSync } from "node:fs";

const data = JSON.parse(readFileSync(process.argv[2], "utf8"));
const words = data.word_segments;
const captions = [];

words.forEach((w, i) => {
  // whisperX can omit timings for words it couldn't align (e.g. numbers): borrow neighbours'.
  const start = w.start ?? words[i - 1]?.end ?? 0;
  const end = w.end ?? words[i + 1]?.start ?? start + 0.2;
  captions.push({
    text: (i === 0 ? "" : " ") + w.word.trim(),
    startMs: Math.round(start * 1000),
    endMs: Math.round(end * 1000),
    timestampMs: Math.round(((start + end) / 2) * 1000),
    confidence: w.score ?? null,
    ...(/[.!?]["')\]]?$/.test(w.word.trim()) ? { pageBreakAfter: true } : {}),
  });
});

process.stdout.write(JSON.stringify(captions, null, 2) + "\n");
