// Voiceover leveler profile: per-second gain (dB) that pulls the narration's
// 7-second loudness toward its median. Silence is ignored.
// Usage: node scripts/vo-level.mjs public/<video>/voiceover.wav src/<video>/vo-level.json
import { spawnSync } from "node:child_process";
import { writeFileSync } from "node:fs";
const [wav, out] = process.argv.slice(2);
const text = spawnSync("ffmpeg", ["-hide_banner", "-nostats", "-v", "verbose", "-i", wav, "-af", "ebur128=framelog=verbose", "-f", "null", "-"], { encoding: "utf8", maxBuffer: 1 << 28 }).stderr;
const per = [];
for (const m of text.matchAll(/t:\s*([\d.]+)\s+TARGET.*?M:\s*(-?[\d.]+)/g)) {
  const t = Math.floor(Number(m[1])); const v = Number(m[2]);
  (per[t] ??= []).push(v);
}
const sec = per.map((a) => (a && a.length ? 10 * Math.log10(a.reduce((s, v) => s + Math.pow(10, v / 10), 0) / a.length) : -70));
const W = 7;
const win = sec.map((_, i) => {
  const xs = sec.slice(Math.max(0, i - 3), i + 4).filter((v) => v > -35);
  return xs.length ? 10 * Math.log10(xs.reduce((s, v) => s + Math.pow(10, v / 10), 0) / xs.length) : null;
});
const vals = win.filter((v) => v !== null).sort((a, b) => a - b);
const median = vals[Math.floor(vals.length / 2)];
const gainDb = win.map((v) => (v === null ? 0 : Math.round((median - v) * 100) / 100));
writeFileSync(out, JSON.stringify({ median, windowS: W, gainDb }));
console.log("median", median.toFixed(2), "seconds", gainDb.length, "max boost", Math.max(...gainDb), "max cut", Math.min(...gainDb));
