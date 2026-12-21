# Boeing 737 MAX and MCAS: research notes

**Primary sources read (December 21, 2026):**
- **KNKT final report, Lion Air Flight 610, PK-LQP** (Indonesia's National Transportation Safety Committee, KNKT.18.10.33.04, October 2019), from knkt.go.id. History of the flight (§1.1), MCAS design history (§1.18), findings (§3.1) and contributing factors (§3.2).
- **EAIB final report, Ethiopian Airlines Flight 302, ET-AVJ** (Ethiopian Aircraft Accident Investigation Bureau, December 2022), the copy hosted by France's BEA (bea.aero). History of the flight (§1.1), probable cause (§3.2), contributing factors (§3.3).
- **NTSB Safety Recommendation Report ASR-19-01** (September 2019): assumptions about pilot response in the safety assessment.
- **FAA, Summary of the FAA's Review of the Boeing 737 MAX** (return-to-service summary, November 2020), from faa.gov: the three MCAS changes.

**Secondary (to back the parts no primary source here covers):** Wikipedia articles "Boeing 737 MAX", "Boeing 737 MAX certification", "Boeing 737 MAX groundings", "Maneuvering Characteristics Augmentation System", "Lion Air Flight 610", "Ethiopian Airlines Flight 302", and their cited news sources; CNBC (Nov 6, 2025) and AP via U.S. News (Mar 31, 2026) for the criminal case.

**Not reachable:** the House Transportation and Infrastructure Committee's final report (September 2020): its old URL on transportation.house.gov returns 404 (the committee site changed hands). The DOJ press release (justice.gov) blocks automated reads. Facts that rest on those are marked *(House report, via secondary)* or *(DOJ, via secondary)* below.

## Confirmed
| Fact | Value | Source |
|---|---|---|
| The 737 | first flew 1967; low to the ground, designed for 1960s engines and airstairs | secondary |
| Why the MAX | Airbus A320neo threatened a big American Airlines order (2011); Boeing re-engined the 737 rather than design a new plane | secondary |
| Same type rating | Boeing's goal: no new type rating, no simulator training for pilots moving from the 737 NG | secondary; KNKT finding 30 (no additional training since "similar to previous 737 models") |
| Engines | CFM LEAP-1B, larger; mounted further forward and higher | secondary |
| Pitch-up | flaps up, high angle of attack, manual flight: tendency for the nose to pitch up; MCAS added so it would handle like the NG and meet the stick-force rules | secondary; FAA RTS summary ("Without the MCAS function… the 737 MAX would not meet FAA's regulatory requirements") |
| What MCAS does | moves the horizontal stabilizer nose-down; only manual flight, flaps up, elevated AOA | KNKT finding 1 |
| One sensor | MCAS used one AOA sensor (the one on the side of the flight control computer in charge) | KNKT finding 18, CF 3; EAIB CF 1 |
| March 2016 change | MCAS revised for low Mach: up to 2.5° of stabilizer per activation at low speed, about 0.65° at high speed (originally 0.6°) | KNKT §1.18, finding 1 |
| Hazard class | uncommanded MCAS rated "Major", so no FMEA or fault tree required; not reclassified after the 2016 change; uncommanded MCAS simulated only to the 0.6° high-speed limit, never 2.5°, never repeated activations | KNKT findings 2, 8; MCAS article quoting KNKT |
| Reset | electric trim by the pilot resets MCAS; it fires again ~5 s later, each time adding nose-down | KNKT finding 13; EAIB history; FAA RTS safety item 2 |
| Pilot assumption | the assessment assumed pilots would respond correctly within 3 seconds | KNKT finding 5; NTSB ASR-19-01 |
| Column cutout | on the MAX with MCAS active, pulling the column doesn't stop electric nose-down trim | KNKT finding 22 |
| Paperwork | Boeing didn't submit the updated stabilizer safety assessment; FAA specialists may not have been aware of the change | KNKT finding 26 |
| Manual | no MCAS information in flight crew manuals or training (MCAS was only in the glossary) | KNKT finding 74; EAIB CF 7, 9; secondary (glossary) |
| AOA DISAGREE | alert not correctly enabled: tied to the optional AOA indicator; Boeing found it in 2017, after deliveries began; Lion Air had neither option | KNKT CF 5, finding 64; secondary (2017, options) |
| Certification | FAA certified the MAX in March 2017; first deliveries May 2017 | secondary |
| PK-LQP's sensor | left AOA sensor replaced in Denpasar (Bali) on Oct 28, 2018; the replacement had been mis-calibrated during an earlier repair, about 21° off | KNKT synopsis, CF 6, finding 86 |
| Flight before (LNI043, Denpasar–Jakarta, Oct 28) | stick shaker the whole flight; MCAS; crew used STAB TRIM CUTOUT and flew on with manual trim; deadheading crew helped in the cockpit; the logbook entry left out the stick shaker and the cutout | KNKT synopsis, findings 48, 53, 54; CF 8 |
| LNI610 | Oct 29, 2018; Jakarta (Soekarno-Hatta) to Pangkal Pinang; airborne 23:20:40 UTC = 6:20 a.m. local; 189 aboard | KNKT §1.1 |
| LNI610 sequence | stick shaker from rotation; IAS and ALT DISAGREE; 21° AOA difference; MCAS activations from 23:22 on, each countered by the captain's nose-up trim; captain handed over at 23:30:48; first officer trimmed less; recording ended 23:31:54 (6:31 a.m.), about 11 minutes after takeoff | KNKT §1.1 |
| LNI610 count | "more than twenty" MCAS activations (secondary sources give 21–26; KNKT doesn't give a single total). Script says "more than twenty times" | secondary; KNKT §1.1 count of AND trims |
| LNI610 column force | over 100 lb at the end; regulation limit 75 lb | KNKT finding 21 |
| After Lion Air | Boeing bulletin Nov 6, 2018; FAA Emergency AD 2018-23-51, Nov 7, 2018: use the runaway stabilizer procedure (cut out the electric trim) | secondary; EAIB CF 2 |
| ET302 | March 10, 2019; Addis Ababa to Nairobi; liftoff 05:38:34 UTC = 8:38 a.m. local; 157 aboard (149 passengers, 8 crew) | EAIB §1.1, §1.2 |
| ET302 sequence | left AOA jumped to 74.5° right after liftoff; stick shaker; MCAS at 05:40:00; crew cut out the electric trim at ~05:40:38; at high speed (overspeed warning from 05:41:21, ~340 kt) the first officer said the manual trim "is not working"; switches restored at ~05:43:11; MCAS fired again at 05:43:21; recording ended 05:43:44, about five minutes after liftoff | EAIB §1.1 |
| ET302 probable cause (EAIB) | repetitive uncommanded nose-down inputs from MCAS due to erroneous AOA | EAIB §3.2 |
| Dispute | the NTSB and BEA commented that the crew's handling (thrust left high, speed) also contributed and that the AOA failure was likely a bird or object strike; EAIB disagreed | secondary; BEA comments (bea.aero) |
| Grounding | China grounded first (March 11, 2019); FAA among the last (March 13); all 387 delivered MAXes grounded by March 18 | secondary |
| Return | FAA ended the grounding November 18, 2020, after 20 months | secondary; FAA RTS summary |
| Fixes | MCAS compares both AOA sensors and won't act if they disagree; activates once per high-AOA event; its authority limited so the pilot can always overpower it with the column; AOA DISAGREE alert standard; simulator training required | FAA RTS summary safety items 1–3; secondary |
| CEO | Dennis Muilenburg dismissed December 23, 2019 | secondary |
| House report | Sept 2020: Boeing's production pressure, faulty assumptions, culture of concealment, FAA oversight failures | *(House report, via secondary)* |
| Internal messages | Boeing released employee messages in January 2020, including "This airplane is designed by clowns who in turn are supervised by monkeys" | *(via secondary; not used in the script)* |
| DOJ 2021 | January 7, 2021: deferred prosecution agreement, over $2.5 billion (fine $243.6 M, $1.77 B to airlines, $500 M fund for families) | *(DOJ, via secondary)* |
| Later | Alaska Airlines door plug, January 5, 2024; DOJ found Boeing breached the agreement (May 2024); plea deal July 2024, rejected by the judge December 2024; May 2025 non-prosecution agreement; judge dismissed the case November 6, 2025, saying he disagreed it was in the public interest but lacked authority to refuse; families' appeal denied by the 5th Circuit, March 31, 2026 | CNBC, AP/U.S. News |
| Certification law | Aircraft Certification, Safety, and Accountability Act, December 2020 | secondary |

## Uncertain or left out
- **The $1 million per plane rebate to Southwest** if simulator training were required: from the House report (via secondary). Script mentions it with "according to a congressional investigation". Remove it if the owner wants primary-only claims; I couldn't open the House report from here.
- **Exact MCAS count on LNI610:** "more than twenty".
- **ET302 crew handling:** investigators disagree. The script says so in one line and doesn't blame the crew.
- **Names:** no pilots, technicians, Boeing employees or FAA officials are named. The Boeing technical pilot charged in 2021 was acquitted in 2022: left out entirely. Dennis Muilenburg is named only as "the CEO".
- **The repair shop** (in Florida) is named in the KNKT report; the script says "a repair shop" without the name.
- **Cost to Boeing:** estimates of $20 billion+ vary by what they count; left out.
- Alaska 1282 (a MAX 9 door plug) is a different failure; mentioned only for its effect on the criminal case.
