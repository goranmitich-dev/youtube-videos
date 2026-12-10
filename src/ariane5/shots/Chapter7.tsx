import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Stamp } from "../../aiteam/ui";
import { LikeSubscribe } from "../../gimli/shots/Chapter4";
import { ParchmentCard } from "../../grid/ui";
import { SatIcon } from "../../orbit/icons";
import { cueFrame, shotByNumber } from "../data";
import { Caption, Doc, Mark, Navy, NumberBox, PriceTag, RocketGlyph, SriBox } from "../parts";
import { colors, fonts } from "../theme";
import { Ariane5, camAt, flight, FlyingA5, KourouScene, Puffs, trailPuffs, V3 } from "../three/Kourou";
import { ClusterField } from "./Chapter1";
import { ChapterOpen } from "./kit";
import { at, beatAt, ramp, shotLen, TopTag } from "./common";

const OUT = "#0c0f18";

const SYMPTOMS = ['"IT\'S PROVEN"', "ASSUMPTIONS WITH NO EXPIRATION DATE", "CODE THAT RUNS BECAUSE NOBODY TURNED IT OFF", "A BACKUP THAT WASN'T", "SKIPPING THE EXPENSIVE TEST"];

/** The diagnosis clipboard: five numbered slots; `n` filled, the last one fills at `at`. */
const Clipboard: React.FC<{ n: number; at?: number; p?: number }> = ({ n, at: a = 0, p = 1 }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: "absolute", left: 960, top: 560, translate: `-50% ${-50 + (1 - p) * 8}%`, opacity: p, width: 1300 }}>
      <div style={{ position: "absolute", left: 560, top: -40, width: 180, height: 70, background: "#8e9399", border: `5px solid ${OUT}`, borderRadius: 14, zIndex: 2 }} />
      <div style={{ background: "#8a6a48", border: `6px solid ${OUT}`, borderRadius: 24, padding: 30, boxShadow: "16px 18px 0 rgba(0,0,0,0.45)" }}>
        <div style={{ background: colors.parchment, padding: "34px 50px" }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 54, color: colors.ink, borderBottom: "3px solid #1a1a1a", paddingBottom: 10, marginBottom: 14 }}>DIAGNOSIS: THE PROVEN-PART SYNDROME</div>
          {SYMPTOMS.map((t, i) => {
            const shown = i < n - 1 ? 1 : i === n - 1 ? ramp(f, a, a + 10) : 0;
            return (
              <div key={i} style={{ display: "flex", alignItems: "center", gap: 24, height: 78, fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: colors.ink, background: i === n - 1 ? `rgba(240,200,60,${0.5 * shown})` : undefined, padding: "0 10px" }}>
                <div style={{ width: 56, height: 56, border: `5px solid ${OUT}`, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 32 }}>{i + 1}</div>
                <div style={{ opacity: shown }}>{t}</div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

/** 104: chapter card; it turns into the clipboard; slot 1 fills. */
const Shot104: React.FC = () => {
  const f = useCurrentFrame();
  const b0 = beatAt(104, 0);
  const b1 = beatAt(104, 1);
  return (
    <ChapterOpen title="THE PROVEN-PART" sub="SYNDROME" until={b0}>
      <Navy>
        <Clipboard n={f >= b1 ? 1 : 0} at={b1} p={ramp(f, b0 - 6, b0 + 8)} />
        <TopTag from={b0 + 4} size={44} top={60}>
          5 SYMPTOMS
        </TopTag>
      </Navy>
    </ChapterOpen>
  );
};

/** Slot shots: the clipboard with slot n filling. */
const Slot: React.FC<{ n: number }> = ({ n }) => (
  <Navy>
    <Clipboard n={n} at={4} />
  </Navy>
);

/** 105: proven on a different rocket; only under the conditions tested. */
const Shot105: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(105, 0);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 560, translate: "-50% -50%", width: 1200, padding: "50px 70px", background: "#f4f1e8", border: `10px double ${colors.gold}`, boxShadow: "16px 18px 0 rgba(0,0,0,0.45)", textAlign: "center", opacity: ramp(f, 0, 12) }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 72, color: colors.ink, letterSpacing: 3, whiteSpace: "nowrap" }}>CERTIFICATE OF PROOF</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: "#5a4a30", marginTop: 20 }}>SRI SOFTWARE · FLOWN SUCCESSFULLY ON:</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 46, color: colors.ink, marginTop: 24 }}>ARIANE 4 ✓</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 46, color: "#b9ae92", marginTop: 10 }}>ARIANE 5 —</div>
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 24, color: colors.redBright, marginTop: 30, opacity: ramp(f, b, b + 10) }}>* ONLY UNDER THE CONDITIONS TESTED</div>
      </div>
      <TopTag from={6} size={42}>
        PROVEN ON A DIFFERENT ROCKET
      </TopTag>
    </Navy>
  );
};

/** 107: an old sign-off with no expiry date; still true? */
const Shot107: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(107, 0);
  return (
    <Navy>
      <Doc x={880} y={520} w={1100} p={ramp(f, 0, 12)} title="SIGN-OFF" sub="ARIANE 4 PROGRAM" rows={[{ text: '"THIS VALUE WILL NEVER GET THAT BIG"', mark: "hl" }, { text: "VALID FOR: ARIANE 4" }, { text: "EXPIRES: ________", mark: "blank" }]} />
      {f >= b - 4 ? (
        <div style={{ position: "absolute", left: 1560, top: 760, translate: "-50% -50%", display: "flex", alignItems: "center", gap: 24, padding: "20px 34px", background: "#1b2236", border: `5px solid ${colors.alert}`, opacity: ramp(f, b, b + 8) }}>
          <div style={{ width: 64, height: 64, border: "6px solid #cfd6e4" }} />
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 44, color: colors.white }}>STILL TRUE?</div>
        </div>
      ) : null}
    </Navy>
  );
};

/** 109: the rocket at T+36 s with the alignment function still blinking. */
const Shot109: React.FC = () => {
  const f = useCurrentFrame();
  const t = 34 + f / 60;
  const blink = Math.floor(f / 10) % 2 === 0 ? 1 : 0.15;
  const { p } = flight(t);
  const cam = { position: [p[0] + 40, p[1] + 20, 70] as V3, target: [p[0], p[1] + 32, 0] as V3, fov: 40, far: 9000 };
  return (
    <AbsoluteFill>
      <KourouScene mood="cloudy" camera={cam} fogRange={[1500, 9000]}>
        <FlyingA5 t={t} main={1} boosters={1} bayGlow={blink} />
        <Puffs puffs={trailPuffs(t)} />
      </KourouScene>
      <div style={{ position: "absolute", right: 90, top: 300, display: "flex", alignItems: "center", gap: 18, padding: "16px 26px", background: "rgba(6,10,20,0.85)", border: "1px solid rgba(255,255,255,0.3)" }}>
        <div style={{ width: 32, height: 32, borderRadius: 16, background: blink > 0.5 ? colors.ok : "#30343c", boxShadow: blink > 0.5 ? `0 0 18px ${colors.ok}` : undefined }} />
        <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: colors.white }}>ALIGNMENT FUNCTION: RUNNING</div>
      </div>
      <TopTag from={6} size={44}>
        NO JOB · CRITICAL MOMENT
      </TopTag>
    </AbsoluteFill>
  );
};

/** 111: identical boxes, identical code; they go dark 0.05 s apart. */
const Shot111: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(111, 0);
  const d1 = b + 10;
  const d2 = b + 40;
  const timer = ramp(f, d1, d2, 0, 0.05);
  return (
    <Navy>
      <SriBox x={620} y={520} label="SRI 1" led={f >= d1 ? "off" : "amber"} dark={f >= d1 ? 1 : 0} code="same_code.ada" />
      <SriBox x={1300} y={520} label="SRI 2" led={f >= d2 ? "off" : "green"} dark={f >= d2 ? 1 : 0} code="same_code.ada" />
      {f >= d1 ? <div style={{ position: "absolute", left: 960, top: 280, translate: "-50% -50%", fontFamily: fonts.mono, fontWeight: 600, fontSize: 64, color: colors.amber }}>+{timer.toFixed(3)} S</div> : null}
      {f >= b ? (
        <TopTag from={b + 4} size={42} color={colors.alert}>
          FAIL IN SEQUENCE · 0.05 S APART
        </TopTag>
      ) : null}
    </Navy>
  );
};

/** 113: the test costs time and money; not testing cost a rocket. */
const Shot113: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(113, 0);
  return (
    <Navy>
      <div style={{ position: "absolute", left: 520, top: 500, translate: "-50% -50%", width: 520, padding: "40px 0", background: "#1b2236", border: "6px solid #cfd6e4", textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: colors.white, opacity: ramp(f, 0, 10) }}>
        FULL SYSTEM TEST
      </div>
      <PriceTag x={520} y={720} text="TIME + MONEY" p={ramp(f, 10, 20)} size={46} />
      {f >= b - 4 ? (
        <>
          <RocketGlyph kind={5} x={1380} y={860} h={460} p={ramp(f, b, b + 10)} />
          <PriceTag x={1560} y={760} text="A ROCKET" p={ramp(f, b + 6, b + 16)} size={52} color={colors.alert} rot={8} />
          <Caption x={1380} y={180} from={b + 4} size={40} color={colors.alert}>
            NOT TESTING
          </Caption>
        </>
      ) : null}
      <Caption x={520} y={180} from={4} size={40}>
        TESTING
      </Caption>
    </Navy>
  );
};

/** 114: back to that number: the 16-bit box; its lid glows. */
const Shot114: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(114, 0);
  const g = ramp(f, b, b + 12) * (0.75 + 0.25 * Math.sin(f / 6));
  return (
    <Navy>
      <div style={{ position: "absolute", left: 960, top: 380, translate: "-50% -50%", fontFamily: fonts.mono, fontWeight: 600, fontSize: 120, color: colors.gold, opacity: g, textShadow: `0 0 ${40 * g}px ${colors.gold}` }}>32,767</div>
      <NumberBox x={960} y={600} w={330} h={170} label="16-BIT" value="" lid="MAX 32,767" p={ramp(f, 0, 14)} size={76} />
    </Navy>
  );
};

/** 115: a limit that was always there: the rocket on the pad at golden hour. */
const Shot115: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [150, 30, 190], target: [0, 30, 0], fov: 38 }, { position: [120, 40, 150], target: [0, 36, 0], fov: 38 }, shotLen(115), f);
  return (
    <AbsoluteFill>
      <KourouScene mood="sunrise" camera={cam}>
        <group position={[0, 7.5, 0]}>
          <Ariane5 bayGlow={0.5} />
        </group>
      </KourouScene>
      <TopTag from={10} size={44}>
        A LIMIT THAT WAS ALWAYS THERE
      </TopTag>
    </AbsoluteFill>
  );
};

/** 116: on the pad again, a new dawn. */
const Shot116: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [320, 60, 380], target: [0, 30, 0], fov: 36 }, { position: [290, 54, 350], target: [0, 30, 0], fov: 36 }, shotLen(116), f);
  return (
    <AbsoluteFill>
      <KourouScene mood="dawn" camera={cam}>
        <group position={[0, 7.5, 0]}>
          <Ariane5 />
        </group>
      </KourouScene>
      <TopTag from={4} size={44}>
        FLIGHT 502 · OCT 30, 1997
      </TopTag>
    </AbsoluteFill>
  );
};

/** 117: partly successful; a lower orbit than planned. */
const Shot117: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(117, 0);
  const out = ramp(f, b - 4, b + 8);
  return (
    <Navy>
      <AbsoluteFill style={{ opacity: 1 - out }}>
        <div style={{ position: "absolute", left: 460, top: 480, width: 1000, height: 110, background: "#1b2236", border: "6px solid #cfd6e4" }} />
        <div style={{ position: "absolute", left: 466, top: 486, width: 988 * 0.5 * ramp(f, 4, 20), height: 98, background: colors.amber }} />
        <TopTag from={4} size={46} color={colors.amber}>
          PARTLY SUCCESSFUL
        </TopTag>
      </AbsoluteFill>
      {f >= b - 4 ? (
        <AbsoluteFill style={{ opacity: out }}>
          <svg width={1920} height={1080} style={{ position: "absolute" }}>
            <ellipse cx={960} cy={560} rx={620} ry={300} fill="none" stroke="#cfd6e4" strokeWidth={6} strokeDasharray="20 14" />
            <ellipse cx={960} cy={560} rx={460} ry={220 * ramp(f, b, b + 30)} fill="none" stroke={colors.amber} strokeWidth={8} />
            <circle cx={960} cy={560} r={140} fill="#2f6fb0" stroke={OUT} strokeWidth={6} />
            <text x={1600} y={300} fill="#cfd6e4" fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} textAnchor="middle">
              PLANNED
            </text>
            <text x={1450} y={430} fill={colors.amber} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={30} textAnchor="middle">
              REACHED
            </text>
          </svg>
          <TopTag from={b + 4} size={44}>
            LOWER ORBIT THAN PLANNED
          </TopTag>
        </AbsoluteFill>
      ) : null}
    </Navy>
  );
};

/** Flight counter with checks piling up. */
const Counter: React.FC<{ n: number; label?: string }> = ({ n, label }) => (
  <>
    <div style={{ position: "absolute", left: 960, top: 300, translate: "-50% -50%", textAlign: "center" }}>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: "#cfd6e4", letterSpacing: 4 }}>ARIANE 5 FLIGHTS</div>
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 200, color: colors.white, lineHeight: 1 }}>{n}</div>
    </div>
    <div style={{ position: "absolute", left: 260, top: 520, width: 1400, display: "flex", flexWrap: "wrap", gap: 6 }}>
      {Array.from({ length: n }, (_, i) => (
        <div key={i} style={{ width: 34, height: 34, borderRadius: 17, background: i === 0 || i === 1 ? (i === 0 ? colors.alert : colors.amber) : colors.ok, border: `3px solid ${OUT}` }} />
      ))}
    </div>
    {label ? (
      <Caption x={960} y={880} from={0} size={44} color={colors.ok}>
        {label}
      </Caption>
    ) : null}
  </>
);

/** 118: the counter starts ticking, then speeds up. */
const Shot118: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(118, 0);
  const n = Math.round(f < b ? ramp(f, 0, b, 2, 8, (x) => x) : ramp(f, b, shotLen(118) + 60, 8, 90, (x) => x));
  return (
    <Navy>
      <Counter n={n} />
    </Navy>
  );
};

/** 119: the counter lands on 117, until 2023. */
const Shot119: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.round(ramp(f, 0, at(119, "S164:seventeen") + 4, 90, 117));
  return (
    <Navy>
      <Counter n={n} label={n >= 117 ? "117 FLIGHTS · 1996–2023" : undefined} />
    </Navy>
  );
};

/** A real photo, full frame: cover crop at a vertical anchor (0 top, 100 bottom), a slow push-in, a vignette, a tag and a credit. */
const Photo: React.FC<{ src: string; f: number; dur: number; y: number; zoom: [number, number]; credit: string; tag?: string }> = ({ src, f, dur, y, zoom, credit, tag }) => {
  const z = interpolate(f, [0, dur], zoom, { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#0b0d12", overflow: "hidden" }}>
      <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: `50% ${y}%`, scale: String(z), transformOrigin: `50% ${y}%`, filter: "saturate(0.9) contrast(1.05)" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)" }} />
      {tag ? (
        <div style={{ position: "absolute", top: 60, left: 80, opacity: ramp(f, 6, 18), background: colors.parchment, color: colors.ink, fontFamily: fonts.mono, fontWeight: 600, fontSize: 38, letterSpacing: 3, padding: "12px 26px", boxShadow: "0 8px 24px rgba(0,0,0,0.45)" }}>{tag}</div>
      ) : null}
      <div style={{ position: "absolute", right: 40, bottom: 30, fontFamily: fonts.mono, fontSize: 22, letterSpacing: 2, color: "rgba(255,255,255,0.85)", textShadow: "0 2px 6px rgba(0,0,0,0.8)" }}>{credit}</div>
    </AbsoluteFill>
  );
};

/** 120: Christmas Day 2021: two NASA photos of the Webb launch (public domain). */
const Shot120: React.FC = () => {
  const f = useCurrentFrame();
  const cut = 66;
  const x = ramp(f, cut - 10, cut + 10);
  const credit = "PHOTO: NASA/BILL INGALLS · PUBLIC DOMAIN";
  return (
    <AbsoluteFill>
      <Photo src="ariane5/photos/jwst-launch-10.jpg" f={f} dur={cut + 10} y={8} zoom={[1, 1.06]} credit={credit} tag="DEC 25, 2021 · JAMES WEBB SPACE TELESCOPE" />
      {f >= cut - 10 ? (
        <AbsoluteFill style={{ opacity: x }}>
          <Photo src="ariane5/photos/jwst-launch-15.jpg" f={f - cut + 10} dur={shotLen(120) - cut + 10} y={2} zoom={[1, 1.05]} credit={credit} tag="DEC 25, 2021 · JAMES WEBB SPACE TELESCOPE" />
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** 121: Webb's fuel: enough for many extra years. */
const Shot121: React.FC = () => {
  const f = useCurrentFrame();
  const a = ramp(f, 6, 30);
  const b = ramp(f, at(121, "S166:longer") - 20, at(121, "S166:longer") + 20);
  return (
    <Navy>
      <TopTag from={4} size={44} color={colors.ok}>
        FUEL FOR MANY EXTRA YEARS
      </TopTag>
      <div style={{ position: "absolute", left: 220, top: 400, fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: "#cfd6e4" }}>PLANNED</div>
      <div style={{ position: "absolute", left: 520, top: 380, width: 560 * a, height: 90, background: "#cfd6e4", border: `5px solid ${OUT}` }} />
      <div style={{ position: "absolute", left: 220, top: 600, fontFamily: fonts.mono, fontWeight: 600, fontSize: 36, color: colors.ok }}>FUEL LEFT</div>
      <div style={{ position: "absolute", left: 520, top: 580, width: 560 * a + 640 * b, height: 90, background: colors.ok, border: `5px solid ${OUT}` }} />
      <svg width={1920} height={1080} style={{ position: "absolute", opacity: b }}>
        <line x1={1090} y1={720} x2={1720} y2={720} stroke={colors.ok} strokeWidth={5} strokeDasharray="14 10" />
        <text x={1400} y={770} fill={colors.ok} fontFamily="IBM Plex Mono" fontWeight={600} fontSize={32} textAnchor="middle">
          + MANY YEARS
        </text>
      </svg>
    </Navy>
  );
};

/** 122: Cluster? Rebuilt, launched in pairs in 2000. */
const Shot122: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(122, 0);
  const up = (k: number) => ramp(f, b + 10 + k * 20, b + 60 + k * 20);
  return (
    <Navy>
      {f < b ? (
        <TopTag from={2} size={50} color={colors.gold}>
          CLUSTER?
        </TopTag>
      ) : null}
      {[0, 1, 2, 3].map((i) => (
        <div key={i} style={{ position: "absolute", left: 640 + i * 210, top: 300, translate: "-50% -50%", opacity: ramp(f, 2 + i * 3, 10 + i * 3) * (f >= b ? 1 - ramp(f, b, b + 10) : 1) }}>
          <SatIcon size={150} accent={colors.gold} />
        </div>
      ))}
      {f >= b ? (
        <>
          {[0, 1].map((k) => (
            <React.Fragment key={k}>
              <div style={{ position: "absolute", left: 0, top: -560 * up(k), width: 1920, height: 1080 }}>
                <RocketGlyph kind={4} x={700 + k * 520} y={940} h={380} flame={up(k) > 0 ? 1 : 0} p={ramp(f, b, b + 8)} />
                <div style={{ position: "absolute", left: 700 + k * 520 - 90, top: 430, display: "flex", gap: 10, opacity: ramp(f, b, b + 8) }}>
                  <SatIcon size={80} accent={colors.gold} />
                  <SatIcon size={80} accent={colors.gold} />
                </div>
              </div>
            </React.Fragment>
          ))}
          <Caption x={960} y={200} from={b + 4} size={42}>
            REBUILT · LAUNCHED 2000
          </Caption>
        </>
      ) : null}
    </Navy>
  );
};

/** 123: the four in formation through the field lines; 20+ years. */
const Shot123: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Navy>
      <ClusterField f={f + 400} p={ramp(f, 0, 12)} />
      <TopTag from={at(123, "S169:twenty") - 4} size={46} color={colors.ok}>
        20+ YEARS OF SCIENCE
      </TopTag>
    </Navy>
  );
};

/** 124: Ariane 5 on the pad at sunrise; name and date. */
const Shot124: React.FC = () => {
  const f = useCurrentFrame();
  const cam = camAt({ position: [300, 50, 360], target: [0, 32, 0], fov: 34 }, { position: [270, 46, 330], target: [0, 32, 0], fov: 34 }, shotLen(124), f);
  return (
    <AbsoluteFill>
      <KourouScene mood="sunrise" camera={cam}>
        <group position={[0, 7.5, 0]}>
          <Ariane5 />
        </group>
      </KourouScene>
      <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 110 }}>
        <ParchmentCard from={6} style={{ padding: "26px 70px", textAlign: "center" }}>
          <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 84, color: colors.ink, letterSpacing: 3 }}>ARIANE 5 · FLIGHT 501</div>
          <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 40, color: "#5a4a30", letterSpacing: 6, marginTop: 8, opacity: ramp(f, at(124, "S171") - 4, at(124, "S171") + 6) }}>JUNE 4, 1996</div>
        </ParchmentCard>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** 125: like-and-subscribe demo, thanks card, then quiet end-screen space. */
const Shot125: React.FC = () => {
  const f = useCurrentFrame();
  const s = shotByNumber(125);
  const b = beatAt(125, 0);
  const clickAt = (cue: string) => cueFrame(cue) - s.from;
  const end = shotLen(125);
  const demoOut = ramp(f, b + 40, b + 60);
  const fadeOut = 1 - ramp(f, end - 60, end - 10);
  const cam = camAt({ position: [270, 46, 330], target: [0, 32, 0], fov: 34 }, { position: [200, 40, 250], target: [0, 32, 0], fov: 34 }, end, f);
  return (
    <AbsoluteFill style={{ opacity: fadeOut }}>
      <KourouScene mood="sunrise" camera={cam}>
        <group position={[0, 7.5, 0]}>
          <Ariane5 />
        </group>
      </KourouScene>
      <AbsoluteFill style={{ background: "rgba(5,8,20,0.5)" }} />
      <AbsoluteFill style={{ opacity: 1 - demoOut }}>
        <LikeSubscribe g={f} clicks={[clickAt("S172:like"), clickAt("S172:subscribe"), clickAt("S173:help")]} title="THANKS FOR WATCHING" />
      </AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 380, opacity: demoOut }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 90, color: colors.white, letterSpacing: 3 }}>THANKS FOR WATCHING</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const CH7: Record<number, React.FC> = {
  104: Shot104,
  105: Shot105,
  106: () => <Slot n={2} />,
  107: Shot107,
  108: () => <Slot n={3} />,
  109: Shot109,
  110: () => <Slot n={4} />,
  111: Shot111,
  112: () => <Slot n={5} />,
  113: Shot113,
  114: Shot114,
  115: Shot115,
  116: Shot116,
  117: Shot117,
  118: Shot118,
  119: Shot119,
  120: Shot120,
  121: Shot121,
  122: Shot122,
  123: Shot123,
  124: Shot124,
  125: Shot125,
};

export const _u7 = [Stamp, Mark, interpolate];
