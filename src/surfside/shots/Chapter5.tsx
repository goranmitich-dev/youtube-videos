import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { colors, fonts } from "../theme";
import { Board, Bubble, Checklist, Doc, PriceTag, Stamp } from "./cards";
import { at, beatAt, Blueprint, ramp, TopTag } from "./common";
import { ChapterOpen } from "./kit";

const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** 53: chapter card; a price tag swings in: in a condo, the residents pay. */
const Shot53: React.FC = () => {
  const f = useCurrentFrame();
  const until = 50;
  const sw = Math.sin((f - until) / 9) * 10 * Math.exp(-(f - until) / 40);
  return (
    <ChapterOpen title="THE REPAIR THAT WAS COMING" until={until}>
      <Blueprint>
        <PriceTag x={960} y={420} text="CONCRETE REPAIRS: $$$" rot={-4 + sw} size={70} p={ramp(f, until, until + 12)} />
        <TopTag from={at(53, "S72:residents")} size={46} top={720}>
          IN A CONDO, THE RESIDENTS PAY
        </TopTag>
      </Blueprint>
    </ChapterOpen>
  );
};

/** 54: plan, agree, raise the funds. */
const Shot54: React.FC = () => (
  <Blueprint>
    <Checklist
      title="BEFORE THE WORK CAN START"
      rows={[
        { text: "PLAN", at: at(54, "S73:plan") },
        { text: "AGREE", at: at(54, "S73:agree") },
        { text: "RAISE THE FUNDS", at: at(54, "S73:raise") },
      ]}
      w={900}
      size={50}
    />
  </Blueprint>
);

/** 55: a budget-meeting agenda. */
const Shot55: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <Doc
        title="BOARD MEETING · AGENDA"
        sub="BUDGET"
        p={ramp(f, 0, 12)}
        w={1100}
        size={40}
        rows={[
          { text: "1. Minutes of the last meeting", at: 6 },
          { text: "2. Landscaping contract", at: 12 },
          { text: "3. Concrete repair (pool deck, garage)", at: 18, mark: "hl" },
          { text: "4. Other business", at: 24 },
        ]}
      />
    </Blueprint>
  );
};

/** 56: priced, discussed, moved to next year. */
const Shot56: React.FC = () => {
  const f = useCurrentFrame();
  const priced = at(56, "S75:priced");
  const disc = at(56, "S75:discussed");
  const moved = at(56, "S75:moved");
  const x = interpolate(f, [moved, moved + 22], [560, 1360], { ...C });
  const col = (left: number, title: string) => (
    <div style={{ position: "absolute", left, top: 230, width: 600, height: 640, translate: "-50% 0", border: "3px solid rgba(255,255,255,0.3)", background: "rgba(255,255,255,0.04)" }}>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, letterSpacing: 5, color: colors.white, textAlign: "center", padding: 18, borderBottom: "3px solid rgba(255,255,255,0.3)" }}>{title}</div>
    </div>
  );
  return (
    <Blueprint>
      {col(560, "THIS YEAR")}
      {col(1360, "NEXT YEAR")}
      <div style={{ position: "absolute", left: x, top: 600, translate: "-50% -50%", width: 460, background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "10px 12px 0 rgba(0,0,0,0.45)", padding: "24px 30px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.ink, textAlign: "center" }}>
        BIG REPAIR
        <div style={{ fontSize: 30, color: colors.redBright, opacity: ramp(f, priced, priced + 8), marginTop: 8 }}>$ PRICED</div>
      </div>
      <Bubble x={x - 120} y={500} p={ramp(f, disc, disc + 8) * (1 - ramp(f, moved, moved + 6))} size={36}>
        Hmm…
      </Bubble>
      <Bubble x={x + 140} y={490} p={ramp(f, disc + 8, disc + 16) * (1 - ramp(f, moved, moved + 6))} size={36} tail="left">
        Next year?
      </Bubble>
    </Blueprint>
  );
};

/** 57: nobody says no; everyone says not yet. */
const Shot57: React.FC = () => {
  const f = useCurrentFrame();
  const ny = at(57, "S77");
  return (
    <Blueprint>
      <div style={{ position: "absolute", left: 560, top: 470, translate: "-50% -50%", fontFamily: fonts.mono, fontWeight: 600, fontSize: 120, letterSpacing: 8, color: "rgba(244,239,226,0.5)", opacity: ramp(f, 2, 12) }}>
        NO
        <div style={{ position: "absolute", left: -20, right: -20, top: "50%", height: 12, background: colors.redBright, scale: `${ramp(f, 14, 26)} 1`, transformOrigin: "left" }} />
      </div>
      <Stamp text="NOT YET" at={ny + 2} x={1320} y={470} size={110} rot={-8} color={colors.gold} />
    </Blueprint>
  );
};

/** 58: the April 2021 letter: about $15 million; accelerating. */
const Shot58: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(58, 0);
  return (
    <Blueprint>
      <Doc
        title="Letter to Residents"
        sub="APRIL 2021 · FROM THE BOARD (SUMMARY)"
        p={ramp(f, 0, 14)}
        w={1250}
        size={38}
        rows={[
          { text: "The repair plan is ready", at: 20 },
          { text: "Work: about $15 million", at: at(58, "S79:fifteen") - 4, mark: "hl" },
          { text: "Concrete deterioration: accelerating", at: at(58, "S79:accelerating") - 4, mark: "hl" },
        ]}
      />
      <TopTag from={10} size={46}>
        APRIL 2021
      </TopTag>
      <div style={{ opacity: ramp(f, b, b + 10) }} />
    </Blueprint>
  );
};

/** 59: much worse since 2018. */
const Shot59: React.FC = () => (
  <Blueprint>
    <Doc
      title="Letter to Residents"
      sub="APRIL 2021 · FROM THE BOARD (SUMMARY)"
      w={1250}
      size={38}
      rows={[
        { text: "The repair plan is ready", at: 0 },
        { text: "Work: about $15 million", at: 0 },
        { text: "Concrete deterioration: accelerating", at: 0 },
        { text: "“much worse” since 2018", at: at(59, "S80:much") - 4, mark: "red" },
      ]}
    />
  </Blueprint>
);

/** 60: what had started, and what hadn't. */
const Shot60: React.FC = () => {
  const f = useCurrentFrame();
  const b1 = beatAt(60, 0);
  const b2 = beatAt(60, 1);
  return (
    <Blueprint>
      <Board
        p={ramp(f, 0, 12)}
        rows={[
          { text: "ROOF REPAIRS", status: "STARTED", on: ramp(f, 10, 20), color: colors.ok },
          { text: "40-YEAR RECERTIFICATION", status: "UNDER WAY", on: ramp(f, b1, b1 + 10), color: colors.gold },
          { text: "CONCRETE REPAIRS", status: "NOT STARTED", on: ramp(f, b2, b2 + 10), color: colors.redBright },
        ]}
      />
    </Blueprint>
  );
};

export const CH5: Record<number, React.FC> = { 53: Shot53, 54: Shot54, 55: Shot55, 56: Shot56, 57: Shot57, 58: Shot58, 59: Shot59, 60: Shot60 };
