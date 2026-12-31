# Solar Superstorm photoreal remake: 3D storyboard

The working shot list for the remake. Shot numbers, cut times, narration and the on-screen words are those of the approved `storyboard-v2.md` and `public/solarstorm/timeline.json`; nothing there changes. This file says where each shot plays and what is seen. **SHOWPIECE** marks the shots of the showpiece sequences in `remake-plan.md`, plus the four the owner named on 2026-12-30 (the telegraph sparks, the magnetic bubble, the city lights, the red-hot transformer).

Sets and their modules (all in `blender/solarstorm/` unless a folder is given):
- **SPACE**: `sun.py` (the Sun, the cloud, the coronagraph picture, `cloud_front`), `earth.py` (the globe by day and night, city lights, aurora oval, atmosphere edge), `magneto.py` (field lines, the magnetic bubble, radio arcs, the satellite swarm, orbit tracks, the polar route, GPS rays), `craft.py` (spacecraft), `spacekit.py` (stars, sunlight).
- **TOWN** (outdoors): `town.py` with `aurora.py` (the town at night and in the morning, the power line, the 1859 camp, the barn), `land.py` (the field and tractor, the ground cut open), `yard.py` (the substation yard, the big transformer of `xfmr.py`, trailers).
- **LAB**: `xlab.py` (New Glenn's test lab with the transformer of `xfmr.py` cut open).
- **TABLE**: `blender/newglenn/table.py` (the room and table) with `track.py` (the Sun-to-Earth track, three small models, the orrery), `maps.py` (relief maps), `period.py` (the 1859 telescope, telegraph and tagged wire), `gridmodel.py` (the model power grid, the rock slices).
- **DESK**: `blender/newglenn/desk.py`, `desk_props.py` (the room and desk) with `forecast.py` (papers and desk instruments).
- **CARD**: 2D, drawn in Remotion over the 3D picture; the Blender frames under it continue the scene named.

Rules for every shot:
- The words in the "On-screen text" column of `storyboard-v2.md` are used exactly (they are `CH.shot(n).text` and the beats' `.text`). In SPACE and TOWN they are crisp mid-air labels (`seq.labels`, warm white; `edge=0.05` over bright or busy backgrounds). At the DESK and on the TABLE they are printed on a paper prop, plate or tag where one fits, otherwise crisp labels in dark ink. A text that begins `SCENARIO ·` or `REAL ·` keeps that word as its own first line: `REAL` in gold, `SCENARIO` in pale blue, the rest in the scene's label color. Labels and action stay in the top two-thirds; the captions own the bottom fifth.
- No people or body parts, no logos, no agency or company marks beyond the words of the on-screen text. Chairs are empty, the helmet's visor is dark, yards are empty.
- Every shot has a slow camera move (push, drift or orbit); nothing is locked off.
- Shots listed together as one scene with "one move" share one camera that does not cut. Other shots of a scene cut between views of it.
- A beat is a moment inside a shot (its frame is `CH.shot(n).beats[i].f`): the picture changes there without a cut unless the row says "cut".

## Chapter 1: Tomorrow, a little after ten (shots 1–8, frames 0–1316)

| Shot | Set · scene | What we see |
|---|---|---|
| 1 | SPACE · `sun_flash` | **SHOWPIECE.** The Sun fills the right of the frame, slowly turning. Beside the sunspot group a patch flashes white on "flashes white". Slow push in. |
| 2 | SPACE · `earth_day` | The Earth's day side. A soft white wash arrives across it and the shortwave radio arcs over the day side fade out. |
| 3 | SPACE · `sun_flash` | **SHOWPIECE.** Back on the Sun: behind the flash the cloud lifts off the surface and starts to swell toward the camera. |
| 4 | SPACE · `sun_cloud` | **SHOWPIECE.** Wide: the cloud leaving the Sun, growing. Beat: the camera eases back as the cloud heads out; the label changes to the arrival time. |
| 5 | DESK · `desk_scenario` | The SCENARIO card on the desk. Beat: the six gold REAL tags turn up one by one with their years (1859, 1989, 2003, 2012, 2022, 2024). |
| 6 | SPACE · `earth_night` | **SHOWPIECE** (city lights). From orbit over eastern North America at night: Québec's lights go out in a wave from north to south. Beat: the camera tilts up from the dark province to satellites above the limb, falling and burning up as short streaks. |
| 7 | TOWN · `field_dawn` | **SHOWPIECE.** A field at dawn, low camera: the tractor draws a row that wanders. |
| 8 | CARD over SPACE · `sun_limb` | The Sun's limb with glowing loops, a slow drift along it. (The title is drawn over it in Remotion.) |

## Chapter 2: Three things leave the Sun (shots 9–23, frames 1317–3358)

| Shot | Set · scene | What we see |
|---|---|---|
| 9 | TABLE · `tab_track` | The Sun-to-Earth track model, full length, three empty lanes; the plates 1, 2, 3. |
| 10 | TABLE · `tab_track` | Lane 1: the white ray crosses in an instant. Beat: the lane's plate reads 8 MINUTES. |
| 11 | TABLE · `tab_track` | The envelope token leaves the Sun with the ray and arrives beside it at the Earth, too late. |
| 12 | TABLE · `tab_track` | Lane 2: the stream of steel beads runs along its curved rail to the Earth. |
| 13 | TABLE · `tab_icons` | The helmet, the satellite and the airliner over its polar chart light up in turn. |
| 14 | SPACE · `sun_profile` | **SHOWPIECE.** The eruption in profile, huge against the Sun's edge. Beat: the second label types on. |
| 15 | SPACE · `sun_loops` | **SHOWPIECE.** Close on the cloud: looped field lines inside the gold shell, an arrow marking its field. |
| 16 | TABLE · `tab_track` | Lane 3: a slow cloud token with its plate. Beat: a faster one overtakes it. |
| 17 | TABLE · `tab_telescope` | **SHOWPIECE.** The 1850s brass telescope throwing the Sun's disk onto its card; two white patches appear on the drawn sunspots on "flare". Slow orbit toward the card. |
| 18 | TABLE · `tab_track` | The distance rule along the track, a cloud token crossing. Beat: our scenario's cloud token snaps onto the same lane. |
| 19 | DESK · `desk_forecast` | The forecaster's desk, the chair empty: the forecast card with one blank field. |
| 20 | SPACE · `earth_field` | **SHOWPIECE** (the magnetic bubble). The Earth inside its magnetic bubble and field lines; the cloud front approaching, its field arrow spinning undecided. |
| 21 | SPACE · `earth_field` | **SHOWPIECE.** The arrow settles south: the front slams into the bubble, the cloud's lines join the Earth's and gold energy streams in at both poles. |
| 22 | SPACE · `earth_field` | **SHOWPIECE.** The arrow north: the cloud drapes around the bubble and slides past. |
| 23 | TABLE · `tab_track` | The question-mark tag rides the cloud token all the way across and is lifted off only at the lookout post near the Earth. |

## Chapter 3: Hour zero: the flare (shots 24–33, frames 3359–4866)

| Shot | Set · scene | What we see |
|---|---|---|
| 24 | SPACE · `earth_east` | The Earth, the US east coast in morning light. |
| 25 | SPACE · `earth_east` | A soft white wash sweeps the day side; the shortwave radio arcs bouncing off the upper atmosphere fade out. |
| 26 | TABLE · `tab_atlantic` | The North Atlantic chart with airliner models on their tracks; their radio threads to shore drop away and threads up to the satellite model appear. Beats: the two later labels. |
| 27 | TABLE · `tab_track` | Lane 2 at the Earth end: the beads arrive. |
| 28 | SPACE · `earth_route` | The Earth from above the pole: the route over the pole fades and a new one is drawn farther south. |
| 29 | SPACE · `space_station` | **SHOWPIECE.** A space station over the Earth; one module glows softly as the shelter. Slow orbit. Beat: the REAL label. |
| 30 | SPACE · `space_corona` | **SHOWPIECE.** The coronagraph's picture: a dark disk hides the Sun and the cloud is a halo growing around it. |
| 31 | SPACE · `space_observatory` | **SHOWPIECE.** Pull back on the old solar observatory, weathered, the Sun small and far behind it. |
| 32 | DESK · `desk_mission` | The mission plan card; the flip calendar flips far past it. Beat: the timesheet stamped OVERTIME APPROVED slides in. |
| 33 | DESK · `desk_bulletin` | The forecast bulletin slides in. Beat: the arrival field fills in. |

## Chapter 4: The longest afternoon (shots 34–43, frames 4867–6399)

| Shot | Set · scene | What we see |
|---|---|---|
| 34 | TABLE · `tab_track` | The track: the cloud token a third of the way across, the long countdown bar. |
| 35 | DESK · `desk_binder` | The binder with the tab STORM PROCEDURE opens on the desk. |
| 36 | TABLE · `tab_grid` | The model grid: the orange maintenance cones lift off a line and a transformer. |
| 37 | TABLE · `tab_grid` | Two more plant models start up (windows light, a wisp of steam). |
| 38 | TABLE · `tab_grid` | The gauges beside each line drop to a comfortable level. |
| 39 | TABLE · `tab_nz` | The relief map of New Zealand; the long lines on the South Island. |
| 40 | TABLE · `tab_nz` | A few of the long lines turn gray and open at each end; shield tokens at their ends. Beat: every town on the map stays lit. |
| 41 | DESK · `desk_binder` | A satellite operations checklist and an airline dispatch clipboard side by side, each getting a tick. |
| 42 | DESK · `desk_binder` | The forecast card again, its blank field highlighted. Beat: the brass compass, its needle swinging between N and S. |
| 43 | CARD over DESK · `desk_binder` | The desk, the camera drifting on slowly. (Like and subscribe, then the comment card, are drawn over it.) |

## Chapter 5: Fifteen minutes of warning (shots 44–50, frames 6400–7322)

| Shot | Set · scene | What we see |
|---|---|---|
| 44 | SPACE · `earth_night` | **SHOWPIECE** (city lights). The Earth's night side, city lights across North America. |
| 45 | SPACE · `space_lookout` | **SHOWPIECE**, one move with 46. A lookout spacecraft holding station, the Sun behind it. Beat: two more, each a different craft, come into view. |
| 46 | SPACE · `space_lookout` | **SHOWPIECE.** The front of the cloud washes over the spacecraft; an indicator on it wakes up. |
| 47 | DESK · `desk_compass` | The compass needle swings and locks on S. Beat: it presses hard against its stop. |
| 48 | DESK · `desk_compass` | The 60-minute timer dial, the pointer at 60. |
| 49 | DESK · `desk_compass` | The pointer runs down to 15. |
| 50 | DESK · `desk_compass` | The two strips side by side: the long one and the very short one. Beat: the short strip is picked out by the lamp. |

## Chapter 6: The sky lights up (shots 51–56, frames 7323–8226)

| Shot | Set · scene | What we see |
|---|---|---|
| 51 | TOWN · `town_glow` | **SHOWPIECE.** The dark town; the first green glow rises on the northern horizon. |
| 52 | SPACE · `earth_pole` | **SHOWPIECE.** The Earth from above the pole at night: the aurora ring swells and slides south over the US. |
| 53 | TOWN · `camp_1859` | **SHOWPIECE.** The miners' camp in the mountains: tents, a coffee pot on the fire, the sky deep red. Nobody there. |
| 54 | SPACE · `earth_band` | **SHOWPIECE.** The night side: the red-green band reaching down to two small markers at the Florida Keys and Mexico. |
| 55 | TOWN · `town_yards` | **SHOWPIECE**, one move with 56. Porch lights on, phones on tripods in the empty yards pointed up, red and green curtains overhead. Beat: a slow tilt up into the aurora. |
| 56 | TOWN · `town_yards` | **SHOWPIECE.** The aurora alone, full frame. No label. |

## Chapter 7: Satellites and GPS (shots 57–69, frames 8227–10315)

| Shot | Set · scene | What we see |
|---|---|---|
| 57 | SPACE · `earth_limb` | The edge of the atmosphere against black: the thin blue layer puffs upward; a small altitude scale beside it. |
| 58 | SPACE · `space_drag` | **SHOWPIECE.** A satellite in orbit: faint streaks of air drag past it and its orbit line sags. |
| 59 | SPACE · `space_stack` | **SHOWPIECE.** The 49 small flat satellites just released, drifting apart in a line over the Earth. |
| 60 | SPACE · `space_stack` | **SHOWPIECE.** 38 of them sink and burn up as short streaks; 11 climb away. A counter in the label. |
| 61 | DESK · `desk_scale` | The five-step storm scale card, the pointer clip on the bottom step. Beat: the bottom step is picked out. |
| 62 | SPACE · `earth_swarm` | **SHOWPIECE.** The Earth with thousands of satellites as moving points. |
| 63 | SPACE · `earth_swarm` | **SHOWPIECE.** Half of them flare a small thruster puff at once and climb. Beat: the counter label. |
| 64 | SPACE · `earth_swarm` | Tidy orbit lines turn into a smeared, shifting band. |
| 65 | SPACE · `earth_swarm` | Tonight: some points dim. Beat: a few orbits end. |
| 66 | DESK · `desk_gps` | The paper map: the position dot blurs into a wide circle. |
| 67 | SPACE · `earth_gps` | GPS signal rays from a satellite bending and scattering through a disturbed glowing layer on their way to a receiver on the ground. |
| 68 | DESK · `desk_gps` | The dealer notice; the quoted words are highlighted. |
| 69 | TOWN · `field_top` | **SHOWPIECE.** The field from above: the tractor planting rows that wander. Beat: the camera pulls back and up: one wavy row among ruler-straight ones, the low Sun in the corner of the frame. |

## Chapter 8: The current in the ground (shots 70–91, frames 10316–13442)

| Shot | Set · scene | What we see |
|---|---|---|
| 70 | TOWN · `town_line` | The town's power line against the night sky, the aurora faint behind it. |
| 71 | SPACE · `earth_shake` | **SHOWPIECE** (the magnetic bubble). The Earth's field lines and bubble shaking under the storm. |
| 72 | TOWN · `ground_cut` | **SHOWPIECE**, one move with 73. The ground cut open: a gold current wanders through the rock, searching. |
| 73 | TOWN · `ground_cut` | **SHOWPIECE.** The camera rises to the long wire on poles above, grounded at both ends; the current jumps up into it and the wire glows. Beat: a scale bar under the wire. |
| 74 | TABLE · `tab_telegraph` | **SHOWPIECE** (the telegraph sparks). The 1859 telegraph set in close-up. Beat: sparks snap across the key. Beat: the paper tape scorches and a small flame curls on it. |
| 75 | TABLE · `tab_boston` | The relief map of the New England coast: Boston and Portland joined by a wire; at each end the battery jars are unplugged. Beat: the label for the two hours. |
| 76 | TABLE · `tab_telegraph` | **SHOWPIECE.** The sounder keeps ticking with the battery leads off; the tape runs out with its dots and dashes. |
| 77 | TABLE · `tab_tag` | The sales tag hanging on the telegraph wire; it lets go and falls. |
| 78 | TABLE · `tab_grid` | The model grid: the camera travels from the old telegraph wire at the board's edge to the towers, transformers and town. |
| 79 | TABLE · `tab_grid` | A blue sine ribbon runs along a line. Beat: a flat gold ribbon rises from the ground beside it. |
| 80 | LAB · `lab_xfmr` | **SHOWPIECE.** The big transformer cut open: the gold current creeps in through the ground lead into the windings. |
| 81 | LAB · `lab_xfmr` | **SHOWPIECE** (the red-hot transformer). The core glows red hot; the sine ribbon leaving it turns lopsided; the gauge's needle sags. |
| 82 | TABLE · `tab_quebec` | **SHOWPIECE.** The relief map of Québec with its long lines from the far north down to the cities. |
| 83 | TABLE · `tab_quebec` | **SHOWPIECE.** A clock beside the map at 2:44. Beat: along the northern lines the small flags flip up one after another. |
| 84 | TABLE · `tab_quebec` | **SHOWPIECE.** The province's lights go out from north to south. Beat: the data label. |
| 85 | DESK · `desk_failures` | The first file card. Beat: three ticks. |
| 86 | DESK · `desk_failures` | The second file card slides over it. |
| 87 | LAB · `lab_xfmr` | The cutaway: heat marks on the windings, melted connections picked out. |
| 88 | TABLE · `tab_safrica` | The relief map of South Africa: transformer tokens fail one by one. |
| 89 | TOWN · `yard_pad` | **SHOWPIECE.** The big transformer on its pad in the substation yard, a pickup beside it for scale. Slow rise. |
| 90 | TOWN · `yard_haul` | **SHOWPIECE.** The transformer on its heavy-haul trailer on the road. |
| 91 | DESK · `desk_failures` | The order form; the flip calendar flips two years. |

## Chapter 9: How bad would it get? (shots 92–108, frames 13443–15776)

| Shot | Set · scene | What we see |
|---|---|---|
| 92 | DESK · `desk_ruler` | The long scale bar on the desk, A BAD WEEK to A BAD DECADE, empty. Beat: two pins drop at opposite ends. |
| 93 | DESK · `desk_ruler` | A report cover in plain type beside the bar. |
| 94 | DESK · `desk_ruler` | A flag lands at the bar's far end with the numbers. |
| 95 | DESK · `desk_ruler` | A second flag under it with the cost. |
| 96 | DESK · `desk_ruler` | The small transformer token is set on the long end. |
| 97 | DESK · `desk_ruler` | A second report cover. Beat: its pin lands near the short end. |
| 98 | TABLE · `tab_usa` | The relief map of North America: all its lights blink out and come back. |
| 99 | TABLE · `tab_usa` | Every region lit. Beat: the status label. |
| 100 | DESK · `desk_bars` | The card with two bars, the second more than twice as tall. |
| 101 | DESK · `desk_bars` | The test form with its result left blank. |
| 102 | TABLE · `tab_usa` | The map in its two-tone hazard paint. Beat: the source label. |
| 103 | TABLE · `tab_usa` | Pins at Maine and Idaho. Beat: the two rock slices beside the map, hard old rock and layered soft ground. |
| 104 | DESK · `desk_ruler` | The hand-drawn paper flag is set in the middle of the bar. |
| 105 | TABLE · `tab_usa` | Parts of the Northeast and the Upper Midwest go dark. |
| 106 | TABLE · `tab_usa` | Most of the dark area relights. |
| 107 | TABLE · `tab_usa` | Transformer tokens marked damaged; three hatched patches stay. |
| 108 | TOWN · `town_dark` | The town at night with every window dark, the aurora above; two lines of type, then a hold. |

## Chapter 10: The storm that missed, 2012 (shots 109–113, frames 15777–16699)

| Shot | Set · scene | What we see |
|---|---|---|
| 109 | TABLE · `tab_orrery` | **SHOWPIECE.** The brass orrery from above: the Sun, the Earth on its ring. |
| 110 | TABLE · `tab_orrery` | **SHOWPIECE.** The wedge of light leaves the Sun and sweeps across the ring. Beat: it crosses an empty stretch; the Earth is well along its path. |
| 111 | TABLE · `tab_orrery` | **SHOWPIECE.** The small spacecraft model on the ring takes the light. |
| 112 | TABLE · `tab_orrery` | **SHOWPIECE.** The quote card standing by the orrery; the orrery is turned back one week and the Earth sits in the path. |
| 113 | DESK · `desk_dial` | The probability dial; the band is shaded. Beat: the band's two ends are flagged. |

## Chapter 11: Four fixes (shots 114–123, frames 16700–18478)

| Shot | Set · scene | What we see |
|---|---|---|
| 114 | DESK · `desk_invite` | The calendar invite card. |
| 115 | SPACE · `space_weather` | A weather satellite with its coronagraph, the Sun beyond with a cloud leaving it. |
| 116 | SPACE · `space_newlook` | The new spacecraft holding station at the lookout point. Beat: the status label. |
| 117 | DESK · `desk_invite` | The STORM PROCEDURE binder and the study report beside it. |
| 118 | LAB · `lab_block` | **SHOWPIECE.** The cutaway transformer with the blocker box on its ground lead: the gold current stops at the box, the blue ribbon runs on. |
| 119 | TABLE · `tab_usa` | The map with one pin, in Wisconsin. Beat: the label for the years. |
| 120 | TOWN · `yard_spares` | **SHOWPIECE.** Three smaller transformers on road trailers arrive at the substation. |
| 121 | TOWN · `yard_live` | **SHOWPIECE.** The three units in place; their lamps come on as the stopwatch label stops. |
| 122 | DESK · `desk_invite` | The two-bar card: 5 days against 2 years. |
| 123 | TABLE · `tab_quebec` | The Québec map: small boxes appear along the long lines. Beat: every light stays on under a band of aurora light. |

## Chapter 12: The same night, replayed (shots 124–132, frames 18479–19596)

| Shot | Set · scene | What we see |
|---|---|---|
| 124 | DESK · `desk_replay` | The desk clock runs backward to 10:04; the SCENARIO and REPLAY tags; the four numbered tokens with their check marks. |
| 125 | SPACE · `sun_replay` | The Sun's flash again, quick. Beat: the second label. |
| 126 | DESK · `desk_replay` | The binder open, the bulletin beside it. |
| 127 | DESK · `desk_replay` | The compass locked on S, the timer at 15. |
| 128 | TABLE · `tab_grid` | The model grid: the long lines already gray and open; the gold glow in the ground stops at the blocker boxes. |
| 129 | TOWN · `town_lit` | **SHOWPIECE.** The aurora over the town, every window and streetlight on. |
| 130 | TOWN · `town_barn` | A tractor parked by a barn under the glow; high above, points of light climbing. Beat: the second label. |
| 131 | TOWN · `town_morning` | **SHOWPIECE**, one move with 132. Morning over the same town, lights on, a TV in a window showing aurora pictures. |
| 132 | TOWN · `town_morning` | **SHOWPIECE.** The camera lifts to the calm morning sky; one line of type. |

## Chapter 13: Thanks for watching (shots 133–137, frames 19597–20861)

| Shot | Set · scene | What we see |
|---|---|---|
| 133 | SPACE · `sun_calm` | The Sun, calm, slowly turning; a faint new sunspot group coming into view at its edge. |
| 134 | DESK · `desk_dawn` | The desk at dawn: the chair empty, the binder closed, a coffee cup, low warm light. |
| 135 | CARD over DESK · `desk_dawn` | The desk, the camera drifting on. (Like and subscribe is drawn over it.) |
| 136 | CARD over DESK · `desk_dawn` | The same. (The comment card is drawn over it.) |
| 137 | CARD over TOWN · `town_end` | The aurora over the town, a very slow drift for 21.6 s. (The end card is drawn over it; keep the town along the bottom edge and calm sky above.) |
