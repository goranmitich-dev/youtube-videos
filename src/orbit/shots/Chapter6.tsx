import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { GenericMap, landPoints } from "../diagrams";
import { BankIcon, HospitalIcon, HouseDishIcon, PlaneIcon, RadioIcon, RigIcon, ShipIcon, SignalIcon, TentIcon } from "../icons";
import { colors, fonts } from "../theme";
import { CLOUDS } from "../three/scenes";
import { OrbitView } from "../three/OrbitView";
import { DebrisCloud, Flash, GEO_R, GPS_R, OrbitLine, SHELL_HIGH, orbitPoint } from "../three/Space";
import { BigStat, IconTile, SpaceBg, TimeTag } from "../ui";
import { at, beatAt, PhotoPrint, ramp, shotLen, Tag, TopTag } from "./common";

const Center: React.FC<{ y: number; children: React.ReactNode }> = ({ y, children }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: y, display: "flex", justifyContent: "center" }}>{children}</div>
);

/** Night map: city lights on the generic continents; some patches go dark. */
const NightMap: React.FC<{ dark: number }> = ({ dark }) => {
  const pts = React.useMemo(() => landPoints(1920, 1080, 900, 5), []);
  return (
    <GenericMap land="#16233a" ocean="#060c18">
      {pts.map(([x, y], i) => {
        const patch = Math.sin(x / 140) * Math.cos(y / 120) > 0.3 && i % 3 !== 0;
        const on = patch ? 1 - dark : 1;
        return <circle key={i} cx={x} cy={y} r={3.4} fill={colors.cityLight} opacity={0.15 + 0.85 * on} />;
      })}
    </GenericMap>
  );
};

/** 71: day three: down here, things start to go quiet; not all at once, not everywhere. */
const Shot71: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(71);
  const b1 = beatAt(71, 1);
  const map = ramp(f, b1 - 10, b1 + 8);
  return (
    <AbsoluteFill>
      {map < 1 ? <OrbitView d={b1 + 10} t0={600} from={{ position: [24, 6, -30], target: [0, 0, 0], fov: 40 }} to={{ position: [16, 3, -19], target: [2, -1, -2], fov: 40 }} sats={{ oldDead: 0.8, dead: 0.1, lost: 0.2 }} /> : null}
      {map > 0 ? (
        <AbsoluteFill style={{ opacity: map, scale: String(1.02 + 0.03 * ramp(f, b1, d)) }}>
          <NightMap dark={ramp(f, b1 + 10, d - 10)} />
        </AbsoluteFill>
      ) : null}
      <TimeTag text="DAY 3" from={2} />
      <TopTag from={beatAt(71, 0)} size={44}>
        DOWN HERE, THINGS GO QUIET
      </TopTag>
    </AbsoluteFill>
  );
};

/** 72: most of the internet runs through cables on the ocean floor. */
const Shot72: React.FC = () => {
  const f = useCurrentFrame();
  const cables = [
    "M 260 380 C 520 300 760 420 980 360",
    "M 980 360 C 1220 300 1420 420 1700 380",
    "M 300 640 C 560 760 860 600 1120 700",
    "M 1120 700 C 1360 790 1540 640 1760 700",
    "M 640 220 C 760 420 820 560 900 860",
    "M 1300 200 C 1260 420 1380 600 1440 880",
    "M 160 520 C 520 520 1400 520 1800 540",
  ];
  return (
    <AbsoluteFill>
      <GenericMap land="#22344f" ocean="#071426">
        {cables.map((dd, i) => {
          const L = 2200;
          const p = ramp(f, 6 + i * 8, 50 + i * 8);
          return <path key={i} d={dd} fill="none" stroke={colors.gold} strokeWidth={6} strokeDasharray={L} strokeDashoffset={L * (1 - p)} opacity={0.9} style={{ filter: "drop-shadow(0 0 8px #d4a23a)" }} />;
        })}
      </GenericMap>
      <TopTag from={at(72, "S118:cables") - 6} size={46}>
        MOST INTERNET TRAFFIC: OCEAN CABLES
      </TopTag>
    </AbsoluteFill>
  );
};

/** 73: your phone in a city keeps working. */
const Shot73: React.FC = () => (
  <SpaceBg>
    <div style={{ position: "absolute", left: 810, top: 220, width: 300, height: 560, borderRadius: 40, border: `10px solid ${colors.white}`, background: "#101a2e", display: "flex", flexDirection: "column", alignItems: "center", paddingTop: 50 }}>
      <SignalIcon size={130} bars={4} />
      <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: colors.ok, marginTop: 30 }}>CONNECTED</div>
    </div>
    <Center y={830}>
      <Tag from={6} size={46} color={colors.ok}>
        IN A CITY: STILL WORKING
      </Tag>
    </Center>
  </SpaceBg>
);

const USERS = [
  { label: "SHIPS", Icon: ShipIcon },
  { label: "AIRPLANES", Icon: PlaneIcon },
  { label: "OIL RIGS", Icon: RigIcon },
  { label: "RURAL TOWNS", Icon: HouseDishIcon },
  { label: "DISASTER ZONES", Icon: TentIcon },
  { label: "ARMIES", Icon: RadioIcon },
  { label: "HOSPITALS", Icon: HospitalIcon },
  { label: "BANKS (BACKUP)", Icon: BankIcon },
];
const pos = (i: number): [number, number] => [300 + (i % 4) * 440, i < 4 ? 380 : 700];

/** The grid of satellite users: tiles appear on their words; `dims` dims them one by one. */
const UserGrid: React.FC<{ appear: number[]; dims?: number[] }> = ({ appear, dims = [] }) => (
  <SpaceBg>
    {USERS.map((u, i) => {
      const [x, y] = pos(i);
      const dim = dims[i] ?? 0;
      return <IconTile key={u.label} x={x} y={y} from={appear[i]} dim={dim} label={u.label} icon={<u.Icon size={190} />} badge={dim > 0 ? <SignalIcon size={70} bars={4} lost={dim} /> : undefined} />;
    })}
  </SpaceBg>
);

/** 74: a lot of the world lives on low-orbit satellites. */
const Shot74: React.FC = () => {
  const b = [0, 1, 2, 3, 4, 5, 6].map((i) => beatAt(74, i));
  const appear = [b[0], b[1], b[2], b[3], b[4], b[5], b[6], b[6] + 10];
  return (
    <AbsoluteFill>
      <UserGrid appear={appear} />
      <TopTag from={6} size={42}>
        LIVING ON LOW-ORBIT SATELLITES
      </TopTag>
    </AbsoluteFill>
  );
};

/** 75: as sections shut down, they drop out one by one. */
const Shot75: React.FC = () => {
  const f = useCurrentFrame();
  const dims = USERS.map((_, i) => ramp(f, 20 + i * 14, 32 + i * 14));
  return (
    <AbsoluteFill>
      <UserGrid appear={USERS.map(() => -30)} dims={dims} />
      <TopTag from={4} size={46} color={colors.alert}>
        DROPPING OUT
      </TopTag>
    </AbsoluteFill>
  );
};

/** 76–77: the higher orbits: GPS and the geostationary ring, far above the debris. */
const HighOrbits: React.FC<{ g: number; d: number }> = ({ g, d }) => {
  const b0 = shotLen(76) + beatAt(77, 0);
  const b1 = shotLen(76) + beatAt(77, 1);
  const geoSats = Array.from({ length: 24 }, (_, i) => orbitPoint(GEO_R, 0.0, 0, (i / 24) * Math.PI * 2));
  return (
    <OrbitView d={d} f0={g} t0={700} from={{ position: [40, 60, 150], target: [0, 0, 0], fov: 40 }} to={{ position: [30, 70, 170], target: [0, 0, 0], fov: 40 }} sats={{ oldDead: 0.8, size: 2.2, dead: 0.1 }}>
      {(t, _c, ff) => (
        <>
          {CLOUDS.map((c, i) => (
            <DebrisCloud key={i} c={c} t={t} spread={1} heat={0.5} size={2.4} />
          ))}
          <OrbitLine r={GPS_R} inc={0.96} raan={0.3} color={colors.gps} width={ff > shotLen(76) ? 4 : 2.5} opacity={ramp(ff, 6, 30)} />
          <OrbitLine r={GPS_R} inc={0.96} raan={2.4} color={colors.gps} width={2.5} opacity={ramp(ff, 6, 30) * 0.7} />
          <OrbitLine r={GPS_R} inc={0.96} raan={4.5} color={colors.gps} width={2.5} opacity={ramp(ff, 6, 30) * 0.7} />
          <OrbitLine r={GEO_R} inc={0.0} raan={0} color={colors.gold} width={4} opacity={ramp(ff, b0 - 6, b0 + 14)} />
          {ff > b0
            ? geoSats.map((p, i) => <Flash key={i} at={p} p={0.3} scale={3} color={colors.gold} />)
            : null}
          {ff > b1 ? <OrbitLine r={SHELL_HIGH * 1.02} inc={0.4} raan={0} color={colors.alert} width={3} opacity={0.5 + 0.3 * Math.sin(ff / 6)} /> : null}
        </>
      )}
    </OrbitView>
  );
};

/** 76: some things are fine, at least for now. */
const Shot76: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <HighOrbits g={0} d={shotLen(76) + shotLen(77)} />
      <TopTag from={4} size={46} color={colors.ok}>
        SOME THINGS ARE FINE (FOR NOW)
      </TopTag>
      <div style={{ display: "none" }}>{f}</div>
    </AbsoluteFill>
  );
};

/** 77: GPS at ~12,500 mi; TV and weather at ~22,000 mi; the debris can't reach them. */
const Shot77: React.FC = () => {
  const [b0, b1] = [beatAt(77, 0), beatAt(77, 1)];
  return (
    <AbsoluteFill>
      <HighOrbits g={shotLen(76)} d={shotLen(76) + shotLen(77)} />
      <div style={{ position: "absolute", left: 90, top: 300, display: "flex", flexDirection: "column", gap: 20 }}>
        <Tag from={4} size={38} color={colors.gps}>
          GPS · ~12,500 MI UP
        </Tag>
        <Tag from={b0} size={38} color={colors.gold}>
          TV & WEATHER · ~22,000 MI
        </Tag>
        <Tag from={b1} size={38} color={colors.alert}>
          DEBRIS: FAR BELOW
        </Tag>
      </div>
      <TopTag from={b1 + 4} size={46} color={colors.ok}>
        OUT OF REACH
      </TopTag>
    </AbsoluteFill>
  );
};

/** 78: the polar weather satellites live in the debris zone. */
const Shot78: React.FC = () => {
  const f = useCurrentFrame();
  const d = shotLen(78);
  const b = beatAt(78, 0);
  return (
    <AbsoluteFill>
      <OrbitView d={d} t0={800} from={{ position: [34, 10, 22], target: [0, 0, 0], fov: 40 }} to={{ position: [30, 14, 28], target: [0, 0, 0], fov: 40 }} sats={{ oldDead: 0.8, dead: 0.1, lost: 0.2 }}>
        {(t) => {
          const p = orbitPoint(SHELL_HIGH * 0.99, Math.PI / 2 - 0.1, 0.9, t * 0.5);
          return (
            <>
              {CLOUDS.map((c, i) => (
                <DebrisCloud key={i} c={c} t={t} spread={1} heat={0.5} size={2.6} />
              ))}
              <OrbitLine r={SHELL_HIGH * 0.99} inc={Math.PI / 2 - 0.1} raan={0.9} color={f > b ? colors.alert : colors.frost} width={4} opacity={ramp(f, 4, 20)} />
              <Flash at={p} p={0.3} scale={2.2} color="#ffffff" />
            </>
          );
        }}
      </OrbitView>
      <TopTag from={6} size={44}>
        POLAR WEATHER SATELLITES
      </TopTag>
      <div style={{ position: "absolute", left: 0, right: 0, top: 790, display: "flex", justifyContent: "center" }}>
        <Tag from={b} size={50} color={colors.alert}>
          RIGHT IN THE DEBRIS ZONE
        </Tag>
      </div>
    </AbsoluteFill>
  );
};

/** 79: a big share of the measurements forecasts are built on. */
const Shot79: React.FC = () => {
  const f = useCurrentFrame();
  const grey = ramp(f, 30, 80);
  return (
    <AbsoluteFill>
      <GenericMap land="#3b5a43" ocean="#14365e">
        {Array.from({ length: 7 }, (_, i) => (
          <ellipse key={i} cx={980 + Math.sin(i) * 30} cy={520} rx={140 + i * 110} ry={80 + i * 60} fill="none" stroke="#e8eef5" strokeWidth={3} opacity={0.55} />
        ))}
        <rect x={0} y={0} width={1920} height={1080} fill="#808080" opacity={0} />
        <rect x={700} y={0} width={420} height={1080} fill="#2a2a2a" opacity={0.75 * grey} />
      </GenericMap>
      <div style={{ position: "absolute", left: 720, top: 460, width: 380, textAlign: "center", fontFamily: fonts.mono, fontWeight: 600, fontSize: 34, color: colors.white, opacity: grey }}>
        POLAR SATELLITE DATA
        <br />
        MISSING
      </div>
      <TopTag from={4} size={44}>
        A BIG SHARE OF FORECAST DATA
      </TopTag>
    </AbsoluteFill>
  );
};

/** The splashdown photo (shots 80–81), with its own slow zoom. */
const Splash: React.FC<{ g: number; opacity?: number }> = ({ g, opacity = 1 }) => (
  <AbsoluteFill style={{ opacity }}>
    <Img src={staticFile("orbit/photos/crew4-splashdown.jpg")} style={{ position: "absolute", inset: 0, width: 1920, height: 1080, objectFit: "cover", filter: "blur(26px) brightness(0.5)", scale: "1.1" }} />
    <div style={{ position: "absolute", inset: 0, scale: String(1 + g * 0.0004) }}>
      <PhotoPrint src="orbit/photos/crew4-splashdown.jpg" x={960} y={560} w={1000} h={562} credit="Crew capsule splashdown, 2022 · NASA/Bill Ingalls · public domain" />
    </div>
  </AbsoluteFill>
);

/** 80: day five: the astronauts come home. */
const Shot80: React.FC = () => {
  const f = useCurrentFrame();
  const b = beatAt(80, 0);
  const p = ramp(f, b - 12, b + 4);
  return (
    <AbsoluteFill>
      <OrbitView d={b + 10} t0={900} from={{ position: [-30, 6, 30], target: [0, 0, 0], fov: 38 }} to={{ position: [-26, 5, 26], target: [0, 0, 0], fov: 38 }} sats={{ oldDead: 0.8, dead: 0.1, lost: 0.2 }} />
      {p > 0 ? <Splash g={f - b + 12} opacity={p} /> : null}
      <TimeTag text="DAY 5" from={2} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 150, display: "flex", justifyContent: "center" }}>
        <Tag from={b + 4} size={44} color={colors.ok}>
          THE CREW COMES HOME
        </Tag>
      </div>
    </AbsoluteFill>
  );
};

/** 81: nobody living in space for the first time in about 25 years. */
const Shot81: React.FC = () => {
  const f = useCurrentFrame();
  const carry = shotLen(80) - beatAt(80, 0) + 12;
  const out = ramp(f, 60, 74);
  return (
    <AbsoluteFill>
      <SpaceBg>
        <BigStat value="0" caption="PEOPLE LIVING IN SPACE" from={64} y={380} size={240} color={colors.white} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 660, display: "flex", justifyContent: "center" }}>
          <Tag from={at(81, "S138:quarter") - 4} size={44} color={colors.gold}>
            FIRST TIME IN ~25 YEARS
          </Tag>
        </div>
      </SpaceBg>
      {out < 1 ? <Splash g={f + carry} opacity={1 - out} /> : null}
    </AbsoluteFill>
  );
};

export const CH6: Record<number, React.FC> = { 71: Shot71, 72: Shot72, 73: Shot73, 74: Shot74, 75: Shot75, 76: Shot76, 77: Shot77, 78: Shot78, 79: Shot79, 80: Shot80, 81: Shot81 };
