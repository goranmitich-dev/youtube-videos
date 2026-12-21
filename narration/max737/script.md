# One Sensor, Two Crashes: The Boeing 737 MAX and MCAS (working title)

**Story:** to compete with Airbus without retraining pilots, Boeing fits bigger engines to the 1960s 737 and adds software, MCAS, to make it fly like the old one. MCAS reads one sensor, grows in secret, and isn't in the manual. Lion Air 610 (October 29, 2018) and Ethiopian 302 (March 10, 2019): 346 people die. Twenty months of grounding, a fix, and a criminal case that ends without a trial.
**Length:** about 2,060 words of narration, about 11:47 at ~177 words per minute including three short music pauses and the reminders, then the 20 s end screen (about 12:07 in all). Longer than the 8–10 minute default; the story has two flights and a long aftermath, so I didn't trim.
**Narrator:** first person, 38-year-old engineer with practical engineering, business and management experience. Calm, dry humor, never preachy. Same voice (Davith).
**Sensitivity rules (proposed; 346 people died, families still in court until 2026):** humor only about the paperwork, the sales promises and the software logic; never the passengers, the crews or the crashes. No people on screen: the flights are diagrams (a flight-path line, a stabilizer gauge, a trim counter, the two AOA vanes); no crash images, no wreckage, no crash or alarm sounds. The pilots are never blamed or named; where investigators disagree about crew handling, the script says so once and moves on. No individual Boeing or FAA employee is named; the CEO only by title. The criminal case only as the official record has it (dismissed, appeal denied). No names of the dead on screen; a memorial line with the numbers, and the owner decides about the description.
**Visuals (owner to decide):** drawn only, or with public-domain U.S. government photos (FAA, NTSB) of the aircraft type and the fix (no crash sites).
**Sources:** checked against the KNKT final report (Lion Air 610, October 2019), the EAIB final report (Ethiopian 302, December 2022), the NTSB's ASR-19-01 and the FAA's return-to-service summary (November 2020). Details in `research.md`.

Section timings are approximate. Text in *[brackets]* is a note, not narration.

---

## 1. Hook (0:00 – 0:18)

October twenty-ninth, 2018. Jakarta, twenty past six in the morning. A brand-new Boeing 737 MAX takes off with a hundred and eighty-nine people on board.

Eleven minutes later, it's in the sea.

Four and a half months after that, in Ethiopia, another brand-new 737 MAX does almost exactly the same thing. In six minutes.

## 2. An engineer's post-mortem (0:18 – 0:47)

Both planes were pushed into a dive by a piece of software the pilots had never been told about. It was called MCAS. And it was listening to one sensor, about the size of your hand.

But a bad sensor is never the whole story. You also need a deadline, a promise to the customer, and a safety analysis that stopped matching the design.

I'm an engineer, and to me this is a project post-mortem. So let's do one.

*[Music-only pause, ~2 s: title card.]*

## 3. The race (0:47 – 1:50)

In 2011, Boeing had a problem. Airbus had just launched a new version of its best seller, the A320, with new engines that burned about fifteen percent less fuel. And American Airlines, one of Boeing's oldest customers, was about to buy hundreds of them.

Boeing had two choices. Design a brand-new plane, which takes ten years. Or put new engines on the 737, a plane that first flew in 1967. It picked the 737.

There was a second reason. Airlines love the 737 because thousands of their pilots already fly it. If the new one counted as the same plane, those pilots could switch with a short course on a computer. No time in a flight simulator. For an airline, simulator training means pilots off the line for days, in machines that cost millions of dollars.

So that became the promise: same plane, same pilots, no simulator. According to a congressional investigation, Boeing even agreed to give one airline a million dollars a plane if its pilots ended up needing simulator time.

That's a project requirement. And as we'll see, it's the one that shaped everything else.

*[Fact check: A320neo launched December 2010, ~15% fuel burn claim (Airbus); American Airlines order July 2011; MAX launched August 2011; 737 first flight 1967. Southwest clause: House T&I report, via secondary (research.md).]*

## 4. Big engines, short legs (1:50 – 3:02)

Here's the physics. The 737 sits low to the ground. It was designed in the sixties, for skinny engines and for airports without jet bridges. The new engines were much bigger around. There was no room under the wing.

So the engineers moved them forward and up. That fixed the ground clearance. But it changed how the plane handled.

In one corner of the flight envelope, with the flaps up, the nose high and a pilot flying by hand, the big engine housings started making lift of their own. Out in front of the wing. So the nose wanted to keep coming up.

The rules say that as you pull back, the control column has to get steadily heavier. On the MAX, in that corner, it got lighter.

The aerodynamic fix would have meant changing the airframe. The cheaper fix was software. Boeing called it the Maneuvering Characteristics Augmentation System. MCAS.

When the angle of attack got too high, MCAS moved the horizontal tail and pushed the nose down a little. The pilot would just feel a normal 737.

How did MCAS know the angle of attack? From a small vane on the side of the nose. The plane has two of them, one on each side. MCAS read only one.

*[Fact check: KNKT finding 1 (manual flight, flaps up, elevated AOA); FAA RTS summary: without MCAS the MAX would not meet the regulations (stick-force gradient, 14 CFR 25.173/25.203); KNKT finding 18 and contributing factor 3: single AOA sensor.]*

## 5. The fix that grew (3:02 – 4:16)

In its first version, MCAS was a small thing. It only worked at high speed, and each time it could move the tail by about half a degree.

Then, in March 2016, test flying showed a problem at low speed too. So MCAS was changed. Now it worked at low speed, and each time it could move the tail by two and a half degrees. Four times as much. And if it still thought the nose was too high, it could do it again. And again.

Here's the part every engineer in this audience will wince at. The safety analysis was never redone for the new version. It still described the old, small MCAS. A failure was rated "major", not "hazardous" or "catastrophic", so nobody was required to dig into what one bad sensor could do. In the simulator, nobody tested a full two-and-a-half-degree push, or one that kept repeating.

The analysis also assumed that if MCAS misfired, the pilots would spot it and react in about three seconds. That's not an assumption about pilots. That's an assumption about robots.

And the pilots wouldn't spot it, because Boeing asked the regulator to leave MCAS out of the pilot manual. The regulator agreed. The system that could point the nose at the ground was mentioned once, in the glossary.

*[Fact check: KNKT §1.18: March 2016 revision, 2.5° at low Mach, ~0.65° at high Mach (original 0.6°); hazard class "Major" unchanged; uncommanded MCAS only simulated to 0.6°, not 2.5°, no repeated activations (findings 2, 8); 3-second response assumption (finding 5; NTSB ASR-19-01); updated safety assessment not submitted to the FAA (finding 26); no MCAS in manuals or training (finding 74). "Four times as much": 2.5° vs ~0.6°.]*

## 6. The warning light that wasn't (4:16 – 4:51)

There was one more safety net. If the two angle-of-attack vanes disagreed, the cockpit was supposed to show a message: AOA DISAGREE. That would tell pilots, and later the mechanics, that one vane was lying.

On most MAXes, that message didn't work. By mistake, it had been tied to an extra display that airlines had to pay for. Most didn't buy it. Boeing found the problem in 2017, after the planes were already flying, and decided it could wait for a software update.

It's a strange feeling, reading that. The one alarm for the one sensor, sold as part of an option package.

*[Fact check: KNKT contributing factor 5, findings 31–32, 64: AOA DISAGREE not correctly enabled; tied to the optional AOA indicator; found 2017 (secondary); Lion Air had neither option.]*

## 7. First reminder (4:51 – 4:57)

*[Reminder clip in a hold.]*

If you're liking this video, please hit like and subscribe. It's a free way to support this channel.

## 8. The night before (4:57 – 6:05)

The MAX entered service in 2017. A year later, Lion Air in Indonesia was flying one that was two months old.

On October twenty-sixth, 2018, its pilots started seeing speed and altitude warnings. Over two days, mechanics worked on it, and in Bali they replaced the left angle-of-attack vane.

The replacement had come from a repair shop. It had been calibrated wrong. It read about twenty-one degrees too high. And the test after it was installed didn't catch it.

That evening, the plane flew from Bali to Jakarta. MCAS kicked in, again and again. The crew, with help from another pilot riding in the cockpit, worked out that the tail trim was running away, and flipped the two switches that cut its power. They flew the rest of the way trimming by hand, and landed.

In the logbook, they wrote about the speed and altitude problems. They didn't write that the stall warning had been shaking the control column the whole flight, or that they'd had to cut the trim. And the AOA DISAGREE message, which would have pointed straight at the vane, never appeared. It didn't work on this plane.

Overnight, the mechanics fixed what was written down.

*[Fact check: KNKT synopsis; contributing factors 5–8; findings 38–54: replacement sensor mis-calibrated ~21° during an earlier repair; installation test not shown to have been done properly; LNI043 crew used STAB TRIM CUTOUT; deadheading crew assisted; logbook didn't record stick shaker or cutout. Aircraft delivered August 2018 (secondary).]*

## 9. Flight 610 (6:05 – 7:15)

The next morning, the same plane took off from Jakarta as Lion Air Flight 610.

At the moment the nose came up, the captain's stick shaker started. Speed and altitude disagreement warnings came on. The two pilots were reading different numbers.

The flaps went up. And MCAS woke up.

Every few seconds, the nose went down. Every time, the captain used the trim switch on his control wheel to bring it back up. Which worked. And which also reset MCAS. Five seconds later, it pushed again.

This happened more than twenty times. The captain kept the plane level through all of them, while the first officer looked for the right checklist. Nobody in that cockpit had ever heard the word MCAS.

Then the captain handed the controls to the first officer, to look at the checklist himself. The first officer pulled back hard. But he trimmed in shorter bursts. And each time MCAS took a little more than he gave back.

The pull needed on the column went past a hundred pounds. The rules allow seventy-five.

At six thirty-one in the morning, eleven minutes after takeoff, Flight 610 went into the Java Sea. All hundred and eighty-nine people on board died.

*[Music-only pause, ~2 s.]*

*[Fact check: KNKT §1.1: stick shaker from rotation; IAS/ALT DISAGREE; MCAS reset by pilot electric trim (finding 13); handover 23:30:48; FO's shorter trim inputs (finding 76); column force >100 lb vs 75 lb (finding 21); recording ended 23:31:54 UTC = 6:31 local; 189 aboard. "More than twenty": research.md.]*

## 10. Four and a half months (7:15 – 7:49)

After the crash, Boeing and the regulator sent a bulletin to every MAX pilot in the world. It finally named MCAS. And it said: if the trim runs away, flip the two cutout switches, and trim by hand.

Boeing started working on a software fix. The planes kept flying.

Now here's the hard truth about that procedure. The manual trim wheel turns the tail through a long screw. At high speed, with the tail pushed far nose-down and the pilots pulling hard against it, the air load on that screw is enormous. The wheel can become almost impossible to turn by hand.

*[Fact check: Boeing bulletin November 6, 2018; FAA Emergency AD 2018-23-51, November 7, 2018 (secondary; EAIB contributing factor 2). Manual trim wheel loads at high speed: EAIB history (F/O: "It is not working" at ~340 kt); MCAS article.]*

## 11. Flight 302 (7:49 – 8:50)

March tenth, 2019. Addis Ababa. Ethiopian Airlines Flight 302, a MAX four months old, takes off for Nairobi with a hundred and fifty-seven people on board.

Right after liftoff, the left angle-of-attack vane jumps to seventy-four degrees. That's not an airplane. That's a fridge falling off a truck.

The stick shaker starts. The flaps come up. MCAS pushes the nose down.

This crew knew about the bulletin. After two pushes, they did what it said. They cut the electric trim.

But they were going very fast, and the nose was already trimmed well down. The first officer tried the trim wheel. It wouldn't move. Both pilots pulled on their columns, together, for more than two minutes.

Then they switched the electric trim back on, to try to use it. Five seconds later, MCAS fired again.

Flight 302 went down about five minutes after it left the ground. All hundred and fifty-seven people on board died.

Investigators still disagree about how much the crew's speed and handling mattered. They don't disagree about what started it.

*[Music-only pause, ~2 s.]*

*[Fact check: EAIB §1.1: liftoff 05:38:34 UTC (8:38 local); left AOA 74.5°; MCAS at 05:40:00 and 05:40:22; cutout ~05:40:38; overspeed from 05:41:21; FO "it is not working" 05:41:56; switches restored ~05:43:11; MCAS 05:43:21; recording ended 05:43:44; 157 aboard. EAIB probable cause §3.2: repetitive MCAS from erroneous AOA. NTSB and BEA comments: crew handling (thrust, speed) also contributed; EAIB disagreed. "Fridge" line: owner to approve, see Comedic lines.]*

## 12. Grounded (8:50 – 10:01)

Within days, China grounded the MAX. Then Europe, then almost everyone else. The U.S. regulator, the FAA, was one of the last, on March thirteenth. Every one of the three hundred eighty-seven MAXes in service sat on the ground.

They stayed there for twenty months.

The investigations found what we've just walked through. A hazard rated too low. A design change the safety paperwork didn't follow. A regulator that had handed much of the checking to Boeing itself. And pilots kept in the dark to save on training.

Boeing's CEO was fired in December 2019.

In 2021, Boeing admitted that two of its employees had misled the regulator about MCAS, and paid two and a half billion dollars to settle a criminal fraud charge. Most of it went to airlines. Five hundred million went to the families.

Then, in 2024, a door plug blew out of a different MAX, over Oregon. Prosecutors said Boeing had broken the settlement. There was a guilty plea, which a judge threw out, and then a new deal. In November 2025, the same judge dismissed the case. He wrote that he didn't think it was in the public interest, but he couldn't stop it. In 2026, an appeals court turned the families down.

*[Fact check: groundings March 11–18, 2019; 387 aircraft; FAA March 13; return November 18, 2020. KNKT findings 26, 83 (FAA oversight); House report (via secondary). CEO dismissed December 23, 2019. DOJ deferred prosecution agreement January 7, 2021: $243.6 M fine, $1.77 B to airlines, $500 M fund (via secondary); the agreement's statement of facts: two Boeing 737 MAX technical pilots deceived the FAA's Aircraft Evaluation Group about MCAS. Alaska 1282, January 5, 2024 (MAX 9, near Portland). Plea July 2024, rejected December 2024; non-prosecution agreement May 2025; dismissed November 6, 2025 (CNBC); 5th Circuit denied the families' petition March 31, 2026 (AP).]*

## 13. The fix (10:01 – 10:30)

The fixed MAX went back into service at the end of 2020. Here's what changed.

MCAS now reads both vanes. If they disagree, it does nothing.

It pushes once per event, not over and over.

It can never push harder than the pilot can pull.

The AOA DISAGREE message works on every plane, for free.

And pilots now train for it in a simulator.

Every one of those fixes was cheap. Most of them were ideas that were on the table before the first plane flew.

*[Fact check: FAA RTS summary, safety items 1–3 (two sensors compared, one activation per high-AOA event, authority limit so the column can always override); AOA DISAGREE standard at no cost (Boeing FAQ, secondary); simulator training in the FAA's training requirements (FSB report 2020). Return to service: FAA November 18, 2020; first passenger flights December 2020. "On the table": KNKT finding 19 (redundant AOA inputs "could have been considered"). Owner may prefer to drop the last sentence.]*

## 14. The single-sensor syndrome (10:30 – 11:33)

So here's the diagnosis. I call it the single-sensor syndrome. Five symptoms.

One. The requirement wrote the design. "No simulator training" sounds like a sales line. It became an engineering constraint. Every choice after that, from hiding MCAS to skipping the alert, protected that promise.

Two. The fix grew, and the paperwork didn't. A small, high-speed patch turned into a powerful one that could repeat itself. The safety analysis still described the small one. If your design changes and your risk assessment doesn't, you no longer have a risk assessment. You have a souvenir.

Three. The human was the backup, on a three-second timer. The design counted on pilots to catch a failure they'd never been told could happen.

Four. You can't troubleshoot what you don't know exists. Not the pilots, not the mechanics who fixed what was written in the logbook.

Five. The checker trusted the checked. The regulator relied on Boeing to review Boeing, and nobody upstream asked what happens when one vane lies.

Two new airplanes. Three hundred and forty-six people. And one sensor, about the size of your hand, that nobody double-checked.

## 15. End (11:33 – 11:47, then 20 s end screen)

*[Second like-and-subscribe reminder, over the end card.]*

If this post-mortem was worth your time, please like and subscribe. It helps more than you'd think.

Lion Air Flight 610 and Ethiopian Airlines Flight 302. In memory of the three hundred and forty-six people on board.

Thanks for watching.

*[20 s end screen: plain background, music fading out.]*

---

## Comedic lines (for review)
1. "That's not an assumption about pilots. That's an assumption about robots." (the 3-second response time)
2. "The one alarm for the one sensor, sold as part of an option package." (AOA DISAGREE)
3. "That's not an airplane. That's a fridge falling off a truck." (74.5° reading) — the closest to the flight itself; it's about the sensor's number, but **drop it if it feels wrong** at that moment.
4. "You no longer have a risk assessment. You have a souvenir."

None of them touch the passengers, the crews or the crashes.
