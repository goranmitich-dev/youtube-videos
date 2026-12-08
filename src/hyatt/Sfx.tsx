import { Audio } from "@remotion/media";
import React from "react";
import { interpolate, Sequence, staticFile } from "remotion";
import { cueFrame, shotByNumber } from "./data";
import { REMIND_FROM, REMIND_VO_DELAY, REMIND_WORDS } from "./remind";

const sh = (n: number) => shotByNumber(n);
const beat = (n: number, i: number) => sh(n).from + sh(n).beats[i].at;
const S = 30;
const span = (a: number, b: number) => sh(b).from + sh(b).durationInFrames - sh(a).from;

/** One sound: file in public/hyatt/sfx, start frame, length in frames, volume, fades (frames), loop. */
type Cue = { name: string; file: string; from: number; dur: number; vol: number; fadeIn?: number; fadeOut?: number; loop?: boolean };

/** The sound-effects cue list, in video order. Beds sit about 10 dB under the narration. */
export const sfxCues = (): Cue[] => {
  const c: Cue[] = [];
  const add = (name: string, file: string, from: number, dur: number, vol: number, extra: Partial<Cue> = {}) =>
    c.push({ name, file, from: Math.max(0, from), dur, vol, ...extra });

  // Hook
  add("Tea dance (distant)", "party", sh(2).from, span(2, 3), 0.35, { fadeIn: 30, fadeOut: 40, loop: true });
  add("Projector", "projector", sh(7).from, sh(7).durationInFrames, 0.45, { fadeIn: 6, fadeOut: 15 });
  add("Report slides in", "folder", sh(9).from + 4, S, 0.5);
  add("Report opens", "pages", beat(9, 0) - 4, S, 0.4, { fadeOut: 10 });

  // A hotel that wanted to float
  add("Opening day (street)", "wind", sh(11).from, sh(11).durationInFrames + 10, 0.4, { fadeIn: 10, fadeOut: 15 });
  add("Pin drops", "click", sh(12).from + 40, S, 0.55);
  add("Calculator", "click", beat(19, 0) + 6, S, 0.45);

  // The original design
  add("Blueprint unrolls", "pages", sh(21).from, S, 0.4, { fadeOut: 10 });
  add("Nut snaps on", "click", sh(23).from + 20, S, 0.6);
  add("Nut snaps on", "click", sh(23).from + 50, S, 0.6);
  add("Sketch slides over", "pages", sh(30).from + 40, S, 0.35, { fadeOut: 10 });

  // The change
  add("Steel shop", "construction", sh(33).from, span(33, 34), 0.45, { fadeIn: 15, fadeOut: 20, loop: true });
  add("Nut spinning", "typewriter", sh(36).from + 10, span(36, 37) - 20, 0.25, { fadeIn: 10, fadeOut: 10, loop: true });
  add("Proposed change sheet", "pages", sh(38).from, S, 0.4, { fadeOut: 10 });
  add("Phone rings", "phone", cueFrame("S66:called"), 60, 0.4, { fadeOut: 10 });
  add("Shop drawing slides", "folder", sh(50).from + 4, S, 0.4);
  add("Review stamp", "stamp", cueFrame("S70:stamp"), S, 0.6);

  // The warning
  add("Construction site", "construction", sh(53).from, sh(53).durationInFrames + 10, 0.5, { fadeIn: 10, fadeOut: 15 });
  add("Roof section falls (distant)", "boom", cueFrame("S74:collapsed") + 6, 4 * S, 0.3, { fadeOut: 20 });
  add("Folder", "folder", sh(55).from + 10, S, 0.45);
  add("Memo typed", "typewriter", cueFrame("S76:reportedly") - 4, 32, 0.4, { fadeOut: 6 });
  add("Stamp: NOT CAUGHT", "stamp", beat(57, 0), S, 0.35);
  add("Calendar pages", "pages", sh(58).from + 20, sh(58).durationInFrames - 30, 0.25, { fadeIn: 10, fadeOut: 15, loop: true });
  add("Footsteps (guests)", "footsteps", sh(59).from, beat(59, 1) - sh(59).from, 0.35, { fadeIn: 10, fadeOut: 12, loop: true });
  const words = REMIND_WORDS.map((w) => w[0].toLowerCase().replace(/[^a-z]/g, ""));
  for (const w of ["like", "subscribe", "support"]) add(`Reminder click: ${w}`, "click", REMIND_FROM + REMIND_VO_DELAY + Math.round(REMIND_WORDS[words.indexOf(w)][1] * S), S, 0.6);

  // July 17, 1981
  add("Tea dance", "party", sh(62).from, span(62, 65), 0.4, { fadeIn: 30, fadeOut: 25, loop: true });
  add("Popping sounds", "pops", cueFrame("S90:popping") + 4, 3 * S, 0.5, { fadeOut: 10 });
  add("Beam drops a step", "pops", cueFrame("S91:dropped") - 2, 2 * S, 0.4, { fadeOut: 10 });
  add("Nut pulls through (diagram)", "tear", cueFrame("S92:connections"), 3 * S, 0.45, { fadeOut: 10 });
  add("Collapse (distant, muffled)", "boom", cueFrame("S93:both") - 4, 5 * S, 0.45, { fadeOut: 40 });

  // The rescue
  add("Night street, sirens", "nightstreet", sh(71).from, span(71, 73), 0.4, { fadeIn: 20, fadeOut: 25, loop: true });
  add("Dawn", "dawn", sh(74).from, sh(74).durationInFrames + 10, 0.45, { fadeIn: 15, fadeOut: 15 });

  // The investigation
  add("Newspaper", "pages", sh(77).from + 2, S, 0.45, { fadeOut: 10 });
  add("Medal", "chime", cueFrame("S103:pulitzer") - 4, 2 * S, 0.35);
  add("Report slides in", "folder", sh(80).from + 2, S, 0.45);
  add("Weld", "weld", cueFrame("S106:welded"), 3 * S, 0.35, { fadeOut: 10 });
  add("Nut on", "click", cueFrame("S107:nut") - 2, S, 0.6);
  add("Nut pulls through", "tear", cueFrame("S108:bent") - 4, 3 * S, 0.5, { fadeOut: 10 });
  add("Report page turns", "pages", sh(85).from + 30, S, 0.4, { fadeOut: 10 });
  add("Crossed-out calendar", "pages", cueFrame("S115:normal") + 4, 20, 0.3, { fadeOut: 8 });

  // The blame
  add("Stamp: REVOKED", "stamp", cueFrame("S119:revoked") - 2, S, 0.6);
  add("Appeal folder", "folder", sh(96).from, S, 0.4);
  add("Stamp: DENIED", "stamp", cueFrame("S120:lost") - 4, S, 0.6);
  add("Seal", "stamp", beat(98, 0) - 4, S, 0.4);
  add("Settlement files", "coins", cueFrame("S126:million") - 10, 2 * S, 0.35);

  // The one-rod syndrome
  add("Clipboard", "pages", sh(100).from + 2, S, 0.35, { fadeOut: 10 });
  add("Stamp: CHECKED", "stamp", sh(107).from + 6, S, 0.55);
  add("Stamp flips: SEEN", "click", beat(107, 0), S, 0.45);
  add("Stamp: FILED", "stamp", beat(109, 0), S, 0.5);
  add("Tea dance (memory)", "party", sh(112).from, sh(112).durationInFrames + 10, 0.3, { fadeIn: 20, fadeOut: 20 });

  // Today and the end
  add("City day", "wind", sh(115).from, beat(115, 0) + 10 - sh(115).from, 0.35, { fadeIn: 10, fadeOut: 15 });
  add("Memorial at dusk", "dawn", sh(116).from, sh(116).durationInFrames, 0.3, { fadeIn: 20, fadeOut: 20 });
  add("Projector", "projector", sh(117).from, span(117, 118), 0.4, { fadeIn: 8, fadeOut: 20, loop: true });
  for (const cue of ["S165:like", "S165:subscribe", "S166:help"]) add(`End click: ${cue}`, "click", cueFrame(cue), S, 0.6);
  add("Memorial (end)", "wind", sh(119).from, sh(119).durationInFrames + 200, 0.25, { fadeIn: 30, fadeOut: 60, loop: true });
  return c;
};

export const HyattSfx: React.FC<{ endFrame: number }> = ({ endFrame }) => (
  <>
    {sfxCues()
      .filter((q) => q.from < endFrame && q.dur > 0)
      .map((q, i) => (
        <Sequence key={i} name={`SFX: ${q.name}`} from={q.from} durationInFrames={q.dur} layout="none">
          <Audio
            src={staticFile(`hyatt/sfx/${q.file}.mp3`)}
            loop={q.loop}
            volume={(f) =>
              q.vol *
              (q.fadeIn ? interpolate(f, [0, q.fadeIn], [0, 1], { extrapolateRight: "clamp" }) : 1) *
              (q.fadeOut ? interpolate(f, [q.dur - q.fadeOut, q.dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1)
            }
          />
        </Sequence>
      ))}
  </>
);
