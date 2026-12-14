// Run a slow step, time it, and log where it ran and how fast to narration/<video>/timings.csv.
// Usage: node scripts/timed.mjs <video> <step> -- <command ...>
//   e.g. node scripts/timed.mjs keybridge full-render -- npx remotion render KeyBridge out/keybridge-full.mp4 --gl=angle --log=error --concurrency=12
// Steps: transcribe, stills, chapter-render, full-render, audio-render, shorts, qa, finish-audio, upload (any word works).
// Units are worked out where possible: frames from --frames=A-B or public/<video>/timeline.json for a full render,
// audio seconds from a .wav/.mp3 argument (ffprobe), stills from the Comp:frame jobs of scripts/stills.mjs.
// Override with --units=N --unit=<name> before the "--".
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

const argv = process.argv.slice(2);
const sep = argv.indexOf("--");
if (sep < 2 || sep === argv.length - 1) {
  console.error("Usage: node scripts/timed.mjs <video> <step> [--units=N --unit=name] -- <command ...>");
  process.exit(2);
}
const [video, step, ...opts] = argv.slice(0, sep);
const cmd = argv.slice(sep + 1);
const opt = (k) => opts.find((o) => o.startsWith(`--${k}=`))?.split("=")[1];

// Where are we? The desktop is Mitich_Home (WINDOWS-SETUP.md); any other Windows PC is the laptop; Linux is a cloud session.
const host = os.hostname();
const cores = os.cpus().length;
const machine = process.platform === "win32" ? (/^mitich_home$/i.test(host) ? "desktop" : "laptop") : process.platform === "linux" ? "cloud" : host;
const conc = cmd.find((a) => a.startsWith("--concurrency="))?.split("=")[1] ?? "";

// Units of work, for the rate.
let units = opt("units") ? Number(opt("units")) : null;
let unit = opt("unit") ?? null;
const joined = cmd.join(" ");
if (units === null) {
  const fr = cmd.find((a) => a.startsWith("--frames="));
  const audio = cmd.find((a) => /\.(wav|mp3)$/i.test(a) && fs.existsSync(a));
  if (/remotion (render|still)/.test(joined) && !/--codec=wav/.test(joined)) {
    if (fr) {
      const [a, b] = fr.split("=")[1].split("-").map(Number);
      units = (b ?? a) - a + 1;
      unit = "frames";
    } else if (/remotion render/.test(joined)) {
      const tl = path.join("public", video, "timeline.json");
      if (fs.existsSync(tl) && /full/.test(step)) {
        units = JSON.parse(fs.readFileSync(tl, "utf8")).durationInFrames;
        unit = "frames";
      }
    }
  } else if (/stills\.mjs/.test(joined)) {
    units = cmd.filter((a) => /^[A-Za-z0-9-]+:\d+$/.test(a)).length;
    unit = "stills";
  } else if (audio) {
    const p = spawnSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", audio], { encoding: "utf8" });
    const d = Number(p.stdout.trim());
    if (d > 0) { units = Math.round(d); unit = "audio-s"; }
  }
}

const t0 = Date.now();
const started = new Date();
// Windows needs a shell for npx.cmd; quote each argument so cmd.exe passes it through unchanged.
const winq = (a) => (/[\s"&|<>^(){}%!]/.test(a) ? `"${a.replace(/"/g, '""')}"` : a);
const r = process.platform === "win32"
  ? spawnSync(cmd.map(winq).join(" "), { stdio: "inherit", shell: true })
  : spawnSync(cmd[0], cmd.slice(1), { stdio: "inherit" });
const secs = (Date.now() - t0) / 1000;

let rate = "";
if (units && unit === "frames") rate = `${(units / secs).toFixed(1)} fps`;
else if (units && unit === "stills") rate = `${(secs / units).toFixed(1)} s/still`;
else if (units && unit === "audio-s") rate = `${(units / secs).toFixed(2)}x realtime`;
else if (units && unit) rate = `${(units / secs).toFixed(2)} ${unit}/s`;

const pad = (n) => String(n).padStart(2, "0");
const local = `${started.getFullYear()}-${pad(started.getMonth() + 1)}-${pad(started.getDate())} ${pad(started.getHours())}:${pad(started.getMinutes())}`;
const status = r.status === 0 ? "ok" : `exit ${r.status ?? r.signal ?? r.error?.code}`;
const csvq = (s) => `"${String(s).replace(/"/g, '""')}"`;
const dir = path.join("narration", video);
fs.mkdirSync(dir, { recursive: true });
const file = path.join(dir, "timings.csv");
if (!fs.existsSync(file)) fs.writeFileSync(file, "started,machine,host,cores,step,concurrency,seconds,units,unit,rate,status,command\n");
fs.appendFileSync(file, [local, machine, host, cores, step, conc, secs.toFixed(1), units ?? "", unit ?? "", rate, status, csvq(joined)].join(",") + "\n");
console.log(`\n[timed] ${step} on ${machine} (${cores} cores): ${(secs / 60).toFixed(1)} min${rate ? `, ${rate}` : ""} (${status}) → ${file}`);
process.exit(r.status ?? 1);
