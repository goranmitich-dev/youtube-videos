# New opening: hand-off to the desktop

**Status 2026-12-28:** voice and storyboard approved (see `approvals.md`). Next: the build, on the desktop. No video code changed.

**What changes:** shots 1–11 only (0:00–0:38). Everything from "In 2011, Boeing had a problem" is the same, 10.21 s earlier (306–307 frames, by rounding). Running time 12:11 (was 12:21).

**Why it matters:** the finished video opens with a factual error (neither crew told about MCAS). Don't release that file.

## Files
- `storyboard-v2.md`, `shots-v2.json`: written by `build-opening-v2.py` plus `scripts/storyboard.py`.
- `public/max737/v2/`: `voiceover.mp3`, `voiceover.captions.json`, `timeline.json`.
- `opening-v2-concepts.png`: test frames of shots 1, 2 (top) and 4, 9 (bottom).

## Steps
1. Copy the three files in `public/max737/v2/` over the ones in `public/max737/`. Copy `shots-v2.json` over `shots.json` and `storyboard-v2.md` over `storyboard.md`. `shots.py` is then out of date: don't run it. Update the first 13 lines of `sentences.txt` and the opening of `narration-full.txt` from `tts/hook-v2.txt`. (S2 and S3 are one sentence, split in the captions so S14 onward keep their numbers.)
2. `python3 scripts/vo-level.py public/max737/voiceover.mp3 src/max737/vo-level.json`
3. Rebuild shots 1–10 in `src/max737/shots/ChA.tsx`. **There must be exactly 10 plus the title card,** because later shots are looked up by number. `LNI_PATH`, `ET_PATH`, `DateType` and `TagAt` are shared with other shots: keep them.
4. `src/max737/sfxCues.ts`, first chapter: "Dawn wind" and "Climb-out engines" go with the new shot 3, and the pen on shot 10 goes. If the APPROVED stamp gets a sound, use `ink-stamp`. **No sound effects on shots 7 and 8,** where the flight lines end. Later cues follow the shots. The file's header comment lists the silent shots: change 4 to 7 and 8.
5. `npx tsx scripts/check-cues.mjs max737`, then stills, a render of 0:00–0:45 for the owner, and the full render with the usual QA (playbook §10).
6. Description: new title, first chapter name and chapter times (from the storyboard). The factual error in its second paragraph is already fixed in `youtube-description.md`; **the `description.txt` in the release folder still has it.**
7. The Shorts don't use the opening, so they don't change.

## Cameras that worked in the test frames
Plane at (0, Y, 0), `mood="day"`, `ground="none"`, Y = 300.

| Shot | Position | Target | fov |
|---|---|---|---|
| 1 | VANE_X + 0.55, Y + 0.95, -3.05 | VANE_X - 0.1, Y, -1.98 | 34 |
| 2, end | 23, Y + 2.2, -13 | 15, Y + 0.3, 0 | 36 |
| 9 | 30, Y + 1.2, 0 | 15, Y - 0.6, 0 | 32 |

The plane's left side is -z, so from ahead it is on the right of the frame.

## Close-up vane model (prototype)
The vane in `Max737.tsx` is a plain block, too crude for shots 1 and 2. This one worked. Hide the built-in left vane when it is shown (a `vaneLeft="none"` option was used for the test and removed again). In shot 2 it was scaled 1.6 and turned `deg={20}` to line up with air coming from below; negative turns it the wrong way.

```tsx
const VY = 0.03;
const Fin: React.FC<{ deg?: number; k?: number }> = ({ deg = 0, k = 1 }) => {
  const g = toonGradient();
  const m = (c: string) => new THREE.MeshToonMaterial({ color: c, gradientMap: g });
  // blade planform: x = forward, y = outward from the skin; swept back
  const sh = new THREE.Shape([[0.07, 0.03], [-0.13, 0.03], [-0.25, 0.27], [-0.13, 0.29]].map(([x, y]) => new THREE.Vector2(x, y)));
  const geo = new THREE.ExtrudeGeometry(sh, { depth: 0.022, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.012, bevelSegments: 3 });
  return (
    <group position={[VANE_X, Y + VY, -1.875]} rotation={[-Math.PI / 2, 0, 0]} scale={k}>
      <mesh material={m("#8f979f")}><cylinderGeometry args={[0.19, 0.19, 0.03, 48]} /></mesh>
      <mesh material={m("#6d757d")} position={[0, 0.02, 0]}><cylinderGeometry args={[0.1, 0.12, 0.05, 40]} /></mesh>
      {Array.from({ length: 8 }, (_, i) => <mesh key={i} material={m("#4a5159")} position={[Math.cos(i * Math.PI / 4) * 0.155, 0.018, Math.sin(i * Math.PI / 4) * 0.155]}><cylinderGeometry args={[0.014, 0.014, 0.012, 14]} /></mesh>)}
      <group rotation={[0, (deg * Math.PI) / 180, 0]}><mesh geometry={geo} material={m("#e0a92e")} position={[0, 0, -0.011]} /></group>
    </group>
  );
};
```

(Move the geometry and materials into `useMemo` for the real shot.)

## Facts on screen
The 21° error, the left sensor on both flights, 189 people, and MCAS reading one sensor are all in `research.md` (KNKT and EAIB reports).
