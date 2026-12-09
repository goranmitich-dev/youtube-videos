// Render many stills with one bundle (much faster than one `npx remotion still` per frame).
// Usage: node scripts/stills.mjs <outDir> <Comp>:<frame> [<Comp>:<frame> ...] [--scale=0.5]
// Writes <outDir>/<Comp>-<frame>.png. Runs one still at a time (3D scenes need the GPU to themselves).
import { bundle } from "@remotion/bundler";
import { openBrowser, renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
import fs from "node:fs";

const args = process.argv.slice(2);
const scaleArg = args.find((a) => a.startsWith("--scale="));
const scale = scaleArg ? Number(scaleArg.split("=")[1]) : 0.5;
const [outDir, ...jobs] = args.filter((a) => !a.startsWith("--"));
fs.mkdirSync(outDir, { recursive: true });

const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), webpackOverride: (c) => c, enableCaching: true });
const browser = await openBrowser("chrome", { chromiumOptions: { gl: "angle" } });
const comps = new Map();
for (const job of jobs) {
  const [id, frameStr] = job.split(":");
  const frame = Number(frameStr ?? 0);
  if (!comps.has(id)) comps.set(id, await selectComposition({ serveUrl, id, puppeteerInstance: browser, chromiumOptions: { gl: "angle" } }));
  const output = path.join(outDir, `${id}-${frame}.png`);
  const t = Date.now();
  await renderStill({ serveUrl, composition: comps.get(id), frame, output, scale, puppeteerInstance: browser, chromiumOptions: { gl: "angle" }, logLevel: "error" });
  console.log(`${output} (${((Date.now() - t) / 1000).toFixed(1)} s)`);
}
await browser.close({ silent: true });
