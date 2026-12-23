// Check every at(n, "S#:word") cue in a video's shot files: the word must exist and fall inside (or near) its shot.
// Usage: npx tsx scripts/check-cues.mjs <video>
import fs from "node:fs";
import path from "node:path";
const video = process.argv[2];
const { cueFrame, shotByNumber } = await import(path.resolve(`src/${video}/data.ts`).replace(/\\/g, "/").replace(/^([A-Za-z]):/, "file:///$1:"));
const dir = `src/${video}/shots`;
let bad = 0, n = 0;
for (const file of fs.readdirSync(dir).filter((f) => f.endsWith(".tsx"))) {
  const src = fs.readFileSync(path.join(dir, file), "utf8");
  for (const m of src.matchAll(/\bat\((\d+),\s*"([^"]+)"\)/g)) {
    n++;
    const shot = Number(m[1]);
    try {
      const s = shotByNumber(shot);
      const local = cueFrame(m[2]) - s.from;
      if (local < -20 || local > s.durationInFrames + 5) { bad++; console.log(`${file}: at(${shot}, "${m[2]}") = ${local} outside shot (0..${s.durationInFrames})`); }
    } catch (e) { bad++; console.log(`${file}: at(${shot}, "${m[2]}"): ${e.message}`); }
  }
  for (const m of src.matchAll(/\bbeatAt\((\d+),\s*(\d+)\)/g)) {
    const s = shotByNumber(Number(m[1]));
    if (!s.beats[Number(m[2])]) { bad++; console.log(`${file}: beatAt(${m[1]}, ${m[2]}): no such beat`); }
  }
}
console.log(`${n} cues checked, ${bad} problems`);
process.exit(bad ? 1 : 0);
