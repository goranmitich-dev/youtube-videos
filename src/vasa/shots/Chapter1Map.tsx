import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { cueFrame, shotByNumber } from "../data";
import { BalticMap, City, PLACES, ShipIcon } from "../map";
import { colors, fonts } from "../theme";
import { DataBox, DateBox, GridBackground, ParchmentCard, useEnter } from "../ui";

const local = (n: number, cue: string) => cueFrame(cue) - shotByNumber(n).from;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ramp = (f: number, a: number, b: number, e = Easing.inOut(Easing.cubic)) =>
  interpolate(f, [a, b], [0, 1], { ...clamp, easing: e });

/** Points of the "navy bridge": a chain of ships from Stockholm to the Prussian coast. */
const BRIDGE = (() => {
  const [x0, y0] = PLACES.stockholm;
  const [x1, y1] = PLACES.pillau;
  const n = 9;
  return Array.from({ length: n }, (_, i) => {
    const t = (i + 0.5) / n;
    // Gentle curve out into open water.
    const bend = Math.sin(t * Math.PI) * 70;
    return { x: x0 + (x1 - x0) * t + bend, y: y0 + 30 + (y1 - 30 - y0 - 30) * t, t };
  });
})();

const Bridge: React.FC<{ show: number; gap?: number; troops?: number }> = ({ show, gap = 0, troops = 0 }) => {
  const mid = Math.floor(BRIDGE.length / 2);
  return (
    <g>
      {BRIDGE.map((p, i) => {
        const appear = Math.max(0, Math.min(1, show * BRIDGE.length - i));
        const inGap = Math.abs(i - mid) <= 1;
        const fall = inGap ? gap : 0;
        return (
          <ShipIcon
            key={i}
            x={p.x}
            y={p.y + fall * 30}
            size={1.1}
            rotate={fall * (i % 2 ? 40 : -40)}
            opacity={appear * (1 - fall)}
            color={inGap && gap > 0 ? colors.red : colors.ink}
          />
        );
      })}
      {/* Troops crossing the bridge */}
      {troops > 0
        ? Array.from({ length: 5 }, (_, k) => {
            const t = (troops * 1.4 - k * 0.12) % 1.2;
            if (t < 0 || t > 1) return null;
            const i = t * (BRIDGE.length - 1);
            const a = BRIDGE[Math.floor(i)];
            const b = BRIDGE[Math.min(BRIDGE.length - 1, Math.floor(i) + 1)];
            const f = i - Math.floor(i);
            return <circle key={k} cx={a.x + (b.x - a.x) * f + 26} cy={a.y + (b.y - a.y) * f} r={7} fill={colors.swedenYellow} stroke={colors.ink} strokeWidth={2} />;
          })
        : null}
    </g>
  );
};

const Banner: React.FC<{ text: string; from: number; red?: boolean; top?: number }> = ({ text, from, red, top = 110 }) => {
  const p = useEnter(from, 14, 18);
  return (
    <AbsoluteFill style={{ alignItems: "center", top }}>
      <div style={{ opacity: p, scale: String(interpolate(p, [0, 1], [1.3, 1])), height: "fit-content" }}>
        <ParchmentCard
          style={{
            fontSize: 54,
            fontWeight: 700,
            letterSpacing: 4,
            color: red ? colors.white : colors.ink,
            background: red ? colors.red : undefined,
            padding: "14px 40px",
          }}
        >
          {text}
        </ParchmentCard>
      </div>
    </AbsoluteFill>
  );
};

/** Shot 10: Sweden and Poland–Lithuania light up; arrows across the Baltic. */
export const Shot10: React.FC = () => {
  const f = useCurrentFrame();
  const sweden = ramp(f, 0, 18);
  const poland = ramp(f, local(10, "S12:poland") - 4, local(10, "S12:poland") + 14);
  const arrows = ramp(f, local(10, "S12:baltic") - 6, local(10, "S12:baltic") + 30);
  const zoom = interpolate(f, [0, 126], [1.05, 1.12], clamp);
  const [sx, sy] = PLACES.stockholm;
  const targets = [PLACES.danzig, PLACES.pillau, PLACES.riga];
  return (
    <AbsoluteFill>
      <BalticMap light={{ sweden, poland }} view={{ cx: 1000, cy: 560, scale: zoom }}>
        <defs>
          <marker id="arrowhead" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">
            <path d="M0 0 L10 5 L0 10 Z" fill={colors.swedenBlue} />
          </marker>
        </defs>
        {targets.map(([tx, ty], i) => {
          const cx = (sx + tx) / 2 + 80 - i * 40;
          const cy = (sy + ty) / 2;
          return (
            <path
              key={i}
              d={`M ${sx + 10} ${sy + 20} Q ${cx} ${cy} ${tx} ${ty - 14}`}
              fill="none"
              stroke={colors.swedenBlue}
              strokeWidth={6}
              strokeLinecap="round"
              pathLength={1}
              strokeDasharray={1}
              strokeDashoffset={1 - Math.max(0, Math.min(1, arrows * 1.4 - i * 0.2))}
              markerEnd={arrows * 1.4 - i * 0.2 > 0.98 ? "url(#arrowhead)" : undefined}
            />
          );
        })}
        <City at={PLACES.stockholm} name="Stockholm" scale={zoom} />
        <City at={PLACES.riga} name="Riga" scale={zoom} opacity={arrows} />
        <City at={PLACES.danzig} name="Danzig" scale={zoom} dx={-130} opacity={arrows} />
      </BalticMap>
      <DateBox text="1620s · THE BALTIC" from={0} />
    </AbsoluteFill>
  );
};

/** Shot 11: ships line up into a bridge from Stockholm to the southern coast. */
export const Shot11: React.FC = () => {
  const f = useCurrentFrame();
  const show = ramp(f, 4, local(11, "S14:bridge") + 10, Easing.out(Easing.quad));
  const troops = interpolate(f, [local(11, "S14:army"), 160], [0, 1.2], clamp);
  return (
    <AbsoluteFill>
      <BalticMap light={{ sweden: 1, poland: 1 }} view={{ cx: 1000, cy: 560, scale: 1.12 }}>
        <Bridge show={show} troops={troops} />
        <City at={PLACES.stockholm} name="Stockholm" scale={1.12} />
      </BalticMap>
      <Banner text="THE NAVY = THE ARMY'S BRIDGE" from={local(11, "S14:bridge")} />
    </AbsoluteFill>
  );
};

/** Shot 12: zoom to the Gulf of Riga; a storm; ships sink one by one; counter hits 10. */
export const Shot12: React.FC = () => {
  const f = useCurrentFrame();
  const shot = shotByNumber(12);
  const zoomIn = ramp(f, 0, 40);
  const [gx, gy] = PLACES.gulfOfRiga;
  const view = {
    cx: interpolate(zoomIn, [0, 1], [1000, gx]),
    cy: interpolate(zoomIn, [0, 1], [560, gy]),
    scale: interpolate(zoomIn, [0, 1], [1.12, 3.2]),
  };
  const stormIn = ramp(f, local(12, "S15:storm") - 10, local(12, "S15:storm") + 20);
  const firstSink = local(12, "S15:sinks");
  const lastSink = shot.beats[0].at - 6;
  const ships = Array.from({ length: 10 }, (_, i) => {
    const a = (i / 10) * Math.PI * 2 + 0.3;
    const r = 20 + (i % 3) * 9;
    return { x: gx + 4 + Math.cos(a) * r * 1.3, y: gy + Math.sin(a) * r * 0.9, at: firstSink + ((lastSink - firstSink) * i) / 9 };
  });
  const lost = ships.filter((s) => f >= s.at).length;
  const big = useEnter(shot.beats[0].at, 12, 14);
  const s = view.scale;
  return (
    <AbsoluteFill>
      <BalticMap light={{ sweden: 1, poland: 1 }} view={view} showLabels={zoomIn < 0.5}>
        {/* Storm swirl */}
        <g transform={`translate(${gx + 4} ${gy}) rotate(${f * 4})`} opacity={stormIn * 0.85}>
          {[0, 1, 2, 3].map((k) => (
            <path
              key={k}
              transform={`rotate(${k * 90})`}
              d={`M 0 0 Q ${60 / 1} -10 ${90} ${40} Q 100 90 40 110`}
              fill="none"
              stroke="#3d4a5c"
              strokeWidth={10 / s}
              strokeLinecap="round"
              opacity={0.7}
            />
          ))}
          <circle r={14} fill="#3d4a5c" opacity={0.6} />
        </g>
        {ships.map((sh, i) => {
          const sink = ramp(f, sh.at, sh.at + 14, Easing.in(Easing.quad));
          return (
            <ShipIcon
              key={i}
              x={sh.x}
              y={sh.y + sink * 14}
              size={0.42}
              rotate={sink * (i % 2 ? 60 : -60) + Math.sin(f / 4 + i) * 8 * stormIn}
              opacity={1 - sink}
              color={sink > 0 ? colors.red : colors.ink}
            />
          );
        })}
        <City at={PLACES.riga} name="Riga" scale={s} />
      </BalticMap>
      <DateBox text="1625 · OFF RIGA" from={20} />
      <DataBox from={firstSink - 10} rows={[{ label: "SHIPS LOST", value: String(lost), color: lost ? colors.redBright : undefined }]} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: big, background: `rgba(11,19,41,${0.55 * big})` }}>
        <div style={{ scale: String(interpolate(big, [0, 1], [1.6, 1])), fontFamily: fonts.mono, color: colors.white, textAlign: "center" }}>
          <div style={{ fontSize: 46, letterSpacing: 8, opacity: 0.8 }}>SHIPS LOST</div>
          <div style={{ fontSize: 280, fontWeight: 600, color: colors.redBright, lineHeight: 1 }}>10</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Shot 13: back to the bridge; a gap tears open in the middle. */
export const Shot13: React.FC = () => {
  const f = useCurrentFrame();
  const tear = ramp(f, local(13, "S18:hole") - 4, local(13, "S18:hole") + 16);
  const mid = BRIDGE[Math.floor(BRIDGE.length / 2)];
  return (
    <AbsoluteFill>
      <BalticMap light={{ sweden: 1, poland: 1 }} view={{ cx: 1000, cy: 560, scale: 1.12 }}>
        <Bridge show={1} gap={tear} />
        <g opacity={tear} transform={`translate(${mid.x} ${mid.y})`}>
          <path
            d="M -10 -120 L 14 -80 L -12 -40 L 16 0 L -14 40 L 12 80 L -8 120"
            fill="none"
            stroke={colors.redBright}
            strokeWidth={8}
            strokeLinejoin="round"
            pathLength={1}
            strokeDasharray={1}
            strokeDashoffset={1 - tear}
          />
        </g>
        <City at={PLACES.stockholm} name="Stockholm" scale={1.12} />
      </BalticMap>
      <Banner text="HOLE IN THE STRATEGY" from={local(13, "S18:hole")} red />
    </AbsoluteFill>
  );
};

/** Shot 14: a royal order, wax seal stamps down on "fast". */
export const Shot14: React.FC = () => {
  const f = useCurrentFrame();
  const paper = useEnter(0, 200, 20);
  const stamp = useEnter(local(14, "S19:fast"), 10, 12);
  const shake = f >= local(14, "S19:fast") + 4 && f < local(14, "S19:fast") + 10 ? Math.sin(f * 4) * 5 : 0;
  return (
    <GridBackground>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div
          style={{
            position: "relative",
            width: 980,
            translate: `${shake}px ${interpolate(paper, [0, 1], [700, 0])}px`,
            rotate: "1.5deg",
          }}
        >
          <ParchmentCard style={{ padding: "50px 70px 70px", textAlign: "center" }}>
            <div style={{ fontSize: 34, letterSpacing: 10, opacity: 0.7 }}>BY ORDER OF THE KING</div>
            <div style={{ fontSize: 92, fontWeight: 700, letterSpacing: 6, margin: "10px 0 6px" }}>ROYAL ORDER</div>
            <div style={{ height: 3, background: colors.ink, margin: "10px 80px 30px" }} />
            <div style={{ fontFamily: "'IBM Plex Mono', monospace", fontSize: 56, fontWeight: 600, lineHeight: 1.4 }}>
              NEW WARSHIPS
              <br />
              <span style={{ color: colors.red, opacity: interpolate(f, [local(14, "S19:fast") - 6, local(14, "S19:fast")], [0, 1], clamp) }}>
                FAST
              </span>
            </div>
            <div style={{ fontStyle: "italic", fontSize: 44, marginTop: 34, textAlign: "right", paddingRight: 180 }}>Gustavus Adolphus</div>
          </ParchmentCard>
          {/* Wax seal */}
          <div
            style={{
              position: "absolute",
              right: 40,
              bottom: 30,
              width: 150,
              height: 150,
              borderRadius: "50%",
              background: `radial-gradient(circle at 40% 35%, #c0392b, ${colors.red} 70%)`,
              border: `4px solid #5e0000`,
              boxShadow: "4px 6px 0 rgba(0,0,0,0.35)",
              opacity: stamp,
              scale: String(interpolate(stamp, [0, 1], [2.4, 1])),
              display: "flex",
              justifyContent: "center",
              alignItems: "center",
              color: "#f2c9a0",
              fontFamily: fonts.serif,
              fontWeight: 700,
              fontSize: 58,
            }}
          >
            GA
          </div>
        </div>
      </AbsoluteFill>
    </GridBackground>
  );
};
