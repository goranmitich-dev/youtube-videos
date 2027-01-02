import React from "react";
import { AbsoluteFill, interpolate } from "remotion";
import { LikeSubscribe } from "../gimli/shots/Chapter4";
import { CommentCard as CommentCardBase } from "../titan/shots/bits";
import { shotByNumber } from "./data";
import { COMMENT_END_FROM, COMMENT_MID_FROM, commentWord, REMIND_FROM, remindClicks } from "./remind";
import { at, ramp, shotLen } from "./shots/common";
import { C, mono, serif } from "./shots/kit";
import { colors } from "./theme";

/*
 * The 2D cards used by both the flat video (shots/Ch*.tsx, over navy) and the photoreal remake
 * (Remake.tsx, over the 3D picture). f = frames since the card's shot started.
 */

const CommentCard: React.FC<{ g: number }> = ({ g }) => <CommentCardBase g={g} word={commentWord} />;

/** Like and subscribe, then (cm = local frame of the comment clip) the comment card; fades out at d. */
const LikeThenComment: React.FC<{ f: number; cm: number; d: number; children: React.ReactNode }> = ({ f, cm, d, children }) => (
  <AbsoluteFill style={{ opacity: interpolate(f, [d - 10, d], [1, 0], C) }}>
    <AbsoluteFill style={{ opacity: 1 - ramp(f, cm - 12, cm - 4) }}>{children}</AbsoluteFill>
    <AbsoluteFill style={{ opacity: ramp(f, cm - 6, cm) }}>
      <CommentCard g={f - cm} />
    </AbsoluteFill>
  </AbsoluteFill>
);

/** Shot 56, the mid-video music-only hold. */
export const MidCards: React.FC<{ f: number }> = ({ f }) => (
  <LikeThenComment f={f} cm={COMMENT_MID_FROM - shotByNumber(56).from} d={shotLen(56)}>
    <LikeSubscribe g={f + shotByNumber(56).from - REMIND_FROM} clicks={remindClicks()} title="LIKING THIS VIDEO?" />
  </LikeThenComment>
);

/** Shot 148: like and subscribe on the spoken line, then the comment card in the hold. */
export const EndCards: React.FC<{ f: number }> = ({ f }) => (
  <LikeThenComment f={f} cm={COMMENT_END_FROM - shotByNumber(148).from} d={shotLen(148)}>
    <LikeSubscribe g={f} clicks={[at(148, "S208:like"), at(148, "S208:subscribe"), at(148, "S209:helps")]} title="WORTH YOUR TIME?" />
  </LikeThenComment>
);

/** Frames (local to shot 149) of the end card's three lines, and when they start to leave. */
export const endCardCues = () => {
  const names = at(149, "S210");
  const memory = at(149, "S211");
  const thanks = at(149, "S212");
  return { names, memory, thanks, out: thanks + 90 };
};

/** Shot 149's lettering (the names, the memorial line, thanks), starting `top` px down the frame. */
export const EndLettering: React.FC<{ f: number; top: number }> = ({ f, top }) => {
  const { names, memory, thanks, out } = endCardCues();
  return (
    <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: top, opacity: 1 - ramp(f, out, out + 40) }}>
      <div style={{ background: colors.parchment, padding: "26px 70px", textAlign: "center", boxShadow: "14px 16px 0 rgba(0,0,0,0.35)", opacity: ramp(f, names - 4, names + 10) }}>
        <div style={{ ...serif, fontSize: 64, color: colors.ink, letterSpacing: 2, whiteSpace: "nowrap" }}>LION AIR 610 · ETHIOPIAN 302</div>
      </div>
      <div style={{ ...serif, fontSize: 50, color: colors.white, letterSpacing: 3, marginTop: 50, textShadow: "0 4px 18px rgba(0,0,0,0.6)", opacity: ramp(f, memory - 2, memory + 14), whiteSpace: "nowrap" }}>IN MEMORY OF THE 346 PEOPLE ON BOARD</div>
      <div style={{ ...serif, fontSize: 48, color: colors.white, marginTop: 50, textShadow: "0 4px 18px rgba(0,0,0,0.6)", opacity: ramp(f, thanks, thanks + 12) }}>THANKS FOR WATCHING</div>
    </AbsoluteFill>
  );
};

/** Shot 11's lettering over the 3D picture: the old card's words, set as the other remakes set their titles. */
export const TitleLettering: React.FC<{ f: number }> = ({ f }) => {
  const a = ramp(f, 6, 26);
  const b = ramp(f, 20, 40);
  const out = 1 - ramp(f, shotLen(11) - 12, shotLen(11) - 1);
  const shadow = "0 6px 0 rgba(0,0,0,0.55), 0 0 40px rgba(0,0,0,0.9)";
  return (
    <AbsoluteFill style={{ alignItems: "center", opacity: out }}>
      <div style={{ ...serif, marginTop: 330, fontSize: 106, letterSpacing: 12 - 8 * a, color: "#fff", opacity: a, whiteSpace: "nowrap", textShadow: shadow }}>ONE SENSOR, TWO CRASHES</div>
      <div style={{ ...mono, fontWeight: 700, marginTop: 10, fontSize: 58, letterSpacing: 14 - 6 * b, color: colors.gold, opacity: b, whiteSpace: "nowrap", textShadow: shadow }}>THE BOEING 737 MAX</div>
      <div style={{ width: 760 * ramp(f, 34, 60), height: 7, background: colors.redBright, marginTop: 20, borderRadius: 4 }} />
    </AbsoluteFill>
  );
};
