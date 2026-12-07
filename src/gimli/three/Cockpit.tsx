import { Outlines } from "@react-three/drei";
import React, { useMemo } from "react";
import * as THREE from "three";
import { colors } from "../theme";
import { toonGradient } from "./toon";

/*
 * Stylized airliner cockpit. The crew faces +x; the captain sits on the left
 * (z < 0), the first officer on the right (z > 0). Units are meters; the floor
 * is y = 0. The main panel sits around x = 1.25.
 *
 * modern: the 767's six screens (two per pilot plus two engine/alert screens
 * in the middle). classic: round dials, plus a flight engineer's station on the
 * right-hand wall behind the first officer.
 */

const OUT = "#07090c";

const useToon = (color: string) => {
  const g = toonGradient();
  return useMemo(() => new THREE.MeshToonMaterial({ color, gradientMap: g }), [color, g]);
};
const useGlow = (color: string, on: number) =>
  useMemo(
    () => new THREE.MeshBasicMaterial({ color: new THREE.Color("#05070a").lerp(new THREE.Color(color), on) }),
    [color, on],
  );

/** A flat panel element on the main panel's tilted plane. */
const PANEL_TILT = -0.32; // panel leans back toward the crew

/** One CRT screen. kind sets the picture; on 0..1 fades it to dark. */
const Screen: React.FC<{ kind: "adi" | "hsi" | "eicas" | "alerts" | "fuel"; on: number; w?: number; h?: number }> = ({
  kind,
  on,
  w = 0.2,
  h = 0.2,
}) => {
  const bezel = useToon("#1c2026");
  const black = useGlow("#000000", 0);
  const sky = useGlow("#2f7fd6", on);
  const ground = useGlow("#8a5a2b", on);
  const green = useGlow(colors.screen, on);
  const white = useGlow("#e8eef4", on);
  const amber = useGlow(colors.amber, on);
  const cyan = useGlow("#5fd3ff", on);
  const z = 0.012;
  return (
    <group>
      <mesh material={bezel}>
        <boxGeometry args={[w + 0.04, h + 0.04, 0.02]} />
      </mesh>
      <mesh position={[0, 0, 0.011]} material={black}>
        <planeGeometry args={[w, h]} />
      </mesh>
      {kind === "adi" ? (
        <>
          <mesh position={[0, h / 4, z]} material={sky}>
            <planeGeometry args={[w * 0.9, h * 0.45]} />
          </mesh>
          <mesh position={[0, -h / 4, z]} material={ground}>
            <planeGeometry args={[w * 0.9, h * 0.45]} />
          </mesh>
          <mesh position={[0, 0, z + 0.001]} material={amber}>
            <planeGeometry args={[w * 0.5, 0.008]} />
          </mesh>
        </>
      ) : null}
      {kind === "hsi" ? (
        <>
          <mesh position={[0, -h * 0.1, z]} material={white}>
            <ringGeometry args={[w * 0.33, w * 0.36, 32, 1, 0.3, Math.PI - 0.6]} />
          </mesh>
          <mesh position={[0, -h * 0.05, z]} material={green}>
            <planeGeometry args={[0.006, h * 0.55]} />
          </mesh>
          <mesh position={[w * 0.12, h * 0.15, z]} material={cyan}>
            <circleGeometry args={[0.01, 8]} />
          </mesh>
        </>
      ) : null}
      {kind === "eicas" ? (
        <>
          {[-1, 1].map((s) => (
            <group key={s} position={[s * w * 0.22, h * 0.12, z]}>
              <mesh material={white}>
                <ringGeometry args={[w * 0.12, w * 0.14, 24, 1, -0.6, 4.2]} />
              </mesh>
              <mesh position={[0.0, 0.015, 0]} rotation={[0, 0, -0.5]} material={green}>
                <planeGeometry args={[0.005, w * 0.12]} />
              </mesh>
            </group>
          ))}
          <mesh position={[0, -h * 0.28, z]} material={green}>
            <planeGeometry args={[w * 0.7, 0.01]} />
          </mesh>
        </>
      ) : null}
      {kind === "alerts" ? (
        <>
          {[0.25, 0.12, -0.01, -0.14].map((y, i) => (
            <mesh key={y} position={[-w * 0.1, h * y, z]} material={i === 0 ? white : green}>
              <planeGeometry args={[w * (0.5 - i * 0.06), 0.012]} />
            </mesh>
          ))}
        </>
      ) : null}
      {kind === "fuel" ? (
        <>
          <mesh position={[0, h * 0.28, z]} material={cyan}>
            <planeGeometry args={[w * 0.5, 0.014]} />
          </mesh>
          {[-1, 0, 1].map((i) => (
            <mesh key={i} position={[i * w * 0.28, -h * 0.05, z]} material={white}>
              <planeGeometry args={[w * 0.22, h * 0.14]} />
            </mesh>
          ))}
          <mesh position={[0, -h * 0.3, z]} material={green}>
            <planeGeometry args={[w * 0.6, h * 0.1]} />
          </mesh>
        </>
      ) : null}
    </group>
  );
};

/** Round analog dial (classic cockpits). */
const Dial: React.FC<{ r?: number; on?: number; highlight?: number }> = ({ r = 0.045, on = 1, highlight = 0 }) => {
  const rim = useToon("#2a2e34");
  const face = useGlow("#e9edf0", 0.25 + 0.55 * on);
  const needle = useGlow(colors.amber, on);
  const hl = useGlow(colors.amber, highlight);
  return (
    <group>
      <mesh material={rim}>
        <cylinderGeometry args={[r * 1.18, r * 1.18, 0.02, 20]} />
      </mesh>
      <mesh position={[0, 0.011, 0]} rotation={[-Math.PI / 2, 0, 0]} material={face}>
        <circleGeometry args={[r, 20]} />
      </mesh>
      <mesh position={[0, 0.013, -r * 0.3]} rotation={[-Math.PI / 2, 0, 0.6]} material={needle}>
        <planeGeometry args={[0.006, r * 1.1]} />
      </mesh>
      {highlight > 0 ? (
        <mesh position={[0, 0.012, 0]} rotation={[-Math.PI / 2, 0, 0]} material={hl}>
          <ringGeometry args={[r * 1.25, r * 1.45, 24]} />
        </mesh>
      ) : null}
    </group>
  );
};

/** A small round standby instrument; glow 0..1 lights its face. */
const StandbyDial: React.FC<{ glow: number }> = ({ glow }) => {
  const rim = useToon("#1c2026");
  const face = useGlow("#f2e6c4", glow);
  const needle = useGlow("#1a1a1a", glow);
  return (
    <group>
      <mesh material={rim}>
        <cylinderGeometry args={[0.052, 0.052, 0.02, 20]} />
      </mesh>
      <mesh position={[0, 0.011, 0]} rotation={[-Math.PI / 2, 0, 0]} material={face}>
        <circleGeometry args={[0.042, 20]} />
      </mesh>
      <mesh position={[0, 0.013, -0.012]} rotation={[-Math.PI / 2, 0, 0.5]} material={needle}>
        <planeGeometry args={[0.005, 0.04]} />
      </mesh>
    </group>
  );
};

/** Simple seated pilot: white shirt, head, uniform cap. Faces +x. */
const Pilot: React.FC<{ z: number; captain?: boolean }> = ({ z }) => {
  const shirt = useToon("#dfe4ea");
  const skin = useToon("#c99a7a");
  const cap = useToon("#1b2440");
  const trousers = useToon("#262c3a");
  return (
    <group position={[0.02, 0, z]}>
      <mesh position={[0.2, 0.68, 0]} rotation={[0, 0, Math.PI / 2]} material={trousers}>
        <capsuleGeometry args={[0.13, 0.3, 4, 10]} />
      </mesh>
      <mesh position={[-0.02, 0.98, 0]} material={shirt}>
        <capsuleGeometry args={[0.17, 0.4, 4, 12]} />
        <Outlines thickness={2} color={OUT} />
      </mesh>
      {[-1, 1].map((s) => (
        <mesh key={s} position={[0.17, 1.06, s * 0.2]} rotation={[0, 0, -1.9]} material={shirt}>
          <capsuleGeometry args={[0.05, 0.28, 4, 8]} />
        </mesh>
      ))}
      <mesh position={[0.0, 1.4, 0]} material={skin}>
        <sphereGeometry args={[0.12, 16, 12]} />
        <Outlines thickness={2} color={OUT} />
      </mesh>
      <mesh position={[0.0, 1.5, 0]} material={cap}>
        <cylinderGeometry args={[0.125, 0.13, 0.08, 16]} />
      </mesh>
      <mesh position={[0.1, 1.47, 0]} rotation={[0, 0, -0.2]} material={cap}>
        <boxGeometry args={[0.1, 0.015, 0.2]} />
      </mesh>
    </group>
  );
};

/** Pilot seat. lit adds a warm pool of light on it. */
const Seat: React.FC<{ position: [number, number, number]; lit?: number; ghost?: boolean; rotation?: number }> = ({
  position,
  lit = 0,
  ghost = false,
  rotation = 0,
}) => {
  const base = useToon(ghost ? "#6c7480" : "#3b3f46");
  const cushion = useToon(ghost ? "#8a93a0" : new THREE.Color("#4a5160").lerp(new THREE.Color("#8a7f6a"), lit).getStyle());
  const ghostMat = useMemo(
    () => new THREE.MeshBasicMaterial({ color: "#b8c4d6", transparent: true, opacity: 0.18, depthWrite: false }),
    [],
  );
  const m = ghost ? ghostMat : undefined;
  return (
    <group position={position} rotation={[0, rotation, 0]}>
      <mesh position={[0, 0.25, 0]} material={m ?? base}>
        <boxGeometry args={[0.3, 0.5, 0.3]} />
      </mesh>
      <mesh position={[0, 0.55, 0]} material={m ?? cushion}>
        <boxGeometry args={[0.5, 0.12, 0.5]} />
        {!ghost ? <Outlines thickness={2} color={OUT} /> : null}
      </mesh>
      <mesh position={[-0.24, 0.98, 0]} rotation={[0, 0, 0.12]} material={m ?? cushion}>
        <boxGeometry args={[0.12, 0.8, 0.48]} />
        {!ghost ? <Outlines thickness={2} color={OUT} /> : null}
      </mesh>
      <mesh position={[-0.28, 1.45, 0]} material={m ?? cushion}>
        <boxGeometry args={[0.1, 0.22, 0.3]} />
      </mesh>
    </group>
  );
};

const Yoke: React.FC<{ z: number }> = ({ z }) => {
  const mat = useToon("#2b2f35");
  return (
    <group position={[0.75, 0, z]}>
      <mesh position={[0, 0.45, 0]} material={mat}>
        <boxGeometry args={[0.08, 0.9, 0.08]} />
      </mesh>
      <mesh position={[-0.05, 0.92, 0]} rotation={[0, 0, Math.PI / 2 - 0.3]} material={mat}>
        <torusGeometry args={[0.15, 0.022, 6, 16, Math.PI * 1.3]} />
      </mesh>
    </group>
  );
};

export type CockpitProps = {
  classic?: boolean;
  /** Screen brightness 0..1, in order: capt ADI, capt HSI, upper EICAS, lower EICAS, F/O ADI, F/O HSI. */
  screens?: number[];
  /** Overhead fuel quantity gauges: 1 = showing numbers, 0 = blank. */
  fuelGauges?: number;
  /** Warm light on the two crew seats (0..1). */
  seatsLit?: number;
  /** Show a ghost outline of a third (engineer) seat in the modern cockpit. */
  ghostSeat?: number;
  /** Show the flight engineer's seat (classic cockpit only). */
  engineerSeat?: boolean;
  /** Amber highlight on the flight engineer's fuel dials (classic). */
  engineerHighlight?: number;
  /** Show the lower center screen as the fuel page instead of alerts. */
  fuelPage?: boolean;
  /** Two simple pilot figures in the seats. */
  pilots?: boolean;
  /** Standby instruments below the screens; the value is their glow (0..1). Omit to hide them. */
  standby?: number;
  /** Warning lights on the glareshield (0..1) and their color. */
  warn?: number;
  warnColor?: string;
};

export const Cockpit: React.FC<CockpitProps> = ({
  classic = false,
  screens = [1, 1, 1, 1, 1, 1],
  fuelGauges = 1,
  seatsLit = 0,
  ghostSeat = 0,
  engineerSeat = true,
  engineerHighlight = 0,
  fuelPage = false,
  pilots = false,
  standby,
  warn = 0,
  warnColor = colors.amber,
}) => {
  const warnMat = useGlow(warnColor, warn);
  const shell = useToon("#3a4049");
  // Instrument panels: a lighter Boeing-style gray with a little self-light, so screens and
  // dials read clearly even in the shadow of the glareshield or at night.
  const panel = useMemo(
    () => new THREE.MeshToonMaterial({ color: "#58616c", emissive: "#2a3038", gradientMap: toonGradient() }),
    [],
  );
  const glare = useToon("#3a4049");
  const floor = useToon("#30343a");
  const frame = useToon("#1d2127");
  const lit = useGlow(colors.amber, 1);
  const fuelOn = useGlow("#ffffff", fuelGauges);
  const fuelBlank = useGlow("#000000", 0);
  const panelZ = [-0.62, -0.38, -0.12, 0.12, 0.38, 0.62];
  return (
    <group>
      {/* Floor */}
      <mesh position={[0, -0.02, 0]} material={floor}>
        <boxGeometry args={[4, 0.04, 2.8]} />
      </mesh>
      {/* Side walls (lower part; window openings above) */}
      {[-1, 1].map((s) => (
        <mesh key={s} position={[0.2, 0.55, s * 1.25]} material={shell}>
          <boxGeometry args={[3.2, 1.1, 0.06]} />
        </mesh>
      ))}
      {/* Window frame posts and roof */}
      {[
        [1.55, -0.45],
        [1.55, 0.45],
        [1.35, -0.95],
        [1.35, 0.95],
        [0.9, -1.22],
        [0.9, 1.22],
      ].map(([x, z], i) => (
        <mesh key={i} position={[x, 1.55, z]} rotation={[0, 0, 0.35]} material={frame}>
          <boxGeometry args={[0.07, 0.95, 0.07]} />
        </mesh>
      ))}
      <mesh position={[1.62, 1.12, 0]} material={frame}>
        <boxGeometry args={[0.1, 0.08, 2.4]} />
      </mesh>
      <mesh position={[0.2, 2.05, 0]} rotation={[0, 0, 0.12]} material={shell}>
        <boxGeometry args={[3.2, 0.06, 2.5]} />
      </mesh>
      {/* Overhead panel with the three fuel quantity gauges */}
      <group position={[0.75, 1.92, 0]} rotation={[0, 0, 0.5]}>
        <mesh material={panel}>
          <boxGeometry args={[0.9, 0.05, 0.8]} />
          <Outlines thickness={1.6} color={OUT} />
        </mesh>
        {[-0.2, 0, 0.2].map((z) => (
          <group key={z} position={[0.15, -0.03, z]}>
            <mesh material={frame}>
              <boxGeometry args={[0.12, 0.02, 0.15]} />
            </mesh>
            {[-0.04, 0, 0.04].map((dz) => (
              <mesh key={dz} position={[0, -0.012, dz]} rotation={[Math.PI / 2, 0, 0]} material={fuelGauges > 0.01 ? fuelOn : fuelBlank}>
                <planeGeometry args={[0.05, 0.03]} />
              </mesh>
            ))}
          </group>
        ))}
        {/* switch rows */}
        {Array.from({ length: 18 }, (_, i) => (
          <mesh key={i} position={[-0.25 + (i % 3) * 0.12, -0.03, -0.32 + Math.floor(i / 3) * 0.13]} material={lit}>
            <boxGeometry args={[0.03, 0.01, 0.03]} />
          </mesh>
        ))}
      </group>
      {/* Glareshield */}
      <mesh position={[1.12, 1.17, 0]} material={glare}>
        <boxGeometry args={[0.45, 0.08, 2.3]} />
        <Outlines thickness={1.6} color={OUT} />
      </mesh>
      {/* Main panel */}
      <group position={[1.3, 0.92, 0]} rotation={[0, 0, PANEL_TILT]}>
        <group rotation={[0, -Math.PI / 2, 0]}>
          <mesh material={panel}>
            <boxGeometry args={[2.3, 0.42, 0.05]} />
            <Outlines thickness={1.6} color={OUT} />
          </mesh>
          {!classic
            ? panelZ.map((z, i) => {
                const kinds = ["adi", "hsi", "eicas", fuelPage ? "fuel" : "alerts", "adi", "hsi"] as const;
                // Center screens stack vertically on the real 767; here they sit side by side.
                return (
                  <group key={i} position={[z * 1.45, 0.02, 0.03]}>
                    <Screen kind={kinds[i]} on={screens[i] ?? 1} w={0.21} h={0.21} />
                  </group>
                );
              })
            : panelZ.map((z, i) => (
                <group key={i} position={[z * 1.45, 0.0, 0.03]} rotation={[Math.PI / 2, 0, 0]}>
                  {[-0.08, 0.08].map((dx) => (
                    <group key={dx} position={[dx, 0, 0]}>
                      <Dial r={0.05} on={screens[i] ?? 1} />
                    </group>
                  ))}
                </group>
              ))}
          {standby !== undefined && !classic
            ? [-0.33, -0.11, 0.11, 0.33].map((x) => (
                <group key={x} position={[x, -0.15, 0.03]} rotation={[Math.PI / 2, 0, 0]}>
                  <StandbyDial glow={standby} />
                </group>
              ))
            : null}
        </group>
      </group>
      {/* Master warning lights on the glareshield */}
      {warn > 0
        ? [-0.5, 0.5].map((z) => (
            <mesh key={z} position={[0.885, 1.17, z]} material={warnMat}>
              <boxGeometry args={[0.02, 0.05, 0.1]} />
            </mesh>
          ))
        : null}
      {pilots ? (
        <>
          <Pilot z={-0.62} captain />
          <Pilot z={0.62} />
        </>
      ) : null}
      {/* Center pedestal with thrust levers */}
      <mesh position={[0.55, 0.45, 0]} material={panel}>
        <boxGeometry args={[0.9, 0.9, 0.32]} />
        <Outlines thickness={1.6} color={OUT} />
      </mesh>
      {[-0.06, 0.06].map((z) => (
        <mesh key={z} position={[0.75, 0.98, z]} rotation={[0, 0, -0.5]} material={frame}>
          <boxGeometry args={[0.04, 0.22, 0.04]} />
        </mesh>
      ))}
      <Yoke z={-0.62} />
      <Yoke z={0.62} />
      <Seat position={[0.05, 0, -0.62]} lit={seatsLit} />
      <Seat position={[0.05, 0, 0.62]} lit={seatsLit} />
      {ghostSeat > 0.01 && !classic ? (
        <group scale={[1, ghostSeat, 1]}>
          <Seat position={[-0.9, 0, 0.75]} ghost rotation={-Math.PI / 2} />
        </group>
      ) : null}
      {classic ? (
        <group>
          {/* Flight engineer's station on the right wall, behind the first officer */}
          <group position={[-0.9, 1.05, 1.18]}>
            <mesh material={panel}>
              <boxGeometry args={[1.3, 0.9, 0.06]} />
              <Outlines thickness={1.6} color={OUT} />
            </mesh>
            {Array.from({ length: 15 }, (_, i) => {
              const col = i % 5;
              const row = Math.floor(i / 5);
              const fuel = row === 2;
              return (
                <group key={i} position={[-0.48 + col * 0.24, 0.26 - row * 0.25, -0.04]} rotation={[-Math.PI / 2, 0, 0]}>
                  <Dial r={0.07} highlight={fuel ? engineerHighlight : 0} />
                </group>
              );
            })}
          </group>
          {engineerSeat ? <Seat position={[-0.9, 0, 0.6]} rotation={-Math.PI / 2} lit={seatsLit} /> : null}
        </group>
      ) : null}
    </group>
  );
};
