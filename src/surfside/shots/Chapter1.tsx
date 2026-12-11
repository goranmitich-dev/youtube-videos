import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ParchmentCard, useEnter } from "../../grid/ui";
import { BeachScene, camAt, orbit } from "../three/Beach";
import { colors, fonts } from "../theme";
import { Doc, TimelineBar } from "./cards";
import { at, beatAt, Blueprint, PhotoPrint, ramp, shotLen, Statement, TopTag, Typewriter } from "./common";
import { MarginBars, PlanView } from "./diagrams";
import { Dark } from "./kit";

/** Place and date, typed top-left. */
const PlaceDate: React.FC<{ placeFrom: number }> = ({ placeFrom }) => {
  const p = useEnter(2);
  const q = useEnter(placeFrom);
  return (
    <div style={{ position: "absolute", top: 80, left: 80, opacity: p, background: "rgba(0,0,0,0.72)", border: "1px solid rgba(255,255,255,0.25)", padding: "12px 26px", color: colors.white }}>
      <Typewriter text="JUNE 24, 2021" from={6} perChar={2} style={{ fontSize: 40, letterSpacing: 4 }} />
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 4, opacity: q, marginTop: 4, color: colors.sand }}>SURFSIDE, FLORIDA</div>
    </div>
  );
};

/** 1: the Atlantic at dawn; drift along the beach to one tower. */
const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [330, 24, 330], target: [40, 22, 120], fov: 40 }, { position: [185, 24, 140], target: [0, 20, 16], fov: 38 }, shotLen(1), f);
  const fade = ramp(f, 0, 24);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ opacity: fade }}>
        <BeachScene mood="dawn" camera={cam} deck={{ planters: 1 }} />
      </AbsoluteFill>
      <PlaceDate placeFrom={beatAt(1, 0)} />
    </AbsoluteFill>
  );
};

/** 2: the plan; the middle and east parts gray out slowly. Nothing falls. */
const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <PlanView middle={ramp(f, 60, 130)} east={ramp(f, 120, 190)} labels={ramp(f, 0, 20)} oy={50} />
      <TopTag from={10} size={46} top={50}>
        PARTIAL COLLAPSE · 1:22 A.M.
      </TopTag>
    </Blueprint>
  );
};

/** 3: the number. */
const Shot3: React.FC = () => (
  <Dark>
    <Statement text="98" size={260} from={0} />
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 300 }}>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 46, letterSpacing: 10, color: colors.white, opacity: 0.85 }}>LIVES LOST</div>
    </AbsoluteFill>
  </Dark>
);

/** 4: SUDDEN — the question mark lands on "It wasn't". */
const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  const q = ramp(f, at(4, "S6") - 2, at(4, "S6") + 6);
  return (
    <Dark>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 60 }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 200, color: colors.white, letterSpacing: 10 }}>
          SUDDEN<span style={{ color: colors.redBright, opacity: q, display: "inline-block", scale: String(1.6 - 0.6 * q) }}>?</span>
        </div>
      </AbsoluteFill>
    </Dark>
  );
};

/** 5: back three weeks on a timeline; then the margin, a sliver from day one. */
const Shot5: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(5, 0);
  const slide = ramp(f, 14, 70);
  const out = ramp(f, b - 12, b);
  const bars = ramp(f, b - 4, b + 24);
  const x = 1700 - slide * (1700 - 420);
  return (
    <Blueprint>
      <AbsoluteFill style={{ opacity: 1 - out }}>
        <TimelineBar
          ticks={[
            { at: 0.135, label: "EARLY JUNE", color: colors.gold, p: ramp(f, 60, 74) },
            { at: 1, label: "JUNE 24", color: colors.redBright },
          ]}
        />
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          <path d={`M ${x} 470 L ${x - 22} 430 L ${x + 22} 430 Z`} fill={colors.gold} opacity={ramp(f, 8, 16)} />
        </svg>
        <TopTag from={64} size={48} top={300}>
          IT STARTED 3 WEEKS EARLIER
        </TopTag>
      </AbsoluteFill>
      {f >= b - 6 ? (
        <AbsoluteFill style={{ opacity: bars }}>
          <MarginBars demand={0.8} capacity={0.86} p={ramp(f, b, b + 30)} gapLabel="MARGIN" gapP={ramp(f, b + 30, b + 44)} base={820} height={560} />
          <TopTag from={b + 20} size={46} top={110}>
            VERY LITTLE TO SPARE · FROM DAY ONE
          </TopTag>
        </AbsoluteFill>
      ) : null}
    </Blueprint>
  );
};

/** 6: the tower in daylight, slow orbit. */
const Shot6: React.FC = () => {
  const f = useCurrentFrame();
  const cam = orbit([0, 18, 12], 190, 46, 0.55, 0.78, shotLen(6), f, 38);
  return (
    <AbsoluteFill>
      <BeachScene camera={cam} />
      <PhotoPrint src="surfside/photos/tower-2015.jpg" x={1520} y={540} w={680} h={449} rot={2} opacity={ramp(f, 8, 20)} credit="PHOTO 2015: MICROSOFT STREETSIDE VIA MAPILLARY · CC BY-SA 4.0" />
      <TopTag from={8} size={50}>
        CHAMPLAIN TOWERS SOUTH
      </TopTag>
    </AbsoluteFill>
  );
};

/** 7: the findings, as a plain document. */
const Shot7: React.FC = () => {
  const f = useCurrentFrame();
  const p = ramp(f, 0, 16);
  return (
    <Blueprint>
      <Doc
        title="Collapse of Champlain Towers South"
        sub="TECHNICAL FINDINGS · NIST · JUNE 22, 2026"
        p={p}
        y={520}
        w={1300}
        size={34}
        rows={[
          { text: "Initiated in the pool deck", at: 70 },
          { text: "Punching shear at slab-column connections", at: 110 },
          { text: "Design below code strength", at: 150 },
          { text: "Built differently from the drawings", at: 190 },
          { text: "Added weight · corrosion over decades", at: 225 },
        ]}
      />
      <TopTag from={20} size={42} top={70}>
        NIST · TECHNICAL FINDINGS · JUNE 2026
      </TopTag>
    </Blueprint>
  );
};

/** 8: the post-mortem form; "carefully" written in the margin. */
const Shot8: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(8, 0);
  const write = ramp(f, b + 2, b + 26);
  return (
    <Blueprint>
      <Doc
        title="PROJECT POST-MORTEM"
        sub="ENGINEERING REVIEW"
        p={ramp(f, 0, 14)}
        w={1200}
        y={470}
        size={40}
        rows={[
          { text: "PROJECT:  Champlain Towers South", at: 20 },
          { text: "WHAT FAILED:  ________________", at: 34, mark: "blank" },
          { text: "WHY:  ________________________", at: 44, mark: "blank" },
          { text: "LESSONS:  ____________________", at: 54, mark: "blank" },
        ]}
      />
      <div style={{ position: "absolute", left: 1290, top: 250, rotate: "-8deg", fontFamily: fonts.serif, fontStyle: "italic", fontWeight: 600, fontSize: 92, color: colors.redBright, clipPath: `inset(0 ${(1 - write) * 100}% 0 0)` }}>carefully.</div>
    </Blueprint>
  );
};

/** 9: title over the tower and the sea at dawn. */
const Shot9: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [250, 34, 150], target: [0, 22, 10], fov: 38 }, { position: [240, 36, 140], target: [0, 23, 10], fov: 37 }, shotLen(9), f);
  return (
    <AbsoluteFill>
      <BeachScene mood="dawn" camera={cam} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 120 }}>
        <ParchmentCard from={2} style={{ padding: "30px 70px", textAlign: "center" }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 104, color: colors.ink, letterSpacing: 3, lineHeight: 1.02 }}>
            WHY THIS FLORIDA CONDO
            <br />
            SUDDENLY COLLAPSED
          </div>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: "#5a4a30", letterSpacing: 6, marginTop: 14 }}>CHAMPLAIN TOWERS SOUTH · 1981–2021</div>
        </ParchmentCard>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const CH1: Record<number, React.FC> = { 1: Shot1, 2: Shot2, 3: Shot3, 4: Shot4, 5: Shot5, 6: Shot6, 7: Shot7, 8: Shot8, 9: Shot9 };

