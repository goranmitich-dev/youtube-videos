import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ParchmentCard } from "../../grid/ui";
import { colors, fonts } from "../theme";
import { ramp } from "./common";

/** Chapter card: parchment title over a dark backdrop, then it fades as the shot's content (children) comes in at `until`. */
export const ChapterOpen: React.FC<{ title: string; sub?: string; until: number; children?: React.ReactNode; bg?: React.ReactNode }> = ({ title, sub, until, children, bg }) => {
  const f = useCurrentFrame();
  const out = ramp(f, until - 10, until + 6);
  return (
    <AbsoluteFill>
      {f >= until - 10 ? <AbsoluteFill style={{ opacity: out }}>{children}</AbsoluteFill> : null}
      {out < 1 ? (
        <AbsoluteFill style={{ opacity: 1 - out }}>
          {bg ?? <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, #1a2850 0%, #070b18 75%)" }} />}
          <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingBottom: 80 }}>
            <ParchmentCard from={2} style={{ padding: "34px 90px", textAlign: "center" }}>
              <div style={{ fontFamily: fonts.serif, fontWeight: 700, fontSize: 120, color: colors.ink, letterSpacing: 4 }}>{title}</div>
              {sub ? <div style={{ fontFamily: fonts.mono, fontWeight: 600, fontSize: 32, color: "#5a4a30", letterSpacing: 5, marginTop: 6 }}>{sub}</div> : null}
            </ParchmentCard>
          </AbsoluteFill>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};
/** Dark backdrop for 2D cards in the scenario chapters. */
export const Dark: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 42%, #18254a 0%, #070b18 75%)" }}>{children}</AbsoluteFill>
);
