# What If GPS Went Down for a Week? (working title)

**Story:** A hypothetical. On a Monday afternoon in April, the GPS ground control system sends a routine update to a satellite, and the update is wrong. By the next day it is on every satellite, and the operators switch GPS off until they can trust it again. That takes a week. We follow the week day by day: what breaks on day one (position), what breaks on day two (time), what never breaks at all, and why the outage outlives the fix. Every step has already happened somewhere, and each one is stamped with its real year. Then the fixes, and the same week replayed with the fixes in place.
**Format:** the channel's "what if" variant (playbook §1). Marked SCENARIO on screen. No adversary: the cause is a software mistake. Ends with the "boring is the goal" replay.
**Length:** about 2,230 words of narration, about 12:35 at ~177 words per minute; with the pauses, the reminder, the two comment clips and the 20 s end screen the video should run about 13:30. That is over the 10–12 minutes first planned; the owner's standing note is that a longer video is fine when the story needs it. Sections 8 and 10 are the first places to trim if a shorter cut is wanted.
**Voiceover cost estimate:** about 12,560 characters at ~0.5 credit each ≈ 6,300 ElevenLabs credits (≈ $1.26), under the 12,000-credit cap. The reminder and comment clips are reused at no cost.
**Narrator:** first person, a 38-year-old engineer. Calm, dry humor, never preachy. Same voice (Davith).
**Rules for this video:**
- Every real event carries its year on screen ("REAL · 2016"). Everything else is marked SCENARIO, with a day counter (DAY 0 to DAY 7).
- The script says out loud where the scenario stretches: for GPS itself the real record is hours; the week is borrowed from Europe's Galileo outage in 2019.
- Only GPS fails. The other satellite systems stay up, and the script says what that saves.
- No death counts, no panic, no people on screen (operators as empty chairs and consoles). Emergency services appear only as "slower", never as casualties.
- The cost figures are attributed to who made them, with their fine print.
- No real company is blamed. Real organizations appear in plain type, through their own statements or the public record. The airline in the Estonia example and the phone maker are not named in the narration.
- The 2014 failure is named as Russia's system because it is the public record of an accident; no country is blamed for anything in the scenario.
- Stands alone: no reference to any other video.

**Sources:** `research.md` (the scenario table "link by link" near the top, then fact tables with what was read at the primary source and what was not).

Section timings are approximate. Text in *[brackets]* is a note, not narration.

---

## 1. Hook (0:00 – 0:25)

Monday afternoon, four thirty, on a Space Force base in Colorado. A computer sends a routine update to a satellite twelve thousand miles up.

The update is wrong.

Nobody knows. Not the operators. Not the satellite. And by this time tomorrow, the same mistake will be on every GPS satellite there is.

## 2. The deal (0:25 – 1:05)

This week hasn't happened. But every piece of it has. A bad upload that reached half the constellation before anyone noticed. A navigation system that told the world its satellites were a hundred miles from where they really were. A backup that failed exactly the way the original did. And a full week of silence.

I'm an engineer, and I like a failure I can study before it happens. So let's run the week, day by day, and put a real date on every step.

And I'll warn you now. The things that break are not the things you'd guess.

*[Music-only pause, ~2 s: title card.]*

## 3. A clock that knows where it is (1:05 – 2:15)

GPS is about thirty satellites, twelve and a half thousand miles up. Each one carries atomic clocks, and each one does a single job. It says: this is where I am, and this is what time it is. Over and over.

Your phone hears at least four of them, compares when each message arrived, and works out where it must be standing. Light covers about a foot in a billionth of a second. So if one satellite's clock is off by a millionth of a second, you're off by a thousand feet.

Now here's the part most people never hear. The satellites don't know where they are. They're told. A control station in Colorado tracks every one of them, predicts its orbit and its clock, and sends up a fresh set of numbers. About once a day, for each satellite.

So GPS isn't really thirty satellites. It's thirty satellites reading out loud from a script. And the script is written on the ground.

One more thing. Because every satellite carries the time, GPS became the world's cheapest good clock. Cell towers use it. Power companies use it. Stock exchanges use it. Most of what GPS does for you has nothing to do with a map.

## 4. Day zero: the upload (2:15 – 3:35)

So. Monday. The operators retire an old satellite. It's routine. But the ground software trips over it, and the next batch of numbers comes out wrong. Not wildly wrong. Wrong in a way that starts small and grows.

The uploads go out on schedule. One satellite, then the next.

If that sounds invented, here's January 2016. The Air Force retired its oldest GPS satellite. It was twenty-five years old. The ground software mishandled the change, and bad timing data started going up with the routine uploads. Fifteen satellites got it, over eight hours.

The error was thirteen microseconds. Thirteen millionths of a second.

I've sat in meetings that wasted a billion times that, and they could have been an email. But GPS promised the time to within forty billionths of a second. This was more than three hundred times past the limit.

And the operators didn't catch it. The technical review says they were unaware of the problem until users started calling.

In 2016, the positions stayed right. Only the time was off. Ours is the other kind.

That has happened too. April 2014. Russia's system, called GLONASS. Every satellite started broadcasting bad orbit data at the same moment. The positions they announced were wrong by as much as a hundred and twenty miles. It lasted about ten hours. There was never an official explanation. The outside experts' best guess was a software update.

## 5. Day one: switched off (3:35 – 5:05)

Tuesday morning. The errors have grown past anything a receiver can shrug off. Maps drift. Some receivers notice and stop listening to GPS. Some don't notice. And some just lock up. In 2014, in one network of about sixty professional receivers, forty percent froze and had to be reset by hand.

By now the operators know. And they have a tool for this. Every satellite can be flagged unhealthy, and receivers are built to ignore a satellite that carries the flag.

So they flag them. All of them.

Think about what that means. GPS isn't broken. It's switched off, on purpose. Because a navigation signal you can't trust is worse than no signal at all.

Next, they try the backup. There's a second control station, in California. In our story it runs the same software. So it makes the same mistake.

Europe's system had that exact day, in November 2018. A piece of ground equipment restarted with its clock set to 1994. They switched to the spare. Same malfunction.

That's the trouble with a backup that's an exact copy. It's an exact copy.

So how long is GPS off? I have to be honest here. For the real GPS, the record is hours. To get a week, I have to stack up bad luck.

But Europe did that for me. July 2019. Their system, Galileo, went down in the middle of an upgrade. It took three separate failures, all at once. Switching to the backup equipment didn't work. And by the time they understood the cause, the system had to be brought back up from scratch.

Six days.

So that's our number. Call it a week.

*[Like-and-subscribe reminder clip, then the comment clip, in a hold after this section.]*

## 6. Day one: where am I? (5:05 – 6:55)

Start with the thing everyone expects. Your phone.

Your phone is fine. A modern phone doesn't listen to one satellite system. It listens to five. Take GPS away, and the blue dot barely notices.

That's the first surprise. The device you'd miss the most has four spares.

Airliners? Still flying. The FAA kept the old radio beacons and the radar for exactly this. In January 2022, a stray transmitter jammed GPS around Denver's airport for thirty-three hours. A later study couldn't find any effect on the flights.

The trouble is the small airports. In America, landing approaches that need GPS now outnumber the old radio kind by about four to one. A lot of small fields have nothing else. In 2024, an airline suspended its route to a city in Estonia for a month. GPS there kept getting jammed, and every approach to that runway needed it.

So on a clear day, the small airports are open. On a cloudy day, they're not.

Ships at sea do fine. Navigators still know how to navigate. The ports are the problem. A big container terminal uses GPS to know where every box is, and the cranes use it to know where they are. In one reported case, a GPS problem at an East Coast terminal stopped two cranes and hobbled two more, for seven hours.

Now it's every big port, for a week. They don't close. They go manual. One expert's estimate: half speed.

Then the farms. It's April. More than half of America's corn acres are planted by tractors that steer themselves by satellite. Some of them can use the other systems. The rest get steered by hand. The rows overlap, and planting slows down, in the weeks when it matters most.

And nine-one-one. The call still connects. But the location that comes with it can get rougher, and the map in the dispatch center loses its moving dots. So dispatchers go back to the oldest question in the business. Where are you?

## 7. Day two: what time is it? (6:55 – 8:05)

Wednesday. Now the real problem shows up. And it has nothing to do with maps.

A cell tower has to agree with its neighbors on the time, to about a millionth of a second. That's how thousands of phones share the same airwaves without talking over each other. And the tower gets that time from a GPS antenna.

When GPS goes quiet, the tower coasts on its own clock. Engineers call that holdover. A good clock can coast for weeks. Most towers don't have a good clock. They have a cheap one.

The best study we have says this. For about a day, nothing happens. From the second day, calls start to drop when you move from one tower to the next, and data slows down. After that, the experts split. One said the networks would fail completely in about two weeks. Others said something would still be working after a month.

And the study adds a line I respect. This has never happened, so nobody really knows.

What we do have is 2016 again. Those thirteen microseconds set off hundreds of alarms at one British phone company. Backup clocks carried the network. The bad data was gone in under fourteen hours. Clearing the alarms took four days.

Anyone who has ever been on call knows that ratio.

## 8. Days three and four: the dogs that didn't bark (8:05 – 9:10)

Here's the second surprise. The two disasters everyone predicts never arrive.

The power grid stays on. The Department of Energy and Homeland Security both said so in 2020, in plain words. The grid will continue to operate. A generator doesn't need a satellite to spin. What the grid loses is its best instruments. When a power line fails, the system that pinpoints the break stops working, and a crew has to go and find it. The lights stay on. The repairs get slower.

And the stock market keeps trading. The exchanges have to stamp every trade to a tiny fraction of a second. So they bought atomic clocks. The experts agreed: trading goes on. And if the clocks ever drifted too far, the regulators would relax the rule before they'd close the market.

Notice the pattern. The people who were told, in writing, that time mattered went out and bought a clock. The people who got the time for free, with the antenna, didn't.

Meanwhile, the slow stuff piles up. Containers. Deliveries. A British study found that factories running on just-in-time deliveries start running out of parts on day one.

*[Music-only pause, ~2 s: the stacked-up port, DAY 4.]*

## 9. Days five to seven: the fix, and the tail (9:10 – 10:10)

Sunday. In Colorado, they've found it. The fix is small. They usually are.

And sending it is fast. In 2016, once the operators had good data, they re-uploaded fifteen satellites in an hour and a half. The whole constellation is an afternoon's work.

Monday, the flags come off. GPS is back. One week, almost to the hour.

Except it isn't over. Because some receivers didn't just lose the signal. They choked on it.

April 2019. The week counter inside the GPS signal rolled over to zero. On schedule. Announced years ahead. That night, New York City's wireless network went down. About ten city agencies depended on it. It was out for eleven days. And the city's own review said a firmware update would have prevented it.

So the signal comes back on Monday. The last receiver comes back whenever somebody drives out to it with a laptop.

## 10. The bill (10:10 – 10:50)

What does a week like that cost?

The best American estimate is about a billion dollars a day, and up to half again as much during spring planting. But read the fine print. That study assumed every satellite system failed, not just GPS. It's an average over a month. And its own authors call it a rough order of magnitude.

Britain ran the numbers for seven days. Seven point six billion pounds. Most of it on the roads, in the ports, and in the emergency services.

Ours is milder than both, because the other systems stayed up. So I'll say billions, and I'll say that I'm guessing.

Not a catastrophe. A very expensive week, caused by a handful of wrong numbers.

*[Music-only pause, ~2 s.]*

## 11. The fixes (10:50 – 12:10)

Here's what bothers me. Almost none of this needs new science.

One. Check the upload before it goes. That was the recommendation after 2016. Test the numbers on the ground, before they're sent to a satellite. And the ground system itself is old. Its replacement was canceled in April 2026, after years of delays and more than six billion dollars.

Two. Don't trust one voice. A receiver that hears four systems can notice when one of them is lying. Your phone already listens to five. A lot of critical equipment listens to one.

Three. Buy the clock. A better clock in a cell tower turns a one-day problem into a one-month problem.

Four. Build a backup that isn't a satellite. America had one. It was called Loran, a chain of radio towers on the ground. The Coast Guard switched it off on February eighth, 2010. In 2018, Congress passed a law ordering a new ground-based backup within two years. It came with six words attached. Subject to the availability of appropriations.

It hasn't been built. Britain, meanwhile, put seventy-one million pounds into its own version in 2025.

Five. Keep the old stuff. That airport in Estonia got its flights back with an old-fashioned radio beacon. It took about a month.

## 12. The replay (12:10 – 12:50)

So run the week again, with all of it in place.

Monday, four thirty. The old satellite is retired. The software trips. The bad numbers come out.

And a checker on the ground compares them with yesterday's, sees they don't fit, and refuses to send them. Somebody gets paged.

But say it slips through anyway. Tuesday morning, receivers notice that one system disagrees with three others, and they stop listening to it. Towers coast on better clocks, with a signal from the ground to keep them honest. Planes fly the old beacons. The ports never notice.

A few days later, GPS comes back. Most people never knew it left.

Boring is the goal.

*[Comment clip, then:]*

## 13. End (12:50 – 13:05)

GPS is free. It's everywhere. And it almost never fails. That's exactly what makes it risky. Nobody decided to depend on it. It was just always there.

If this was useful, please like and subscribe. Thanks for watching.

*[End card: WHAT IF GPS WENT DOWN FOR A WEEK? · SCENARIO · every step has a real date. Then 20 s of end-screen space.]*

---

## Fact-check notes (see `research.md` for sources and confidence)

| Line | Basis | Note |
|---|---|---|
| Space Force base in Colorado; "twelve thousand miles up" | Master control station at Schriever SFB; altitude about 12,550 miles (gps.gov) | A §5. "Four thirty" Mountain time matches the 2016 start (23:26 UTC) |
| "every GPS satellite there is"; "about thirty" | 31 (gps.gov, 2023) to 32 (Coast Guard table, Dec 2026) | A §5. On screen: "about 30" |
| "a hundred miles from where they really were" | GLONASS 2014: "up to about ±200km" (124 miles) | A §2 |
| Atomic clocks; where I am and what time it is; at least four | standard description (gps.gov) | not disputed |
| A foot per billionth of a second; a millionth of a second = a thousand feet | speed of light: 0.98 ft per nanosecond, 984 ft per microsecond | our arithmetic |
| "The satellites don't know where they are. They're told." "About once a day" | "each satellite in the constellation is uploaded at least once per day" (SPS Performance Standard 2020) | A §5. A simplification: satellites store the predictions and replay them |
| Cell towers, power companies, stock exchanges use GPS time | DHS 2020, DOE 2020, Blackett review | B §1–3 |
| 2016: oldest satellite, twenty-five years old | SVN 23, launched Nov 1990, removed 25 Jan 2016 | A §1. Age and the link to the retirement: Air Force release as reproduced by Chronos and GPS World (secondary) |
| "ground software mishandled the change" | Air Force: "an issue in the Global Positioning System ground software" | A §1, secondary reproduction of the release |
| Fifteen satellites over eight hours | Kovach et al. 2016 | A §1, primary read |
| Thirteen microseconds | "approximately -13.0 usec"; Air Force: "13 microseconds" | A §1 |
| "a billion times that" (the meeting joke) | 13 microseconds × 1,000,000,000 = 13,000 s, about 3.6 hours | our arithmetic |
| "promised the time to within forty billionths"; "more than three hundred times" | 40 ns (95%) in the 2008 standard in force in 2016; 13,000 / 40 = 325 | A §6. Today's figure is 30 ns |
| "unaware of the problem until users started calling" | "the operators were unaware of the problem until external user reports arrived at 2SOPS" | A §1, primary read |
| "the positions stayed right" | "The flaws had no impact on GPS positioning and navigation." | A §1 |
| GLONASS: every satellite, same moment, about ten hours, no official explanation, "best guess was a software update" | IGS briefing to the U.S. PNT Advisory Board, June 2014: "probably caused by a software update" | A §2, primary read. Seven satellites recovered earlier; "about ten hours" is the whole event |
| Sixty receivers, forty percent, reset by hand | GPS World analysis | A §2, secondary. On screen: "about 40% of one network's receivers" |
| Unhealthy flag; receivers ignore it | SPS Performance Standard 2020 | A §5 |
| "In our story it runs the same software" | the alternate station at Vandenberg is real; the repeat of the fault is the scenario's assumption | marked SCENARIO; research.md "Honest limits" 3 |
| Nov 2018: clock set to 1994, spare, same malfunction | ESA slides: "Its clock was set to a date in 1994 after a reboot. A swap to the redundant facility led to the same malfunction." | A §3, primary read. "only a few hours downtime" |
| "For the real GPS, the record is hours" | 2016: 13 h 45 min | A §1 |
| Galileo July 2019: during an upgrade, three failures, backup switch failed, from scratch, six days | ESA slides; official notices 11–18 July 2019 | A §3, primary read |
| Phones listen to five systems | a current iPhone lists GPS, GLONASS, Galileo, QZSS, BeiDou (Apple's spec page) | B §8. QZSS is regional; "five" is the maker's list |
| FAA kept the beacons and radar | FAA Navigation Programs Update, April 2026 | B §4, primary read |
| Denver, January 2022, thirty-three hours, stray transmitter | CISA Insights, Dec 2022 | B §4, primary read. "jammed": the transmitter was "errantly broadcasting", an accident |
| "A later study couldn't find any effect on the flights" | London Economics for the RNT Foundation, May 2024: "No effect of the GPS disruption could be observed at either airport" | B §4, secondary |
| Four to one | 4,985 LPV/LP procedures vs 1,290 Cat I ILS (FAA, March 2026) | B §4, primary read (3.9 to 1) |
| Estonia 2024: a month, jammed, approaches needed GPS | Finnair's notice: suspended 29 Apr–1 Jun 2024; "The approach methods currently used at Tartu Airport are based on a GPS signal." | C c1, primary read |
| East Coast terminal, two cranes stopped, two degraded, seven hours | GPS World 2015, reporting a Coast Guard official | B §5, secondary: hence "in one reported case" |
| Ports go manual; half speed | RTI 2019 §9: "would have to use manual means"; one expert: "efficiency of larger ports might drop by 50%" | B §5, primary read |
| More than half of corn acres | USDA ERS: 58.4% of corn acres (2016 survey) | B §6. Data are from 2016–2019 surveys |
| "Some of them can use the other systems" | not checked for farm receivers | hedged on purpose |
| 911: call connects, location rougher, dispatch map | NSTAC 2008; CISA/SAFECOM 2024 | B §7. "can get rougher": modern phones also use Wi-Fi and cell location, so the wording stays soft |
| Tower timing "about a millionth of a second" | DHS 2020: "1.5µs for 4G" | B §1, primary read |
| "Most towers ... have a cheap one" | RTI: "most base stations have relatively low-quality holdover devices" | B §1 |
| A day fine; from the second day drops and slow data; experts split (two weeks vs a month) | RTI 2019, pp. 4-11 to 4-16 | B §1, primary read. DHS 2020 is more optimistic ("days, weeks, and potentially months") and the UK study found five days of holdover: say on screen that sources disagree |
| "This has never happened, so nobody really knows" | RTI: "such a catastrophic failure has never happened before, making the outcome unpredictable" | paraphrase, not a quote card |
| Hundreds of alarms, backup clocks, four days | Blackett review 2018, "A glitch in time" | B §1, primary read |
| "under fourteen hours" | 13 h 45 min | A §1 |
| Grid "will continue to operate" | DHS 2020: "the electric grid will continue to operate"; DOE 2020 | B §2, primary read |
| Fault location stops; crews find it | DOE 2020: traveling-wave fault locators "will not be available"; "manual discovery ... would be required" | B §2 |
| Markets: stamp rules, atomic clocks, trading continues, regulators relax | FINRA 4590, CAT, MiFID II; RTI §7.5 | B §3 |
| Just-in-time factories, day one | London Economics 2017 (UK, all satellite navigation lost) | C a2, primary read |
| Fifteen satellites in an hour and a half | "15 SVs were uploaded, for a rate of 10 uploads/hr" | A §1, primary read |
| NYC, April 2019: eleven days, about ten agencies, firmware | City of New York incident assessment (Gartner), 30 Apr 2019 | A §4, primary read. 6–17 April |
| Rollover "on schedule, announced years ahead" | gps.gov rollover notice | A §4 |
| A billion dollars a day; half again in planting; assumptions | RTI for NIST, June 2019 | C a1, primary read |
| Seven point six billion pounds; roads, ports, emergency services | London Economics 2023 update: £7,644m; 87.6% in those three | C a2, primary read |
| "Ours is milder ... I'm guessing" | our inference; no study prices a GPS-only week | marked SCENARIO |
| Recommendation after 2016 | Kovach et al.: checks "after an upload is prepared and prior to the moment the data are uploaded" | A §1 |
| Replacement canceled April 2026, more than six billion dollars, years of delays | Space Force release, 20 Apr 2026: canceled 17 April, "approximately $6.27 billion"; GAO-27-107676 | A §5, primary read |
| Loran switched off Feb 8, 2010 | Coast Guard release | C b1, primary read |
| 2018 law, two years, six words | 49 U.S.C. 312: "Subject to the availability of appropriations" | C b2, primary read |
| "It hasn't been built" | GAO (page updated Dec 2025): DOT still "working to identify potential GPS backups"; RNT Foundation, June 2026 | C b2. No official statement that it exists was found; DOT's own report could not be opened |
| Britain, seventy-one million pounds, 2025 | gov.uk, 19 Nov 2025 | C b1, primary read |
| Estonia: radio beacon, about a month | Estonian Air Navigation Services: DME available from 1 June 2024 | B §4 |
| "a signal from the ground to keep them honest" (replay) | eLoran as a timing source (FCC 25-20; ATIS 2017 recommendation) | C b1; SCENARIO |

## Comedic lines (for the owner's eye)
1. "I've sat in meetings that wasted a billion times that, and they could have been an email." (thirteen microseconds)
2. "That's the trouble with a backup that's an exact copy. It's an exact copy."
3. "The device you'd miss the most has four spares."
4. "Anyone who has ever been on call knows that ratio." (fourteen hours of bad data, four days of alarms)
5. "The fix is small. They usually are."
6. "The last receiver comes back whenever somebody drives out to it with a laptop."
7. "It came with six words attached. Subject to the availability of appropriations."
