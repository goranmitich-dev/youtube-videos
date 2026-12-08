import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import { Svg, Thermostat } from "../interiors";
import { project } from "../map";
import { ControlRoom, Snow, Street } from "../scenes";
import { colors, fonts } from "../theme";
import { clamp, GridBackground, HappenedTag, lerp, SlowZoom } from "../ui";
import { at, Center, HouseIcon, PlantIcon, PowerLine, shotLen, USMap } from "./common";
import { ramp } from "./Chapter3";
import { Compressor, SensingLine } from "./Chapter4";
import { TopTag } from "./Chapter6";

/* ---------------- helpers ---------------- */

/** A rounded label box that fades and rises in at `p` 0..1. */
export const Badge: React.FC<{ p: number; children: React.ReactNode; color?: string; size?: number; style?: React.CSSProperties }> = ({ p, children, color = colors.white, size = 40, style }) => (
  <div
    style={{
      display: "inline-block",
      padding: "10px 24px",
      background: "rgba(5,8,18,0.82)",
      border: `3px solid ${color}`,
      borderRadius: 12,
      color,
      fontFamily: fonts.mono,
      fontWeight: 600,
      fontSize: size,
      letterSpacing: 3,
      opacity: p,
      translate: `0px ${(1 - p) * 16}px`,
      whiteSpace: "nowrap",
      ...style,
    }}
  >
    {children}
  </div>
);

/** Absolute-positioned element centered on (x, y). */
export const At: React.FC<{ x: number; y: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ x, y, children, style }) => (
  <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", ...style }}>{children}</div>
);

/** A green check mark drawing on with p. */
export const Check: React.FC<{ p: number; size?: number; color?: string }> = ({ p, size = 60, color = colors.hzGreen }) => (
  <svg width={size} height={size} viewBox="0 0 60 60">
    <path d="M8,32 L24,48 L52,12" stroke={color} strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
  </svg>
);

/** A wrench glyph. */
const Wrench: React.FC<{ size?: number }> = ({ size = 200 }) => (
  <svg width={size} height={size} viewBox="0 0 200 200">
    <path d="M140,20 a40,40 0 0 0 -38,52 L30,144 a16,16 0 0 0 26,26 L128,98 a40,40 0 0 0 52,-38 l-24,14 -20,-6 -6,-20 z" fill="#c9ced6" stroke="#0b0f1c" strokeWidth={6} strokeLinejoin="round" />
  </svg>
);

/* ---------------- 134–136 ---------------- */

/** 134: a snowy street at dawn, warm light starting to come back. */
export const Shot134: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(134);
  const warm = ramp(f, 6, d, 0, 1, Easing.inOut(Easing.quad));
  return (
    <SlowZoom durationInFrames={d} from={1.04} to={1.1} origin="50% 60%">
      <Street dusk={0.25 + warm * 0.5} lamps={0} lit={(h, w) => clamp(warm * 3 - ((h * 2 + w) % 5) * 0.5)} />
    </SlowZoom>
  );
};

/** 135: a wrench and a checklist: none of the fixes are mysterious; most have already started. */
export const Shot135: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(135);
  const started = at(135, "S186");
  const items = ["WINTERIZE", "SHARE POWER", "PRACTICE", "HOMES"];
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <Center style={{ flexDirection: "row", gap: 110, paddingBottom: 60 }}>
          <div style={{ opacity: ramp(f, 4, 16), rotate: `${lerp(-30, -10, ramp(f, 4, 24, 0, 1, Easing.out(Easing.cubic)))}deg` }}>
            <Wrench size={300} />
          </div>
          <div style={{ width: 640, background: colors.parchment, border: `5px solid ${colors.ink}`, borderRadius: 14, padding: "30px 40px", boxShadow: "10px 12px 0 rgba(0,0,0,0.35)", opacity: ramp(f, 8, 20) }}>
            {items.map((it, i) => (
              <div key={it} style={{ display: "flex", alignItems: "center", gap: 24, height: 86 }}>
                <div style={{ width: 60, height: 60, border: `4px solid ${colors.ink}`, borderRadius: 8, background: "#fff" }}>
                  <Check p={ramp(f, started - 4 + i * 8, started + 10 + i * 8)} size={52} color="#1f8f4a" />
                </div>
                <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 42, color: colors.ink, letterSpacing: 2 }}>{it}</div>
              </div>
            ))}
          </div>
        </Center>
      </SlowZoom>
      <TopTag from={10} color={colors.window}>
        NONE OF THE FIXES ARE MYSTERIOUS
      </TopTag>
      <At x={960} y={830}>
        <Badge p={ramp(f, started + 20, started + 32)} color={colors.hzGreen} size={38}>
          ALREADY STARTED
        </Badge>
      </At>
    </GridBackground>
  );
};

/** 136: a path from the power plant to the living room; stops pop up along it. */
export const Shot136: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(136);
  const stops = ["PLANT", "FUEL", "REGIONS", "CONTROL ROOM", "HOME"];
  const draw = ramp(f, 6, d - 20, 0, 1, Easing.inOut(Easing.quad));
  const xs = stops.map((_, i) => 230 + i * 365);
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <Svg>
          <path d={`M${xs[0]},520 L${xs[4]},520`} stroke={colors.window} strokeWidth={10} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
        </Svg>
        {stops.map((s, i) => {
          const p = ramp(f, 6 + (d - 26) * (i / 4) - 2, 6 + (d - 26) * (i / 4) + 10, 0, 1, Easing.out(Easing.back(1.6)));
          return (
            <At key={s} x={xs[i]} y={520}>
              <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 20 }}>
                <div style={{ width: 64, height: 64, borderRadius: 32, background: colors.window, border: "5px solid #0b0f1c", scale: String(clamp(p, 0, 1.2)) }} />
                <div style={{ position: "absolute", top: 90, fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, letterSpacing: 2, color: colors.white, opacity: clamp(p), whiteSpace: "nowrap" }}>{s}</div>
              </div>
            </At>
          );
        })}
        <At x={xs[0]} y={340}>
          <div style={{ opacity: ramp(f, 4, 14) }}>
            <PlantIcon size={190} steam={false} />
          </div>
        </At>
        <At x={xs[4]} y={340}>
          <div style={{ opacity: ramp(f, d - 26, d - 14) }}>
            <HouseIcon size={190} lit={1} />
          </div>
        </At>
      </SlowZoom>
    </GridBackground>
  );
};

/* ---------------- 137–140: at the plants ---------------- */

/** A pipe run with an insulation wrap advancing along it (0..1). */
const WrappedPipe: React.FC<{ wrap: number; y?: number }> = ({ wrap, y = 560 }) => (
  <Svg>
    <rect x={100} y={y - 50} width={1720} height={100} fill="#8a8f98" stroke="#0b0f1c" strokeWidth={6} />
    <rect x={100} y={y - 50} width={1720} height={22} fill="#a9aeb6" />
    <rect x={100} y={y - 64} width={1720 * wrap} height={128} rx={20} fill="#e9a23b" stroke="#0b0f1c" strokeWidth={5} />
    {Array.from({ length: Math.floor(wrap * 30) }, (_, i) => (
      <line key={i} x1={130 + i * 57} y1={y - 60} x2={110 + i * 57} y2={y + 60} stroke="#b9761f" strokeWidth={5} />
    ))}
  </Svg>
);

/** 137: the plant in snow; crews wrap the pipes. Build for the worst night. */
export const Shot137: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(137);
  const worst = at(137, "S189:worst");
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#0a1124, #1d2a4a)" }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.08} origin="50% 60%">
        <At x={700} y={470}>
          <PlantIcon size={520} />
        </At>
        <Svg>
          <rect y={790} width={1920} height={290} fill={colors.snow} opacity={0.85} />
          {/* pipe rack in front, being wrapped */}
          <rect x={980} y={640} width={760} height={50} fill="#8a8f98" stroke="#0b0f1c" strokeWidth={5} />
          <rect x={980} y={632} width={760 * ramp(f, 10, d - 10)} height={66} rx={14} fill="#e9a23b" stroke="#0b0f1c" strokeWidth={4} />
          {/* two workers in hi-vis */}
          {[0, 1].map((i) => {
            const x = 1000 + 760 * ramp(f, 10, d - 10) - 30 + i * 70;
            return (
              <g key={i} transform={`translate(${x},${700})`}>
                <circle cx={0} cy={-120} r={18} fill="#e8c9a0" stroke="#0b0f1c" strokeWidth={3} />
                <path d="M-18,-124 a18,18 0 0 1 36,0 Z" fill={colors.hzAmber} stroke="#0b0f1c" strokeWidth={3} />
                <rect x={-22} y={-100} width={44} height={60} rx={8} fill="#ff8a1e" stroke="#0b0f1c" strokeWidth={3} />
                <rect x={-22} y={-78} width={44} height={8} fill="#e8f0f8" />
                <rect x={-18} y={-40} width={14} height={60} fill="#2a3142" />
                <rect x={4} y={-40} width={14} height={60} fill="#2a3142" />
              </g>
            );
          })}
        </Svg>
        <Snow opacity={0.6} />
      </SlowZoom>
      <TopTag from={6} color={colors.window}>
        AT THE PLANTS
      </TopTag>
      <At x={1360} y={420}>
        <Badge p={ramp(f, worst - 4, worst + 8)} color={colors.ice} size={40}>
          BUILD FOR THE WORST NIGHT
        </Badge>
      </At>
    </AbsoluteFill>
  );
};

/** 138: wrap the pipes; heat the sensing lines; walls around equipment in the wind. */
export const Shot138: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(138);
  const b1 = 35;
  const b2 = 77;
  if (f < b1) {
    return (
      <GridBackground>
        <SlowZoom durationInFrames={b1 + 10} from={1.0} to={1.04}>
          <WrappedPipe wrap={ramp(f, 0, b1, 0.1, 1, Easing.inOut(Easing.quad))} />
        </SlowZoom>
        <TopTag from={0} color={colors.window}>
          WRAP THE PIPES
        </TopTag>
      </GridBackground>
    );
  }
  if (f < b2) {
    const g = f - b1;
    const glow = ramp(g, 4, 20);
    const pulse = 0.75 + 0.25 * Math.sin(g / 6);
    return (
      <GridBackground>
        <SlowZoom durationInFrames={b2 - b1 + 10} from={1.1} to={1.15} origin="40% 45%">
          <SensingLine ice={0} haywire={0} trip={0} />
          <Svg>
            <path d="M520,600 L520,380 L1180,380" stroke="#ff7a3a" strokeWidth={8} fill="none" strokeDasharray="18 12" opacity={glow * pulse} style={{ filter: "drop-shadow(0 0 14px #ff7a3a)" }} />
          </Svg>
        </SlowZoom>
        <TopTag from={b1} color="#ff9a5a">
          HEAT THE SENSING LINES
        </TopTag>
      </GridBackground>
    );
  }
  const g = f - b2;
  const rise = ramp(g, 6, 50, 0, 1, Easing.out(Easing.cubic));
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#0a1124, #1d2a4a)" }}>
      <SlowZoom durationInFrames={d - b2} from={1.0} to={1.06}>
        <Svg>
          <rect y={780} width={1920} height={300} fill={colors.snow} opacity={0.85} />
          {/* equipment: a pump skid */}
          <rect x={760} y={560} width={400} height={220} rx={10} fill="#5b6478" stroke="#0b0f1c" strokeWidth={6} />
          <circle cx={880} cy={670} r={60} fill="#8a8f98" stroke="#0b0f1c" strokeWidth={5} />
          <rect x={980} y={620} width={140} height={100} fill="#8a8f98" stroke="#0b0f1c" strokeWidth={5} />
          {/* wind streaks, blocked once the walls are up */}
          {Array.from({ length: 7 }, (_, i) => {
            const t = ((g * 6 + i * 70) % 500) / 500;
            const stop = lerp(1920, 560, rise);
            const x = 0 + t * 1920;
            return x < stop ? <line key={i} x1={x} y1={540 + i * 34} x2={x + 140} y2={540 + i * 34} stroke="#cfe3f5" strokeWidth={4} strokeLinecap="round" opacity={0.6 * Math.sin(t * Math.PI)} /> : null;
          })}
          {/* walls rising */}
          <rect x={580} y={780 - 300 * rise} width={40} height={300 * rise} fill="#9aa1a8" stroke="#0b0f1c" strokeWidth={5} />
          <rect x={1300} y={780 - 300 * rise} width={40} height={300 * rise} fill="#9aa1a8" stroke="#0b0f1c" strokeWidth={5} />
          <rect x={580} y={780 - 300 * rise} width={760} height={30} fill="#9aa1a8" stroke="#0b0f1c" strokeWidth={5} opacity={rise > 0.95 ? 1 : 0} />
        </Svg>
        <Snow opacity={0.7} speed={1.6} />
      </SlowZoom>
      <TopTag from={b2} color={colors.ice}>
        WALLS AGAINST THE WIND
      </TopTag>
    </AbsoluteFill>
  );
};

/** 139: an inspector with a clipboard; a FINE stamp. */
export const Shot139: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(139);
  const insp = at(139, "S193:inspections");
  const fine = at(139, "S193:fines");
  const stamp = ramp(f, fine - 2, fine + 8, 0, 1, Easing.out(Easing.back(1.4)));
  const rows = ["Sensing lines heated", "Pipes wrapped", "Wind walls", "Cold-weather test"];
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <Center style={{ paddingBottom: 60, flexDirection: "row", gap: 80 }}>
          {/* inspector */}
          <svg width={300} height={520} viewBox="0 0 300 520" style={{ opacity: ramp(f, 2, 14) }}>
            <circle cx={150} cy={90} r={56} fill="#e8c9a0" stroke="#0b0f1c" strokeWidth={5} />
            <path d="M94,80 a56,56 0 0 1 112,0 L220,92 L80,92 Z" fill="#f4efe2" stroke="#0b0f1c" strokeWidth={5} />
            <rect x={70} y={160} width={160} height={220} rx={30} fill="#2f5d8a" stroke="#0b0f1c" strokeWidth={5} />
            <rect x={90} y={380} width={44} height={130} fill="#1d2433" />
            <rect x={166} y={380} width={44} height={130} fill="#1d2433" />
          </svg>
          {/* clipboard */}
          <div style={{ position: "relative", width: 640, background: colors.parchment, border: `5px solid ${colors.ink}`, borderRadius: 14, padding: "50px 40px 30px", boxShadow: "10px 12px 0 rgba(0,0,0,0.35)", opacity: ramp(f, 6, 18) }}>
            <div style={{ position: "absolute", left: 230, top: -22, width: 180, height: 44, background: "#8a8f98", border: `4px solid ${colors.ink}`, borderRadius: 10 }} />
            {rows.map((r, i) => (
              <div key={r} style={{ display: "flex", alignItems: "center", gap: 20, height: 76 }}>
                <div style={{ width: 52, height: 52, border: `4px solid ${colors.ink}`, borderRadius: 6, background: "#fff" }}>
                  <Check p={ramp(f, insp - 6 + i * 10, insp + 6 + i * 10)} size={44} color="#1f8f4a" />
                </div>
                <div style={{ fontFamily: fonts.sans, fontSize: 38, color: colors.ink }}>{r}</div>
              </div>
            ))}
            <div style={{ position: "absolute", right: 30, bottom: 20, rotate: "-12deg", opacity: clamp(stamp), scale: String(lerp(1.6, 1, clamp(stamp))), border: `6px solid ${colors.redBright}`, color: colors.redBright, fontFamily: fonts.mono, fontWeight: 600, fontSize: 64, letterSpacing: 6, padding: "4px 20px", borderRadius: 8 }}>
              FINE
            </div>
          </div>
        </Center>
      </SlowZoom>
      <TopTag from={8} color={colors.window}>
        RULES · INSPECTIONS · FINES
      </TopTag>
    </GridBackground>
  );
};

/** 140: Texas stamps DONE; national standards tightening. */
export const Shot140: React.FC = () => {
  const f = useCurrentFrame();
  const nat = at(140, "S194:national");
  const stamp = ramp(f, 30, 40, 0, 1, Easing.out(Easing.back(1.4)));
  const [tx, ty] = project(-99, 31.3);
  const zoom = ramp(f, nat - 10, nat + 20, 0, 1, Easing.inOut(Easing.quad));
  return (
    <AbsoluteFill style={{ background: "#050915" }}>
      <AbsoluteFill style={{ scale: String(lerp(1.9, 1.15, zoom)), transformOrigin: `${lerp(tx / 19.2, 50, zoom)}% ${lerp(ty / 10.8, 52, zoom)}%` }}>
        <USMap texas={0.9} east={0} land={colors.land} />
        <AbsoluteFill style={{ background: `rgba(95,168,211,${0.12 * ramp(f, nat + 4, nat + 24)})` }} />
        <At x={tx} y={ty}>
          <div style={{ rotate: "-10deg", opacity: clamp(stamp) * (1 - zoom * 0.4), scale: String(lerp(1.5, 1, clamp(stamp)) * 0.5), border: `8px solid ${colors.hzGreen}`, color: colors.hzGreen, background: "rgba(5,9,21,0.7)", fontFamily: fonts.mono, fontWeight: 600, fontSize: 90, letterSpacing: 8, padding: "6px 26px", borderRadius: 10 }}>
            DONE
          </div>
        </At>
      </AbsoluteFill>
      <div style={{ position: "absolute", top: 90, width: "100%", display: "flex", justifyContent: "center" }}>
        <HappenedTag text="THIS HAPPENED: TEXAS" from={8} />
      </div>
      <At x={960} y={860}>
        <Badge p={ramp(f, nat + 10, nat + 22)} color={colors.ice} size={42}>
          NATIONAL STANDARDS TIGHTENING
        </Badge>
      </At>
    </AbsoluteFill>
  );
};

/* ---------------- 141–142: the fuel ---------------- */

/** 141: the compressor station keeps its lights on, tagged CRITICAL, while blocks around it go dark. */
export const Shot141: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(141);
  const crit = at(141, "S196:critical");
  const roll = at(141, "S196:rolling");
  const tag = ramp(f, crit - 4, crit + 10, 0, 1, Easing.out(Easing.back(1.5)));
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#05070f, #121b36)" }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.08} origin="50% 55%">
        <Svg>
          {/* neighborhood blocks around it; they roll dark */}
          {Array.from({ length: 8 }, (_, i) => {
            const x = [60, 370, 1300, 1610, 60, 60, 1610, 1610][i];
            const y = i < 4 ? 250 : i % 2 ? 420 : 560;
            const dark = ramp(f, roll + i * 6, roll + i * 6 + 12);
            return (
              <g key={i}>
                <rect x={x} y={y} width={250} height={130} rx={8} fill="#141a2c" stroke="#24345c" strokeWidth={3} />
                {[0, 1, 2, 3].map((k) => (
                  <rect key={k} x={x + 20 + k * 58} y={y + 40} width={36} height={44} fill={colors.window} opacity={0.9 * (1 - dark)} />
                ))}
              </g>
            );
          })}
          <Compressor lights={1} x={650} y={480} s={1} />
          <rect y={780} width={1920} height={20} fill="#3a4252" opacity={0.6} />
        </Svg>
        <At x={960} y={700}>
          <div style={{ rotate: "-4deg", opacity: clamp(tag), scale: String(lerp(1.4, 1, clamp(tag))) }}>
            <Badge p={1} color={colors.hzGreen} size={52}>
              CRITICAL · KEEP ON
            </Badge>
          </div>
        </At>
      </SlowZoom>
      <TopTag from={6} color={colors.window}>
        THE FUEL
      </TopTag>
    </AbsoluteFill>
  );
};

/** 142: a plant with an on-site fuel tank and a dual-fuel switch; the pipeline freezes, the switch flips. */
export const Shot142: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(142);
  const site = at(142, "S197:site");
  const second = at(142, "S197:second");
  const frozen = at(142, "S197:frozen");
  const ice = ramp(f, frozen - 6, frozen + 20);
  const flip = ramp(f, frozen + 14, frozen + 24, 0, 1, Easing.inOut(Easing.quad));
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <Svg>
          {/* gas pipeline from the left */}
          <rect x={0} y={560} width={560} height={50} fill="#d9b23a" stroke="#0b0f1c" strokeWidth={5} />
          <rect x={0} y={560} width={560 * ice} height={50} fill={colors.frost} opacity={0.95} />
          <text x={120} y={540} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34} fill="#d9b23a">
            GAS
          </text>
          {/* on-site tank */}
          <g opacity={ramp(f, site - 4, site + 8)}>
            <rect x={420} y={700} width={360} height={150} rx={70} fill="#8a6a3a" stroke="#0b0f1c" strokeWidth={5} />
            <text x={600} y={790} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34} fill="#f4efe2">
              OIL ON SITE
            </text>
            <rect x={780} y={760} width={130} height={30} fill="#8a6a3a" stroke="#0b0f1c" strokeWidth={4} />
          </g>
          {/* switch */}
          <g opacity={ramp(f, second - 4, second + 8)} transform="translate(560,585)">
            <circle r={60} fill="#16213f" stroke={colors.white} strokeWidth={5} />
            <line x1={0} y1={0} x2={lerp(-42, 0, flip)} y2={lerp(0, 42, flip)} stroke={colors.window} strokeWidth={12} strokeLinecap="round" />
            <circle r={10} fill={colors.white} />
            <text y={-80} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={colors.white}>
              DUAL FUEL
            </text>
          </g>
          <rect x={620} y={560} width={300} height={50} fill={flip > 0.5 ? "#8a6a3a" : "#d9b23a"} stroke="#0b0f1c" strokeWidth={5} />
        </Svg>
        <At x={1250} y={540}>
          <PlantIcon size={520} steam={true} />
        </At>
      </SlowZoom>
      <TopTag from={6} color={colors.window}>
        SECOND FUEL
      </TopTag>
    </GridBackground>
  );
};

/* ---------------- 143–145: between regions ---------------- */

/** Cold (north/east) and warm (south/west) blobs on the map. */
export const ColdWarm: React.FC<{ p: number }> = ({ p }) => {
  const [cx, cy] = project(-84, 43);
  const [wx, wy] = project(-104, 32);
  return (
    <g clipPath="url(#us-clip)" opacity={p}>
      <circle cx={cx} cy={cy} r={460} fill="#4f9fe0" opacity={0.55} style={{ filter: "blur(40px)" }} />
      <circle cx={wx} cy={wy} r={420} fill="#f08a3a" opacity={0.5} style={{ filter: "blur(40px)" }} />
    </g>
  );
};

/** 143: cold region blue, warm region orange. */
export const Shot143: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(143);
  const other = at(143, "S199:another");
  const [cx, cy] = project(-84, 44.5);
  const [wx, wy] = project(-104, 33);
  return (
    <AbsoluteFill style={{ background: "#050915" }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06}>
        <USMap>
          <ColdWarm p={ramp(f, 10, 40)} />
        </USMap>
        <At x={cx} y={cy}>
          <Badge p={ramp(f, at(143, "S199:freezing") - 4, at(143, "S199:freezing") + 8)} color="#8cc6f5" size={40}>
            −20°F
          </Badge>
        </At>
        <At x={wx} y={wy}>
          <Badge p={ramp(f, other - 4, other + 8)} color="#ffb070" size={40}>
            40°F
          </Badge>
        </At>
      </SlowZoom>
      <TopTag from={6} color={colors.window}>
        BETWEEN REGIONS
      </TopTag>
    </AbsoluteFill>
  );
};

/** 144: new high-voltage lines draw between regions; power flows from warm to cold. */
export const Shot144: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(144);
  const links: [number, number, number, number][] = [
    [-104, 33, -88, 41],
    [-100, 30, -84, 36],
    [-110, 36, -94, 44],
  ];
  return (
    <AbsoluteFill style={{ background: "#050915" }}>
      <SlowZoom durationInFrames={d} from={1.06} to={1.12}>
        <USMap>
          <ColdWarm p={1} />
          {links.map(([a, b, c, e], i) => {
            const [x1, y1] = project(a, b);
            const [x2, y2] = project(c, e);
            const p = ramp(f, 8 + i * 14, 40 + i * 14, 0, 1, Easing.inOut(Easing.quad));
            return (
              <g key={i}>
                <line x1={x1} y1={y1} x2={lerp(x1, x2, p)} y2={lerp(y1, y2, p)} stroke={colors.gold} strokeWidth={8} strokeLinecap="round" />
                {p >= 1 ? <PowerLine x1={x1} y1={y1} x2={x2} y2={y2} flow={1} width={8} /> : null}
              </g>
            );
          })}
        </USMap>
      </SlowZoom>
      <TopTag from={6} color={colors.gold}>
        MORE HIGH-VOLTAGE LINES
      </TopTag>
    </AbsoluteFill>
  );
};

/** 145: battery containers at a substation; battery capacity growing over ten years. */
export const Shot145: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(145);
  const barely = at(145, "S201:barely");
  const now = at(145, "S201:now");
  // stylized growth: tiny ten years ago, steep recently
  const years = [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025];
  const vals = years.map((_, i) => Math.pow(i / 10, 2.6));
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.05}>
        <Svg>
          {/* containers */}
          {[0, 1, 2].map((i) => (
            <g key={i} opacity={ramp(f, 4 + i * 6, 14 + i * 6)}>
              <rect x={150} y={330 + i * 150} width={560} height={120} rx={6} fill="#e9ecef" stroke="#0b0f1c" strokeWidth={5} />
              {Array.from({ length: 8 }, (_, k) => (
                <rect key={k} x={180 + k * 64} y={350 + i * 150} width={14} height={80} fill="#b9c0ca" />
              ))}
              <circle cx={680} cy={350 + i * 150} r={8} fill={colors.hzGreen} opacity={0.6 + 0.4 * Math.sin(f / 10 + i)} />
            </g>
          ))}
          {/* chart */}
          <line x1={880} y1={800} x2={1780} y2={800} stroke={colors.white} strokeWidth={4} />
          {vals.map((v, i) => {
            const p = ramp(f, barely + i * 5, barely + i * 5 + 16, 0, 1, Easing.out(Easing.cubic));
            const h = Math.max(4, 440 * v * p);
            return <rect key={i} x={900 + i * 80} y={800 - h} width={56} height={h} fill={colors.hzGreen} opacity={ramp(f, barely + i * 5, barely + i * 5 + 4)} />;
          })}
          <text x={928} y={850} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={colors.white} opacity={ramp(f, barely, barely + 10)}>
            10 YRS AGO
          </text>
          <text x={1728} y={850} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} fill={colors.white} opacity={ramp(f, barely + 40, barely + 50)}>
            NOW
          </text>
        </Svg>
        <At x={1330} y={300}>
          <Badge p={ramp(f, now - 4, now + 8)} color={colors.window} size={38}>
            COVERS THE EVENING PEAK
          </Badge>
        </At>
      </SlowZoom>
      <TopTag from={6} color={colors.hzGreen}>
        GRID BATTERIES
      </TopTag>
    </GridBackground>
  );
};

/* ---------------- 146–148: practice ---------------- */

/** 146: control room drill. */
export const Shot146: React.FC = () => {
  const d = shotLen(146);
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.0} to={1.06} origin="50% 40%">
        <ControlRoom hz={60} operatorLook={0.5} />
      </SlowZoom>
      <At x={960} y={880}>
        <Badge p={1} color={colors.hzAmber} size={44} style={{ background: "#2a2210" }}>
          RESTORATION DRILL
        </Badge>
      </At>
      <TopTag from={4} color={colors.window}>
        PRACTICE
      </TopTag>
    </AbsoluteFill>
  );
};

const ISLANDS: [number, number][] = [
  [-85, 36], [-80, 41.5], [-76, 43], [-90, 34], [-82, 33], [-88, 41.5], [-95, 38], [-78, 37.5], [-84, 39.5], [-92, 44], [-97, 33], [-73, 41.5],
];

/** Black map with practice islands lighting up; `n` islands lit (fractional). */
const DrillMap: React.FC<{ n: number }> = ({ n }) => (
  <USMap land="#0a1124" showNeighbors={false}>
    {ISLANDS.map(([lo, la], i) => {
      const [x, y] = project(lo, la);
      const p = clamp(n - i);
      return <circle key={i} cx={x} cy={y} r={70 * p} fill={colors.window} opacity={0.6 * p} style={{ filter: "blur(12px)" }} />;
    })}
  </USMap>
);

/** 147: operators rehearse rebuilding island by island. */
export const Shot147: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(147);
  return (
    <AbsoluteFill style={{ background: "#02040a" }}>
      <SlowZoom durationInFrames={d} from={1.15} to={1.2} origin="66% 45%">
        <DrillMap n={ramp(f, 30, d, 0, 4, Easing.linear)} />
      </SlowZoom>
      <TopTag from={4} color={colors.hzAmber}>
        RESTORATION DRILL
      </TopTag>
    </AbsoluteFill>
  );
};

/** 148: islands light up in quick succession: days, not weeks. */
export const Shot148: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(148);
  return (
    <AbsoluteFill style={{ background: "#02040a" }}>
      <SlowZoom durationInFrames={d} from={1.2} to={1.25} origin="66% 45%">
        <DrillMap n={ramp(f, 0, d - 30, 4, 12, Easing.inOut(Easing.quad))} />
      </SlowZoom>
      <TopTag from={at(148, "S203:days") - 2} color={colors.hzGreen}>
        DAYS, NOT WEEKS
      </TopTag>
    </AbsoluteFill>
  );
};

/* ---------------- 149–153: our homes ---------------- */

/** 149: from the transmission line down to a single house. */
export const Shot149: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(149);
  const edges = at(149, "S205");
  const homes = at(149, "S206");
  const z = ramp(f, 0, d, 0, 1, Easing.inOut(Easing.cubic));
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ scale: String(lerp(1.0, 2.2, z)), transformOrigin: "50% 62%" }}>
        <Street lit={(h) => (h === 2 ? 1 : 0.6)} dusk={0.15} lamps={0.6} />
        <Svg>
          {/* lines running along the street */}
          <path d="M0,300 Q480,340 960,300 T1920,300" stroke="#1d2433" strokeWidth={5} fill="none" />
          <path d="M0,300 Q480,340 960,300 T1920,300" stroke={colors.gold} strokeWidth={5} fill="none" strokeDasharray="20 40" strokeDashoffset={-f * 4} opacity={0.7 * (1 - z)} />
        </Svg>
      </AbsoluteFill>
      <TopTag from={edges} color={colors.window}>
        {f < homes ? "THE EDGES" : "OUR HOMES"}
      </TopTag>
    </AbsoluteFill>
  );
};

/** 150: a smart thermostat graph: preheat in the afternoon, ease off at 8 p.m. */
export const Shot150: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(150);
  const pre = at(150, "S207:preheats");
  const ease = at(150, "S207:eases");
  // x: 12 p.m. → 12 a.m. over 1200 px; temperature curve
  const X = (h: number) => 380 + ((h - 12) / 12) * 1200;
  const Y = (t: number) => 720 - (t - 64) * 40;
  const normal = (h: number) => 68;
  const smart = (h: number) => (h < 14 ? 68 : h < 18 ? lerp(68, 71, (h - 14) / 4) : h < 20 ? 71 : h < 22 ? lerp(71, 67.5, (h - 20) / 2) : 67.5);
  const reveal = ramp(f, pre - 6, ease + 40, 0, 1, Easing.linear);
  const pts = (fn: (h: number) => number, upto: number) =>
    Array.from({ length: 121 }, (_, i) => 12 + (i / 120) * 12)
      .filter((h) => h <= 12 + 12 * upto)
      .map((h) => `${X(h)},${Y(fn(h))}`)
      .join(" ");
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04}>
        <Svg>
          <line x1={X(12)} y1={760} x2={X(24)} y2={760} stroke={colors.white} strokeWidth={4} />
          {[12, 15, 18, 20, 24].map((h) => (
            <text key={h} x={X(h)} y={805} textAnchor="middle" fontFamily="IBM Plex Mono" fontSize={30} fill={h === 20 ? colors.window : "rgba(244,239,226,0.7)"}>
              {h === 12 ? "NOON" : h === 24 ? "12 AM" : h === 20 ? "8 PM" : `${h - 12} PM`}
            </text>
          ))}
          <rect x={X(19.5)} y={300} width={X(21) - X(19.5)} height={460} fill={colors.hzRed} opacity={0.12} />
          <polyline points={pts(normal, 1)} fill="none" stroke="rgba(244,239,226,0.35)" strokeWidth={5} strokeDasharray="12 10" />
          <polyline points={pts(smart, reveal)} fill="none" stroke={colors.window} strokeWidth={8} strokeLinejoin="round" />
          <text x={X(16)} y={Y(71) - 30} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34} fill={colors.window} opacity={ramp(f, pre, pre + 12)}>
            PREHEAT
          </text>
          <text x={X(21.8)} y={Y(67.5) + 60} textAnchor="middle" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={34} fill={colors.ice} opacity={ramp(f, ease + 10, ease + 22)}>
            EASE OFF
          </text>
        </Svg>
        <At x={220} y={500}>
          <div style={{ opacity: ramp(f, 2, 12) }}>
            <Thermostat setpoint={Math.round(smart(12 + 12 * reveal))} size={260} />
          </div>
        </At>
      </SlowZoom>
      <TopTag from={6} color={colors.window}>
        PREHEAT · EASE OFF
      </TopTag>
    </GridBackground>
  );
};

/** 151: multiply by millions of homes: the 8 p.m. peak gets shaved. */
export const Shot151: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(151);
  const mil = at(151, "S209:millions");
  const edge = at(151, "S209:edge");
  const shave = ramp(f, edge - 10, edge + 30, 0, 1, Easing.inOut(Easing.quad));
  const X = (h: number) => 260 + ((h - 12) / 12) * 1400;
  const demand = (h: number) => {
    const base = 300 + 40 * Math.sin(((h - 12) / 12) * Math.PI);
    const peak = 260 * Math.exp(-Math.pow((h - 20) / 1.3, 2));
    return base + peak * (1 - 0.45 * shave) + 40 * shave * Math.exp(-Math.pow((h - 16) / 2, 2));
  };
  const pts = Array.from({ length: 121 }, (_, i) => 12 + (i / 120) * 12).map((h) => `${X(h)},${820 - demand(h)}`).join(" ");
  return (
    <GridBackground>
      <SlowZoom durationInFrames={d} from={1.0} to={1.04}>
        <Svg>
          {/* thermostat dots filling the background */}
          {Array.from({ length: 180 }, (_, i) => {
            const x = 80 + ((i * 97) % 1760);
            const y = 140 + ((i * 53) % 260);
            return <circle key={i} cx={x} cy={y} r={6} fill={colors.window} opacity={0.6 * ramp(f, mil - 6 + (i % 30), mil + 4 + (i % 30))} />;
          })}
          <line x1={X(12)} y1={820} x2={X(24)} y2={820} stroke={colors.white} strokeWidth={4} />
          <polyline points={pts} fill="none" stroke={colors.hzRed} strokeWidth={8} strokeLinejoin="round" />
          <text x={X(20)} y={870} textAnchor="middle" fontFamily="IBM Plex Mono" fontSize={30} fill={colors.window}>
            8 PM
          </text>
        </Svg>
      </SlowZoom>
      <TopTag from={mil} color={colors.window}>
        × MILLIONS
      </TopTag>
    </GridBackground>
  );
};

/** A house cutaway with solar panels on the roof and a battery in the garage. */
const SolarHouse: React.FC<{ solar: number; battery: number; lit?: number; glow?: number }> = ({ solar, battery, lit = 1, glow = 0 }) => {
  const f = useCurrentFrame();
  return (
    <Svg>
      {/* house body */}
      <rect x={560} y={460} width={620} height={360} fill="#3c4a66" stroke="#0b0f1c" strokeWidth={6} />
      <polygon points="520,470 870,230 1220,470" fill="#2c3344" stroke="#0b0f1c" strokeWidth={6} />
      {/* solar panels on the roof */}
      <g opacity={solar}>
        {[0, 1, 2].map((i) => (
          <polygon key={i} points={`${900 + i * 90},${270 + i * 62} ${980 + i * 90},${325 + i * 62} ${980 + i * 90 - 30},${355 + i * 62} ${900 + i * 90 - 30},${300 + i * 62}`} fill="#1d3f8a" stroke="#9fc4ff" strokeWidth={3} />
        ))}
      </g>
      {/* windows */}
      {[[620, 520], [820, 520], [620, 660]].map(([x, y], i) => (
        <rect key={i} x={x} y={y} width={140} height={110} fill={lit > 0 ? colors.window : colors.windowDark} opacity={lit > 0 ? 0.4 + 0.6 * lit : 1} stroke="#0b0f1c" strokeWidth={5} />
      ))}
      {/* garage */}
      <rect x={1180} y={560} width={340} height={260} fill="#34405a" stroke="#0b0f1c" strokeWidth={6} />
      <polygon points="1170,570 1350,480 1530,570" fill="#2c3344" stroke="#0b0f1c" strokeWidth={6} />
      <g opacity={battery}>
        <rect x={1240} y={640} width={110} height={160} rx={12} fill="#e9ecef" stroke="#0b0f1c" strokeWidth={5} />
        <circle cx={1295} cy={670} r={9} fill={colors.hzGreen} opacity={0.6 + 0.4 * Math.sin(f / 12)} />
        <path d="M1300,700 L1280,740 L1300,740 L1288,780" stroke={colors.hzGreen} strokeWidth={6} fill="none" />
      </g>
      {glow > 0 ? <rect x={560} y={460} width={960} height={360} fill="none" stroke={colors.window} strokeWidth={8} opacity={glow} style={{ filter: "drop-shadow(0 0 30px #f4b860)" }} /> : null}
      <rect y={820} width={1920} height={260} fill={colors.snow} opacity={0.8} />
    </Svg>
  );
};

/** 152: solar on the roof, a battery in the garage: a microgrid. */
export const Shot152: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(152);
  const solar = at(152, "S210:solar");
  const batt = at(152, "S210:battery");
  const b = 224;
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#2a4a7a, #8ab0d8)" }}>
      <SlowZoom durationInFrames={d} from={1.0} to={1.08} origin="55% 55%">
        <SolarHouse solar={ramp(f, solar - 4, solar + 12)} battery={ramp(f, batt - 4, batt + 12)} lit={1} glow={ramp(f, b, b + 14)} />
        <Snow opacity={0.4} />
      </SlowZoom>
      {f >= b ? (
        <TopTag from={b} color={colors.window} size={64}>
          A MICROGRID
        </TopTag>
      ) : null}
    </AbsoluteFill>
  );
};

/** 153: the street goes dark; this house stays lit; furnace fan, fridge and phones keep running. */
export const Shot153: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(153);
  const dc = at(153, "S212:disconnects");
  const dark = ramp(f, 6, 26);
  const icons: [string, string][] = [
    ["FURNACE FAN", "S212:furnace"],
    ["FRIDGE", "S212:fridge"],
    ["PHONES", "S212:phones"],
  ];
  return (
    <AbsoluteFill>
      <SlowZoom durationInFrames={d} from={1.0} to={1.08} origin="50% 60%">
        <Street lit={(h) => (h === 2 ? 1 : 1 - dark)} lamps={1 - dark} />
      </SlowZoom>
      <At x={975} y={250}>
        <Badge p={ramp(f, dc - 4, dc + 8)} color={colors.hzGreen} size={36}>
          DISCONNECTED · ON ITS OWN
        </Badge>
      </At>
      <div style={{ position: "absolute", top: 120, width: "100%", display: "flex", justifyContent: "center", gap: 30 }}>
        {icons.map(([label, cue]) => (
          <Badge key={label} p={ramp(f, at(153, cue) - 4, at(153, cue) + 8)} color={colors.window} size={34}>
            {label} ✓
          </Badge>
        ))}
      </div>
    </AbsoluteFill>
  );
};

