# Europe's $370 Million Rocket Lasted 37 Seconds. One Number Didn't Fit.

*[Working title. Final titles come after the video is built.]*

**Story:** Ariane 5 Flight 501, Kourou, French Guiana, June 4, 1996.
**Target length:** ~9:00 at a calm ~150 words per minute (about 1,350 words of narration), plus music-only pauses, the two like-and-subscribe reminders and the 20 s end screen.
**Narrator:** first person, 38-year-old engineer with practical engineering, business and management experience. Calm, dry humor, never preachy. Same voice (Davith).
**Tone note:** nobody was hurt. Dry humor about the engineering, the software and the paperwork is fine throughout.

Section timings are approximate. Text in *[brackets]* is a note for you or for the edit, not narration.

---

## 1. Hook (0:00 – 0:15)

June fourth, 1996. Kourou, French Guiana. Europe's brand-new rocket, Ariane 5, lights its main engine and lifts off on its very first flight.

Thirty-seven seconds after ignition, it turns sideways, breaks apart, and blows itself up.

Nobody is hurt. But the rocket and four science satellites, about three hundred and seventy million dollars, are gone. And the cause is one number that didn't fit.

## 2. What we're doing (0:15 – 0:30)

This is one of the most famous software failures ever. I'm an engineer, and to me it's a project post-mortem. So let's do one.

*[Music-only pause, ~2 s: title card.]*

## 3. A bigger rocket (0:30 – 1:30)

In the early nineties, Europe was very good at launching satellites. Its rocket, Ariane 4, won about half of the world's commercial satellite launches. It was reliable, it made money, and it had a long record of success.

But satellites were getting heavier. So Europe approved a new, much bigger rocket: Ariane 5. A new main engine. Two huge solid boosters on the sides. Nearly a decade of work, and billions of dollars.

For its first flight, it carried real cargo. Cluster: four identical satellites, built to fly in formation and study how the solar wind hits Earth's magnetic field. Years of scientific work, sitting on top of a rocket that had never flown.

That's a bold choice for a test flight. Engineers would call it confidence. Insurers would call it something else.

## 4. The box that knows where it is (1:30 – 2:40)

A rocket has to know which way it's pointing and how fast it's moving, every fraction of a second. On Ariane 5, that job belonged to a box called the inertial reference system. Gyroscopes and accelerometers, plus a small computer that turns their readings into position, speed and attitude.

The main flight computer reads those numbers, and steers. It swivels the engine nozzles to keep the rocket on course.

Because this box is so important, there were two of them. One active, one hot backup, ready to take over instantly. Same hardware. Same software.

And that software wasn't new. It came from Ariane 4, where it had flown for years without a problem. That's the logic every project manager loves. It works. It's proven. Don't touch it.

Keep that thought. It's about to cost a lot of money.

## 5. The number that didn't fit (2:40 – 4:10)

Computers store numbers in fixed-size boxes. A sixty-four-bit floating-point number can hold almost anything. A sixteen-bit signed integer can't. The biggest number it holds is thirty-two thousand, seven hundred and sixty-seven. Try to squeeze in a bigger one, and in this software, the computer raised an error. It called it an Operand Error.

Inside the inertial reference software, there were several of these conversions. Big numbers, squeezed into small boxes. The developers had looked at seven variables that could overflow. Four of them got protection: a check that catches the problem. Three didn't.

Why not? Two reasons. First, the computer had a workload limit. The target was to use no more than eighty percent of its capacity, and every check costs time. Second, the team decided those three values could never get big enough. On Ariane 4's flight path, that was true.

One of those three was called BH. Horizontal bias. It's related to how fast the rocket is moving sideways.

Now, the part of the software that used BH was an alignment function. It figures out where the platform is pointing before launch. After liftoff, it does nothing useful. The inquiry said it plainly: once the rocket lifts off, the function serves no purpose.

So why was it still running? Because on Ariane 4, it was set to keep running for about forty seconds into the flight. If a countdown stopped in its last seconds, the team could restart quickly without redoing the whole alignment, which takes forty-five minutes or more. A useful feature for Ariane 4. It was used exactly once, in 1989.

Ariane 5 didn't need it. Nobody turned it off.

## 6. Reminder (4:10 – 4:20)

*[Like-and-subscribe reminder, recorded as its own clip and played in a hold after section 5, about a third of the way in. Line: "If you're liking this video, please hit like and subscribe. It's a free way to support this channel."]*

## 7. The test that never happened (4:20 – 5:20)

Ariane 5 is a much more powerful rocket. It climbs differently. In its first minute, it builds up sideways speed much faster than Ariane 4 ever did.

Which means BH gets much bigger.

Could testing have caught it? Yes. But the requirements for the inertial reference system didn't include Ariane 5's flight path. Nobody wrote down the new numbers, so nobody checked the old code against them.

And the full system test, with the real inertial reference boxes in the loop and a simulated Ariane 5 flight feeding them data, was never done. The original plan included the real boxes. In 1992, that changed. The boxes were considered fully qualified, so they were replaced with a computer model. So the one test that would have shown the problem was the one that assumed there wasn't one.

If you've ever heard "we don't need to test that, it's the same part we used last time", this is where that sentence ends up.

## 8. Thirty-seven seconds (5:20 – 6:40)

Launch morning. The countdown is held for about an hour, waiting for visibility to improve. At nine thirty-three and fifty-nine seconds, local time, the main engine ignites. The boosters fire. Ariane 5 lifts off.

For thirty-six seconds, everything is perfect.

Then BH gets bigger than thirty-two thousand, seven hundred and sixty-seven.

The backup inertial reference box hits the Operand Error, and shuts itself down. About a twentieth of a second later, the active box runs the same software, on the same data, and does exactly the same thing. That's the thing about identical backups. They're very good at failing identically.

As it shuts down, the active box sends out a diagnostic message. An error report. But the flight computer reads it as flight data. As if the rocket were suddenly pointing in a completely different direction.

So the flight computer does its job. It corrects. Hard. It swings the nozzles of the boosters and the main engine all the way over.

The rocket pitches sideways at more than twenty degrees, at high speed. The air hits it side-on, and the aerodynamic loads tear it apart. The boosters start breaking away, and that triggers the self-destruct.

Thirty-nine seconds after ignition, about four kilometers up, Ariane 5 is a cloud of debris.

*[Music-only pause, ~2.5 s: the debris cloud over the coast.]*

## 9. Picking up the pieces (6:40 – 7:15)

The debris came down over about twelve square kilometers east of the launch pad. Mostly mangrove swamp and savanna. Getting anything out of it was hard work. But the teams found what mattered most: the two inertial reference boxes.

Both were found. Their memories could still be read. And they told the whole story.

## 10. The inquiry (7:15 – 8:10)

Europe set up an inquiry board, led by the French mathematician Jacques-Louis Lions. It delivered its report in just six weeks. And it's still one of the clearest failure reports ever written.

The cause was simple: an unprotected conversion, an Operand Error, and two computers shutting down. But the board went deeper.

The software was designed to treat any error as a hardware fault. If a chip fails, you shut it down and switch to the backup. That makes sense for a random hardware failure. But a software error isn't random. The backup runs the same code. It fails the same way.

And the board didn't blame one programmer. It wrote that the reviews and tests in the program had not included adequate analysis and testing of this system. In other words, this wasn't a typo. It was a decision that nobody revisited.

Then it listed fourteen recommendations. The first one: switch off the alignment function right after liftoff. Don't run software in flight unless it's needed.

## 11. The proven-part syndrome (8:10 – 9:10)

So here's my diagnosis. Five symptoms.

One. "It's proven." It was proven on a different rocket. Proven only means it worked under the conditions it was tested in.

Two. Assumptions with no expiration date. "This value will never get that big" was true for Ariane 4. Nobody checked whether it was still true.

Three. Code that runs because nobody turned it off. A function with no job, running at the most critical moment of the flight.

Four. A backup that wasn't really a backup. Two identical boxes with identical software don't protect you from a software error. They just fail in sequence, a twentieth of a second apart.

Five. Skipping the expensive test. The full system test costs time and money. Not running it cost a rocket.

Back to that number. Thirty-two thousand, seven hundred and sixty-seven. A limit that was always there, waiting for a rocket fast enough to find it.

## 12. What happened next (9:10 – 9:45)

Ariane 5 flew again in October 1997. Partly successful. It reached orbit, but a lower one than planned. After that, it got good. Very good. It flew one hundred and seventeen times, until 2023. On Christmas Day, 2021, it launched the James Webb Space Telescope. A launch so precise that Webb saved enough fuel to work for many years longer than planned.

And Cluster? The four satellites were rebuilt and launched in 2000. They studied Earth's magnetic field for more than twenty years.

## 13. End card

*[Over a quiet shot of an Ariane 5 on the pad at sunrise:]*

Ariane 5, Flight 501. June 4, 1996.

If this was worth your time, please like the video and subscribe. It really does help the channel. Thanks for watching.

*[20 s end-screen space after the last line.]*

---

## Notes for proofing

- *[Sources: Inquiry Board report, "ARIANE 5 Flight 501 Failure", Paris, July 19, 1996, chaired by Prof. Jacques-Louis Lions; ESA/CNES joint press release N° 33-96 (July 23, 1996); ESA press release "Flight 501 failure – first information" (June 1996); ESA Bulletin 89. Checked against the full report (MIT OCW copy) on December 9, 2026.]*
- *[Launch time: H0 (Vulcain ignition) at 09:33:59 Kourou time (12:33:59 UTC). The countdown was held at H0 − 7 min because visibility criteria weren't met at the opening of the window (08:35 local); the report says the weather was otherwise acceptable. "About an hour" follows from those two times.]*
- *[Timeline (report): nominal until H0 + 36 s; at H0 + 36.7 s (about 30 s after liftoff) the back-up SRI failed; "approx. 0.05 seconds later" the active SRI failed (the report elsewhere says the back-up had ceased "during the previous data cycle (72 milliseconds period)"; script uses "about a twentieth of a second"); the active SRI sent a diagnostic bit pattern read as flight data; full nozzle deflections; angle of attack over 20°; disintegration at about H0 + 39 s; self-destruct on booster separation. The report's "37 seconds" is counted from main engine ignition (H0), so the hook says "after ignition".]*
- *[Altitude: the report gives about 3,700 m in its summary (when it veered off) and "an altitude of 4 km and a distance of 1 km from the launch pad" for the self-destruct. Script: "about four kilometers up".]*
- *[Debris: about 12 km² east of the launch pad, nearly all mangrove swamp or savanna (report). Both SRIs were recovered and "the failure context was precisely determined from memory readouts" (report). Script makes no claim about how long recovery took.]*
- *[Operand Error on conversion of BH (horizontal bias) from 64-bit floating point to 16-bit signed integer; max value 32,767. Seven variables analyzed for operand errors, four protected, three not; the SRI computer's maximum workload target of 80% was a reason given for not protecting all of them. Confirmed in the report: seven variables at risk, protection added to four, three left unprotected; "a maximum workload target of 80% had been set for the SRI computer"; no justification for leaving the three unprotected was found in the source code.]*
- *[Alignment function: meaningful only before liftoff, "serves no purpose" after (report). Kept running for about 40 s of flight (some sources: 50 s after flight mode starts at H0 − 3 s), a requirement from Ariane 4 to allow a quick restart after a late countdown hold. Report: operative for 50 s after flight mode starts (H0 − 3 s on Ariane 5), so about 40 s of flight; normal alignment "takes 45 minutes or more"; the quick-restart feature "was used once, in 1989 on Flight 33". Kept on Ariane 5 "for commonality reasons".]*
- *[Horizontal velocity: the report says Ariane 5's early trajectory gives "considerably higher horizontal velocity values" than Ariane 4. Secondary sources say "up to five times"; script doesn't give a factor.]*
- *[Testing: Ariane 5 trajectory data not in the SRI specification; no closed-loop test with real SRIs and simulated Ariane 5 flight (report; recommendation R2 asks for it). Report: the plan to have the SRIs in the loop was changed in 1992, partly because "the SRIs should be considered to be fully qualified at equipment level"; "had such a test been performed… the failure mechanism would have been exposed". The report's line: the extensive reviews and tests "did not include adequate analysis and testing of the inertial reference system or of the complete flight control system" (report section 3.2; paraphrased in the script).]*
- *[Exception handling: the specification said the SRI processor shuts down after an exception; the board noted the design assumed failures would be random hardware failures. Script paraphrases.]*
- *[Recommendations: 14 in total, R1 "switch off the alignment function of the inertial reference system immediately after lift-off. More generally, no software function should run during flight unless it is needed." Report delivered July 19, 1996, about six weeks after the flight.]*
- *[Cost: about $370 million (rocket and payload) is the figure most often quoted (e.g. ACM SIGSOFT); it is not from the report. Higher figures ($500 million) appear in headlines. Title and hook use "$370 million" / "about three hundred and seventy million dollars" (owner's request); the description should call it an often-quoted estimate for the rocket and payload. Cluster was reportedly uninsured (secondary source; script only hints at it with the insurers joke).]*
- *[Ariane 4 "won about half of the world's commercial satellite launches": ESA and Wikipedia give about 50% of the commercial launch market over its working life (1988–2003; 113 successes in 116 launches).]*
- *[Development: approved in 1987; "nearly a decade of work, and billions of dollars". A total development cost wasn't confirmed by a source here, so no figure is given.]*
- *[Ariane 5 SRI made by Sextant Avionique, software in Ada (secondary sources). Not named in the script.]*
- *[Flight 502: October 30, 1997, reached a lower orbit than planned (roll control problem). Final flight: VA261, July 5, 2023 (22:00 UTC), the 117th. JWST launched December 25, 2021 on VA256; NASA said the precise launch left fuel for well over the planned ten years. NASA (Dec 29, 2021): enough propellant for "significantly more than a 10-year science lifetime"; ESA later cited about 20 years. Script: "many years longer than planned".]*
- *[Cluster: original four spacecraft lost on 501; rebuilt as Cluster II, launched in pairs on Soyuz-Fregat from Baikonur, July 16 and August 9, 2000. The mission ended with re-entries from September 2024 (Salsa) onward; "more than twenty years" is safe.]*
- *[Like-and-subscribe reminders: first after section 5 (about a third of the way in), second in the end card. 20 s end-screen gap after the last line.]*
