import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { Ship } from "../three/Ship";
import { Harbor, Scene3D, Water, waveHeight } from "../three/World";
import { DataBox, DateBox, Label, ParchmentCard, useEnter } from "../ui";
import { cueFrame, shotByNumber } from "../data";
import { colors, fonts } from "../theme";

const ease = Easing.inOut(Easing.cubic);
const lerp = (f: number, a: number, b: number, from: number, to: number, e = ease) =>
  interpolate(f, [a, b], [from, to], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e });

type V3 = [number, number, number];
const mix3 = (p: number, a: V3, b: V3): V3 => [
  a[0] + (b[0] - a[0]) * p,
  a[1] + (b[1] - a[1]) * p,
  a[2] + (b[2] - a[2]) * p,
];

/** The ship on the water: bobs with the swell; heel and sink are driven by the shot. */
const ShipOnWater: React.FC<{
  x: number;
  heel?: number;
  sink?: number;
  t: number;
  sails?: number;
  ports?: number;
  guns?: number;
}> = ({ x, heel = 0, sink = 0, t, sails = 1, ports = 0, guns = 0 }) => {
  const bob = waveHeight(x, 0, t) * 0.8;
  const pitch = Math.sin(t * 0.9) * 0.012;
  const roll = Math.sin(t * 0.7 + 1) * 0.02 + heel;
  return (
    <group position={[x, bob - sink, 0]} rotation={[roll, 0, pitch]}>
      <Ship sailsSet={sails} gunportsOpen={ports} gunsOut={guns} wave={t * 3} />
    </group>
  );
};

/** Shot 1: Stockholm harbor, golden light, slow push-in from the water line. */
export const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames: d } = shotByNumber(1);
  const t = f / 30;
  const p = lerp(f, 0, d, 0, 1, Easing.out(Easing.quad));
  const fadeIn = interpolate(f, [0, 20], [0, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ opacity: fadeIn }}>
        <Scene3D
          camera={{
            position: mix3(p, [26, 1.6, 34], [17, 1.3, 22]),
            target: [0, 4.2, -2],
            fov: 38,
          }}
        >
          <Water t={t} />
          <Harbor />
          <ShipOnWater x={-2 + t * 0.4} t={t} />
        </Scene3D>
      </AbsoluteFill>
      <DateBox text="10 AUGUST 1628 · STOCKHOLM" from={12} />
    </AbsoluteFill>
  );
};

/** Shot 2: low tracking shot along the hull; push in on the gun decks as the ports open. */
export const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(2);
  const beat = shot.beats[0].at; // "Sixty-four cannons"
  const t = (f + shot.from) / 30;
  const shipX = -2 + t * 0.4;
  const track = lerp(f, 0, beat, 0, 1, Easing.inOut(Easing.sin));
  const push = lerp(f, beat - 6, beat + 30, 0, 1);
  const camA = mix3(track, [shipX - 9, 0.9, 9.5], [shipX - 1, 1.1, 8.5]);
  const camB: V3 = [shipX - 1.2, 1.0, 6.2];
  const tgtA = mix3(track, [shipX - 4, 2.2, 0], [shipX + 2, 2.0, 0]);
  const tgtB: V3 = [shipX - 0.3, 0.9, 0];
  const ports = lerp(f, beat - 14, beat + 8, 0, 1);
  const guns = lerp(f, beat + 2, beat + 26, 0, 1, Easing.out(Easing.back(1.4)));
  return (
    <AbsoluteFill>
      <Scene3D
        camera={{ position: mix3(push, camA, camB), target: mix3(push, tgtA, tgtB), fov: 42 }}
      >
        <Water t={t} />
        <Harbor />
        <ShipOnWater x={shipX} t={t} ports={ports} guns={guns} />
      </Scene3D>
      <AbsoluteFill style={{ opacity: 1 - push }}>
        <Label text="VASA" sub="Royal Swedish Navy · 1628" x={1180} y={250} pinX={960} pinY={520} from={14} fontSize={54} />
      </AbsoluteFill>
      <DataBox
        from={beat}
        rows={[
          { label: "GUNS", value: "64" },
          { label: "GUN DECKS", value: "2" },
        ]}
      />
    </AbsoluteFill>
  );
};

/** Shot 3: she sails out, the distance climbs; then she heels hard and goes under. */
export const Shot3: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(3);
  const beat = shot.beats[0].at; // "rolls over"
  const t = (f + shot.from) / 30;
  const shipX = -6 + f * 0.05;
  const dist = Math.round(lerp(f, 0, beat + 6, 0, 1300, Easing.out(Easing.quad)) / 10) * 10;
  const heel = lerp(f, beat - 6, beat + 40, 0, 1.25, Easing.in(Easing.quad));
  const sink = lerp(f, beat + 26, shot.durationInFrames - 4, 0, 14, Easing.in(Easing.cubic));
  const ports = lerp(f, 0, 10, 1, 1);
  const cam = mix3(lerp(f, 0, shot.durationInFrames, 0, 1), [14, 5.5, 40], [10, 4.5, 34]);
  return (
    <AbsoluteFill>
      <Scene3D camera={{ position: cam, target: [shipX + 1, 3, 0], fov: 36 }}>
        <Water t={t} />
        <Harbor />
        <ShipOnWater x={shipX} t={t} heel={heel} sink={sink} ports={ports} guns={1} />
      </Scene3D>
      <DataBox
        from={0}
        rows={[
          {
            label: "DISTANCE",
            value: `${dist.toLocaleString("en-US")} m`,
          },
          { label: "", value: dist >= 1300 ? "(0.8 mi)" : " " },
          {
            label: "HEEL",
            value: `${Math.round((heel * 180) / Math.PI)}°`,
            color: heel > 0.3 ? colors.orange : undefined,
          },
        ]}
      />
    </AbsoluteFill>
  );
};

/** Shot 4 (music-only pause): mast tips above calm water, title over it. */
export const Shot4: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(4);
  const t = (f + shot.from) / 30;
  const fadeIn = interpolate(f, [0, 12], [0, 1], { extrapolateRight: "clamp" });
  const title = useEnter(18, 200, 30);
  const sub = useEnter(44, 200, 30);
  const cam = mix3(lerp(f, 0, shot.durationInFrames, 0, 1), [6, 2.2, 22], [5, 2.0, 18]);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ opacity: fadeIn }}>
        <Scene3D
          camera={{ position: cam, target: [0, 3.6, 0], fov: 40 }}
          sky="linear-gradient(180deg, #2f4560 0%, #7b8c98 45%, #d9a86c 66%, #e8bb7e 100%)"
          fog="#c7a77c"
        >
          <Water t={t} amp={0.6} color="#34505a" />
          <Harbor />
          <group position={[0, -9.6, 0]}>
            <Ship sailsSet={0} wave={t * 2} outline />
          </group>
        </Scene3D>
      </AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 380 }}>
        <div style={{ opacity: title, scale: String(interpolate(title, [0, 1], [0.94, 1])) }}>
          <ParchmentCard style={{ textAlign: "center", padding: "26px 70px 30px" }}>
            <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 150, letterSpacing: 26, lineHeight: 1, marginRight: -26 }}>
              VASA
            </div>
            <div
              style={{
                opacity: sub,
                fontFamily: fonts.serif,
                fontStyle: "italic",
                fontWeight: 500,
                fontSize: 40,
                marginTop: 14,
                maxWidth: 900,
              }}
            >
              Sweden spent years building a warship.
              <br />
              It sank in 20 minutes.
            </div>
          </ParchmentCard>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Local frame (inside shot n) of a narration cue. */
export const localCue = (n: number, cue: string) => cueFrame(cue) - shotByNumber(n).from;
