# Visual style guide: The Great Molasses Flood

Same channel look as the earlier videos: low-poly 3D with flat toon shading and dark outlines, 2D diagrams on a navy blueprint grid, parchment cards and stamps, black monospace tags, subtle vignette. An engineering post-mortem of a deadly failure, so it follows the Hyatt rules (§15).

## Tone and sensitivity
- 21 people died. Humor only in the narration's dry lines about the company's paperwork and excuses (the brown paint, "the tank is fine"); the visuals never joke about the flood.
- **No victims on screen.** People appear only as small faceless silhouettes before the flood (walkers under the El, kids by the tank, neighbors with buckets). No figures in any flood or aftermath shot.
- Archival photos show the site, the tank before 1919, and rescuers at a distance. Nothing closer.
- The memorial card (21 LIVES LOST) is plain white on navy, held, with no sound effects.

## Palette
- Shared: navy, parchment, ink, red, gold (grid theme).
- Molasses: `#3a1c0b`, light `#6b3a17`, amber `#c77a28`; the tank gray steel `#8d9397`, painted brown `#5a3a26`.
- Physics: pressure arrows orange `#d97706`; safe green `#3ccf6e`; warning `#ffb000`; danger red `#ff4b3e`.
- Temperature: cold `#7fb8e6`, warm `#f08a4b`.
- Moods in 3D: winter (cool light), noon (the day of the flood), gray (aftermath), summer (the park today).

## The 3D waterfront (`src/molasses/three/Waterfront.tsx`)
Commercial Street with the elevated railway, tenements on the city side, the Purity freight yard, the firehouse, a steamer in the harbor and the tank (built course by course, gray, leaking, painted, cut away with the hoop band, bursting into 14 panels). The wave is a lathe mound highest at its front. The park replaces the yard for the ending.

## Lessons for next time
- Cameras on the street side sit above the tenement roofs or on the harbor side; low street cameras only right under the El.
- Check every cue word against the captions before rendering (numbers are spelled as spoken, e.g. "twentyfive").
