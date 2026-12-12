import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { ArchivePhoto } from "../../vasa/shots/Chapter7";
import { camAt, Wave, Waterfront } from "../three/Waterfront";
import { colors, fonts } from "../theme";
import { CREDIT_PANORAMA, Flow } from "./Chapter1";
import { Silhouette } from "./Chapter2";
import { Doc, Stamp, TimelineBar } from "./cards";
import { at, beatAt, Blueprint, ramp, shotLen, Statement, TopTag } from "./common";
import { Arrow, Chart, Svg, T } from "./diagrams";
import { ChapterOpen } from "./kit";

const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const W = colors.white;
export const CREDIT_RESCUE = "Photographer unknown · Public domain";

/** Thickness rises steeply as temperature falls (schematic). */
const VISC: [number, number][] = Array.from({ length: 30 }, (_, i) => {
  const u = i / 29; // temperature, warm (left) to cold (right)
  return [u, 0.06 + 0.9 * Math.pow(u, 3.2)];
});

const ViscosityChart: React.FC<{ draw: number; dot?: number }> = ({ draw, dot }) => (
  <Svg>
    <Chart x={500} y={200} w={920} h={480} xLabel="COLDER →" yLabel="THICKER →" pts={VISC} draw={draw} dot={dot} />
  </Svg>
);

/** 79: chapter card; then the chart frame. */
const Shot79: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <ChapterOpen title="STUCK" until={30}>
      <Blueprint>
        <ViscosityChart draw={ramp(f, 40, shotLen(79) + 30) * 0.3} />
      </Blueprint>
    </ChapterOpen>
  );
};

/** 80: the curve rises steeply as it cools. */
const Shot80: React.FC = () => {
  const f = useCurrentFrame();
  const d = 0.3 + 0.7 * ramp(f, 0, shotLen(80) - 8);
  return (
    <Blueprint>
      <ViscosityChart draw={d} dot={d} />
      <TopTag from={4} top={80}>
        COLDER → THICKER
      </TopTag>
    </Blueprint>
  );
};

/** 81: high view after the wave, gray light: a thin sheet across the blocks. */
const Shot81: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [-90, 60, -80], target: [0, 2, 16], fov: 42 }, { position: [-80, 54, -72], target: [0, 2, 16], fov: 42 }, shotLen(81), f);
  return (
    <AbsoluteFill>
      <Waterfront camera={cam} mood="gray" tank={{ burst: 1 }} el={{ buckle: 1 }} firehouse={{ crush: 1 }} yard={{ flatten: 1 }} steamer={false}>
        <Wave R={80} H={1.6 - 0.4 * ramp(f, 0, shotLen(81))} />
      </Waterfront>
      <TopTag from={at(81, "S107:thickened") - 4}>IN THE WINTER AIR, IT THICKENED</TopTag>
    </AbsoluteFill>
  );
};

/** 82: rescuers under the elevated tracks. */
const Shot82: React.FC = () => {
  const f = useCurrentFrame();
  return <ArchivePhoto src="molasses/photos/GreatMolassesFlood_1919-Wreckage_under_the_elevated_tracks.jpg" f={f} dur={shotLen(82)} zoom={[1.05, 1.16]} pan={[[0, 0], [2, -1]]} credit={CREDIT_RESCUE} tag="RESCUERS, JANUARY 1919" />;
};

/** 83: Harvard 2016: a scale model, syrup poured; then the result. */
const Shot83: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(83, 0);
  const pour = ramp(f, at(83, "S110:corn") - 6, b);
  return (
    <Blueprint>
      <Svg>
        {/* the model: a channel with little blocks */}
        <rect x={360} y={520} width={1200} height={160} fill="#1d2a4a" stroke={W} strokeWidth={4} />
        {[0, 1, 2, 3, 4].map((k) => (
          <rect key={k} x={520 + k * 200} y={460} width={110} height={60} fill="#26355e" stroke={W} strokeWidth={3} />
        ))}
        <rect x={360} y={330} width={120} height={190} fill="none" stroke={W} strokeWidth={4} />
        <rect x={364} y={334 + 182 * pour} width={112} height={182 * (1 - pour)} fill="#d9a441" />
        <path d={`M 480 680 L ${480 + 1000 * pour} 680 L ${480 + 1000 * pour} ${680 - 50 * (1 - pour * 0.6)} Q ${430 + 600 * pour} 600 480 610 Z`} fill="#d9a441" opacity={0.95} />
        <T x={960} y={760} size={28} o={0.8}>
          SCALE MODEL · CORN SYRUP
        </T>
      </Svg>
      <TopTag from={4} top={110}>
        HARVARD, 2016
      </TopTag>
      <AbsoluteFill style={{ opacity: ramp(f, b - 2, b + 10) }}>
        <div style={{ position: "absolute", top: 220, width: "100%", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 52, color: colors.gold, letterSpacing: 4 }}>THE COLD MADE IT WORSE</div>
      </AbsoluteFill>
    </Blueprint>
  );
};

/** 84: FAST, then a TRAP. */
const Shot84: React.FC = () => {
  const f = useCurrentFrame();
  const a = ramp(f, 2, 14);
  const t = ramp(f, at(84, "S112:trap") - 6, at(84, "S112:trap") + 6);
  return (
    <Blueprint>
      <Svg>
        <Arrow x1={300} y1={420} x2={300 + 600 * a} y2={420} color={colors.amber} w={30} head={70} />
        <T x={600} y={540} size={60} o={a}>
          FAST
        </T>
        <g opacity={t}>
          <path d="M1120 300 L1640 300 L1580 560 L1180 560 Z" fill={colors.molasses} stroke={colors.amber} strokeWidth={6} />
          <path d="M1140 300 L1620 300" stroke={W} strokeWidth={4} strokeDasharray="12 10" />
        </g>
        <T x={1380} y={660} size={60} o={t}>
          THEN A TRAP
        </T>
      </Svg>
    </Blueprint>
  );
};

/** 85: the panorama; search 4 days, then cleanup weeks. */
const Shot85: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(85, 0);
  const q = ramp(f, b - 4, b + 6);
  return (
    <AbsoluteFill>
      <ArchivePhoto src="molasses/photos/BostonMolassesDisaster.jpg" f={f} dur={shotLen(85)} zoom={[1.16, 1.08]} pan={[[-3, 1], [2, 0]]} credit={CREDIT_PANORAMA} />
      <div style={{ position: "absolute", top: 90, width: "100%", display: "flex", justifyContent: "center" }}>
        <div style={{ position: "relative", background: "rgba(0,0,0,0.75)", padding: "12px 30px", fontFamily: fonts.mono, fontWeight: 600, fontSize: 50, color: W, letterSpacing: 4 }}>
          <span style={{ opacity: 1 - q }}>SEARCH: 4 DAYS</span>
          <span style={{ position: "absolute", left: 30, opacity: q, color: colors.gold }}>CLEANUP: WEEKS</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** 86: salt water from a fireboat; then sand. */
const Shot86: React.FC = () => {
  const f = useCurrentFrame();
  const h = ramp(f, 0, at(86, "S115:fireboat") + 6);
  const s = ramp(f, at(86, "S115:sand") - 6, at(86, "S115:sand") + 8);
  return (
    <Blueprint>
      <Svg>
        <g opacity={h}>
          <path d="M260 600 L560 600 L520 660 L300 660 Z" fill={colors.redBright} stroke="#14161c" strokeWidth={4} />
          <rect x={360} y={540} width={100} height={60} fill={W} stroke="#14161c" strokeWidth={4} />
          <path d={`M 470 545 Q ${620} ${380} ${780 * h + 120 * (1 - h)} 560`} fill="none" stroke="#7fc4ef" strokeWidth={14} strokeLinecap="round" strokeDasharray="4 18" />
          <T x={420} y={740} size={34}>
            SALT WATER
          </T>
        </g>
        <g opacity={s}>
          {Array.from({ length: 40 }, (_, i) => (
            <circle key={i} cx={1180 + ((i * 53) % 420)} cy={560 + ((i * 37) % 90) - (1 - s) * 80} r={9} fill="#d8bf8a" />
          ))}
          <path d="M1160 660 Q1390 560 1620 660 Z" fill="#d8bf8a" />
          <T x={1390} y={740} size={34}>
            SAND
          </T>
        </g>
      </Svg>
    </Blueprint>
  );
};

/** 87: the harbor tinted brown, gray day. */
const Shot87: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [70, 30, 150], target: [0, 2, 40], fov: 42 }, { position: [62, 28, 146], target: [0, 2, 40], fov: 42 }, shotLen(87), f);
  return (
    <AbsoluteFill>
      <Waterfront camera={cam} mood="gray" tank={{ burst: 1 }} el={{ buckle: 1 }} firehouse={{ crush: 1 }} yard={{ flatten: 1 }} brownHarbor steamer={false}>
        <Wave R={80} H={1.1} />
      </Waterfront>
      <TopTag from={4}>HARBOR: BROWN UNTIL SUMMER</TopTag>
    </AbsoluteFill>
  );
};

/** A dashed bomb outline with a question mark. */
const BombIcon: React.FC<{ p: number }> = ({ p }) => (
  <Svg opacity={p}>
    <circle cx={960} cy={560} r={140} fill="none" stroke={W} strokeWidth={8} strokeDasharray="22 16" />
    <rect x={920} y={390} width={80} height={40} fill="none" stroke={W} strokeWidth={8} strokeDasharray="14 10" />
    <path d="M960 390 Q990 330 1050 340" fill="none" stroke={colors.gold} strokeWidth={8} />
    <T x={960} y={600} size={140} color={colors.gold}>
      ?
    </T>
  </Svg>
);

/** 88: chapter card; then the company's claim; then a bomb with a question mark. */
const Shot88: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(88, 0);
  const q = ramp(f, b - 4, b + 8);
  return (
    <ChapterOpen title="WHO'S TO BLAME?" until={30}>
      <Blueprint>
        <AbsoluteFill style={{ opacity: ramp(f, 36, 46) * (1 - q * 0.75), translate: `0px ${-q * 260}px` }}>
          <Statement text="“ANARCHISTS!”" size={120} from={36} />
        </AbsoluteFill>
        <BombIcon p={q} />
        <AbsoluteFill style={{ opacity: q }}>
          <div style={{ position: "absolute", top: 780, width: "100%", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 46, color: W, letterSpacing: 5 }}>A BOMB?</div>
        </AbsoluteFill>
      </Blueprint>
    </ChapterOpen>
  );
};

/** 89: plant → alcohol → munitions; not a crazy story. */
const Shot89: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <TopTag from={at(89, "S119:bombs") - 4} top={120}>
        BOMBS IN OTHER U.S. CITIES
      </TopTag>
      <Flow
        y={520}
        steps={[
          { text: "THE PLANT", at: at(89, "S119:alcohol") - 6 },
          { text: "ALCOHOL", at: at(89, "S119:alcohol"), color: "#2f5d7a" },
          { text: "MUNITIONS", at: at(89, "S119:munitions"), color: "#5a1f1a" },
        ]}
      />
      <AbsoluteFill style={{ opacity: ramp(f, at(89, "S119:crazy") - 4, at(89, "S119:crazy") + 8) }}>
        <div style={{ position: "absolute", top: 720, width: "100%", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: colors.gold, letterSpacing: 4 }}>NOT A CRAZY STORY</div>
      </AbsoluteFill>
    </Blueprint>
  );
};

/** 90: NOT TRUE. */
const Shot90: React.FC = () => (
  <Blueprint>
    <Svg opacity={0.35}>
      <circle cx={960} cy={500} r={140} fill="none" stroke={W} strokeWidth={8} strokeDasharray="22 16" />
    </Svg>
    <Stamp text="NOT TRUE" at={at(90, "S120:true") - 6} x={960} y={500} size={120} rot={-8} />
  </Blueprint>
);

/** 91: 119 dots fill a grid. */
const Shot91: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.round(119 * ramp(f, 2, shotLen(91) - 10));
  const cols = 17;
  return (
    <Blueprint>
      <Svg>
        {Array.from({ length: 119 }, (_, i) => (
          <circle key={i} cx={560 + (i % cols) * 50} cy={260 + Math.floor(i / cols) * 56} r={17} fill={i < n ? colors.gold : "rgba(244,239,226,0.12)"} />
        ))}
      </Svg>
      <div style={{ position: "absolute", top: 700, width: "100%", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 56, color: W, letterSpacing: 4 }}>{n} PEOPLE SUED</div>
    </Blueprint>
  );
};

/** 92: a court document header. */
const Shot92: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <Doc
        title="Residents v. U.S. Industrial Alcohol Co."
        sub="MASSACHUSETTS · ONE OF THE FIRST CLASS ACTIONS"
        w={1300}
        p={ramp(f, 0, 10)}
        rows={[
          { text: "PLAINTIFFS: 119", at: 8 },
          { text: "CLAIM: damages from the tank's failure", at: 20 },
        ]}
      />
    </Blueprint>
  );
};

/** 93: the auditor. */
const Shot93: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <Svg>
        <Silhouette x={960} y={640} s={1.2} o={ramp(f, 2, 14)} />
      </Svg>
      <div style={{ position: "absolute", top: 690, width: "100%", textAlign: "center", opacity: ramp(f, at(93, "S123:hugh") - 6, at(93, "S123:hugh") + 6) }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 64, color: W }}>HUGH W. OGDEN</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, letterSpacing: 5, color: colors.gold }}>COURT-APPOINTED AUDITOR</div>
      </div>
    </Blueprint>
  );
};

/** 94: three years of hearings. */
const Shot94: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Blueprint>
      <TimelineBar
        p={ramp(f, 0, 30)}
        ticks={[
          { at: 0, label: "HEARINGS BEGIN", p: ramp(f, 0, 8) },
          { at: 0.33, label: "YEAR 1", p: ramp(f, 8, 14) },
          { at: 0.66, label: "YEAR 2", p: ramp(f, 14, 20) },
          { at: 1, label: "YEAR 3", p: ramp(f, 20, 26), color: colors.gold },
        ]}
      />
      <TopTag from={4} top={240}>
        3 YEARS OF HEARINGS
      </TopTag>
    </Blueprint>
  );
};

/** 95: a stack of pages grows; two engineers. */
const Shot95: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.round(24 * ramp(f, 0, shotLen(95) * 0.7));
  return (
    <Blueprint>
      <Svg>
        {Array.from({ length: n }, (_, i) => (
          <rect key={i} x={810 + ((i * 7) % 13) - 6} y={760 - i * 16} width={300} height={14} fill="#f4efe0" stroke="#b8ab84" strokeWidth={2} />
        ))}
        <g opacity={ramp(f, at(95, "S125:engineers") - 4, at(95, "S125:engineers") + 10)}>
          <Silhouette x={440} y={780} s={0.9} />
          <Silhouette x={1480} y={780} s={0.9} />
          <T x={440} y={860} size={30}>
            RIVETS!
          </T>
          <T x={1480} y={860} size={30}>
            STEEL!
          </T>
        </g>
      </Svg>
      <TopTag from={4} top={110}>
        THOUSANDS OF PAGES
      </TopTag>
    </Blueprint>
  );
};

/** 96: split card: the company's experts, then the other side. */
const Shot96: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(96, 0);
  const side = (title: string, quote: string, p: number, x: number, color: string) => (
    <div style={{ position: "absolute", left: x, top: 470, width: 760, translate: "-50% -50%", opacity: p, background: colors.parchment, border: "2px solid #b8ab84", boxShadow: "14px 16px 0 rgba(0,0,0,0.45)", padding: "34px 40px", textAlign: "center" }}>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 30, letterSpacing: 4, color: "#5a4a30" }}>{title}</div>
      <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 72, color, marginTop: 14 }}>{quote}</div>
    </div>
  );
  return (
    <Blueprint>
      {side("THE COMPANY'S EXPERTS", "“Strong enough.”", ramp(f, 4, 14), 540, colors.ink)}
      {side("THE OTHER SIDE'S EXPERTS", "“It wasn't.”", ramp(f, b - 4, b + 8), 1380, colors.redBright)}
      <AbsoluteFill style={{ opacity: ramp(f, at(96, "S126:else") - 4, at(96, "S126:else") + 8) * (1 - ramp(f, b - 4, b + 4)) }}>
        <div style={{ position: "absolute", top: 720, left: 540, translate: "-50% 0", fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: W, letterSpacing: 3 }}>SO SOMETHING ELSE BROKE IT</div>
      </AbsoluteFill>
    </Blueprint>
  );
};

/** 97: the auditor's finding: no bomb; too weak. */
const Shot97: React.FC = () => {
  const b1 = beatAt(97, 0);
  const b2 = beatAt(97, 1);
  return (
    <Blueprint>
      <Doc
        title="Auditor's finding"
        sub="H. W. OGDEN · REPORT TO THE COURT"
        w={1200}
        rows={[
          { text: "SIDED WITH: the tank's critics", at: at(97, "S128:critics") - 6 },
          { text: "CAUSE: the tank was too weak", at: b2 - 2, mark: "hl" },
          { text: "       for what it held", at: b2 + 4, mark: "hl" },
        ]}
      />
      <Stamp text="NO BOMB" at={b1 - 2} x={1300} y={300} size={90} rot={8} />
    </Blueprint>
  );
};

/** 98: $628,000 in damages; then about $7,000 per family. */
const Shot98: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(98, 0);
  return (
    <Blueprint>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 120, fontFamily: fonts.mono, fontWeight: 600, textAlign: "center" }}>
        <div style={{ fontSize: 150, color: colors.gold, opacity: ramp(f, at(98, "S131:six") - 4, at(98, "S131:six") + 8) }}>$628,000</div>
        <div style={{ fontSize: 40, color: W, letterSpacing: 5, opacity: ramp(f, at(98, "S131:damages") - 4, at(98, "S131:damages") + 8) }}>IN DAMAGES</div>
        <div style={{ fontSize: 64, color: W, marginTop: 50, opacity: interpolate(f, [b - 2, b + 10], [0, 1], C) }}>≈ $7,000 PER FAMILY</div>
        <div style={{ fontSize: 30, color: W, letterSpacing: 4, opacity: 0.75 * interpolate(f, [b + 6, b + 16], [0, 1], C) }}>FOR EACH LIFE LOST</div>
      </AbsoluteFill>
    </Blueprint>
  );
};

export const CH4: Record<number, React.FC> = {
  79: Shot79, 80: Shot80, 81: Shot81, 82: Shot82, 83: Shot83, 84: Shot84, 85: Shot85, 86: Shot86, 87: Shot87, 88: Shot88,
  89: Shot89, 90: Shot90, 91: Shot91, 92: Shot92, 93: Shot93, 94: Shot94, 95: Shot95, 96: Shot96, 97: Shot97, 98: Shot98,
};
