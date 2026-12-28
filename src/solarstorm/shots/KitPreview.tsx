import React from "react";
import { AbsoluteFill, Composition, useCurrentFrame } from "remotion";
import { Finish } from "../../grid/ui";
import { Binder, Cap, Compass, Console, GeoMap, GridLine, llPath, Navy, Pin, proj, QUEBEC, RealBg, RealFrame, RealTag, ScenarioClock, Svg, Track, USMap, usXY, VIEWS, WarnBar, XfmrCut, HelmetIcon, SatIcon, PlaneIcon, TractorIcon, RadioIcon, Envelope } from "./kit";

/** Test stills of the 2D kit (not in the video). */
const Views: React.FC = () => {
  const f = useCurrentFrame();
  const v = Math.floor(f / 10);
  const body = () => {
    switch (v) {
      case 0:
        return (
          <Navy>
            <Track title="THREE DELIVERIES" lanes={[{ label: "1 · LIGHT", sub: "8 MINUTES", u: 1, clock: "8 MIN" }, { label: "2 · RADIATION", sub: "WITHIN THE HOUR", u: 0.7, clock: "~40 MIN" }, { label: "3 · THE CLOUD", sub: "~18 HOURS", u: 0.35, u2: 0.15, clock: "T+6 h", clock2: "2-3 DAYS", q: 1 }]} l1={1} frame={f} />
            <ScenarioClock time="10:04 a.m." tplus="T+0:00" day="TOMORROW" a={-20} />
          </Navy>
        );
      case 1:
        return (
          <Navy>
            <GridLine frame={f} gic={1} loadP={1} load={0.6} cones={1} extra={1} labels={1} shields={1} />
            <Cap text="TODAY THE WIRE IS THE POWER GRID" a={-20} />
          </Navy>
        );
      case 2:
        return (
          <Navy>
            <GridLine frame={f} gic={1} open={1} blockers={1} ac={1} />
            <ScenarioClock time="3:40 a.m." tplus="T+17:36" replay a={-20} />
          </Navy>
        );
      case 3:
        return (
          <Navy>
            <XfmrCut frame={f} gic={1} heat={1} wave={1} spots={1} labels={1} />
          </Navy>
        );
      case 4:
        return (
          <Navy>
            <XfmrCut frame={f} gic={1} blocker={1} />
            <Svg>
              <Compass x={1560} y={420} r={170} deg={180} pin={1} hot={1} />
              <WarnBar x={1200} y={760} w={600} frac={0.25} label="THIS ONE" value="15 MIN" color="#e2483b" />
            </Svg>
          </Navy>
        );
      case 5:
        return (
          <AbsoluteFill>
            <Console frame={f} cup />
            <Binder x={620} y={420} label={"STORM\nPROCEDURE"} open={0.2} />
            <Binder x={1300} y={420} label="X" open={1} lines={["1 · CANCEL MAINTENANCE", "2 · EXTRA PLANTS ONLINE", "3 · RUN IT GENTLY"]} />
          </AbsoluteFill>
        );
      case 6:
        return (
          <RealBg>
            <GeoMap view={VIEWS.quebec} fills={{ Canada: "#2c3b5e" }} clips={["Canada"]}>
              {(vw) => (
                <>
                  <g clipPath="url(#ss-clip-Canada)"><path d={llPath(vw, QUEBEC, true)} fill="rgba(232,193,90,0.3)" stroke="#e8c15a" strokeWidth={6} /></g>
                  <Pin x={proj(vw, -73.6, 45.5)[0]} y={proj(vw, -73.6, 45.5)[1]} text="MONTRÉAL" />
                  <Pin x={proj(vw, -77.7, 53.8)[0]} y={proj(vw, -77.7, 53.8)[1]} text="JAMES BAY" />
                </>
              )}
            </GeoMap>
            <RealTag year="MARCH 13, 1989" text="QUÉBEC" a={-20} />
            <RealFrame a={-20} />
          </RealBg>
        );
      case 7:
        return (
          <AbsoluteFill>
            <USMap regions={[{ id: "northeast", fill: "#05070f", o: 0.85 }, { id: "upperMidwest", fill: "#05070f", o: 0.85 }, { id: "hazardEast", fill: "", hatch: true, o: 0.5 }]}>
              <Pin x={usXY(-69.2, 45.2)[0]} y={usXY(-69.2, 45.2)[1]} text="MAINE" />
              <Pin x={usXY(-114.5, 44)[0]} y={usXY(-114.5, 44)[1]} text="IDAHO" />
            </USMap>
            <ScenarioClock time="4:31 a.m." tplus="T+18:27" note="VOLTAGE COLLAPSE" a={-20} />
          </AbsoluteFill>
        );
      case 8:
        return (
          <AbsoluteFill>
            <GeoMap view={VIEWS.newZealand} fills={{ "New Zealand": "#33507a" }} />
            <Svg>
              <HelmetIcon x={300} y={800} />
              <SatIcon x={500} y={800} />
              <PlaneIcon x={700} y={800} />
              <TractorIcon x={900} y={800} />
              <RadioIcon x={1100} y={800} />
              <Envelope x={1300} y={800} />
            </Svg>
            <RealTag year="MAY 2024" text="NEW ZEALAND" a={-20} />
            <RealFrame a={-20} />
          </AbsoluteFill>
        );
      default:
        return (
          <AbsoluteFill>
            <GeoMap view={v === 9 ? VIEWS.atlantic : v === 10 ? VIEWS.southAfrica : VIEWS.gulf} />
          </AbsoluteFill>
        );
    }
  };
  return (
    <AbsoluteFill>
      {body()}
      <Finish />
    </AbsoluteFill>
  );
};

export const SolarKitPreviews: React.FC = () => <Composition id="SolarPreviewKit" component={Views} durationInFrames={120} fps={30} width={1920} height={1080} />;
