import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { colors, fonts } from "../theme";
import { Checklist, Doc, TimelineBar } from "./cards";
import { at, beatAt, Blueprint, PhotoPrint, ramp, shotLen, Statement, TopTag } from "./common";
import { JointSection, MarginBars } from "./diagrams";
import { ChapterOpen, Dark } from "./kit";

const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const OUT = "#14161c";

const SitePhoto: React.FC = () => (
  <PhotoPrint src="surfside/photos/site-2021-10.jpg" x={620} y={500} w={900} h={465} rot={-1.5} credit="THE SITE, OCT 2021 · PHOTO: STEVE JURVETSON · CC BY 2.0" />
);

/** 93: chapter card over the cleared site; then the findings cover beside the photo. */
const Shot93: React.FC = () => {
  const f = useCurrentFrame();
  const until = 46;
  return (
    <ChapterOpen
      title="THE INVESTIGATION"
      sub="NIST · 5 YEARS"
      until={until}
      bg={
        <Blueprint>
          <AbsoluteFill style={{ opacity: 0.55 }}>
            <SitePhoto />
          </AbsoluteFill>
        </Blueprint>
      }
    >
      <Blueprint>
        <SitePhoto />
        <Doc title="NIST Technical Findings" sub="CHAMPLAIN TOWERS SOUTH · JUNE 2026" x={1460} y={440} p={ramp(f, until, until + 12)} w={720} size={30} rot={1.5} rows={[{ text: "Investigation: 2021–2026", at: until + 10 }]} />
      </Blueprint>
    </ChapterOpen>
  );
};

/** 94: two dozen possible ways it could have started, narrowed to one. */
const Shot94: React.FC = () => {
  const f = useCurrentFrame();
  const keep = 14;
  return (
    <Blueprint>
      <div style={{ position: "absolute", left: 960, top: 520, translate: "-50% -50%", display: "grid", gridTemplateColumns: "repeat(6, 220px)", gap: 22 }}>
        {Array.from({ length: 24 }, (_, i) => {
          const p = ramp(f, i * 1.5, i * 1.5 + 8);
          const out = i === keep ? 0 : ramp(f, 60 + ((i * 7) % 24) * 1.6, 70 + ((i * 7) % 24) * 1.6);
          const hl = i === keep ? ramp(f, 100, 112) : 0;
          return (
            <div key={i} style={{ height: 130, background: hl > 0.5 ? colors.parchment : "rgba(220,211,184,0.85)", border: `4px solid ${hl > 0.5 ? colors.gold : "#b8ab84"}`, opacity: p * (1 - out * 0.85), scale: String(1 + hl * 0.12), display: "flex", alignItems: "center", justifyContent: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 24, color: colors.ink, textAlign: "center", lineHeight: 1.2 }}>
              {i === keep && hl > 0.5 ? (
                <span>
                  POOL DECK
                  <br />
                  FIRST
                </span>
              ) : (
                `SCENARIO ${i + 1}`
              )}
            </div>
          );
        })}
      </div>
      <TopTag from={6} size={44} top={40}>
        24 POSSIBLE SCENARIOS
      </TopTag>
    </Blueprint>
  );
};

/** Lab rig: a slab specimen on a column stub, with jacks around it. `crack` breaks it. */
const Specimen: React.FC<{ jacks?: number; crack?: number; tank?: number; rust?: number; load?: number }> = ({ jacks = 1, crack = 0, tank = 0, rust = 0, load = 0 }) => {
  const f = useCurrentFrame();
  const y = 520;
  return (
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      {/* lab floor */}
      <rect x={0} y={860} width={1920} height={220} fill="#2a3045" />
      {/* salt-water tank */}
      {tank > 0 ? (
        <g opacity={tank}>
          <rect x={420} y={y - 70} width={1080} height={250} fill={colors.water} opacity={0.35} stroke={colors.white} strokeWidth={4} />
          {[620, 960, 1300].map((x) => (
            <g key={x}>
              <line x1={x} y1={140} x2={x} y2={y - 20} stroke="#f2c230" strokeWidth={5} />
              <circle cx={x} cy={y - 20 + Math.sin(f / 8 + x) * 4} r={8} fill="#f2c230" />
            </g>
          ))}
        </g>
      ) : null}
      {/* column stub */}
      <rect x={900} y={y + 60} width={120} height={300} fill={colors.concrete} stroke={OUT} strokeWidth={5} />
      {/* slab specimen */}
      <rect x={480} y={y} width={960} height={70} fill={`rgb(${200 - rust * 40},${196 - rust * 60},${187 - rust * 80})`} stroke={OUT} strokeWidth={5} />
      {crack > 0 ? (
        <g stroke={OUT} strokeWidth={5}>
          <line x1={900} y1={y + 70} x2={900 - 70 * crack} y2={y + 70 - 70 * crack} />
          <line x1={1020} y1={y + 70} x2={1020 + 70 * crack} y2={y + 70 - 70 * crack} />
        </g>
      ) : null}
      {/* jacks pulling the slab edges down (load) */}
      {jacks > 0
        ? [520, 640, 760, 860, 1060, 1160, 1280, 1400].map((x, i) => (
            <g key={x} opacity={interpolate(jacks, [i / 10, i / 10 + 0.2], [0, 1], C)}>
              <rect x={x - 18} y={y + 70} width={36} height={160 + load * 10} fill="#5b6270" stroke={OUT} strokeWidth={4} />
              <rect x={x - 28} y={y + 230 + load * 10} width={56} height={30} fill="#3a3f48" stroke={OUT} strokeWidth={4} />
              <line x1={x} y1={y + 270} x2={x} y2={860} stroke="#3a3f48" strokeWidth={10} />
            </g>
          ))
        : null}
    </svg>
  );
};

/** 95: eight full-size copies of the slab-column connections; stone from the same Miami-area source. */
const Shot95: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(95, 0);
  return (
    <Blueprint>
      <Specimen jacks={ramp(f, 20, 90)} />
      <div style={{ position: "absolute", left: 140, top: 190, display: "grid", gridTemplateColumns: "repeat(4, 70px)", gap: 14, opacity: ramp(f, 30, 44) }}>
        {Array.from({ length: 8 }, (_, i) => (
          <div key={i} style={{ height: 40, background: colors.concrete, border: `3px solid ${OUT}`, opacity: ramp(f, 30 + i * 4, 38 + i * 4) }} />
        ))}
      </div>
      <div style={{ position: "absolute", left: 140, top: 310, fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, color: colors.white, opacity: ramp(f, 40, 52) }}>× 8 FULL SIZE</div>
      {f > b - 4 ? (
        <div style={{ position: "absolute", right: 140, top: 190, fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: colors.sand, opacity: ramp(f, b, b + 12), textAlign: "right" }}>
          <svg width={180} height={90}>
            {Array.from({ length: 12 }, (_, i) => (
              <ellipse key={i} cx={20 + ((i * 37) % 150)} cy={70 - Math.floor(i / 4) * 18} rx={16} ry={11} fill={["#b9ad94", "#9d917a", "#cfc4ab"][i % 3]} stroke={OUT} strokeWidth={2} />
            ))}
          </svg>
          <div>SAME MIAMI-AREA STONE</div>
        </div>
      ) : null}
      <TopTag from={8} size={44} top={40}>
        8 FULL-SIZE REPLICAS
      </TopTag>
    </Blueprint>
  );
};

/** 96: rusted on purpose in salt water; then loaded until they broke. */
const Shot96: React.FC = () => {
  const f = useCurrentFrame();
  const l = at(96, "S132:loaded");
  return (
    <Blueprint>
      <Specimen tank={1 - ramp(f, l - 10, l)} rust={ramp(f, 0, l)} jacks={ramp(f, l - 4, l + 10)} load={ramp(f, l + 10, l + 50)} crack={ramp(f, l + 40, l + 60)} />
      <TopTag from={4} size={44} top={40}>
        {f < l ? "RUSTED ON PURPOSE · SALT WATER" : "LOADED TO FAILURE"}
      </TopTag>
    </Blueprint>
  );
};

/** A big press arrow with the load. */
const Press: React.FC<{ p: number; text: string }> = ({ p, text }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", opacity: p }}>
    <rect x={560} y={70} width={400} height={60} fill="#3a3f48" stroke={OUT} strokeWidth={5} />
    <rect x={730} y={130} width={60} height={90 * p} fill="#5b6270" stroke={OUT} strokeWidth={4} />
    <path d={`M 700 ${220 * p} L 760 ${270 * p} L 820 ${220 * p} Z`} fill={colors.demand} />
    <text x={1000} y={120} fontFamily={fonts.mono} fontWeight={600} fontSize={40} fill={colors.demand}>
      {text}
    </text>
  </svg>
);

/** 97: full-size joints under 650,000 pounds; the deck section torn away. */
const Shot97: React.FC = () => {
  const f = useCurrentFrame();
  const t = at(97, "S133:tore");
  return (
    <Blueprint>
      <JointSection tear={ramp(f, t, t + 30)} />
      <Press p={ramp(f, at(97, "S133:six") - 6, at(97, "S133:six") + 10)} text="650,000 LB (295 T)" />
      <div style={{ position: "absolute", left: 1220, top: 300, fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: colors.white, opacity: ramp(f, 4, 16) }}>JOINT REPLICA · FULL SIZE</div>
    </Blueprint>
  );
};

/** 98: the joint lost its strength; the column started to drop. */
const Shot98: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <JointSection tear={1} weak={1} crush={ramp(f, 10, 60)} />
      <Press p={1} text="650,000 LB (295 T)" />
      <div style={{ position: "absolute", left: 1220, top: 300, fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.redBright, opacity: ramp(f, 14, 26) }}>THE JOINT LOST ITS STRENGTH</div>
    </Blueprint>
  );
};

const RULED = [
  { text: "VIBRATIONS FROM CONSTRUCTION NEXT DOOR", note: "FELT BY RESIDENTS · TOO SMALL AT THE DECK'S COLUMNS" },
  { text: "FOUNDATION · SINKHOLES · SETTLING", note: "" },
  { text: "HURRICANES · EXPLOSIONS · ROOF WORK", note: "" },
];

/** 99–102: the ruled-out list. */
const RuledOut: React.FC<{ n: number }> = ({ n }) => {
  const f = useCurrentFrame();
  const shots = [99, 100, 101, 102];
  const idx = shots.indexOf(n);
  return (
    <Blueprint>
      <Checklist
        title="RULED OUT (NIST)"
        w={1500}
        y={400}
        size={44}
        p={n === 99 ? ramp(f, 0, 10) : 1}
        rows={RULED.map((r, i) => ({ text: r.text, at: i + 1 < idx ? -100 : i + 1 === idx ? 8 : 9999, mark: "cross" as const }))}
      />
      {idx >= 1 ? (
        <div style={{ position: "absolute", left: 960, top: 700, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, whiteSpace: "nowrap", color: colors.sand, opacity: idx === 1 ? ramp(f, at(100, "S136:felt") - 4, at(100, "S136:felt") + 8) : 0 }}>{RULED[0].note}</div>
      ) : null}
    </Blueprint>
  );
};

/** 103: why 2021, forty years after it was built? */
const Shot103: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <TimelineBar
        p={ramp(f, 0, 30)}
        ticks={[
          { at: 0, label: "1981 · BUILT", color: colors.capacity },
          { at: 1, label: "2021", color: colors.redBright, p: ramp(f, 30, 40) },
        ]}
      />
      <div style={{ position: "absolute", left: 1700, top: 380, translate: "-50% -50%", fontFamily: fonts.serif, fontWeight: 700, fontSize: 150, color: colors.gold, opacity: ramp(f, 44, 56) }}>?</div>
      <TopTag from={20} size={50}>
        WHY 2021?
      </TopTag>
    </Blueprint>
  );
};

/** 104: no single triggering event. */
const Shot104: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Dark>
      <svg width={1920} height={1080} style={{ position: "absolute", top: -170, opacity: ramp(f, 2, 12) }}>
        <path d="M 1000 220 L 900 420 L 980 420 L 900 600 L 1080 360 L 990 360 L 1060 220 Z" fill={colors.gold} stroke={OUT} strokeWidth={5} />
        <line x1={820} y1={240} x2={1140} y2={600} stroke={colors.redBright} strokeWidth={18} strokeDasharray={480} strokeDashoffset={480 * (1 - ramp(f, 14, 26))} />
      </svg>
      <AbsoluteFill style={{ paddingTop: 300 }}>
        <Statement text="NO SINGLE TRIGGER" size={80} from={18} />
      </AbsoluteFill>
    </Dark>
  );
};

/** 105: a thin margin, made thinner by added weight, used up by corrosion. */
const Shot105: React.FC = () => {
  const f = useCurrentFrame();
  const w = at(105, "S141:weight");
  const c = at(105, "S141:corrosion");
  const demand = ramp(f, w - 6, w + 40, 0.8, 0.83);
  const cap = ramp(f, c - 6, c + 30, 0.86, 0.83);
  const yr = Math.round(interpolate(f, [0, shotLen(105) - 20], [1981, 2021], C));
  return (
    <Blueprint>
      <MarginBars demand={demand} capacity={cap} base={790} height={560} gapLabel="MARGIN" gapP={1 - ramp(f, c + 10, c + 30)} />
      <div style={{ position: "absolute", top: 70, right: 80, background: "rgba(0,0,0,0.75)", border: "2px solid rgba(255,255,255,0.3)", padding: "8px 24px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 52, color: colors.gold }}>{yr}</div>
      <div style={{ position: "absolute", left: 140, top: 300, fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, lineHeight: 1.8, color: colors.white }}>
        <div style={{ opacity: ramp(f, 4, 14) }}>THIN MARGIN</div>
        <div style={{ opacity: ramp(f, w - 4, w + 8), color: colors.demand }}>+ ADDED WEIGHT</div>
        <div style={{ opacity: ramp(f, c - 4, c + 8), color: colors.rust }}>+ CORROSION</div>
        <div style={{ opacity: ramp(f, c + 30, c + 42), color: colors.redBright, marginTop: 30, fontSize: 44 }}>= NO MARGIN LEFT</div>
      </div>
    </Blueprint>
  );
};

export const CH8: Record<number, React.FC> = {
  93: Shot93, 94: Shot94, 95: Shot95, 96: Shot96, 97: Shot97, 98: Shot98,
  99: () => <RuledOut n={99} />, 100: () => <RuledOut n={100} />, 101: () => <RuledOut n={101} />, 102: () => <RuledOut n={102} />,
  103: Shot103, 104: Shot104, 105: Shot105,
};
