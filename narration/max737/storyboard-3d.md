# 737 MAX photoreal remake: 3D storyboard, shot by shot

Written 2027-01-01. The narration, on-screen words and cuts of every shot are in `storyboard-v3.md` (the approved `storyboard-v2.md` plus the two comment-card holds) and in `public/max737/timeline.json`. This file says, for every shot, which set it plays on, which scene it belongs to and what is seen. Old 2D frames: `out/max737/r3d/old/shot_NNN.jpg` (beats `_b1`, `_b2`).

## Rules for every shot

- **Sets and modules** (all in `blender/max737/` unless a folder is named): AIRCRAFT = `jet.py` (the airliner), `vane.py` (the angle-of-attack vane and the nose), `sky.py` (dawn sea, above cloud, high sky). AIRPORT = `airport.py`. HANGAR = New Glenn's lab room with `nacelle.py` (engines and wing rig), `trimsys.py` (tail cutaway, tail rig with protractor), `vane.py` (fixture, parts box). DECK = `flightdeck.py` (the mock-up). BENCH = `maxbench.py` (recorder, gauges, needles, plotter). TABLE = New Glenn's `table.py` with `maxtable.py`, `maxbits.py`, `maxmaps.py`. DESK = New Glenn's `desk.py` with `maxpapers.py` (chapters 1–6) and `maxdocs.py` (chapters 7–11). Words: `words.py`.
- **No people, no body parts** (empty seats, no hands: a switch flips, a wheel turns, a stamp comes down on its own handle). No logos, no company or agency marks; liveries are generic. Airline and maker names appear only as the timeline's words.
- **The two accident flights are never shown as an airplane.** No aircraft in trouble, no view out of a cockpit, no dive, no impact, no wreckage, nothing falling. They are told on the BENCH, the DECK mock-up and the map table. The flight line on a map stops and turns dashed; nothing marks a crash site.
- **Colors with a meaning, everywhere:** red = the software, MCAS, nose down, the bad sensor. Gold = the pilots, nose up, and the vane when it is singled out. Green = true or fixed. Amber = the AOA DISAGREE message on the display. Take them from `words.py` (`RED`, `GOLD`, `GREEN`, `AMBER`, and the paint versions for bright rooms), never your own.
- **Words:** exactly the timeline's strings through `words.say(...)`. A leading date or time is the gold tag; a lone number leads its line. Dark sets and sky: warm white (with `edge` over sky or cloud). TABLE and DESK: printed on the prop where one fits, else ink. Capitals at least 4.5% of the frame height. Top two-thirds only; the bottom fifth is the captions'.
- **Cards** (2D, drawn later in Remotion; nothing is built): shot 11 (title: lettering across the middle; the picture is the dawn sky with the airliner small and LOW in the frame), shot 56 (dark scrim over the whole frame, 13 s: anything calm), shots 87 and 108 (a plain navy card covers everything), shot 148 (dark scrim), shot 149 (end card: lettering in the lower middle over the horizon; the calm dawn sea, empty, for 30 s). Mark them with `seq.hold`.
- **SHOWPIECE** rows get the most care: a real camera move, depth of field, motion with a reason. "One move" = the shots share one camera that does not cut.

## Chapter 1: A sensor the size of your hand (part a: shots 1–11)

| # | Set | Scene | What is seen |
|---|---|---|---|
| 1 | AIRCRAFT | a_vane | SHOWPIECE, one move with 2. The left vane close up in flight: a gold fin on its round screwed-down mount, fuselage skin, sky and sea below. A dashed hand outline (flat mark, not a hand) draws beside it on "hand". |
| 2 | AIRCRAFT | a_vane | The camera pulls straight back until the whole nose and cockpit windows are in frame, seen from the plane's left; a gold ring stays on the vane. Beat: thin airflow lines stream past, tilt to come from below, the vane turns with them. |
| 3 | AIRCRAFT | a_climb | SHOWPIECE. The white MAX climbing over a calm sea at dawn, side-on, flying left. |
| 4 | BENCH | a_needles | Two needles from one pivot on a brass dial without numbers: the red SENSOR SAYS needle swings up. Beat: a dashed green ACTUAL needle at the true angle, the gap marked 21°. |
| 5 | AIRCRAFT | a_signal | The MAX side-on, nose left, in calm flight: a pulse of light runs from the vane along the fuselage to a small glowing box (the software) and on to the tail; the tail surface tilts on "pushed"; a short curved arrow at the nose points down. The plane itself stays level. |
| 6 | BENCH | a_trace | The chart recorder: one red push already drawn, then the gold correction. Beat: red again; the pattern repeats. |
| 7 | TABLE | a_map | Relief map of the Java Sea: a thin flight line from Jakarta stops and turns dashed. Nothing else. |
| 8 | TABLE | a_map | The camera slides to a second map, Ethiopia: a second line stops and turns dashed. |
| 9 | AIRCRAFT | a_front | SHOWPIECE. The nose from straight ahead on a calm sky: a vane on each side, both ringed in gold, a thin line from each down to a small box. Beat: the plane's left one (right of frame) stays lit, the other goes gray. |
| 10 | DESK | a_form | A generic certification form; an ink stamp comes down on "approved": APPROVED. |
| 11 | CARD | a_title | Title card over the dawn sky, the airliner small and low, flying away. |

## Chapter 2: The race with Airbus (part a: shots 12–22)

| # | Set | Scene | What is seen |
|---|---|---|---|
| 12 | TABLE | a_race | A model of the old 737 on a stand, blue cheatline, no logo. |
| 13 | TABLE | a_race | A second model rolls in beside it (the rival: different nose, tail and wingtips); a NEW ENGINE badge on its stand and a small fuel gauge whose needle drops. |
| 14 | TABLE | a_order | An order book opens; a stack of small jet models slides toward the rival's side. |
| 15 | TABLE | a_doors | Two model doors, A and B. Beat: door A opens on a rolled blueprint and a desk calendar whose pages flip: 10 years. |
| 16 | HANGAR | a_turn | SHOWPIECE. The old 737 turning slowly on a turntable in the bay. Beats: CHOSEN (a stamp mark on a floor placard B); A SECOND REASON. |
| 17 | TABLE | a_caps | A grid of small captain's caps, hundreds, receding out of focus. |
| 18 | TABLE | a_course | A laptop, a short progress bar filling; a SAME TYPE RATING tag. Beat: SHOWPIECE start: the full-motion simulator model (a cab on six legs) beside it, crossed out with a two-stroke X. |
| 19 | TABLE | a_sim | SHOWPIECE. The simulator close, slow orbit: a price tag on a string, a calendar block beside it. |
| 20 | TABLE | a_promise | A brass plaque: three lines stamp on one after another. |
| 21 | DESK | a_contract | A contract page; one clause highlighted: $1 MILLION PER PLANE; source line. |
| 22 | DESK | a_require | A project form, the REQUIREMENT field filled with the promise. Beat: printed arrows fan out from it to blank boxes below. |

## Chapter 3: Bigger engines, same short legs (part a: 23–29; part b: 30–36)

| # | Set | Scene | What is seen |
|---|---|---|---|
| 23 | AIRPORT | a_low | SHOWPIECE. The old 737 on the apron, side view, camera low: the small gap under the engine. Beat: a dimension line under the engine. |
| 24 | TABLE | a_sixties | A small diorama: the 1960s jet with skinny engines at a ramp with airstairs. |
| 25 | HANGAR | a_fans | SHOWPIECE. Two engine fans side by side on stands: old (small) and new (much larger). Beat: the wing rig: the big engine under the old position touches the floor, a red outline where it clips. |
| 26 | HANGAR | a_fans | One move: the engine slides forward and up ahead of the wing. Beat: the clearance dimension turns green. |
| 27 | AIRCRAFT | a_handle | SHOWPIECE, 27–29 one scene. The MAX in flight above cloud, side view; a small question mark over the tail. |
| 28 | AIRCRAFT | a_handle | Flaps up, nose high (an angle arc drawn); small lift arrows appear on the engine housings, ahead of the wing. |
| 29 | AIRCRAFT | a_handle | Close on the arrows, ahead of the wing's center of lift. Beat: a curved arrow at the nose: it keeps coming up. |
| 30 | BENCH | b_plot | A pen plotter draws column force against pull: the required line rises steadily. Beat: the MAX curve flattens and dips at the top, in red. |
| 31 | TABLE | b_fixes | Two fix cards on stands. A: an airframe blueprint, coin stacks, a calendar. Beat: B: a small chip, one coin; B gets the check. |
| 32 | BENCH | b_name | The long name types on letter by letter in mid-air over the dark bench, the plotter behind. Beat: it collapses into four letters: MCAS. |
| 33 | AIRCRAFT | b_mcas | SHOWPIECE. The MAX side view, nose high: the whole horizontal tail turns leading edge up, the nose eases down; a small trim gauge stands in the scene, ticking nose-down. |
| 34 | BENCH | b_plot | The plotter again: the MAX curve now lies on the required line. |
| 35 | AIRCRAFT | b_nose | SHOWPIECE. Push in to the nose; two small vanes, one each side. Beat: the vane close, with its needle readout. |
| 36 | AIRCRAFT | b_top | The nose from above: LEFT VANE and RIGHT VANE. Beat: a wire draws from the left vane only to the MCAS box; the right stays gray. |

## Chapter 4: The fix that grew (part a: 37–46; part b: 47–55)

| # | Set | Scene | What is seen |
|---|---|---|---|
| 37 | HANGAR | a_rig | SHOWPIECE. The tail on its rig with a brass protractor: a small wedge. Beat: the tail steps 0.6°; a HIGH SPEED ONLY plate. |
| 38 | DESK | a_test | A flight-test clipboard, MARCH 2016; LOW SPEED: PROBLEM written in. |
| 39 | HANGAR | a_rig | The rig's version plate flips v1 → v2. Beats: the wedge grows to 2.5°, a LOW SPEED plate joins; the two wedges side by side, ×4. |
| 40 | HANGAR | a_rig | The tail steps again; a small mechanical counter ticks. Beat: and again. |
| 41 | DESK | a_docs | Two documents side by side: DESIGN (v2, the big wedge) and SAFETY ANALYSIS. Beat: the analysis page is still stamped v1. |
| 42 | DESK | a_docs | Close: the analysis shows the small wedge, the design the big one; a red pencil line joins them. |
| 43 | TABLE | a_ladder | The severity ladder: four rungs, MINOR · MAJOR · HAZARDOUS · CATASTROPHIC; a marker sits on MAJOR; a FAULT TREE block below goes gray. |
| 44 | DESK | a_simlist | A simulator test list: 0.6° PUSH ticked; 2.5° PUSH and REPEATED unticked. |
| 45 | BENCH | a_watch | A stopwatch running to 3 seconds, a captain's cap beside it. |
| 46 | BENCH | a_watch | The same. Beat: the cap slides out, a small toy robot slides in. |
| 47 | DESK | b_manual | The pilot manual, a thick binder; the MCAS page slides out of it. Beat: an approval stamp, no names. |
| 48 | DESK | b_manual | The glossary page; one line highlighted: MCAS. |
| 49 | DECK | b_display | SHOWPIECE, 49–52. The mock-up's flight display, its message area empty. Beat: AOA DISAGREE lights amber. |
| 50 | DECK | b_display | A thin lit line from the message across the panel to a tag: LEFT VANE. |
| 51 | DECK | b_display | The message flickers off; a gray X over the area. |
| 52 | DECK | b_option | The wire from the message runs into a box marked OPTIONAL AOA INDICATOR with a price tag. Beat: an option checklist card, the box unticked. |
| 53 | DESK | b_ticket | A ticket, 2017: FIX IN A LATER SOFTWARE UPDATE. |
| 54 | DESK | b_ticket | Slow push in on the ticket. |
| 55 | DESK | b_brochure | An option brochure: ALARM FOR THE SENSOR as a line item with a price. |

## Chapter 5: The night before Flight 610 (part a: 56–63; part b: 64–71)

| # | Set | Scene | What is seen |
|---|---|---|---|
| 56 | CARD | a_gate | Like, subscribe, comment (dark scrim). Under it: the gate at dusk, calm. |
| 57 | AIRPORT | a_gate | The MAX in the red-and-white livery parked at a gate. |
| 58 | TABLE | a_indo | Relief map of Indonesia; a small jet model on a pin, a tag. |
| 59 | DECK | a_flags | The display with SPD and ALT flags. |
| 60 | HANGAR | a_swap | SHOWPIECE, 60–62. A nose section in the bay: the left vane is out, the replacement goes in (it slides into its mount and the screws turn; no hands). |
| 61 | HANGAR | a_swap | The spare's parts box with a repair tag. Beat: on the calibration fixture, the dial set wrong. |
| 62 | HANGAR | a_swap | The fixture's needle: 21° above the true mark. |
| 63 | DESK | a_check | An installation test checklist: the box ticked, the values field blank. |
| 64 | TABLE | b_indo | The map at evening light: a flight line Bali → Jakarta. |
| 65 | BENCH | b_trace | The recorder: red nose-down pushes start and repeat. |
| 66 | DECK | b_console | SHOWPIECE. The center console: the two STAB TRIM cutout switches flip to CUTOUT; behind, the empty jump seat. |
| 67 | DECK | b_console | The trim wheel turns by its fold-out handle. (The map line reaching Jakarta is a small inset model on the glareshield: leave it out if it crowds.) |
| 68 | DESK | b_log | A logbook page: IAS / ALT DISAGREE written in. |
| 69 | DESK | b_log | Two empty dashed lines appear below: STICK SHAKER ALL FLIGHT · TRIM CUT OUT. |
| 70 | DECK | b_blank | The display's message area stays blank; AOA DISAGREE as dashed ghost letters. Beat: a gray X. |
| 71 | HANGAR | b_night | The bay at night, one work light; two tagged items on a cart, tools beside them. |

## Chapter 6: Flight 610 (part a: 72–79; part b: 80–87)

| # | Set | Scene | What is seen |
|---|---|---|---|
| 72 | AIRPORT | a_dawn | SHOWPIECE. Dawn, the MAX on the runway, rolling (it does not lift off in this shot). |
| 73 | DECK | a_shaker | The captain's control column vibrating (the stick shaker); the other still. |
| 74 | DECK | a_disagree | Two airspeed and altitude readouts, left and right, different numbers. Beat: they drift apart. |
| 75 | AIRCRAFT | a_flaps | SHOWPIECE. From behind the wing, above cloud in calm light: the flaps slide in. Beat: a small box under the words lights red: MCAS. |
| 76 | BENCH | a_tape | SHOWPIECE, 76–79 one move along the recorder's paper. The first red push; the trim gauge's needle moves nose-down. |
| 77 | BENCH | a_tape | A gold answer. Beats: the needle returns; a small RESET flag clicks up on the MCAS box. |
| 78 | BENCH | a_tape | A 5-second countdown; the next red push. |
| 79 | BENCH | a_tape | The paper runs on: red and gold alternate; the counter passes 20. |
| 80 | BENCH | b_level | The trim line holds level across the paper; beside the recorder a checklist binder's pages turn. |
| 81 | BENCH | b_word | The word MCAS on a small plate, a two-stroke X through an empty speech-bubble card above it. |
| 82 | DECK | b_handover | The two empty seats and columns; a small lit marker moves from the left column to the right. Beat: the column-force gauge's bar grows. |
| 83 | BENCH | b_steps | The recorder: the gold answers get shorter. |
| 84 | BENCH | b_steps | The trim line steps down, each red push a little more than the gold after it. |
| 85 | BENCH | b_force | The column-force gauge passes 100 lb. Beat: a limit mark at 75 lb. |
| 86 | TABLE | b_java | The Java Sea map: the flight line stops and fades to a dashed line; a small clock reads 06:31. Nothing else. |
| 87 | CARD | b_java | Plain navy card (2D). The map scene simply goes on under it. |

## Chapter 7: The warning that came too late (part a: 88–94)

| # | Set | Scene | What is seen |
|---|---|---|---|
| 88 | TABLE | a_world | A bulletin sheet in the foreground; behind it the world map with a pin for every operator. Beat: the word MCAS highlighted on the bulletin. |
| 89 | DESK | a_proc | A procedure card: 1. CUTOUT SWITCHES → 2. TRIM BY HAND. |
| 90 | TABLE | a_world | A small progress bar on a stand, stuck at IN WORK. Beat: small jet models keep moving over the world map. |
| 91 | HANGAR | a_tail | The words alone over the dark bay, the cut-open tail dim behind. |
| 92 | HANGAR | a_tail | SHOWPIECE, 92–94 one move. The tail cut open: the trim wheel, the cable, the long screw, the tail surface. |
| 93 | HANGAR | a_tail | Air-load arrows pile onto the tail surface; force arrows on the screw grow; a speed plate counts up. |
| 94 | HANGAR | a_tail | The trim wheel strains a few degrees and stops; a small lock plate drops onto it. |

## Chapter 8: Flight 302 (part a: 95–101; part b: 102–109)

| # | Set | Scene | What is seen |
|---|---|---|---|
| 95 | AIRPORT | a_plateau | SHOWPIECE. Morning, a high-plateau airport, the MAX in the green, yellow and red striped livery lining up. Beat: cut away inside the shot is NOT allowed, so the map is a tag: ADDIS ABABA as words. |
| 96 | AIRPORT | a_plateau | The takeoff roll and liftoff, seen from the side, far off; the shot ends with the plane just airborne, climbing normally. |
| 97 | HANGAR | a_needle | The vane fixture's needle spins up to 74.5°, red. |
| 98 | TABLE | a_fridge | The words. Beat: a tiny fridge tips off the back of a small flatbed truck, deadpan. |
| 99 | DECK | a_shaker | The column vibrating. Beats: the flap lever at UP; on a small recorder inset, one red push. |
| 100 | DESK | a_bulletin | The November bulletin, on a clipboard. |
| 101 | BENCH | a_two | The recorder: two red pushes, then a mark. Beat (same scene, the console stands on the bench beside it): the cutout switches flip. |
| 102 | DECK | b_fast | The speed tape climbing into the red band; the trim indicator stuck well nose-down. |
| 103 | DECK | b_wheel | The trim wheel; its handle out; it rocks and does not turn. Beat: a lock plate. |
| 104 | BENCH | b_both | Two column-force bars, both high; a timer runs past 2 minutes. |
| 105 | DECK | b_switch | The cutout switches flip back to NORMAL. |
| 106 | BENCH | b_again | A 5-second countdown; one more red push on the paper. |
| 107 | TABLE | b_addis | The Ethiopia map: the flight line near Addis Ababa stops and fades to dashed. Nothing else. |
| 108 | CARD | b_addis | Plain navy card (2D). |
| 109 | DESK | b_reports | Two report covers side by side; a small balance scale tips slightly. Beat: both covers share one highlighted line: ERRONEOUS AOA → MCAS. |

## Chapter 9: Grounded (part a: 110–116; part b: 117–124)

| # | Set | Scene | What is seen |
|---|---|---|---|
| 110 | TABLE | a_ground | The world map: China turns red first; small jet models settle onto the map. Beat: Europe and most countries turn red. |
| 111 | TABLE | a_ground | The United States turns red last. |
| 112 | AIRPORT | a_storage | SHOWPIECE. The desert storage apron from the air: rows of parked MAXes, engine covers on, a slow drift. Beat: a calendar tag counts months to 20. |
| 113 | DESK | a_findings | A form, FINDINGS, four lines. Beat: finding 1 with a small severity-ladder drawing. |
| 114 | DESK | a_findings | Finding 2 with the v1/v2 drawing. Beat: finding 3: one rubber stamp resting between two blank nameplates. |
| 115 | DESK | a_findings | Finding 4: a captain's cap in shadow at the edge of the page. |
| 116 | TABLE | a_org | An org chart of wooden blocks: the top block goes gray. No name. |
| 117 | DESK | b_court | Court papers, 2021; a card: $2.5 BILLION; TWO EMPLOYEES MISLED THE REGULATOR. |
| 118 | TABLE | b_coins | Coin stacks for the $2.5 billion: the big stack AIRLINES, a fine, and FAMILIES. Beat: the FAMILIES stack lights. |
| 119 | TABLE | b_plug | A short fuselage section model with a door plug that sits a little out of its frame (no motion, no debris); a tag: OREGON. |
| 120 | DESK | b_court | The 2021 settlement page gets a red BREACHED? tag. |
| 121 | DESK | b_line | A paper timeline: GUILTY PLEA (2024) → REJECTED → NEW DEAL (2025). |
| 122 | DESK | b_line | The timeline: NOV 2025 · CASE DISMISSED. |
| 123 | DESK | b_quote | A quote card (paraphrased, marked so). |
| 124 | DESK | b_line | The timeline: 2026 · APPEAL DENIED. |

## Chapter 10: The fix (part a: 125–132)

| # | Set | Scene | What is seen |
|---|---|---|---|
| 125 | AIRPORT | a_taxi | SHOWPIECE. The MAX taxiing out in daylight, engine covers off. Beat: the words WHAT CHANGED. |
| 126 | AIRCRAFT | a_both | The nose from above: both vanes wired to the MCAS box, a comparator between. Beat: the vanes disagree, the box goes gray: OFF. |
| 127 | BENCH | a_once | The recorder: one red push, then flat. |
| 128 | BENCH | a_cap | Two bars: the column-force bar and the MCAS bar, the MCAS bar capped below it. |
| 129 | DECK | a_free | The display: AOA DISAGREE lit amber; the price tag beside it crossed out. |
| 130 | TABLE | a_simok | The simulator again, a green light on it. |
| 131 | DESK | a_cheap | The four fixes as cards with small price tags. |
| 132 | DESK | a_cheap | A paper timeline: the four cards slide to the early side of 2017. |

## Chapter 11: The single-sensor syndrome (part a: 133–140; part b: 141–149)

| # | Set | Scene | What is seen |
|---|---|---|---|
| 133 | DESK | a_diag | The post-mortem form on a clipboard: DIAGNOSIS. Beats: the title written in; five numbered blank lines. |
| 134 | DESK | a_one | Symptom 1: the number leads its line. The promise plaque lies on a blueprint. |
| 135 | DESK | a_one | A sales brochure line NO SIMULATOR TRAINING. Beat: an engineering spec stamp over it. |
| 136 | DESK | a_one | Printed arrows from the stamp to two cards: MCAS hidden, alert skipped. |
| 137 | HANGAR | a_grew | Symptom 2. The tail rig: the wedge grows 0.6° → 2.5°; beside it the analysis page on a stand stays small. |
| 138 | HANGAR | a_grew | The tail steps again and again. |
| 139 | DESK | a_frame | The analysis page, still v1. |
| 140 | DESK | a_frame | The page slides into a picture frame. Beat: a souvenir-shop price tag on the frame. |
| 141 | BENCH | b_timer | Symptom 3. The 3-second stopwatch and the captain's cap. |
| 142 | DESK | b_blank | The cap beside a manual open on blank pages. |
| 143 | DESK | b_chart | Symptom 4. A troubleshooting flowchart with one box missing. |
| 144 | DESK | b_chart | The cap and a wrench beside the missing box; the logbook page. |
| 145 | DESK | b_signed | Symptom 5. A checklist signed twice in the same ink. |
| 146 | DESK | b_signed | Two identical blank nameplates; a question card: WHAT IF ONE VANE LIES? |
| 147 | AIRCRAFT | b_two | SHOWPIECE. Two white MAXes side by side on a calm dawn apron, seen from far. Beats: 346 PEOPLE (words only, the same picture); the vane close, small and lit, with the dashed hand outline. |
| 148 | CARD | b_sea | Like and subscribe, then the comment card (dark scrim). Under it: the calm dawn sea. |
| 149 | CARD | b_sea | End card over the calm dawn sea, empty horizon, for 30 s; the light slowly grows. |
