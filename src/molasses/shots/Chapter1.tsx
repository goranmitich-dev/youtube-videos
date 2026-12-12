import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ParchmentCard, useEnter } from "../../grid/ui";
import { Doc, Stamp } from "../../surfside/shots/cards";
import { camAt, TANK, WaterfrontScene } from "../three/Waterfront";
import { colors, fonts } from "../theme";
import { at, beatAt, Blueprint, ramp, shotLen, Statement, Tag, TopTag, Typewriter } from "./common";
import { ClockFace, HarborMap, TankSection, Thermometer } from "./diagrams";
import { Dark } from "./kit";

/** Date typed top-left, then the place. */
export const PlaceDate: React.FC<{ date: string; place: string; placeFrom: number }> = ({ date, place, placeFrom }) => {
  const p = useEnter(2);
  const q = useEnter(placeFrom);
  return (
    <div style={{ position: "absolute", top: 80, left: 80, opacity: p, background: "rgba(0,0,0,0.72)", border: "1px solid rgba(255,255,255,0.25)", padding: "12px 26px", color: colors.white }}>
      <Typewriter text={date} from={6} perChar={2} style={{ fontSize: 40, letterSpacing: 4 }} />
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 4, opacity: q, marginTop: 4, color: colors.gold }}>{place}</div>
    </div>
  );
};

/** 1: fade up on the waterfront in winter sun; ease in over the tenements. */
const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-150, 70, 150], target: [20, 0, 0], fov: 40 }, { position: [-70, 42, 95], target: [32, 6, 0], fov: 40 }, shotLen(1), f);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ opacity: ramp(f, 0, 24) }}>
        <WaterfrontScene camera={cam} />
      </AbsoluteFill>
      <PlaceDate date="JANUARY 15, 1919" place="BOSTON · NORTH END" placeFrom={beatAt(1, 0)} />
    </AbsoluteFill>
  );
};

/** 2: thermometer climbs to 41 °F. */
const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  const t = ramp(f, 6, 50, 2, 41);
  return (
    <Dark>
      <Thermometer x={800} y={520} temp={t} label={`${Math.round(t)} °F`} p={ramp(f, 0, 8)} />
      <svg width={260} height={260} style={{ position: "absolute", left: 1180, top: 230, opacity: ramp(f, 40, 52) }}>
        <circle cx={130} cy={130} r={56} fill={colors.gold} />
        {Array.from({ length: 10 }, (_, i) => {
          const a = (i / 10) * Math.PI * 2 + f * 0.01;
          return <line key={i} x1={130 + Math.cos(a) * 76} y1={130 + Math.sin(a) * 76} x2={130 + Math.cos(a) * 110} y2={130 + Math.sin(a) * 110} stroke={colors.gold} strokeWidth={10} strokeLinecap="round" />;
        })}
      </svg>
      <div style={{ position: "absolute", left: 1120, top: 560 }}>
        <Tag from={44} size={48}>
          WARM FOR JANUARY
        </Tag>
      </div>
    </Dark>
  );
};

/** 3: street level under the elevated railway at lunch hour. */
const Shot3: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [9, 2.4, 80], target: [16, 5, 0], fov: 50 }, { position: [10, 2.5, 66], target: [18, 5, -4], fov: 50 }, shotLen(3), f);
  return (
    <AbsoluteFill>
      <WaterfrontScene camera={cam} />
      <TopTag from={8} size={48}>
        LUNCH HOUR · COMMERCIAL STREET
      </TopTag>
    </AbsoluteFill>
  );
};

/** 4: the clock sweeps to 12:30; then the side diagram, a crack runs up from the base. */
const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  const sw = at(4, "S5:breaks") - 30;
  const clockOut = ramp(f, sw, sw + 12);
  return (
    <Dark>
      <AbsoluteFill style={{ opacity: 1 - clockOut }}>
        <ClockFace x={960} y={500} minutes={ramp(f, 4, 40, 0, 30)} p={ramp(f, 0, 8)} />
        <TopTag from={36} size={54} top={800}>
          12:30 P.M.
        </TopTag>
      </AbsoluteFill>
      {f >= sw ? (
        <Blueprint style={{ opacity: clockOut }}>
          <TankSection fill={0.92} ruler={1} crack={ramp(f, sw + 30, sw + 70)} bottomRing={ramp(f, sw + 20, sw + 30) * 0.6} dy={-40} />
          <TopTag from={sw + 6} size={44} top={80}>
            50 FT STEEL TANK · SIDE VIEW
          </TopTag>
        </Blueprint>
      ) : null}
    </Dark>
  );
};

/** 5: plan-view map; the brown spreads from the tank. */
const Shot5: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <HarborMap spread={ramp(f, 10, shotLen(5) - 10, 0, 0.75)} />
      <TopTag from={20} size={52} color={colors.white}>
        <span style={{ background: colors.molasses, padding: "0 14px" }}>2.3 MILLION GALLONS</span>
      </TopTag>
    </AbsoluteFill>
  );
};

/** 6: the number. */
const Shot6: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(6, 0);
  return (
    <Dark>
      <Statement text="21 KILLED" size={190} from={0} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 300, opacity: ramp(f, b, b + 12) }}>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 52, letterSpacing: 10, color: colors.white, opacity: 0.85 }}>ABOUT 150 HURT</div>
      </AbsoluteFill>
    </Dark>
  );
};

/** 7: newspaper-cartoon frame of a molasses jar: slightly comic. */
const Shot7: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 14);
  const wob = Math.sin(f / 9) * 2;
  return (
    <Dark>
      <div style={{ position: "absolute", left: 960, top: 470, translate: "-50% -50%", width: 1100, height: 700, background: "#efe8d2", border: "10px solid #1a1a1a", boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", opacity: p, rotate: "-1.5deg" }}>
        <svg width={1080} height={560} viewBox="0 0 1080 560">
          <g transform={`translate(540 300) rotate(${wob})`}>
            <rect x={-150} y={-180} width={300} height={360} rx={40} fill="#5a2e12" stroke="#1a1a1a" strokeWidth={10} />
            <rect x={-120} y={-220} width={240} height={50} rx={10} fill="#c9b27a" stroke="#1a1a1a" strokeWidth={10} />
            <rect x={-110} y={-50} width={220} height={110} fill="#efe8d2" stroke="#1a1a1a" strokeWidth={8} />
            <text x={0} y={20} textAnchor="middle" fontFamily={fonts.serif} fontWeight={700} fontSize={38} fill="#1a1a1a">
              MOLASSES
            </text>
            <path d="M 150 120 q 40 30 30 90 q -10 40 30 60" fill="none" stroke="#5a2e12" strokeWidth={22} strokeLinecap="round" />
          </g>
        </svg>
        <div style={{ textAlign: "center", fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 700, fontSize: 64, color: "#1a1a1a" }}>“A flood of molasses?”</div>
      </div>
    </Dark>
  );
};

/** 8: ACCIDENT crossed out; PROJECT stamped. */
const Shot8: React.FC = () => {
  const f = useCurrentFrame();
  const s = at(8, "S13");
  const strike = ramp(f, 30, 44);
  return (
    <Blueprint>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 260 }}>
        <div style={{ position: "relative", fontFamily: fonts.serif, fontWeight: 700, fontSize: 150, color: colors.white, letterSpacing: 8, opacity: ramp(f, 0, 10) }}>
          ACCIDENT
          <div style={{ position: "absolute", left: -20, top: "52%", height: 16, width: `${strike * 110}%`, background: colors.redBright, rotate: "-3deg" }} />
        </div>
      </AbsoluteFill>
      <Stamp text="PROJECT" at={s} y={640} size={130} rot={-6} />
    </Blueprint>
  );
};

/** 9: the project sheet: built by, signed off by, tested by: all blank. */
const Shot9: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <Doc
        title="PROJECT: STORAGE TANK"
        sub="COMMERCIAL STREET, BOSTON · 1915"
        p={ramp(f, 0, 14)}
        w={1250}
        y={500}
        size={46}
        rows={[
          { text: "BUILT BY:        ____________", at: at(9, "S14:built") },
          { text: "SIGNED OFF BY:   ____________", at: at(9, "S14:signed") },
          { text: "TESTED BY:       ____________", at: at(9, "S14:testing") - 6 },
        ]}
      />
    </Blueprint>
  );
};

/** 10: the post-mortem form; a pen fills in the project. */
const Shot10: React.FC = () => {
  const f = useCurrentFrame();
  const w = ramp(f, 40, 80);
  return (
    <Blueprint>
      <Doc
        title="PROJECT POST-MORTEM"
        sub="ENGINEERING REVIEW"
        p={ramp(f, 0, 14)}
        w={1250}
        y={480}
        size={44}
        rows={[
          { text: "PROJECT:", at: 10 },
          { text: "CAUSE:    ________________", at: 20, mark: "blank" },
          { text: "LESSONS:  ________________", at: 28, mark: "blank" },
        ]}
      />
      <div style={{ position: "absolute", left: 820, top: 410, fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 600, fontSize: 64, color: "#1c3d8a", clipPath: `inset(0 ${(1 - w) * 100}% 0 0)`, rotate: "-1deg" }}>Molasses tank, 1919</div>
    </Blueprint>
  );
};

/** 11: title card over the waterfront (music only). */
const Shot11: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [125, 12, 60], target: [TANK.x, 10, 0], fov: 40 }, { position: [121, 12, 57], target: [TANK.x, 10, 0], fov: 40 }, shotLen(11), f);
  return (
    <AbsoluteFill>
      <WaterfrontScene camera={cam} />
      <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 110 }}>
        <ParchmentCard from={2} style={{ padding: "30px 70px", textAlign: "center" }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 92, color: colors.ink, letterSpacing: 3, lineHeight: 1.02, whiteSpace: "nowrap" }}>THE TANK NOBODY ENGINEERED</div>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: "#5a4a30", letterSpacing: 6, marginTop: 14 }}>THE GREAT MOLASSES FLOOD · BOSTON, 1919</div>
        </ParchmentCard>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const CH1: Record<number, React.FC> = { 1: Shot1, 2: Shot2, 3: Shot3, 4: Shot4, 5: Shot5, 6: Shot6, 7: Shot7, 8: Shot8, 9: Shot9, 10: Shot10, 11: Shot11 };
