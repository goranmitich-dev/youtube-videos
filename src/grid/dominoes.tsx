import React from "react";
import { clamp, lerp } from "./ui";
import { colors } from "./theme";

/*
 * Dominoes for the cascade: a side-view row that tips over one after another
 * (each a little faster), and an overhead branching field.
 */

export type RowDomino = { label?: string; color?: string };

/** Side-view row. `fallAt(i)` = frame domino i starts to tip (Infinity = standing). */
export const DominoRow: React.FC<{
  f: number;
  items: RowDomino[];
  fallAt: (i: number) => number;
  x0?: number;
  base?: number;
  spacing?: number;
  w?: number;
  h?: number;
  fallFrames?: (i: number) => number;
  /** index of a domino being held upright by a hand, until frame `holdUntil` */
}> = ({ f, items, fallAt, x0 = 200, base = 760, spacing = 230, w = 64, h = 300, fallFrames = () => 14 }) => {
  const lean = (Math.asin(Math.min(0.98, (spacing - w) / h)) * 180) / Math.PI;
  return (
    <g>
      <rect x={0} y={base} width={4000} height={8} fill="#2a3656" />
      {items.map((d, i) => {
        const t = fallAt(i);
        const p = clamp((f - t) / fallFrames(i));
        const last = i === items.length - 1;
        const maxA = last ? 88 : lean;
        const a = Math.pow(p, 1.8) * maxA;
        const x = x0 + i * spacing;
        return (
          <g key={i} transform={`rotate(${a},${x + w},${base})`}>
            <rect x={x} y={base - h} width={w} height={h} rx={6} fill={d.color ?? "#e9e2cf"} stroke="#0b0f1c" strokeWidth={4} />
            <circle cx={x + w / 2} cy={base - h * 0.78} r={6} fill="#0b0f1c" />
            <circle cx={x + w / 2} cy={base - h * 0.25} r={6} fill="#0b0f1c" />
            <line x1={x + 8} y1={base - h / 2} x2={x + w - 8} y2={base - h / 2} stroke="#0b0f1c" strokeWidth={3} />
            {d.label ? (
              <text
                x={x + w / 2 + 9}
                y={base - h / 2}
                transform={`rotate(-90,${x + w / 2 + 9},${base - h / 2})`}
                textAnchor="middle"
                fontFamily="IBM Plex Mono"
                fontWeight={600}
                fontSize={Math.min(26, (h * 1.6) / d.label.length)}
                fill={colors.redBright}
                stroke="#e9e2cf"
                strokeWidth={0}
              >
                {d.label}
              </text>
            ) : null}
          </g>
        );
      })}
    </g>
  );
};

type Node = { x: number; y: number; dir: number; t: number; depth: number };

/** Overhead branching field: 1 → 3 → 10 → … dominoes, each falls at its time. */
export const BRANCHES: Node[] = (() => {
  const out: Node[] = [];
  let s = 17;
  const r = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const grow = (x: number, y: number, dir: number, t: number, depth: number) => {
    // a run of dominoes along `dir`, then split into 3 (depth < 3)
    const run = depth < 2 ? 5 : 4;
    let cx = x;
    let cy = y;
    let ct = t;
    for (let k = 0; k < run; k++) {
      cx += Math.cos(dir) * 34;
      cy += Math.sin(dir) * 34;
      ct += lerp(5, 2.2, depth / 4);
      out.push({ x: cx, y: cy, dir, t: ct, depth });
      dir += (r() - 0.5) * 0.15;
    }
    if (depth < 3) {
      const n = depth === 0 ? 3 : 2 + Math.round(r());
      for (let j = 0; j < n; j++) grow(cx, cy, dir + (j - (n - 1) / 2) * (0.8 - depth * 0.12), ct, depth + 1);
    }
  };
  grow(960, 990, -Math.PI / 2, 0, 0);
  return out;
})();

export const DominoField: React.FC<{ f: number; speed?: number; maxDepth?: number }> = ({ f, speed = 1, maxDepth = 4 }) => (
  <g>
    {BRANCHES.filter((b) => b.depth <= maxDepth).map((b, i) => {
      const p = clamp((f * speed - b.t) / 6);
      const len = lerp(10, 30, p);
      const deg = (b.dir * 180) / Math.PI;
      return (
        <g key={i} transform={`translate(${b.x},${b.y}) rotate(${deg + 90})`}>
          <rect x={-13} y={-len} width={26} height={len + 6} rx={3} fill={p > 0.5 ? mixRed(p) : "#e9e2cf"} stroke="#0b0f1c" strokeWidth={2.5} />
        </g>
      );
    })}
  </g>
);

const mixRed = (p: number) => `rgb(${Math.round(lerp(233, 192, p))},${Math.round(lerp(226, 57, p))},${Math.round(lerp(207, 43, p))})`;
