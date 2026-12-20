import React from "react";
import { AbsoluteFill, Composition, useCurrentFrame } from "remotion";
import { Navy } from "../../soyuz11/shots/parts";
import {
  AwardPlaque,
  BarCompare,
  BudgetBar,
  BumperJack,
  CasingSection,
  CityLetter,
  ClayParticles,
  DepthGauge,
  Envelope,
  HeadlineCards,
  KipCard,
  LawsuitWeb,
  LeanBar,
  LeverDiagram,
  LoadStepsChart,
  MtEndCard,
  MtLikeSubscribe,
  MtTitleCard,
  OldShorelineMap,
  PileCountOptions,
  RateDial,
  ReportStack,
  RoofLeanChart,
  RoofPlanArrows,
  SettlementChart,
  SoilColumn,
  Sponge,
  TiltTag,
  ToleranceGauge,
  TwoStories,
  YearFlip,
  YearStrip,
  ArrowLine,
} from "./mt";

/** Preview sheets for the 2D kit (render stills at frame 40). */
const SHEETS: Record<string, React.FC> = {
  SettlementEarly: () => (
    <Navy>
      <SettlementChart
        until={2010.9}
        markers={[{ year: 2010.5, label: "DIG STARTS", p: 1 }]}
        tags={[
          { year: 2009.6, text: "AUG 2009 · 9 IN", p: 1, dx: -40, dy: 110 },
          { year: 2010.4, text: "~10 IN BEFORE THE DIG", p: 1, dx: 60, dy: -60 },
        ]}
        rings={[{ year: 2008.1, p: 1, text: "STOP AND RECHECK" }]}
      />
    </Navy>
  ),
  SettlementFull: () => (
    <Navy>
      <SettlementChart
        reveal={1}
        highlight={{ from: 2021.35, to: 2021.7, p: 1 }}
        brackets={[
          { from: 2006.6, to: 2021.7, text: "15 YEARS DOWN", p: 1 },
          { from: 2023.46, to: 2026.55, text: "3 YEARS FLAT", p: 1, color: "#3ccf6e" },
        ]}
        tags={[
          { year: 2026.55, text: "~17.5 IN AVERAGE", sub: "~20 IN AT THE WORST CORNER", p: 1, dx: -60, dy: -150 },
          { year: 2016.4, text: "JUNE 2016 · 16 IN", value: 14.5, p: 1, dx: -60, dy: 100 },
        ]}
        check={1}
      />
    </Navy>
  ),
  SettlementProjection: () => (
    <Navy>
      <SettlementChart until={2017.5} projection={{ from: 2017.5, rate: 1, p: 0.7, text: "STILL GOING" }} />
    </Navy>
  ),
  RoofLean: () => (
    <Navy>
      <RoofLeanChart
        parts={1}
        tags={[
          { year: 2023.5, text: "PEAK ~30 IN NORTHWEST", p: 1, dx: -80, dy: -80 },
          { year: 2026.55, text: "BACK ~2 IN", p: 1, dx: -40, dy: 110 },
        ]}
        shade={{ from: 2021.35, to: 2023.46, p: 1, text: "REPAIR WORK" }}
      />
    </Navy>
  ),
  LeanBar: () => (
    <Navy>
      <LeanBar p={1} repairP={1} backP={1} />
    </Navy>
  ),
  Soil: () => {
    const f = useCurrentFrame();
    return (
      <Navy>
        <SoilColumn clayHi={1} villain={1} tower={1} piles={1} frame={f} />
      </Navy>
    );
  },
  SoilPartial: () => (
    <Navy>
      <SoilColumn show={[1, 1, 0.6, 0, 0]} />
    </Navy>
  ),
  Clay: () => (
    <Navy>
      <ClayParticles press={1} squeeze={0.55} clock={0.3} />
    </Navy>
  ),
  ClayStart: () => (
    <Navy>
      <ClayParticles press={0} squeeze={0} />
    </Navy>
  ),
  Sponge: () => (
    <Navy>
      <Sponge squash={0.6} clock={0.4} />
    </Navy>
  ),
  Map: () => (
    <AbsoluteFill>
      <OldShorelineMap fill={1} hull={1} blocks={0.7} pin={1} />
    </AbsoluteFill>
  ),
  MapStart: () => (
    <AbsoluteFill>
      <OldShorelineMap fill={0} hull={0} pin={1} />
    </AbsoluteFill>
  ),
  Lever: () => (
    <Navy>
      <LeverDiagram p={1} />
      <TiltTag />
    </Navy>
  ),
  RoofPlan: () => (
    <Navy>
      <RoofPlanArrows pW={1} pN={1} pT={1} />
    </Navy>
  ),
  Tolerance: () => (
    <Navy>
      <ToleranceGauge value={15} readout="2017: ~15 IN" />
    </Navy>
  ),
  Rate: () => (
    <Navy>
      <RateDial value={0.875} readout="~1 IN / YEAR PACE" />
    </Navy>
  ),
  RateLow: () => (
    <Navy>
      <RateDial value={0.125} readout="~1/8 IN / YEAR" />
    </Navy>
  ),
  Depth: () => (
    <Navy>
      <DepthGauge value={16} />
    </Navy>
  ),
  Bars: () => (
    <Navy>
      <BarCompare actual={17} />
    </Navy>
  ),
  Budget: () => (
    <Navy>
      <BudgetBar fill={1} />
    </Navy>
  ),
  Calendar: () => (
    <Navy>
      <YearStrip from={2008} to={2017} year={2012.3} mark={{ 2009: "LETTER", 2016: "NEWS" }} />
      <YearFlip year={2016.8} y={680} size={0.8} />
    </Navy>
  ),
  TwoStories: () => (
    <Navy>
      <TwoStories
        left={{ title: "THE DEVELOPER'S STORY", quote: "Construction by others", p: 1, cardP: 1 }}
        right={{ title: "THE TRANSIT AGENCY'S STORY", quote: "Heavy building, no rock", p: 1, cardP: 1 }}
        leftArt={
          <svg width={1920} height={1080} style={{ position: "absolute" }}>
            <ArrowLine x1={280} y1={300} x2={680} y2={300} color="#d4a23a" w={10} />
          </svg>
        }
      />
    </Navy>
  ),
  Court: () => (
    <Navy>
      <TwoStories left={{ title: "THE DEVELOPER'S STORY", quote: "Construction by others", p: 1, cardP: 1 }} right={{ title: "THE TRANSIT AGENCY'S STORY", quote: "Heavy building, no rock", p: 1, cardP: 1 }} toCourt={0.8} />
    </Navy>
  ),
  Lawsuit: () => (
    <Navy>
      <LawsuitWeb p={1} arrows={1} brief={0.8} />
    </Navy>
  ),
  Jack: () => (
    <Navy>
      <BumperJack p={1} lift={0} />
    </Navy>
  ),
  JackLifted: () => (
    <Navy>
      <BumperJack p={1} lift={1} />
    </Navy>
  ),
  Casing: () => (
    <Navy>
      <CasingSection p={1} casing={1} arrows={1} />
    </Navy>
  ),
  Piles: () => (
    <Navy>
      <PileCountOptions p={1} circle={1} />
    </Navy>
  ),
  LoadSteps: () => (
    <Navy>
      <LoadStepsChart p={1} dateTag={1} />
    </Navy>
  ),
  LoadStepsMid: () => (
    <Navy>
      <LoadStepsChart p={0.5} />
    </Navy>
  ),
  Kip: () => (
    <Navy>
      <KipCard cars={1} />
    </Navy>
  ),
  Award: () => (
    <Navy>
      <AwardPlaque ribbon={1} />
    </Navy>
  ),
  Reports: () => (
    <Navy>
      <ReportStack />
    </Navy>
  ),
  Headlines: () => (
    <Navy>
      <HeadlineCards
        cards={[
          { kicker: "LOCAL NEWS · AUG 2016", head: "Luxury tower is sinking and tilting", p: 1 },
          { kicker: "ENGINEERING PRESS · 2016", head: "Downtown high-rise settles 16 inches", p: 1 },
          { kicker: "EVENING NEWS · 2016", head: "Who knew, and when?", p: 1 },
        ]}
      />
    </Navy>
  ),
  Letter: () => (
    <Navy>
      <CityLetter date="AUG 2021" line="Please do not restart until we review the new plan." hi={1} />
    </Navy>
  ),
  Envelope: () => (
    <Navy>
      <Envelope p={1} />
    </Navy>
  ),
  Title: () => <MtTitleCard />,
  End: () => {
    const f = useCurrentFrame();
    return <MtEndCard f={f + 100} at={[0, 20, 40]} thanks={70} out={10000} end={100000} />;
  },
  Like: () => {
    const f = useCurrentFrame();
    return <MtLikeSubscribe g={f + 90} />;
  },
};

export const MT_KIT_IDS = Object.keys(SHEETS);

export const MtKitPreviews: React.FC = () => (
  <>
    {Object.entries(SHEETS).map(([k, C]) => (
      <Composition key={k} id={`MtKit-${k}`} component={C} durationInFrames={60} fps={30} width={1920} height={1080} />
    ))}
  </>
);
