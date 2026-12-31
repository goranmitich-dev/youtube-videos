# Titan photoreal remake: 3D storyboard

The working shot list for the remake. Shot numbers, cut times, narration and the on-screen words are those of the approved `storyboard-v2.md` and `public/titan/timeline.json`; nothing there changes. This file says where each shot plays and what is seen. **SHOWPIECE** marks the shots of the 16 showpiece sequences in `remake-plan.md`.

Sets: **LAB** (`blender/titan/lab.py`, `hull.py`), **DESK** (`blender/newglenn/desk.py`, Titan's papers in `blender/titan/papers.py`), **TABLE** (`blender/newglenn/table.py`, Titan's models in `blender/titan/tank.py`), **SEA** (`blender/titan/sea.py`, `sub.py`; includes the parking lot), **CARD** (2D, drawn in Remotion over the 3D picture; the Blender frames under it continue the scene named).

Rules for every shot:
- The words in "Text" columns of `storyboard-v2.md` are used exactly. In the LAB and at SEA they are crisp mid-air labels (`seq.labels`, warm white; `edge=0.05` over bright or busy backgrounds). At the DESK and on the TABLE they are printed on a paper prop or tag where one fits, otherwise crisp labels in dark ink. Labels and action stay in the top two-thirds; the captions own the bottom fifth.
- No people or body parts, no names of people, no logos, no wreckage or debris, nothing imploding or breaking apart. A lost vessel is a thin outline of itself that holds still. Words and paperwork may be dry; the last dive is plain and quiet.
- Every shot has a slow camera move (push, drift or orbit), except the holds marked "still".
- Shots listed together as one scene with "one move" share one camera that does not cut.

## Chapter 1: A bang on the way up (shots 1–10, frames 0–1109)

| Shot | Set · scene | What we see |
|---|---|---|
| 1 | SEA · `sea_up` | **SHOWPIECE.** Underwater, dark blue-black. Titan large in frame, seen from below, nose up, climbing toward a soft patch of surface light. Far below, the Titanic's bow as a dim silhouette, sinking away as the sub rises. Label types on in two lines. |
| 2 | TABLE · `tank_bang` | The water column. The small sub climbs its line in the upper part; on "bang" one thin plain ring of light opens once around it and fades. |
| 3 | LAB · `lab_sensors` | The bare pressure hull, slow orbit; the sensors light up one after another along it. |
| 4 | DESK · `desk_plot` | A data printout: two pen traces draw in together (strain, sound); on "jumped" the strain trace steps up and a burst of marks appears on the other. Shapes only, no values. |
| 5 | DESK · `desk_plot` | The same printout on the desk, wider. Beat: the quote card slides over it, word for word, with its source line. No name. |
| 6 | TABLE · `tank_bang` | The column again, wider. A second line starts down from the ship model. Beat: the small sub goes down toward the same wreck. |
| 7 | TABLE · `tank_bang` | The small sub fades to a thin outline partway down and the picture holds (still). Beat: one line of text, nothing moves. |
| 8 | SEA · `sea_blue` | **SHOWPIECE.** Titan, whole, hanging still in blue water, side-on, light shafts from above. Slow push in. Beat: second label. |
| 9 | DESK · `desk_years` | Documents drop onto a paper timeline strip from the newest back to the oldest: 2022, 2020, 2019, 2018, 2016. Beat: each shows its kind: report, letter, data file. |
| 10 | CARD over SEA · `sea_title` | Dark water, the camera drifting slowly down; nothing in it. (The parchment title card is drawn over it in Remotion.) |

## Chapter 2: Two and a half miles of water (shots 11–21, frames 1110–2581)

| Shot | Set · scene | What we see |
|---|---|---|
| 11 | SEA · `sea_descent` | **SHOWPIECE.** The camera sinks from just under the sunlit surface through blue into black, depth marks passing (small scale numbers every 1,000 m), and settles on the Titanic's bow in the dark as the label arrives. Beat: "NEARLY 2½ MILES". |
| 12 | TABLE · `tab_press` | A dial pressure gauge; the needle climbs to about 5,500 psi. Small arrows close on a one-inch steel cube from all sides. |
| 13 | TABLE · `tab_press` | The one-inch cube with a tall stack of calibrated weights settling onto it. |
| 14 | TABLE · `tab_truck` | A thumbnail-size pad; a model pickup truck is lowered onto it and rests there. |
| 15 | LAB · `lab_vessel` | **SHOWPIECE**, one move with 16. Slow orbit of the assembled pressure hull on its cradles. |
| 16 | LAB · `lab_vessel` | The move goes on; the wall turns clear and shows five empty seats inside. Pressure arrows close on the outside. |
| 17 | LAB · `lab_sphere` | **SHOWPIECE.** A titanium sphere with one small window on a stand, turning slowly. |
| 18 | LAB · `lab_sphere` | Arrows land evenly all around the sphere. Beat: a bench monitor draws a metal's stress–strain curve; the line bends over long before it ends and the bend is ringed. |
| 19 | TABLE · `tab_nine` | Nine small generic deep-sea sub models in a row, each with a depth tag. |
| 20 | TABLE · `tab_nine` | Each of the nine gets a stamped tag: CLASSED or MILITARY STANDARD. |
| 21 | TABLE · `tab_nine` | An empty-seat token under each of the nine: all zero. |

## Chapter 3: Why carbon fiber? (shots 22–33, frames 2582–4380)

| Shot | Set · scene | What we see |
|---|---|---|
| 22 | DESK · `desk_company` | The company card (plain type, no logo). Beat: the requirements list ticks in, three lines. |
| 23 | LAB · `lab_tube` | A dark carbon fiber tube turning on a turntable. |
| 24 | DESK · `desk_quote24` | A quote card with its source line. |
| 25 | LAB · `lab_pull` | A bundle of carbon fibers held in the two grips of a small test frame and pulled; a load bar on its readout fills. Beat: the pull grows, the fibers hold. |
| 26 | TABLE · `tab_race` | A model race car and a fishing rod on a stand. |
| 27 | LAB · `lab_slice` | **SHOWPIECE** (the approved pilot). A slice of the five-layer wall on its cradle; arrows squeeze it; a glowing line opens between two layers and the inner layers bow inward. |
| 28 | LAB · `lab_build` | **SHOWPIECE** (pilot), one move through 30. The bare cylinder; a titanium ring slides onto each end; a glue line glows at each joint. |
| 29 | LAB · `lab_build` | A titanium dome closes on each ring; 18 bolts land around the front one. Beat: the camera comes around to the front dome and its window (dark glass). |
| 30 | LAB · `lab_build` | Push in on the inspection tag tied to the window ring: WINDOW, CERTIFIED TO, 1,000 m. |
| 31 | TABLE · `tank_window` | The water column: a brass marker with a tag at 1,000 m; the camera travels down the rule to the Titanic's bow at 3,840 m; a bracket spans the gap. |
| 32 | DESK · `desk_goal` | The design-goal card; three lines tick in. |
| 33 | DESK · `desk_goal` | The SAFETY FACTOR 2.25 line is ringed in pen; a small tag with the same words is pinned at the corner of the desk. |

## Chapter 4: The first hull, and the first warnings (shots 34–49, frames 4381–6816)

| Shot | Set · scene | What we see |
|---|---|---|
| 34 | LAB · `lab_chamber` | **SHOWPIECE.** A steel pressure-test chamber cut open, the one-third scale model inside. The big dial climbs and stops at about 4,200 m; the model turns to a red outline. No burst, no debris. |
| 35 | LAB · `lab_gap` | Close on the wall slice: a gap between two layers, labeled. |
| 36 | DESK · `desk_inspect` | A job-title badge with a blank photo box (no face): DIRECTOR OF MARINE OPERATIONS, beside an inspection clipboard for hull No. 1. |
| 37 | DESK · `desk_inspect` | The inspection report; the quote highlights. |
| 38 | DESK · `desk_fired` | A January 2018 calendar: the 19th marked (meeting), then the 23rd; the badge slides off the desk. |
| 39 | LAB · `lab_swiss` | **SHOWPIECE.** A slow close pass across the cut-off end of the cylinder: holes between the layers. A quote tag. |
| 40 | DESK · `desk_letter` | A letter; rows of signature lines fill in (scribbles, no names). |
| 41 | DESK · `desk_letter` | Closer; the letter's key line highlights. |
| 42 | DESK · `desk_class` | A rule book with a price tag on a string and an empty checkbox card; two quote tags. |
| 43 | SEA · `sea_tropic` | Hull No. 1's sub lowered into calm tropical water on its platform. Beat: "49 DIVES". |
| 44 | LAB · `lab_crack` | The hull; small pulses of light at points along the cylinder, like ticks of sound. |
| 45 | LAB · `lab_crack` | A thin hairline on the cylinder; a magnifier on a stand swings over it. |
| 46 | DESK · `desk_done` | The badge DIRECTOR OF ENGINEERING; a quote tag: "DONE". |
| 47 | DESK · `desk_done` | A sign-off form with an empty signature line. Beat: the badge slides off the desk. |
| 48 | DESK · `desk_cancel` | A 2019 trip calendar page stamped CANCELED; a hull No. 1 record card stamped SCRAPPED. |
| 49 | DESK · `desk_cancel` | A green check on a card in pen, then a small "×1" beside it on "Once." |

## Chapter 5: The second hull (shots 50–64, frames 6817–9022)

| Shot | Set · scene | What we see |
|---|---|---|
| 50 | LAB · `lab_prepreg` | A roll of carbon fiber tape with the resin already in it, unspooling on its stand. |
| 51 | TABLE · `tab_models` | Two small model hulls side by side, tagged MODEL 1 and MODEL 2. |
| 52 | TABLE · `tank_models` | The water column: model 1's marker stops at 2,800 m; wrinkle lines on its tag card. |
| 53 | TABLE · `tank_models` | Model 2's marker stops at 2,500 m with a small STOP sign. Beat: both markers against the Titanic's bow far below at 3,840 m. |
| 54 | DESK · `desk_method` | A method card flips over. |
| 55 | LAB · `lab_layers` | **SHOWPIECE**, one move with 57 and 58. The cylinder built up as five nested shells: each glows warm as it cures, a glue film, then the next. |
| 56 | DESK · `desk_keyfact` | A card. |
| 57 | LAB · `lab_layers` | Beside the full-size shells, an empty stand with the thin outline of a scale model that was never built. |
| 58 | LAB · `lab_layers` | The five-layer cylinder gets its rings and domes. |
| 59 | TABLE · `tank_test` | The water column, bottom: a test marker at 4,200 m, just below the Titanic's bow at 3,840 m. Beat: a small bracket between the two. |
| 60 | TABLE · `tank_test` | Below 4,200 m the rule is blank; a question-mark tag. |
| 61 | TABLE · `tab_life` | A dive-life dial with no scale and a question-mark card. |
| 62 | DESK · `desk_factor` | The pinned SAFETY FACTOR 2.25 tag is brought back from the corner of the desk. |
| 63 | DESK · `desk_factor` | Two paper bars: 2.25, and much shorter, about 1.1 (tested 4,200 m · needed 3,840 m). |
| 64 | CARD over DESK · `desk_factor` | The bars hold for 20 frames while the sentence ends; the cards are drawn over the rest in Remotion. |

## Chapter 6: Passengers, renamed (shots 65–78, frames 9023–11063)

All DESK.

| Shot | Scene | What we see |
|---|---|---|
| 65 | `desk_law` | A rule card: a small sub token and one ticket, an equals sign, SMALL PASSENGER VESSEL. |
| 66 | `desk_law` | A generic inspection clipboard and a rule book (no seal, no logo). |
| 67 | `desk_reg` | The registration checklist; the first box stays empty. |
| 68 | `desk_reg` | The next two boxes stay empty. |
| 69 | `desk_web` | A plain web-page printout; the product line is struck and retyped. Beat: a card file of categories; there is no EXPERIMENTAL tab. |
| 70 | `desk_web` | Two rule books side by side; a rubber stamp marked EXPERIMENTAL fades to a dashed outline. |
| 71 | `desk_seats` | Five empty seat tokens; the label PASSENGER is struck through. Beat: a new label drops onto them. |
| 72 | `desk_seats` | A task list card. |
| 73 | `desk_tech` | The badge OPERATIONS TECHNICIAN; a quote sheet. |
| 74 | `desk_ntsb` | The NTSB report cover (plain type: NTSB · MIR-25-36). |
| 75 | `desk_ntsb` | A quote from the report, highlighted. |
| 76 | `desk_1993` | A dusty rule book slides in. |
| 77 | `desk_1993` | Its cover date. |
| 78 | `desk_1993` | A paper timeline strip: July 1993 guidance, December 1993 the law changes, then a long empty stretch to 2023. |

## Chapter 7: A safety system, read the wrong way (shots 79–92, frames 11064–12939)

| Shot | Set · scene | What we see |
|---|---|---|
| 79 | LAB · `lab_monitor` | **SHOWPIECE**, one move through 84. The hull; sensors light along the cylinder. |
| 80 | LAB · `lab_monitor` | The wall turns clear: 8 acoustic sensors and 16 strain gauges, thin cables running to the monitoring rack; the camera travels along the hull toward the rack. |
| 81 | LAB · `lab_monitor` | At the rack: a hit counter passes 30 and the signal light goes yellow. Beat: it passes 50; red; ABORT. |
| 82 | LAB · `lab_monitor` | The counter snaps back to 0. |
| 83 | LAB · `lab_monitor` | Small pulses on the hull, but the counter stays at 0. |
| 84 | LAB · `lab_monitor` | Eight channel meters on the rack; three sit flat and gray. |
| 85 | DESK · `desk_subtle` | A card. |
| 86 | LAB · `lab_plots` | An instrument bench monitor: strain against TIME, several dives as humps of different lengths. |
| 87 | LAB · `lab_plots` | The axis label changes from TIME to DEPTH. |
| 88 | LAB · `lab_plots` | Two monitors: time plots that cannot be laid over one another. Beat: depth plots stack into one straight line; one departs from it. |
| 89 | SEA · `sea_ship` | A gray sea; the support ship with the launch platform at its stern ramp. |
| 90 | LAB · `lab_bolts` | **SHOWPIECE.** The front dome close: 18 bolt holes, only 4 filled. |
| 91 | SEA · `sea_ramp` | **SHOWPIECE.** The ship's stern ramp: the platform bumps the deck; the dome slides down the ramp and stops. Only the dome is shown, nobody on deck. Beat: "NOBODY WAS HURT". |
| 92 | LAB · `lab_bolts` | The dome with all 18 bolts landing in place. |

## Chapter 8: Dive 80: a loud bang (shots 93–103, frames 12940–14421)

| Shot | Set · scene | What we see |
|---|---|---|
| 93 | TABLE · `tank_dives` | The water column with thirteen thin dive tracks reaching the Titanic's bow. |
| 94 | TABLE · `tank_dives` | Dive 80's track: the small sub down at the wreck, then starting back up; a date tag. |
| 95 | TABLE · `tank_dives` | It climbs toward the surface; near the top, on "heard", one thin plain ring of light (no sound). |
| 96 | LAB · `lab_cradle` | The hull sitting in its steel cradles; a small arrow suggests a slight shift. |
| 97 | DESK · `desk_data80` | The data printout on the desk; the quote card over it. |
| 98 | TABLE · `tank_more` | Three more dive tracks: 81, 82, 83. Beat: a small signal light beside the column stays green. |
| 99 | DESK · `desk_replot` | An NTSB report page; the same data plotted again, axis DEPTH. |
| 100 | LAB · `lab_line` | The bench monitor: dives up to 80 lie on one straight line (shapes only). |
| 101 | LAB · `lab_line` | Dives 81–83 drawn in gold: bent near the surface, at the start of the descent. |
| 102 | LAB · `lab_into` | **SHOWPIECE.** The camera pushes into the hull wall as a thin gap opens between two layers near one end. |
| 103 | DESK · `desk_files` | A file folder labeled 2022 with the plot inside. Beat: the time plot and the depth plot side by side; the time plot is labeled. |

## Chapter 9: A winter outside (shots 104–111, frames 14422–15711)

| Shot | Set · scene | What we see |
|---|---|---|
| 104 | SEA (lot) · `lot_winter` | **SHOWPIECE.** A plain parking lot, gray sky, a few parked cars and two shipping containers; Titan uncovered on its steel frame. Beat: snow begins to fall and settle on it. |
| 105 | LAB · `lab_ice` | **SHOWPIECE.** Very close on the wall sample: a drop of water in a gap between layers turns to ice, frost spreads, the gap widens. A small IF tag. Beat: "NOBODY CHECKED". |
| 106 | TABLE · `tab_transport` | Two small models side by side: the sub on the ship's deck (2021–22), and on a platform behind the ship (2023). |
| 107 | SEA · `sea_tow` | **SHOWPIECE.** Titan on its platform towed behind the ship on a long line through a choppy gray sea; the camera low over the water. |
| 108 | TABLE · `tab_chart` | A paper chart of the North Atlantic: thread tracks back and forth between St. John's and the dive site. Beat: three words. |
| 109 | DESK · `desk_study` | An empty study folder. |
| 110 | TABLE · `tank_2023` | The top of the water column: four 2023 dive tracks that barely leave the surface. |
| 111 | TABLE · `tank_2023` | A calendar strip from July 2022 to June 2023 beside the column; a fifth track as a dashed line down to the Titanic's bow. |

## Chapter 10: The last dive (shots 112–124, frames 15712–17563)

Kept plain. No sound effects from shot 115 on (music only), as approved.

| Shot | Set · scene | What we see |
|---|---|---|
| 112 | SEA · `sea_morning` | A calm gray sea at first light; the ship far off with the platform. Beat: second label. |
| 113 | TABLE · `tank_last` | The water column: the small sub leaves the surface and starts down. |
| 114 | TABLE · `tank_last` | It passes a marker; a paper message slip rises along the line to the ship. Beat: a tag: a normal step. |
| 115 | TABLE · `tank_last` | The line is empty; the small sub fades to a thin outline at that depth and the picture holds (still). Nothing of the failure is shown. |
| 116 | DESK · `desk_comms` | A communications log sheet with a question mark in pen. Beat: earlier dropouts listed on it. |
| 117 | DESK · `desk_comms` | The plan card: no contact for 1 hour → come up. |
| 118 | DESK · `desk_clock` | A desk clock runs to 3:00 p.m.; a line on the log stays empty. |
| 119 | DESK · `desk_clock` | The clock at 6:55 p.m.; two call slips. |
| 120 | DESK · `desk_standby` | An empty tray labeled for a rescue vehicle on standby. |
| 121 | DESK · `desk_standby` | A guidance sheet; the line highlights (paraphrased, and marked so). |
| 122 | TABLE · `tab_search` | The chart of the North Atlantic: ship and aircraft tokens slide in from several directions over the days (no flags). |
| 123 | TABLE · `tab_floor` | A small sea-floor chart: the Titanic's bow outline and a single pin a short distance from it. Nothing else is drawn. |
| 124 | SEA · `sea_dark` | Dark still water; one line of text comes up and holds, through the 2 s pause. |

## Chapter 11: What the hull showed (shots 125–134, frames 17564–18963)

| Shot | Set · scene | What we see |
|---|---|---|
| 125 | DESK · `desk_trays` | The NTSB report cover opens beside two labeled trays: a plain clean block of layered wall material, and ring-shaped manufacturing offcuts. |
| 126 | LAB · `lab_sample` | **SHOWPIECE**, one unbroken close move through 131 along a clean machined sample of the hull wall on the bench: bubbles (voids) along a glue line. |
| 127 | LAB · `lab_sample` | Tiny pores inside a layer; a caliper shows the layer thicker than drawn. |
| 128 | LAB · `lab_sample` | The too-thick wall against a ring's channel; its outside trimmed to fit. |
| 129 | LAB · `lab_sample` | Wavy fibers in a layer. Beat: a patch ground flat, cut fiber ends showing. |
| 130 | LAB · `lab_sample` | The five layers: two glue joints open, glowing faintly. |
| 131 | LAB · `lab_sample` | Close on one joint: rub marks along both faces. Beat: a tag. |
| 132 | DESK · `desk_cause` | The report's probable cause; the quote highlights; source line NTSB MIR-25-36. |
| 133 | DESK · `desk_cause` | Two empty fields under it. |
| 134 | LAB · `lab_buckle` | The wall slice: the separated inner layers bow inward, slowly, and stop there. |

## Chapter 12: The experimental syndrome (shots 135–148, frames 18964–20382)

All DESK.

| Shot | Scene | What we see |
|---|---|---|
| 135 | `desk_diag` | The clipboard form: the DIAGNOSIS field. Beat: it fills in. Beat: four numbered blanks. |
| 136 | `desk_diag` | Symptom card 1. |
| 137 | `desk_labels` | Two label stickers are pressed on: EXPERIMENTAL, then MISSION SPECIALIST. |
| 138 | `desk_labels` | The stickers on a small hull model in a glass of water; small arrows press on it regardless. |
| 139 | `desk_two` | Symptom card 2. |
| 140 | `desk_two` | A flow sheet: failed models → new method → an arrow that skips the TEST box and goes to FULL SIZE. |
| 141 | `desk_three` | Symptom card 3. |
| 142 | `desk_three` | A plot printout beside an empty frame card: WHAT FAILING LOOKS LIKE. |
| 143 | `desk_four` | Symptom card 4. |
| 144 | `desk_four` | Three job-title badges appear and slide off the desk, one per word. |
| 145 | `desk_under` | The four cards stacked; one line under them. |
| 146 | `desk_under` | The quote card, large. |
| 147 | `desk_under` | The quote is stamped in ink: NOT A TEST PLAN (the stamp lands in the pause; the sound is the existing ink-stamp). |
| 148 | `desk_plan` | A test-plan flow card: model → test to failure → limits → then five empty seat tokens, last. |

## Chapter 13: Thanks for watching (shots 149–152, frames 20383–21509)

| Shot | Set · scene | What we see |
|---|---|---|
| 149 | SEA · `sea_dusk` | **SHOWPIECE.** A calm sea at dusk, an empty horizon. The memorial lines come up one at a time and hold: TITAN · JUNE 18, 2023 · IN MEMORY OF THE FIVE PEOPLE ON BOARD. |
| 150 | CARD over SEA · `sea_dusk` | The sea goes on (the like-and-subscribe card is drawn over it in Remotion). |
| 151 | CARD over SEA · `sea_dusk` | The sea goes on (the comment card is drawn over it). |
| 152 | SEA · `sea_dusk` | The same sea, darker; THANKS FOR WATCHING comes up, holds about 3 s and fades; then 20 s of quiet end-screen space. |
