import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { Checklist, Doc } from "../../surfside/shots/cards";
import { shotByNumber } from "../data";
import { REMIND_FROM, remindClicks } from "../remind";
import { camAt, TANK, WaterfrontScene } from "../three/Waterfront";
import { colors, fonts } from "../theme";
import { at, beatAt, Blueprint, ramp, shotLen, TopTag } from "./common";
import { Arrow, Bucket, NameCard, ShipIcon, TankSection } from "./diagrams";
import { ChapterOpen, Dark } from "./kit";

const OUT = "#14161c";
const REMIND_TITLE = "LIKING THIS VIDEO?";

/** Close-up camera on the tank's street side. */
const closeCam = (f: number, d: number) => camAt({ position: [TANK.x - 26, 4, 24], target: [TANK.x, 6.5, 0], fov: 44 }, { position: [TANK.x - 23, 4.5, 21], target: [TANK.x, 7, 0], fov: 44 }, d, f);

/** 37: chapter card; the tank close up, brown streaks run down the seams. */
const Shot37: React.FC = () => {
  const f = useCurrentFrame();
  const until = 40;
  const no = at(37, "S65");
  return (
    <ChapterOpen title="LEAKS, GROANS, AND BROWN PAINT" until={until}>
      <AbsoluteFill>
        <WaterfrontScene camera={closeCam(f, shotLen(37))} tank={{ streaks: ramp(f, until + 10, shotLen(37)) }} />
        <TopTag from={until + 6} size={48}>
          FIRST FILL: IT LEAKED
        </TopTag>
        <TopTag from={at(37, "S64") + 4} size={36} top={190} color={colors.gold}>
          <span>
            A DRIP IN ONE CORNER? <span style={{ color: "#ff8a7a", opacity: ramp(f, no, no + 4) }}>✗</span>
          </span>
        </TopTag>
      </AbsoluteFill>
    </ChapterOpen>
  );
};

/** 38: riveted lap seam; drops seep between the plates. */
const Shot38: React.FC = () => {
  const f = useCurrentFrame();
  const drip = (i: number) => ((f + i * 23) % 60) / 60;
  const st = at(38, "S67");
  return (
    <Blueprint>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {/* two lapped plates, edge-on */}
        <rect x={260} y={380} width={900} height={60} fill="#8d949b" stroke={OUT} strokeWidth={5} />
        <rect x={760} y={440} width={900} height={60} fill="#7b828a" stroke={OUT} strokeWidth={5} />
        {[840, 960, 1080].map((x) => (
          <g key={x}>
            <rect x={x - 14} y={366} width={28} height={148} fill="#5d646b" stroke={OUT} strokeWidth={4} />
            <ellipse cx={x} cy={366} rx={30} ry={14} fill="#5d646b" stroke={OUT} strokeWidth={4} />
            <ellipse cx={x} cy={514} rx={30} ry={14} fill="#5d646b" stroke={OUT} strokeWidth={4} />
          </g>
        ))}
        <text x={300} y={360} fontFamily={fonts.mono} fontWeight={600} fontSize={30} fill="#e9f1fb">
          STEEL PLATE
        </text>
        <text x={1360} y={540} fontFamily={fonts.mono} fontWeight={600} fontSize={30} fill="#e9f1fb">
          STEEL PLATE
        </text>
        {/* seepage at the seam */}
        {[790, 900, 1020, 1140].map((x, i) => {
          const t = drip(i);
          return (
            <g key={x} opacity={ramp(f, 20 + i * 8, 30 + i * 8)}>
              <path d={`M ${x} 440 q -6 10 0 16 q 6 -6 0 -16 Z`} fill={colors.molassesWarm} />
              <path d={`M ${x} ${500 + t * 260} q -12 20 0 30 q 12 -10 0 -30 Z`} fill={colors.molassesWarm} opacity={1 - t * 0.6} />
            </g>
          );
        })}
        {/* streaks on the outside face */}
        {f > st
          ? [800, 920, 1060].map((x, i) => <line key={x} x1={x} y1={500} x2={x} y2={500 + ramp(f, st + i * 6, st + 40 + i * 6, 0, 280)} stroke={colors.molasses} strokeWidth={14} strokeLinecap="round" />)
          : null}
      </svg>
      <TopTag from={6} size={48} top={110}>
        LEAKING AT THE RIVETED SEAMS
      </TopTag>
      <TopTag from={st} size={36} top={210} color={colors.gold}>
        BROWN STREAKS DOWN THE OUTSIDE
      </TopTag>
    </Blueprint>
  );
};

/** 39: buckets and pans lined up under the dripping tank. */
const Shot39: React.FC = () => {
  const f = useCurrentFrame();
  const xs = [520, 760, 1000, 1240, 1460];
  return (
    <Blueprint>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={300} y={-40} width={1320} height={420} fill="#8d949b" stroke={OUT} strokeWidth={6} />
        {[120, 260].map((y) => (
          <line key={y} x1={300} y1={y} x2={1620} y2={y} stroke="#5d646b" strokeWidth={5} />
        ))}
        {xs.map((x, i) => (
          <g key={x}>
            <line x1={x} y1={120} x2={x} y2={380} stroke={colors.molasses} strokeWidth={10} />
            <path d={`M ${x} ${390 + (((f + i * 13) % 40) / 40) * 300} q -10 16 0 24 q 10 -8 0 -24 Z`} fill={colors.molassesWarm} />
          </g>
        ))}
        <line x1={200} y1={760} x2={1720} y2={760} stroke="#e9f1fb" strokeOpacity={0.5} strokeWidth={4} />
      </svg>
      {xs.map((x, i) => (
        <div key={x} style={{ opacity: ramp(f, 6 + i * 6, 14 + i * 6) }}>
          <Bucket x={x} y={762} s={i % 2 ? 1.1 : 1.4} fill={ramp(f, 20, shotLen(39), 0.1, 0.6)} />
        </div>
      ))}
      <TopTag from={20} size={46} top={830}>
        NEIGHBORS COLLECTED IT
      </TopTag>
    </Blueprint>
  );
};

/** 40: a ship pumps in a load; the tank groans. */
const Shot40: React.FC = () => {
  const f = useCurrentFrame();
  const g = at(40, "S70:groan");
  return (
    <Blueprint>
      <TankSection fill={ramp(f, 30, shotLen(40), 0.55, 0.8)} scale={0.8} dx={-180} groan={f > g - 8 ? f - g + 8 : undefined} />
      <ShipIcon x={1640} y={820} s={1.1} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <path d="M 1560 790 L 1400 790 L 1400 560 L 1310 560" fill="none" stroke={colors.molasses} strokeWidth={12} strokeDasharray="24 14" strokeDashoffset={-f * 2} />
      </svg>
      <TopTag from={6} size={48} top={100}>
        AND IT MADE NOISE
      </TopTag>
      <TopTag from={g} size={40} top={200} color={colors.gold}>
        EVERY NEW LOAD: A GROAN
      </TopTag>
    </Blueprint>
  );
};

/** 41: Isaac Gonzales takes his worries to Arthur Jell. */
const Shot41: React.FC = () => {
  const f = useCurrentFrame();
  const memo = ramp(f, 40, 70);
  const lw = at(41, "S72");
  return (
    <Dark>
      <NameCard name="ISAAC GONZALES" role="IN CHARGE OF THE TANK" x={470} y={330} w={760} size={62} roleSize={30} p={ramp(f, 0, 12)} />
      <NameCard name="ARTHUR JELL" role="TREASURER" x={1450} y={330} w={760} size={62} roleSize={30} p={ramp(f, 26, 38)} />
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: ramp(f, 36, 44) }}>
        <Arrow x1={470 + 300 * memo} y1={560} x2={470 + 300 * memo + 650 * memo + 1} y2={560} color={colors.gold} w={8} />
      </svg>
      <div style={{ position: "absolute", left: 960, top: 680, translate: "-50% -50%", opacity: ramp(f, lw, lw + 10), background: "#f6f1df", border: "2px solid #b8ab84", boxShadow: "12px 14px 0 rgba(0,0,0,0.45)", padding: "20px 40px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.ink, whiteSpace: "nowrap" }}>
        TANK: LEAKING · GROANING
        <div style={{ color: colors.redBright, marginTop: 8, opacity: ramp(f, at(41, "S73"), at(41, "S73") + 8) }}>SOMETHING IS WRONG</div>
      </div>
    </Dark>
  );
};

/** 42: the memo, response pending; then the tank gets painted brown, band by band. */
const Shot42: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(42, 0);
  const cut = ramp(f, b - 8, b);
  return (
    <AbsoluteFill>
      {f >= b - 8 ? (
        <AbsoluteFill>
          <WaterfrontScene camera={closeCam(f + 180, shotLen(37) + 200)} tank={{ streaks: 1, paint: ramp(f, b + 4, shotLen(42) - 6) }} />
          <TopTag from={b + 4} size={56}>
            THEY PAINTED IT BROWN
          </TopTag>
        </AbsoluteFill>
      ) : null}
      {cut < 1 ? (
        <AbsoluteFill style={{ opacity: 1 - cut }}>
          <Blueprint>
            <Doc
              title="MEMO"
              sub="RE: THE TANK"
              p={ramp(f, 0, 12)}
              w={1100}
              y={460}
              size={46}
              rows={[
                { text: "REPORTED:  LEAKING, GROANING", at: 6 },
                { text: "RESPONSE:  …", at: 22 },
              ]}
            />
          </Blueprint>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** Small tank elevation for the before/after. */
const MiniTank: React.FC<{ x: number; brown: boolean; label: string; p: number }> = ({ x, brown, label, p }) => (
  <div style={{ position: "absolute", left: x, top: 470, translate: "-50% -50%", opacity: p, textAlign: "center" }}>
    <svg width={520} height={360} viewBox="0 0 520 360">
      <path d="M 20 340 L 20 60 L 260 30 L 500 60 L 500 340 Z" fill={brown ? colors.paintBrown : "#8d949b"} stroke={OUT} strokeWidth={8} strokeLinejoin="round" />
      {[100, 160, 220, 280].map((y) => (
        <line key={y} x1={20} y1={y} x2={500} y2={y} stroke={brown ? "#4e2c17" : "#5d646b"} strokeWidth={4} />
      ))}
      {[70, 150, 210, 300, 380, 450].map((x, i) => (
        <line key={x} x1={x} y1={100 + (i % 3) * 60} x2={x} y2={210 + (i % 3) * 50} stroke={colors.molasses} strokeWidth={12} strokeLinecap="round" opacity={brown ? 0.12 : 1} />
      ))}
    </svg>
    <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, letterSpacing: 4, color: colors.white, marginTop: 10 }}>{label}</div>
  </div>
);

/** 43: before/after, then the checklist; then the like-and-subscribe card in the hold. */
const Shot43: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(43, 0);
  const remind = REMIND_FROM - shotByNumber(43).from;
  const away = ramp(f, remind + 30, remind + 42);
  const toList = ramp(f, b - 8, b + 4);
  return (
    <AbsoluteFill>
      <Blueprint>
        <AbsoluteFill style={{ opacity: 1 - toList }}>
          <MiniTank x={560} brown={false} label="BEFORE" p={ramp(f, 0, 10)} />
          <MiniTank x={1360} brown label="AFTER" p={ramp(f, 14, 24)} />
          <TopTag from={20} size={46} top={90}>
            A CERTAIN EFFICIENCY
          </TopTag>
        </AbsoluteFill>
        {f >= b - 8 ? (
          <AbsoluteFill style={{ opacity: toList }}>
            <Checklist
              title="LEAK REPAIR · REVIEW"
              y={460}
              w={1150}
              size={52}
              rows={[
                { text: "LEAK FIXED?", at: b, mark: "cross" },
                { text: "LEAK HIDDEN?", at: at(43, "S78:same"), mark: "check" },
              ]}
            />
          </AbsoluteFill>
        ) : null}
      </Blueprint>
      {f >= remind + 30 ? (
        <AbsoluteFill style={{ opacity: away }}>
          <Blueprint>
            <LikeSubscribe g={f - remind} clicks={remindClicks()} title={REMIND_TITLE} />
          </Blueprint>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** 44: the like-and-subscribe card (music only). */
const Shot44: React.FC = () => {
  const f = useCurrentFrame();
  const g = f + shotByNumber(44).from - REMIND_FROM;
  return (
    <Blueprint>
      <LikeSubscribe g={g} clicks={remindClicks()} title={REMIND_TITLE} />
    </Blueprint>
  );
};

export const CH5: Record<number, React.FC> = { 37: Shot37, 38: Shot38, 39: Shot39, 40: Shot40, 41: Shot41, 42: Shot42, 43: Shot43, 44: Shot44 };
