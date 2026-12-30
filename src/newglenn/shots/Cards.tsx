import { Audio } from "@remotion/media";
import React from "react";
import { AbsoluteFill, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { CommentCard } from "../../titan/shots/bits";
import {
  cardClicks,
  COMMENT_END_BREATH,
  COMMENT_FRAMES,
  COMMENT_MID_FROM,
  COMMENT_STARTS,
  END_HOLD,
  END_LIKE,
  endClicks,
  MID_HOLD,
  REMIND_FRAMES,
  REMIND_FROM,
  REMIND_VO_DELAY,
  remindClicks,
} from "../remind";

/**
 * Video 18 (New Glenn): the three 2D card shots. Everything else in this video is photoreal 3D, so the
 * cards never sit on a flat color: each one plays over the held last frame of the 3D shot before it
 * (passed in as `backdrop`), which darkens and softens to the end card's night blue as the card comes up.
 * Without a backdrop they fall back to that night blue.
 */
const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
/** The night sky of the end card (shot 156). */
export const NIGHT = "#040b17";

/** The picture behind a card. It is untouched until `dimFrom`, then dims over half a second. */
const Backdrop: React.FC<{ dimFrom: number; children?: React.ReactNode }> = ({ dimFrom, children }) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [dimFrom, dimFrom + 16], [0, 1], C);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 42%, #0c1829 0%, ${NIGHT} 72%)` }}>
      {children ? <AbsoluteFill style={{ filter: `blur(${24 * p}px) brightness(${1 - 0.28 * p})` }}>{children}</AbsoluteFill> : null}
      <AbsoluteFill style={{ backgroundColor: NIGHT, opacity: 0.4 * p }} />
    </AbsoluteFill>
  );
};

type CardShot = React.FC<{ backdrop?: React.ReactNode }>;

/**
 * Shot 63, the mid-video hold: the like-and-subscribe card with clicks on "like", "subscribe" and "support"
 * of remind.mp3, then the comment card with comment.mp3.
 */
export const MidCardsShot: CardShot = ({ backdrop }) => {
  const f = useCurrentFrame();
  const d = MID_HOLD.durationInFrames;
  const cm = COMMENT_MID_FROM - MID_HOLD.from;
  return (
    <AbsoluteFill>
      <Backdrop dimFrom={0}>{backdrop}</Backdrop>
      <AbsoluteFill style={{ opacity: interpolate(f, [6, 14, cm - 12, cm - 4], [0, 1, 1, 0], C) }}>
        <LikeSubscribe g={f + MID_HOLD.from - REMIND_FROM} clicks={remindClicks()} />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: interpolate(f, [cm - 6, cm, d - 10, d], [0, 1, 1, 0], C) }}>
        <CommentCard g={f - cm} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/**
 * Shot 154, the hold before the closing lines: a one-second breath on the picture of shot 153 (the dark
 * shore), then the comment card with comment.mp3. A comment box types itself and is posted.
 */
export const EndCommentShot: CardShot = ({ backdrop }) => {
  const f = useCurrentFrame();
  const d = END_HOLD.durationInFrames;
  const b = COMMENT_END_BREATH;
  return (
    <AbsoluteFill>
      <Backdrop dimFrom={b - 14}>{backdrop}</Backdrop>
      <AbsoluteFill style={{ opacity: interpolate(f, [b - 4, b + 2, d - 10, d], [0, 1, 1, 0], C) }}>
        <CommentCard g={f - b} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/**
 * Shot 155, "If this was worth your time, please like and subscribe. It helps more than you'd think.":
 * the like-and-subscribe card; the cursor clicks LIKE on "like", SUBSCRIBE on "subscribe" and the bell on "helps".
 */
export const EndLikeShot: CardShot = ({ backdrop }) => {
  const f = useCurrentFrame();
  const d = END_LIKE.durationInFrames;
  const lead = 14;
  const [like, subscribe, bell] = endClicks().map((k) => k - END_LIKE.from + lead);
  return (
    <AbsoluteFill>
      <Backdrop dimFrom={-100}>{backdrop}</Backdrop>
      <AbsoluteFill style={{ opacity: interpolate(f, [0, 6, d - 8, d], [0, 1, 1, 0], C) }}>
        <LikeSubscribe g={f + lead} clicks={[like, subscribe, bell]} title="WORTH YOUR TIME?" />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/**
 * The card shots on the video's clock. `holdFrame` is the video frame whose picture stays behind the card:
 * the last frame of the 3D shot before it.
 */
export const CARD_SHOTS: { n: number; name: string; from: number; durationInFrames: number; holdFrame: number; Shot: CardShot }[] = [
  { ...MID_HOLD, name: "like and subscribe, then the comment card", holdFrame: MID_HOLD.from - 1, Shot: MidCardsShot },
  { ...END_HOLD, name: "the comment card", holdFrame: END_HOLD.from - 1, Shot: EndCommentShot },
  { ...END_LIKE, name: "like and subscribe", holdFrame: END_HOLD.from - 1, Shot: EndLikeShot },
];

/**
 * The card shots, placed at their video frames (put this inside a sequence that is on the video's clock).
 * `from` and `to` limit it to one stretch of the video, such as a chapter. `backdrop` returns the held
 * picture for a video frame.
 */
export const NewGlennCards: React.FC<{ from?: number; to?: number; backdrop?: (holdFrame: number) => React.ReactNode }> = ({ from = 0, to = Infinity, backdrop }) => (
  <>
    {CARD_SHOTS.filter((s) => s.from < to && s.from + s.durationInFrames > from).map(({ n, name, from: at, durationInFrames, holdFrame, Shot }) => (
      <Sequence key={n} name={`Shot ${n}: ${name}`} from={at} durationInFrames={durationInFrames}>
        <Shot backdrop={backdrop?.(holdFrame)} />
      </Sequence>
    ))}
  </>
);

const CLICK_FRAMES = 30;
/** The recorded card lines measure about 2 dB louder than the narration (-14.8 against -16.7 LUFS in the mix); this brings them level. */
const CARD_VOICE = 0.8;

/** The sound of the card shots, on the video's clock: the two recorded clips and the cursor clicks. */
export const NewGlennCardAudio: React.FC<{ from?: number; to?: number }> = ({ from = 0, to = Infinity }) => {
  const inRange = (at: number, frames: number) => at < to && at + frames > from;
  return (
    <>
      {inRange(REMIND_FROM + REMIND_VO_DELAY, REMIND_FRAMES) ? (
        <Sequence name="Voiceover: like and subscribe" from={REMIND_FROM + REMIND_VO_DELAY} durationInFrames={REMIND_FRAMES} layout="none">
          <Audio src={staticFile("newglenn/remind.mp3")} volume={CARD_VOICE} />
        </Sequence>
      ) : null}
      {COMMENT_STARTS.filter((k) => inRange(k, COMMENT_FRAMES)).map((k) => (
        <Sequence key={k} name="Voiceover: drop me a comment" from={k} durationInFrames={COMMENT_FRAMES} layout="none">
          <Audio src={staticFile("newglenn/comment.mp3")} volume={CARD_VOICE} />
        </Sequence>
      ))}
      {cardClicks()
        .filter((q) => inRange(q.from, CLICK_FRAMES))
        .map((q) => (
          <Sequence key={q.name} name={`SFX: ${q.name}`} from={q.from} durationInFrames={CLICK_FRAMES} layout="none">
            <Audio src={staticFile("newglenn/sfx/click.mp3")} volume={q.volume} />
          </Sequence>
        ))}
    </>
  );
};
