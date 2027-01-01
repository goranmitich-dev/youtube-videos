# GPS Down photoreal remake: 3D storyboard

The working shot list for the remake. Shot numbers, cut times, narration and the on-screen words are those of the approved `storyboard.md` and `public/gpsdown/timeline.json`; nothing there changes. This file says where each shot plays and what is seen. **SHOWPIECE** marks the shots of the showpiece sequences in `remake-plan.md`. Each chapter is scripted in parts (`blender/gpsdown/chNN_a.py`, `_b`, `_c`), one builder per part.

Sets and their modules (in `blender/gpsdown/` unless a folder is given); each module's notes are in `out/gpsdown/r3d/briefs/api_<key>.txt`:
- **SPACE**: `orbit.py` (the Earth with the constellation: satellite states white, amber, gray; the upload beam; flags, ghosts, paper sheets and threads; the two other constellations), `gpssat.py` (the satellite close up: cutaway clock, signal rings, flag, tags), on the globe of `blender/solarstorm/earth.py` with the stars of `spacekit.py`.
- **STATION**: `station.py` (the ground station at dusk, the dish, the beam), `opsroom.py` (the control room, its screens and wall display; states OLD and NETWALL).
- **PORT**: `port.py` (the container terminal; states DAY4 and SEA).
- **OUTDOORS**: `airfield.py` (airliner over clouds, beacon and radar, the small airfield in sun and cloud, the approach), `towers.py` (three cell towers; the roadside cabinet and van; the fork in the road), `nightline.py` (the power line at night with the truck; the radio mast; the field with stakes), `city.py` (skyline at night, rooftop links). Reused: `blender/solarstorm/town.py` with `aurora.py` (the town at night; keep the aurora off: a plain starry night), `land.py` (the field and tractor from above), `yard.py` (the substation yard).
- **BENCH**: `clocks.py` and `racks.py` (instruments on a bench in New Glenn's lab room), `rooms.py` (meeting room, nightstand, dispatch desk), `boards.py` (arrivals board, ticker wall, factory line).
- **TABLE**: `blender/newglenn/table.py` (the room and table) with `phone.py` (the phone, the model city block, the four pins), `flow.py` (the upload line), `gpsmaps.py` (relief maps), `tablebits.py` (small models, blocks).
- **DESK**: `blender/newglenn/desk.py`, `desk_props.py` (the room and desk) with `gpspapers.py` and `gpscharts.py`.
- **CARD**: 2D, drawn in Remotion over the 3D picture; the Blender frames under it continue the scene named.
- **Words and the day bar**: `hud.py` (`hud.words` for every on-screen text, `hud.daybar` for the day bar).

Rules for every shot:
- The words in the "On-screen text" column of `storyboard.md` are used exactly (they are `CH.shot(n).text` and the beats' `.text`). In SPACE, STATION, PORT and OUTDOORS they are crisp mid-air words (`hud.words`, warm white; `edge` over bright or busy backgrounds). At the DESK, on the TABLE and on the BENCH they are printed on a paper prop, plate or tag where one fits, otherwise `hud.words` (dark ink in the bright rooms). A text that begins `SCENARIO ·`, `REAL ·` or `REPLAY ·` keeps that word as its own first line: `REAL` in gold, `SCENARIO` and `REPLAY` in pale blue. Words and action stay in the top two-thirds; the captions own the bottom fifth.
- The day bar (`hud.daybar`) is shown where "day bar" is written below, with the day given.
- No people or body parts, no logos, no agency or company marks beyond the words of the on-screen text. Chairs, vehicles and desks are empty.
- Every shot has a slow camera move (push, drift or orbit); nothing is locked off.
- Shots listed with "one move" share one camera that does not cut. A beat is a moment inside a shot (`CH.shot(n).beats[i].f`): the picture changes there without a cut unless the row says "cut".
- A row that says "cut on the beat" needs a second camera cut inside the shot: that is not allowed by `seq.check_cuts` (cuts only on shot boundaries). Do it as one scene with ONE camera that makes a fast eased move (a whip of 6 to 8 frames) between two places of the same set, or keep both things in one framing. Where the two things live in different sets, the row names which one to show and the other is dropped or brought into the same scene as a small prop.

## Chapter 1: Monday, 4:30 p.m.: a routine upload (shots 1–11, frames 0–1706)

Part `ch01_a`: all eleven shots.

| Shot | Set · scene | What we see |
|---|---|---|
| 1 | STATION · `a_dusk` | **SHOWPIECE.** The ground station at dusk: the low building, the big dish, the foothills. Slow push toward the dish. Day bar appears: day 0. |
| 2 | SPACE · `a_beam` | **SHOWPIECE.** From above North America at dusk: the thin beam climbs from Colorado to one satellite high above; packets ride up it. The camera rises with the beam. |
| 3 | STATION · `a_console` | Close on one monitor in the control room: the upload table, rows of numbers; one row quietly turns amber on "wrong". |
| 4 | STATION · `a_console` | The control room, wide: empty chairs, every screen green. Beat: the camera drifts to the wall display, where one satellite's mark takes a faint amber tint (no cut to space). |
| 5 | SPACE · `a_spread` | **SHOWPIECE.** The whole constellation: the amber spreads from that one satellite around the rings until all are amber. Slow orbit. Day bar ticks to day 1 at the end. |
| 6 | DESK · `a_scenario` | The SCENARIO card on the desk. Beat: the six gold REAL tags turn up one by one with their years (2014, 2016, 2018, 2019, 2022, 2024). |
| 7 | DESK · `a_four` | Four small things on the desk, one camera drifting along them, each lit as it is named: a print of the constellation with half its satellites amber (REAL 2016); a print of a satellite and its ghost copy with a dashed line (REAL 2014; beat 1); two small identical control boxes A and B with the same error lamp (REAL 2018; beat 2); the week strip of seven blank days (REAL 2019; beat 3). Each carries its text on a card beside it. |
| 8 | DESK · `a_form` | The PRE-MORTEM form: EVENT, CAUSE, LENGTH fill in as if written. |
| 9 | DESK · `a_week` | The week strip MON to MON; a small gold REAL tag with a year drops onto each day in turn. |
| 10 | TABLE · `a_guess` | Two groups of models: the power plant and the ticker board (WHAT YOU'D GUESS); two shapes under dust cloths with question-mark tags (WHAT BREAKS). |
| 11 | CARD over SPACE · `a_title` | The Earth and its ring of satellites, calm, slowly turning, the Earth low in the frame. (The title is drawn over it in Remotion.) |

## Chapter 2: How GPS really works (shots 12–25, frames 1706–3796)

Part `ch02_a`: shots 12–18. Part `ch02_b`: shots 19–25.

| Shot | Set · scene | What we see |
|---|---|---|
| 12 | SPACE · `a_rings` | **SHOWPIECE.** The six rings and about thirty satellites round the Earth; a slow orbit of the camera. A thin height scale from the surface to the rings on one side. |
| 13 | SPACE · `a_sat` | **SHOWPIECE.** The satellite close up, the Earth below; the camera moves in to the cutaway window where the atomic clock glows. |
| 14 | SPACE · `a_sat` | **SHOWPIECE.** The satellite sends rings of signal toward the Earth; two words ride with the rings, one line after the other. |
| 15 | TABLE · `a_fix` | **SHOWPIECE.** The model city block: the receiver marker at a street corner, four satellites on rods above; a pulse runs down each thread and arrives at a slightly different time (a tiny stopwatch at each); the four range rings cross at the corner. Slow orbit. |
| 16 | BENCH · `a_ruler` | The one-foot steel ruler on the bench; a pulse of light crosses it; the small counter reads 0.000000001 s. |
| 17 | TABLE · `a_fix` | **SHOWPIECE.** The city model again: one satellite's stopwatch is nudged, its ring grows and the crossing point slides off the street. |
| 18 | SPACE · `a_sat2` | The satellite turning slowly, seen from the far side with North America below. Beat: down on the Earth the dish in Colorado lights up and the beam reaches the satellite. |
| 19 | STATION · `b_wall` | The control room's wall display: the world map with tracking stations as dots, the predicted orbit curve, the clock-drift line (TRACK, PREDICT); then the camera comes down to a monitor where the upload table assembles (UPLOAD). One move. |
| 20 | BENCH · `b_dial` | The 24-hour dial: one tick per satellite goes around it once. |
| 21 | SPACE · `b_sheets` | **SHOWPIECE.** Under each satellite hangs a small sheet of paper; a slow drift past the nearest ones. |
| 22 | SPACE into STATION · `b_threads` | **SHOWPIECE.** From orbit: thin threads run from every sheet down to one point in Colorado. (One scene, in SPACE: end looking straight down the threads at the lit dot of the station. If `station.py`'s threads view reads better, use the station at dusk with the threads coming down out of the sky instead; pick one.) |
| 23 | SPACE · `b_time` | The satellite close up; out of its antenna comes a clock dial where a map pin was expected. |
| 24 | OUTDOORS · `b_users` | A cell tower with its cabinet and GPS puck, close (CELL TOWERS). Beats: a whip along to the substation yard behind it (POWER COMPANIES), then to a ticker board standing as a sign at the yard's edge is NOT wanted: instead keep one scene, `towers.py` ROW, and bring in the other two as the storyboard's words only, each lit on its beat. |
| 25 | TABLE · `b_pin` | The map pin shrinks toward the corner; the brass clock grows to fill the plinth. |

## Chapter 3: Day 0: the upload nobody caught (shots 26–47, frames 3796–6429)

Part `ch03_a`: shots 26–36. Part `ch03_b`: shots 37–47.

| Shot | Set · scene | What we see |
|---|---|---|
| 26 | STATION · `a_dusk` | The station at dusk, wide, 1.8 s. Day bar big across the frame: day 0, Monday. |
| 27 | SPACE · `a_old` | One old, weathered satellite; a paper RETIRED tag swings on it and its signal rings stop. |
| 28 | TABLE · `a_line` | **SHOWPIECE.** The upload line: one row of the list is struck out; the GROUND SOFTWARE box jolts; the next cards come out amber and ride to the dish. |
| 29 | BENCH · `a_chart` | The strip-chart recorder: the line starts on zero and curves slowly upward past the dashed limit. |
| 30 | SPACE · `a_uploads` | The dish beams to one satellite (it turns amber), then the next, then the next. |
| 31 | DESK · `a_real16` | The gold REAL card: January 2016. |
| 32 | SPACE · `a_old` | The old satellite close up, weathered; its signal fades out. |
| 33 | TABLE · `a_line` | **SHOWPIECE.** The upload line again from another side, the software box's lamp flagging, the amber card on the belt; the quote on a paper tag in front of it. |
| 34 | SPACE · `a_fifteen` | The ring of 31 satellites; 15 turn amber one by one. |
| 35 | BENCH · `a_counter` | The time-interval counter: 13, the plate MICROSECONDS. Beat: the display changes to 0.000013 and the plate to SECONDS. |
| 36 | BENCH · `a_meeting` | **SHOWPIECE.** The meeting room: the wall clock whose second hand barely moves, the empty table, the coffee cups. On "email" one envelope lands on the table. |
| 37 | DESK · `b_tape` | The steel tape measure: the tiny green first segment (the promise). Beat: the camera pulls back and back along the red tape running far past it. |
| 38 | STATION · `b_room` | The control room: empty chairs, green screens; one desk phone starts to blink. |
| 39 | DESK · `b_review` | The report page; one sentence is highlighted. |
| 40 | TABLE · `b_pinclock` | The pin and the clock on their plinths: the pin's lamp green, the clock's amber. Beat: they swap: the pin's lamp turns amber and the pin starts to slide. |
| 41 | DESK · `b_real14` | The gold REAL card: April 2014. |
| 42 | SPACE · `b_other` | **SHOWPIECE.** The other constellation: 24 satellites on three rings. |
| 43 | SPACE · `b_other` | **SHOWPIECE.** Every satellite turns amber in the same instant. |
| 44 | SPACE · `b_other` | **SHOWPIECE.** Each satellite grows a ghost copy displaced along its orbit, with a dashed measure line. Shots 42–44: one move. |
| 45 | SPACE · `b_other` | The ring returns to white (1.9 s). |
| 46 | DESK · `b_statement` | The blank press statement with its empty signature line. |
| 47 | DESK · `b_slide` | The printed briefing slide with its one line. |

## Chapter 4: Day 1: GPS is switched off (shots 48–73, frames 6430–9731)

Part `ch04_a`: shots 48–56. Part `ch04_b`: shots 57–65. Part `ch04_c`: shots 66–73.

| Shot | Set · scene | What we see |
|---|---|---|
| 48 | BENCH · `a_chart` | The chart recorder: the curve crosses the dashed limit and keeps going. Day bar big in the center for a moment (day 1, Tuesday), then top left. |
| 49 | TABLE · `a_phone` | The phone: the blue dot slides off the road and across the river (1.3 s). |
| 50 | BENCH · `a_three` | Three receivers side by side: the first shows GPS: IGNORED in green. Beats: the second keeps showing a position, unaware; the third freezes, a padlock on its screen. |
| 51 | BENCH · `a_wall` | The wall of 60 receivers; 24 of them freeze. |
| 52 | STATION · `a_alert` | The control room: the wall display amber, phones blinking on every desk. |
| 53 | SPACE · `a_flag` | **SHOWPIECE.** The satellite close up: the small red flag clicks up (UNHEALTHY). |
| 54 | SPACE · `a_flags` | **SHOWPIECE.** The whole constellation: flags go up around the rings, one after another, and each satellite goes dark. |
| 55 | SPACE · `a_flags` | **SHOWPIECE.** The dark constellation, a slow drift; the two lines of words. Shots 54–55: one move. |
| 56 | OUTDOORS · `a_fork` | The fork in the road: one sign pointing confidently one way, one blank. The blank one gets a green check (a crisp flat mark). |
| 57 | TABLE · `b_usa` | The map of the United States: a pin in Colorado (MAIN), a pin in California (BACKUP); the switch arrow flips from one to the other. |
| 58 | TABLE · `b_twin` | **SHOWPIECE.** Two identical upload lines, A and B. B runs: the same jolt, the same amber card. |
| 59 | TABLE · `b_europe` | The map of Europe with the gold REAL card standing on it: November 2018. |
| 60 | BENCH · `b_rack` | **SHOWPIECE.** The equipment rack restarts; its date display spins and settles on 1994. |
| 61 | BENCH · `b_rack` | **SHOWPIECE.** The switch flips to the spare rack; its display also settles on 1994. Shots 60–61: one move. |
| 62 | TABLE · `b_twins` | Two identical cast boxes, ORIGINAL and COPY, with the same crack in the same place. |
| 63 | DESK · `b_week` | The empty week strip with a question mark. |
| 64 | TABLE · `b_blocks` | One short block: the real record. |
| 65 | TABLE · `b_blocks` | Beside it the tall wire outline, A WEEK, and three blocks that stack up to reach it. Shots 64–65: one move. |
| 66 | TABLE · `c_europe` | The map of Europe, the gold REAL card: July 2019. |
| 67 | SPACE · `c_third` | The third constellation (three rings); all of its satellites go gray during an UPGRADE progress bar drawn as crisp graphics. |
| 68 | TABLE · `c_three` | Three numbered blocks drop into a row: 1, 2, 3. |
| 69 | BENCH · `c_switch` | The BACKUP EQUIPMENT switch flips and springs back. |
| 70 | BENCH · `c_progress` | The rack display: the progress bar restarts from zero. |
| 71 | DESK · `c_six` | The week strip: six days fill in gold (1.3 s). |
| 72 | DESK · `c_six` | The strip slides up and the day bar with its eight pips takes its place (all eight lit). |
| 73 | CARD over SPACE · `c_hold` | The dark constellation, calm, a very slow drift, 14 s. (Like and subscribe, then the comment card, are drawn over it; a dark scrim covers the frame.) |

## Chapter 5: Day 1: where am I? (shots 74–99, frames 9732–13294)

Part `ch05_a`: shots 74–81. Part `ch05_b`: shots 82–91. Part `ch05_c`: shots 92–99.

| Shot | Set · scene | What we see |
|---|---|---|
| 74 | TABLE · `a_phone` | **SHOWPIECE.** A dark phone on the table. Beat: it lights up: the blue dot sits exactly on the road. Day bar: day 1. |
| 75 | TABLE · `a_phone` | **SHOWPIECE.** The camera rises: above the phone five small constellations as five colored arcs of beads; five bars on the phone. |
| 76 | TABLE · `a_phone` | **SHOWPIECE.** One arc goes gray; four bars stay; the blue dot's halo widens a little and settles. |
| 77 | TABLE · `a_phone` | The phone and its four lit arcs, a slow push; the words. Shots 74–77: one move. |
| 78 | OUTDOORS · `a_cruise` | **SHOWPIECE.** The airliner cruising above the clouds. |
| 79 | OUTDOORS · `a_beacon` | **SHOWPIECE.** On the ground: the radio beacon hut and the radar dish turning; their signals reach up. |
| 80 | TABLE · `a_denver` | The map of Colorado: a pin on Denver, the shaded circle around it, the small transmitter inside. |
| 81 | BENCH · `a_board` | The split-flap arrivals board: the rows flip to ON TIME. |
| 82 | OUTDOORS · `b_field` | **SHOWPIECE.** The small airfield from above: one runway, the windsock, a few parked planes. |
| 83 | DESK · `b_cards` | Two stacks of approach-chart cards: a tall one (GPS) and a short one (RADIO). Beat: one card slides out in front, marked GPS ONLY (no cut to the airfield). |
| 84 | TABLE · `b_baltic` | The map of the Baltic: the route line from Helsinki to Tartu turns dashed; the calendar APR 29 to JUN 1 stands beside it. |
| 85 | OUTDOORS · `b_approach` | The runway along its approach path; interference ripples cross it and the path breaks up. |
| 86 | OUTDOORS · `b_sun` and `b_cloud` | **SHOWPIECE.** The small airfield in sun: a plane lands. Beat: the same field under low cloud: the plane circles and leaves. (One scene: the cloud deck comes in over the field during the shot, keyed on the beat.) |
| 87 | PORT · `b_sea` | **SHOWPIECE.** The ship at sea; the camera closes on the bridge windows: the radar sweep, the compass, the paper chart. |
| 88 | PORT · `b_port` | **SHOWPIECE.** The terminal, wide and low: cranes working, yard trucks moving. Beat: the camera rises to look down on the yard: every stack has a small position tick, each crane a ring. Day bar: day 1. |
| 89 | PORT · `b_port` | **SHOWPIECE.** Two cranes stop (red lamps), two slow down (amber). |
| 90 | TABLE · `b_ports` | The map of the United States with dots on the biggest container ports; all turn amber. |
| 91 | PORT · `b_port` | **SHOWPIECE.** The position ticks vanish; a clipboard on a stack; the cranes move at half pace. |
| 92 | BENCH · `c_gauge` | The gauge: its needle drops from 100% to 50%. |
| 93 | OUTDOORS · `c_farm` | **SHOWPIECE.** A field from above in spring: bare soil, the tractor drawing perfectly straight rows. |
| 94 | TABLE · `c_corn` | The tall glass cylinder fills with corn kernels to the 58% mark. |
| 95 | OUTDOORS · `c_farm` | **SHOWPIECE.** Two tractors: one keeps its rows straight; the other's rows start to overlap. |
| 96 | DESK · `c_planting` | The planting calendar: the green PLANTING window shrinks as the slow line crawls across it. |
| 97 | BENCH · `c_dispatch` | The dispatch desk with nobody there: the headset, the large wall map with moving vehicle dots. Beat: the call card on the desk screen: CALL CONNECTED, green. |
| 98 | BENCH · `c_dispatch` | On the wall map the caller's circle widens; the vehicle dots fade out one by one. |
| 99 | BENCH · `c_dispatch` | The headset on the desk; the text field: ADDRESS? Shots 97–99: one scene, cuts between views. |

## Chapter 6: Day 2: what time is it? (shots 100–115, frames 13295–15467)

Part `ch06_a`: shots 100–107. Part `ch06_b`: shots 108–115.

| Shot | Set · scene | What we see |
|---|---|---|
| 100 | TABLE · `a_pinclock` | The map pin shrinks away and the clock takes the center. Day bar big in the center for a moment (day 2, Wednesday), then top left. |
| 101 | OUTDOORS · `a_towers` | **SHOWPIECE.** Three cell towers in a row, each with a clock; the three second hands tick in perfect step. |
| 102 | OUTDOORS · `a_towers` | **SHOWPIECE.** Between the towers the transmissions as colored blocks in neat alternating time slots, never overlapping. |
| 103 | OUTDOORS · `a_towers` | **SHOWPIECE.** Close on one tower's cabinet: the cable from the GPS puck to the clock, glowing. |
| 104 | OUTDOORS · `a_towers` | **SHOWPIECE.** The cable goes gray; the clock keeps ticking on its own. |
| 105 | BENCH · `a_two` | **SHOWPIECE.** The heavy lab atomic clock (WEEKS). Beat: the camera moves to the tiny crystal can on its board (ABOUT A DAY), very close. |
| 106 | DESK · `a_cover` | The report cover in plain type. |
| 107 | DESK · `a_days` | The timeline of days 1 to 30: day 1 green. |
| 108 | DESK · `b_days` | From day 2 the strip is amber. Beside the strip two small tower models with a phone model between them; its handoff thread breaks. |
| 109 | DESK · `b_days` | The timeline forks into two branches. Beats: the upper branch ends red at two weeks; the lower stays amber to day 30. |
| 110 | DESK · `b_line` | The report page with one line highlighted. |
| 111 | DESK · `b_real16` | The gold REAL card: January 2016, again. |
| 112 | STATION · `b_netwall` | The phone company's network wall, no people: the map of Britain with site dots; alarm lights come on in hundreds. |
| 113 | BENCH · `b_backup` | A rack with the backup clock module glowing steady green. |
| 114 | TABLE · `b_bars` | Two bars: the short one, UNDER 14 HOURS. Beat: the long one, 4 DAYS, grows beside it. |
| 115 | BENCH · `b_pager` | **SHOWPIECE.** The pager on the nightstand, buzzing, its small screen the only light. |

## Chapter 7: Days 3 and 4: what doesn't break (shots 116–131, frames 15468–17567)

Part `ch07_a`: shots 116–123. Part `ch07_b`: shots 124–131.

| Shot | Set · scene | What we see |
|---|---|---|
| 116 | TABLE · `a_guess` | The two guess models from the opening (power plant, ticker board). Beat: each gets a green check tag. Day bar: day 3. |
| 117 | OUTDOORS · `a_town` | **SHOWPIECE.** The town at night, every window lit, the power line behind (Solar Superstorm's town, no aurora). |
| 118 | DESK · `a_covers` | Two report covers side by side in plain type. |
| 119 | DESK · `a_quote` | The quote card. |
| 120 | BENCH · `a_generator` | The small generator, its rotor spinning in the cutaway housing; the scope shows a smooth sine wave. |
| 121 | BENCH · `a_panel` | The instrument panel: several gauges go dark; the room lights stay on. |
| 122 | OUTDOORS · `a_line` | **SHOWPIECE.** The power line across the hills at night; the FAULT LOCATED pin flickers out; the utility truck drives along the line with its searchlight. |
| 123 | OUTDOORS · `a_town` | **SHOWPIECE.** The lit town again from the hill; far off the truck's light is still moving along the line. |
| 124 | BENCH · `b_ticker` | The ticker wall, numbers flowing, the floor empty. |
| 125 | DESK · `b_slip` | The trade slip gets its time stamp with many decimal places. |
| 126 | BENCH · `b_rackclock` | **SHOWPIECE.** The rack-mount atomic clock slides into the server rack and glows. |
| 127 | DESK · `b_cover` | The report cover again with one line. |
| 128 | DESK · `b_rule` | The rule page: the limit crossed out, a looser one penciled in; the brass bell beside it untouched. |
| 129 | DESK · `b_split` | Left: the letter headed REQUIREMENT with a small clock module on it. Beat: the camera drifts right to the antenna puck with its FREE price tag, and no clock. |
| 130 | PORT · `b_day4` | **SHOWPIECE.** The port on day 4: taller stacks, ships waiting offshore in a line. Day bar: day 4. |
| 131 | BENCH · `b_factory` | **SHOWPIECE.** The factory line: the parts bin runs empty, the arm stops; the wall calendar reads DAY 1. Hold. |

## Chapter 8: Days 5 to 7: the fix, and the tail (shots 132–147, frames 17568–19212)

Part `ch08_a`: shots 132–139. Part `ch08_b`: shots 140–147.

| Shot | Set · scene | What we see |
|---|---|---|
| 132 | STATION · `a_listing` | The control room: one screen shows a single highlighted line in a long listing. Day bar: day 6, Sunday. |
| 133 | STATION · `a_listing` | Close on the listing: one small value changes. Shots 132–133: one move. |
| 134 | SPACE · `a_fix` | The dish sends beam after beam, quickly; satellites turn from dark to white around the rings. |
| 135 | SPACE · `a_fix15` | A ring of 15 satellites turning white, one after another; the mechanical stopwatch is NOT shown (space only). |
| 136 | SPACE · `a_fix` | The last dark satellites turn white. |
| 137 | SPACE · `a_back` | **SHOWPIECE.** The red flags drop all around the rings; the signals resume. Day bar: day 7, Monday. Beat: the day bar across the frame, all eight pips lit. |
| 138 | BENCH · `a_wall` | The wall of receivers: most light up green; the frozen ones stay dark. |
| 139 | BENCH · `a_frozen` | One frozen receiver close up: the padlock, a blinking error code. |
| 140 | BENCH · `b_counter` | **SHOWPIECE.** The mechanical counter, GPS WEEK, at 1023; on the words it rolls to 0000. The gold REAL card beside it. |
| 141 | DESK · `b_circled` | A calendar with the date circled years ahead. |
| 142 | OUTDOORS · `b_city` | **SHOWPIECE.** The city skyline at night; the web of wireless links between the rooftops goes dark. |
| 143 | OUTDOORS · `b_ten` | **SHOWPIECE.** Ten office buildings lose their link lines one by one. |
| 144 | DESK · `b_eleven` | The calendar: April 6 to April 17, eleven days marked. |
| 145 | DESK · `b_review` | The review page with one line highlighted. |
| 146 | OUTDOORS · `b_cabinet` | **SHOWPIECE.** The roadside cabinet, still dark, at dusk; high above, the first satellites as moving points. |
| 147 | OUTDOORS · `b_cabinet` | **SHOWPIECE.** The service van parked by the cabinet; the open laptop on it, the cable plugged in; the cabinet's light turns green. |

## Chapter 9: What a week costs (shots 148–154, frames 19213–20479)

Part `ch09_a`: all seven shots.

| Shot | Set · scene | What we see |
|---|---|---|
| 148 | DESK · `a_invoice` | The blank invoice headed ONE WEEK WITHOUT GPS. |
| 149 | DESK · `a_invoice` | Line 1 fills in. Beat: the second line under it (planting season). |
| 150 | DESK · `a_invoice` | The magnifying glass moves down to the three lines of small print. Beats: each line is read under the glass in turn. |
| 151 | DESK · `a_invoice2` | Line 2, with a small map of Britain printed beside it. Beat: the figure fills in. |
| 152 | TABLE · `a_shares` | Three models: a stretch of road, a container crane, a light bar. |
| 153 | DESK · `a_invoice3` | Line 3, OURS: the amount field in pencil. Beat: BILLIONS, with (A GUESS) beside it. |
| 154 | PORT · `a_dusk` | The port at dusk, ships waiting offshore; the two lines of words; hold, music only. |

## Chapter 10: Five fixes (shots 155–174, frames 20480–22832)

Part `ch10_a`: shots 155–164. Part `ch10_b`: shots 165–174.

| Shot | Set · scene | What we see |
|---|---|---|
| 155 | DESK · `a_fixes` | The checklist card THE FIXES with five empty boxes. |
| 156 | TABLE · `a_check` | **SHOWPIECE.** The upload line with a new CHECK gate between the box and the dish. |
| 157 | DESK · `a_recommend` | The report page with the recommendation highlighted. |
| 158 | TABLE · `a_check` | **SHOWPIECE.** The CHECK gate catches an amber card and holds it; a good one passes. |
| 159 | STATION · `a_old` | The control room with visibly old equipment: beige cabinets, a tape reel. |
| 160 | DESK · `a_binder` | The binder REPLACEMENT GROUND SYSTEM gets its CANCELED stamp in the narration pause; the cost counter stops. |
| 161 | BENCH · `a_four` | A receiver with four antenna inputs. |
| 162 | TABLE · `a_pins` | Four position pins on the city model: three agree, one sits far away and is crossed out (an X in two strokes). |
| 163 | TABLE · `a_five` | The phone with five bars. Beat: the camera drifts to a small equipment cabinet model beside it with one bar. |
| 164 | BENCH · `a_swap` | In the open cabinet tray the cheap crystal board is swapped for the better clock module. |
| 165 | TABLE · `b_bar` | The bar grows from 1 DAY to 1 MONTH. |
| 166 | OUTDOORS · `b_mast` | **SHOWPIECE.** The tall guyed radio mast at dawn; rings of long waves spread out over the land. |
| 167 | TABLE · `b_chain` | The map of the United States with the chain of mast models along the coasts and across the interior, their lamps lit. |
| 168 | TABLE · `b_chain` | The masts' lamps switch off one by one. |
| 169 | DESK · `b_law` | The law page with its two-year deadline bar. |
| 170 | DESK · `b_law` | Close on the page's first line: the six words are highlighted one by one. |
| 171 | OUTDOORS · `b_stakes` | **SHOWPIECE.** The empty field with survey stakes: nothing built. |
| 172 | TABLE · `b_britain` | The map of Britain with a mast model and the figure. |
| 173 | OUTDOORS · `b_hut` | The radio beacon hut. |
| 174 | OUTDOORS · `b_tartu` | The runway with a small beacon mast now beside it and a clean approach path; a plane comes down it. Beat: the calendar's words (ABOUT A MONTH). |

## Chapter 11: The same week, with the fixes (shots 175–184, frames 22833–24049)

Part `ch11_a`: all ten shots.

| Shot | Set · scene | What we see |
|---|---|---|
| 175 | DESK · `a_ticked` | The checklist THE FIXES with all five rows ticked. Day bar rewinds to day 0 with the REPLAY tag. |
| 176 | STATION · `a_dusk` | The station at dusk, as in the opening. Beat: the dish stays dark: nothing is sent (the upload line is not shown here). |
| 177 | TABLE · `a_check` | The CHECK gate holds the amber card; the lamp flashes; the model dish stays dark. Beat: the pager on its side of the table buzzes once (a small pager model beside the machine, no cut). |
| 178 | SPACE · `a_slip` | The constellation: the satellites turn amber. |
| 179 | TABLE · `a_pins` | The four pins: three agree, the GPS one is crossed out. |
| 180 | OUTDOORS · `a_towers` | The three towers ticking in step, long waves from the ground mast reaching them. |
| 181 | OUTDOORS · `a_cruise` | The airliner above the clouds. Beat: the words change (THE PORTS NEVER NOTICE); no cut to the port. |
| 182 | SPACE · `a_back` | The satellites turn white again. Day bar: day 3 only. |
| 183 | TABLE · `a_coffee` | The phone on the table, the blue dot steady, a coffee cup beside it. |
| 184 | SPACE · `a_calm` | The calm ring of satellites; one line of words. |

## Chapter 12: Thanks for watching (shots 185–189, frames 24050–25320)

Part `ch12_a`: all five shots.

| Shot | Set · scene | What we see |
|---|---|---|
| 185 | SPACE · `a_calm` | **SHOWPIECE.** The constellation, calm, slowly turning, all white. |
| 186 | TABLE · `a_threads` | **SHOWPIECE.** The row of everyday models (phone, tower, tractor, crane, airplane, light bar), each with a thin thread up to one satellite model above the table. A slow rise along the threads. |
| 187 | CARD over SPACE · `a_end` | The Earth and its ring, calm. (Like and subscribe is drawn over it; a dark scrim covers the frame.) |
| 188 | CARD over SPACE · `a_end` | The same, going on. (The comment card is drawn over it.) |
| 189 | CARD over SPACE · `a_end` | The Earth and its ring, the Earth to the left; about 20 s, a very slow drift. (The end card's lettering stands on the right, upper half, then the end-screen space.) Shots 187–189: one move. |
