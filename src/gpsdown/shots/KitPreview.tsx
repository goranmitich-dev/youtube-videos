import React from "react";
import { AbsoluteFill, Composition, useCurrentFrame } from "remotion";
import { Beam, COLORADO, Constellation, DAY, Dish, Earth, GALILEO, GLONASS, GpsSat, SignalRings, SpaceCanvas, spinFor, Stars, satPos, surface, wideCam } from "../three/Orbit";
import { Airliner, Beacon, CapR, CellTower, ClockFace, DayBar, DishSite, Dusk, ErrorGraph, Flow, HBar, Lower, Mast, Navy, Pager, Phone, Rack, RealBg, RealFrame, RealTag, Receiver, Sat2D, SigArcs, Svg, TractorTop, UploadCard, WeekStrip } from "./kit";

const A: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <Sat2D x={520} y={200} state={0} />
        <SigArcs x={520} y={260} t={f / 30} />
        <Sat2D x={820} y={200} state={1} />
        <SigArcs x={820} y={260} t={f / 30} state={1} />
        <Sat2D x={1120} y={200} state={2} />
        <Phone x={300} y={640} s={0.9} bars={[1, 0, 1, 1, 1]} dot={[30, -20]} />
        <CellTower x={700} y={900} s={0.9} t={f / 30} waves={1} label="TOWER" />
        <CellTower x={1050} y={900} s={0.9} t={f / 30} gps={0} drift={8} good />
        <Receiver x={1400} y={420} mode="ok" />
        <Receiver x={1680} y={420} mode="wrong" />
        <Receiver x={1400} y={640} mode="frozen" reset={1} />
        <Receiver x={1680} y={640} mode="ignored" />
        <ClockFace x={1540} y={860} r={90} t={f / 3} />
      </Svg>
      <DayBar day={2} />
      <CapR text="THE REAL PROBLEM: TIME" />
      <Lower text="A LOWER LINE OF TYPE" />
    </Navy>
  );
};
const B: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <Svg>
        <Flow frame={f} strike={1} jolt={0.5} bad={1} check={1} held={1} y={300} />
        <ErrorGraph p={0.8} x0={200} x1={900} y0={980} h={330} />
        <WeekStrip x={1380} y={700} w={70} h={80} fill={(i) => (i < 6 ? 1 : 0)} />
        <HBar x={1060} y={860} w={700} frac={0.3} label="BAD DATA" value="UNDER 14 HOURS" />
      </Svg>
      <UploadCard x={1380} y={540} s={0.5} bad={[4, 5]} badP={1} />
      <DayBar day={0} replay note="4:30 p.m." />
    </Navy>
  );
};
const C: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <RealBg>
      <Svg>
        <DishSite x={520} y={900} s={0.7} beam={1} />
        <Rack x={1100} y={820} state="bad" text="1994" label="SPARE" />
        <Mast x={1400} y={900} s={0.8} waves={1} t={f / 30} />
        <Beacon x={1700} y={900} waves={1} t={f / 30} />
        <Airliner x={1500} y={260} s={0.8} />
        <TractorTop x={900} y={300} hand={1} />
        <Pager x={420} y={330} s={0.6} buzz={1} frame={f} />
      </Svg>
      <RealFrame />
      <RealTag year="2016" text="15 SATELLITES · 8 HOURS" />
    </RealBg>
  );
};
const D: React.FC<{ v: number }> = ({ v }) => {
  const f = useCurrentFrame();
  const t = f / 30;
  const spin = spinFor(-100) + t * 0.01;
  const target = satPos(7, t);
  return (
    <AbsoluteFill>
      {v === 0 ? (
        <SpaceCanvas camera={wideCam(0.3 + t * 0.02)} sun={DAY}>
          <Stars />
          <Earth spin={spin} sun={DAY}>
            <Dish on={1} scale={2} />
          </Earth>
          <Constellation t={t} state={(i) => (i % 3 === 0 ? 1 : i % 3 === 1 ? 2 : 0)} hi={(i) => (i === 7 ? 1 : 0)} />
          <Beam from={surface(COLORADO, spin)} to={target} t={t} />
        </SpaceCanvas>
      ) : v === 1 ? (
        <SpaceCanvas camera={{ position: [9, 3, 15], target: [0, -1.5, 0], fov: 38 }} sun={DAY}>
          <Stars />
          <GpsSat rotation={[0.2, 0.5 + t * 0.1, 0.1]} state={0} clock={1} t={t} flag={1} />
          <SignalRings rotation={[0.2, 0.5, 0.1]} t={t} />
        </SpaceCanvas>
      ) : (
        <SpaceCanvas camera={wideCam(0.2, 92)} sun={DAY}>
          <Stars />
          <Earth spin={spin} sun={DAY} />
          <Constellation t={t} layout={v === 2 ? GLONASS : GALILEO} ringColor="#e8c15a" state={() => 1} ghost={v === 2 ? 1 : 0} />
        </SpaceCanvas>
      )}
      <DayBar day={1} />
    </AbsoluteFill>
  );
};
const E: React.FC = () => (
  <Dusk>
    <Svg>
      <DishSite x={900} y={860} beam={0.6} />
    </Svg>
    <DayBar day={0} big={1} />
  </Dusk>
);

export const GpsKitPreviews: React.FC = () => (
  <>
    <Composition id="GpsKit-A" component={A} durationInFrames={90} fps={30} width={1920} height={1080} />
    <Composition id="GpsKit-B" component={B} durationInFrames={90} fps={30} width={1920} height={1080} />
    <Composition id="GpsKit-C" component={C} durationInFrames={90} fps={30} width={1920} height={1080} />
    <Composition id="GpsKit-D0" component={D} durationInFrames={90} fps={30} width={1920} height={1080} defaultProps={{ v: 0 }} />
    <Composition id="GpsKit-D1" component={D} durationInFrames={90} fps={30} width={1920} height={1080} defaultProps={{ v: 1 }} />
    <Composition id="GpsKit-D2" component={D} durationInFrames={90} fps={30} width={1920} height={1080} defaultProps={{ v: 2 }} />
    <Composition id="GpsKit-E" component={E} durationInFrames={90} fps={30} width={1920} height={1080} />
  </>
);
