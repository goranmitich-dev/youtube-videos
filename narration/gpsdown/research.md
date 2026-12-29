# GPS down for a week: research

Research date: 2026-12-27 (desktop session). For "What If GPS Went Down for a Week?" (video 17, what-if format). Cause chosen by the owner: a software mistake, a bad upload from the GPS ground control system. No adversary.

## Read this first: how far each fact was checked

Three research passes ran in parallel on 2026-12-27 (Part A: ground-control failures and how GPS control works; Part B: what depends on GPS; Part C: costs, backups and real events). Each row in the tables below names the page that was actually opened and carries one of these labels:

- **primary read**: read on the agency's or publisher's own page or PDF.
- **primary read (via summary)**: the official page was opened, but its text came through the fetch tool's summarizer. Re-check the wording before a quote goes on screen.
- **secondary**: reliable trade or general press, or a third party quoting the original.
- **snippet only**: seen only in a search-result excerpt. A lead, not a fact.
- **unverified / could not open**: listed at the end of each part.

The main session wrote the script from these tables and did not open the pages a second time. Anything that goes on screen as a quote should be one of the **primary read** rows.

## The lead we were given, and what the sources say

The brainstorming lead: "in January 2016 a timing error of about 13 microseconds was broadcast by some GPS satellites during the retirement of an old satellite." **Confirmed, with corrections** (Part A §1):

- Flawed data was on the air from 23:26:18 UTC on 25 January 2016 to 13:11:18 UTC on 26 January (13 h 45 min). 15 satellites carried it; they received it through routine uploads over 8 hours (Kovach et al., ION GNSS+ 2016, hosted by gps.gov: primary read).
- What was wrong was the GPS-to-UTC conversion data, not GPS time itself and not positions: "The flaws had no impact on GPS positioning and navigation."
- The error was about 13.0 microseconds (the raw parameter was −13.7). The promise in force at the time was 40 nanoseconds, so it was about 325 times over.
- The operators "were unaware of the problem until external user reports arrived."
- The link to the retirement of the oldest satellite (SVN 23, launched 1990) and the words "ground software" come from the Air Force press release, which we have only as reproduced in full by Chronos Technology and GPS World (secondary). The technical paper says only "a rare combination of events."

## Honest limits of the scenario (say these in the script)

1. **A week is a stretch for GPS.** The real GPS record for bad broadcast data is hours (2016: under 14). Russia's GLONASS: about 10 hours with every satellite wrong (2014). A whole system out for about a week has happened once: Europe's Galileo, July 2019, six days, and it took three stacked failures during an upgrade (ESA: "No single or double combination of failures would have resulted in a service interruption"). The script says so and borrows Galileo's six days.
2. **Losing the ground does not stop GPS.** Satellites store at least 60 days of data and stay usable for at least 14 days without contact. So the scenario is not "the control station goes dark"; it is "bad data reaches every satellite through the daily uploads, and the operators mark the constellation unhealthy until they can vouch for a new upload."
3. **"The backup station runs the same software and makes the same mistake" is the scenario's assumption.** The alternate master control station at Vandenberg is real (gps.gov); that it would repeat a software fault is our inference. The real precedent is Galileo, November 2018: "A swap to the redundant facility led to the same malfunction" (ESA slides, primary read).
4. **Only GPS fails here.** Galileo, GLONASS and BeiDou stay up, so phones and other multi-constellation receivers keep their position. The big cost study (RTI for NIST, 2019) assumed all satellite navigation was lost, so its "$1 billion a day" is an upper reference for us, not a forecast.
5. **The doom version is not supported by U.S. official sources.** DOE and DHS (2020): the grid "will continue to operate." RTI's finance experts: trading "could continue largely uninterrupted"; finance loss "Negligible." Denver (33 h, 2022) and Dallas (about 24 h, 2022): no measurable effect on flights. The exposed parts are cell-tower timing, 911 and dispatch location, big container ports, GPS-only airport approaches, precision farming, and GPS-only receivers that crash or need a manual reset.
6. **Claims to keep out** (details in each part's "wrong or shaky" list): "13 of 16 critical sectors" (no DHS source found); San Diego 2007 "chaos" (the Coast Guard called it exaggerated); ATMs and card payments stopping (no source); "$1.5 billion a day in planting season" (the report says "as much as 50% higher"); Dallas "44 hours"; the Newark "trucker" (a pickup driver, a proposed fine); "NIST feeds the stock exchange over fiber" (that service uses GPS common-view); Azerbaijan Airlines 8243 (deaths: do not use).
7. **News since mid-2026 worth using:** the next-generation ground system, OCX, was canceled on 17 April 2026 after about $6.27 billion (Space Force release and GAO-27-107676, both primary read). GPS still runs on the older system (AEP), now being modernized. The operating unit has been the 2nd Navigation Warfare Squadron (Mission Delta 31) since October 2024; it was 2 SOPS in 2010 and 2016.

## The scenario, link by link

| Step in the scenario (SCENARIO) | Real event behind it (REAL) | Where |
|---|---|---|
| A routine change on the ground (retiring an old satellite) makes the ground software produce a bad data set | GPS, 25–26 Jan 2016: Air Force release ties the bad data to the removal of SVN 23 and to "an issue in the Global Positioning System ground software" | A §1 |
| The bad data goes up with the routine daily uploads, satellite by satellite | 2016: "Over the course of 8 hours, 15 satellites were uploaded with this incorrect UTCO data"; each satellite is uploaded "at least once per day" | A §1, §5 |
| The operators don't notice; users do | 2016: "unaware of the problem until external user reports arrived" | A §1 |
| This time it is position data, and it is badly wrong | GLONASS, 1–2 Apr 2014: all satellites, "position errors up to about ±200km", about 10 hours; "probably caused by a software update" (IGS briefing; no official Russian statement) | A §2 |
| Some receivers lock up and need a manual reset | 2014: about 40% of roughly 60 receivers in one network stopped tracking and needed a manual reset (GPS World, secondary) | A §2 |
| Operators mark the satellites unhealthy; receivers ignore them | Health flags and manual removal from service, SPS Performance Standard 2020 | A §5 |
| The backup makes the same mistake | Galileo, Nov 2018: clock "set to a date in 1994 after a reboot. A swap to the redundant facility led to the same malfunction." | A §3 |
| The outage lasts about a week | Galileo, 11–17 July 2019: six days; three stacked failures; "Normal rapid recovery actions based on switching to redundant facilities were not successful" | A §3 |
| Phones keep their location | iPhone lists "GPS, GLONASS, Galileo, QZSS, and BeiDou" | B §8, §10 |
| Airliners keep flying on old radio aids and radar | FAA retains DME, VOR, ILS, radar (FAA slides, April 2026); Denver, Jan 2022, 33 hours (CISA), no observable effect on flights (London Economics for RNT Foundation, secondary) | B §4 |
| Small airports with GPS-only approaches close in bad weather | Tartu, Estonia: Finnair suspended flights 29 Apr–1 Jun 2024 (the cause there was interference); fixed with DME from 1 June. U.S.: 4,985 LPV/LP procedures vs 1,290 Cat I ILS | B §4, C c1 |
| Ports slow down; cranes lose position | East Coast terminal, more than seven hours, two cranes stopped and two degraded (GPS World 2015, secondary); RTI: ports "would have to use manual means", one expert: efficiency down 50% | B §5 |
| Planting slows | USDA ERS: auto-steer and guidance on 58.4% of corn acres (2016 survey); RTI: impacts "as much as 50% higher" in planting season | B §6 |
| 911 location and dispatch maps degrade | NSTAC 2008; CISA/SAFECOM 2024 | B §7 |
| Cell towers coast for about a day, then degrade | RTI 2019: "24 hours unaffected", "24 to 48 hours before it begins to steadily degrade"; experts split on the end state; "such a catastrophic failure has never happened before" | B §1 |
| Timing alarms outlast the fault | 2016: "hundreds of timing equipment alarms" at a UK telecom operator; "it still took four days to clear alarm logs" (Blackett review, primary read) | B §1 |
| The grid stays on, with worse instruments | DOE 2020; DHS 2020: "the electric grid will continue to operate" | B §2 |
| Markets keep trading | RTI 2019 §7.5; FINRA 50 ms; CAT 100 µs; MiFID II 100 µs | B §3 |
| Factories on just-in-time delivery run short | London Economics 2017: "would likely run out of inputs on the first day" (UK, all satellite navigation lost) | C a2 |
| Re-uploading is fast once good data exists | 2016: "15 SVs were uploaded, for a rate of 10 uploads/hr" | A §1 |
| Receivers stay broken after the signal is back | New York City Wireless Network, down 6–17 Apr 2019 after the week-number rollover; "could have been prevented by the timely update of the GPS component firmware" (city's assessment, primary read) | A §4, C c7 |
| The bill | RTI: "$1 billion per-day impact" (30-day average, U.S. private sector, all GNSS lost, "rough order of magnitude"); UK 2023: £7,644m for seven days | C a1, a2 |
| Fix: check the upload before sending | Kovach et al.: "data checks that can be performed in the control segment after an upload is prepared and prior to the moment the data are uploaded" | A §1 |
| Fix: a backup that isn't a satellite | Loran-C ended 8 Feb 2010 (Coast Guard); 49 U.S.C. 312 (2018): in operation within 2 years, "Subject to the availability of appropriations"; GAO: DOT still researching backups; UK: £71 million for eLoran, 19 Nov 2025 | C b1, b2 |
| Fix: better clocks | RTI: cheap holdover "a few hours", rubidium or cesium "several weeks to over a month" | C b6 |
| Fix: keep the old aids | Tartu's DME; FAA's retained network | B §4 |
| The ground system is old | OCX canceled 17 Apr 2026 after about $6.27 billion; original plan: ready by June 2017 (GAO) | A §5 |

---


# Part A

## Original title: Research A: real precedents for "GPS down worldwide for a week" (bad ground upload)

Compiled 2026-12-27. Every row lists the URL actually opened. "How far checked" uses:

- **primary read** = read on the agency's or publisher's own page or PDF (PDF text extracted and read in full where noted).
- **secondary** = trade press, reliable press, or a third party quoting the original.
- **search snippet only** = seen only in a search-engine summary, page not opened. Treat as unverified.
- **could not open** = fetch failed (listed again at the end).

Notes on access: gps.gov was reorganized in 2025. Old gps.gov paths now return 404; the same paths work on `archive.gps.gov`. insidegnss.com, bbc.com, web.archive.org and several .mil mirrors blocked automated reading.

---

#### 1. GPS UTC offset anomaly, January 25–26, 2016

Best source: Kovach, Mendicki, Powers, Renfro, "GPS Receiver Impact from the UTC Offset (UTCO) Anomaly of 25-26 January 2016," ION GNSS+ 2016 (Aerospace Corp., USNO, ARL:UT), hosted by gps.gov. Read in full (9 pages).

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| Start and end of the bad broadcast | "Beginning at 23:26:18 on 25 January 2016, flawed UTCO data was broadcast in LNAV … until 13:11:18 on 26 January 2016" (13 h 45 min) | https://archive.gps.gov/systems/gps/performance/2016-UTC-offset-anomaly-impact.pdf | primary read |
| Number of satellites | "Overall 15 SVs were affected." Table 2 lists them (PRNs 3, 6, 9, 10, 11, 13, 14, 20, 23, 24, 25, 26, 27, 28, 29) | same | primary read |
| Per-satellite duration | From 5 h 00 (PRN 23) to 13 h 30 (PRN 10); Table 2 | same | primary read |
| How the bad data spread | "Over the course of 8 hours, 15 satellites were uploaded with this incorrect UTCO data." | same | primary read |
| What was wrong | The UTC offset data set (WNt, tot, A0, A1) in LNAV subframe 4, page 18. Bad set "EE": A0 = -1.36960298e-05 s, reference time 05/11/14 00:00:00 (almost two years stale) | same (Table 3) | primary read |
| 13.0 vs 13.7 µs | "the UTCO value … is approximately -13.0 usec. This is noticeably different than the A0 value of -13.7 usec" (receivers that ignored the A1 rate term saw -13.7) | same | primary read |
| Position not affected | "The flaws had no impact on GPS positioning and navigation." Also: "GPS time (tGPS) was unaffected." | same | primary read |
| Who was hit | "Many precise timing and time interval (PTTI) users were adversely affected by the -13 usec error" | same | primary read |
| Many receivers were fine | "a significant number of user receivers recognized the flawed UTCO data and did not use the anomalous UTCO data" | same | primary read |
| A good data set was always visible | "all users worldwide always had access to at least one correct UTC data set in addition to the flawed data set" | same | primary read |
| Operators did not notice it themselves | "the operators were unaware of the problem until external user reports arrived at 2SOPS" | same | primary read |
| How it was fixed | "uploads stopped until the problem was corrected, and over the next few hours all satellites were uploaded with correct UTCO information" | same | primary read |
| Speed of the fix | "During the period of roughly 11:30-13:00 of 26 January 2016, 15 SVs were uploaded, for a rate of 10 uploads/hr." | same | primary read |
| Normal upload rate | "Typically, GPS SVs are uploaded once/day. There are 30 SVs so that works out to about 1.25 uploads/hr." | same | primary read |
| Cause as worded by the authors | "A rare combination of events led to the computation of an incorrect UTCO data set." (Paper does not name SVN 23 as the trigger; the USAF release does) | same | primary read |
| Recommended fix on the ground side | "data checks that can be performed in the control segment after an upload is prepared and prior to the moment the data are uploaded" | same | primary read |
| Official USAF press release (full text reproduced inside Chronos case study) | "Further investigation revealed an issue in the Global Positioning System ground software which only affected the time on legacy L-band signals." | https://rntfnd.org/wp-content/uploads/26-January-2016-GPS-Event.pdf | secondary (Chronos Technology case study quoting the release in full; USAF/NAVCEN original not found online) |
| USAF: trigger | "This change occurred when the oldest vehicle, SVN 23, was removed from the constellation." | same | secondary (quoted release) |
| USAF: size | "the coordinated universal time timing signal was off by 13 microseconds which exceeded the design specifications" | same | secondary (quoted release) |
| USAF: times | Verified "On 26 January at 12:49 a.m. MST" (07:49 UTC); "The issue was resolved at 6:10 a.m. MST" (13:10 UTC). About 5 h 20 min from verification to fix | same; also https://www.gpsworld.com/world-dodges-gps-bullet/ | secondary (two independent reproductions agree) |
| USAF: not an attack | "the timing error is not attributable to any type of outside interference such as jamming or spoofing" | same | secondary (quoted release) |
| USAF: stopgap | "Operator procedures were modified to preclude a repeat of this issue until the ground system software is corrected" | same | secondary (quoted release) |
| SVN 23 retirement times | "marked unusable at 15:36 UTC on 25th January and decommissioned at 22:00 UTC later that same day" (NANU 2016008) | https://rntfnd.org/wp-content/uploads/26-January-2016-GPS-Event.pdf | secondary (Chronos citing NANU; NANU itself not opened) |
| SVN 23 background | Launched Nov 1990, first Block IIA; PRN 32 since 2008 | https://archive.gps.gov/cgsic/meetings/2016/curry.pdf (Chronos slides at CGSIC, Sept 2016) | secondary (hosted on gps.gov, authored by Chronos) |
| First alarm seen by Chronos | "26 January 2016 00:21 First UK based alarm message logged by Chronos"; first customer call 02:00 UTC | https://rntfnd.org/wp-content/uploads/26-January-2016-GPS-Event.pdf | primary read (Chronos's own case study, Feb 2016) |
| Chronos: scale of effects | "During the whole course of the event more than 2000 alarms and report messages were dealt with." Another customer: "nearly 2500 alarms" | same | primary read (Chronos) |
| Chronos: telecom effect | "Roughly 40 elements entered holdover due to lack of backup inputs." Customers included UK fixed-line, mobile, and a "London transportation network communications system" | same | primary read (Chronos) |
| Chronos: no traffic loss on its supported networks | "ensured that the problem did not escalate to a traffic impacting situation" | same | primary read (Chronos) |
| Chronos: tail of the event | Events "up to the early hours of the 28th"; USAF statement "not until the 27th Jan" | same; and curry.pdf slides | primary read (Chronos) |
| First public report of the jump | time-nuts list, Paul Boven, "Tue Jan 26 10:12:41 EST 2016 -13.7 µsec jump" | https://archive.gps.gov/cgsic/meetings/2016/curry.pdf | secondary (Chronos slide citing the list; list page itself returned 404) |
| Meinberg (timing receiver maker) | "sporadic time jumps of ~13 microseconds"; several hundred customer reports; began about 02:00 UTC, normal about 12:00 UTC | https://www.meinbergglobal.com/english/news/global-gps-time-anomaly-on-tue-jan-26th.htm | primary read (Meinberg's own notice; figures via page summary) |
| NIST paper | Yao, Lombardi, Novick, Patla, Sherman, Zhang, "The effects of the January 2016 UTC offset anomaly on GPS clocks monitored at NIST," ION PTTI 2017. Abstract: many thousands of GPS clocks in error by about -13 µs; 15 satellites, "half of the available constellation" | https://www.nist.gov/node/1232761 | primary read (abstract page only; full PDF not opened) |
| BBC DAB radio | BBC spokesman: "The outages were caused by a rogue GPS satellite (SVN23), which was taken out of service in the evening of 26 January." | https://www.radioworld.com/trends-1/gps-anomalies-caused-problems-for-dab-around-the-uk | secondary (Radio World, Feb 5, 2016). Note the BBC date is off by a day; see corrections |
| "12 hours of problems" | Chronos CEO Charles Curry to BBC: "What we saw was about 12 hours of problems" | https://rntfnd.org/2016/02/04/gps-error-caused-12-hours-of-problems-for-companies-bbc-com/ | secondary (RNTF excerpt of the BBC article; bbc.com could not be opened) |
| Later gps.gov verdict | No violation of the performance standard "for receivers that honor the UTC offset data set fit interval" | https://archive.gps.gov/systems/gps/performance/ | primary read |

---

#### 2. GLONASS, April 1–2, 2014

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| Start, scope | "April 1, 21:00 GLONASS starts transmitting 'infected' Broadcast messages simultaneously from all satellites." | https://archive.gps.gov/governance/advisory/meetings/2014-06/beutler1.pdf (G. Beutler et al., IGS, briefing to the US PNT Advisory Board, June 2014) | primary read (slides, text extracted) |
| Size of the error | "Bad Broadcast Messages (resulting in satellite position errors up to about ±200km)" | same | primary read |
| End | Back to "normal" around 7h UT of April 2 (about 10 hours) | same | primary read |
| Not all at once on recovery | Satellites 6, 7, 8, 14, 15, 23, 24 "back to normal before end of April 1st (UTC)" | same | primary read |
| Probable cause | "probably caused by a software update, activated on April 1st"; "was not a joke" | same | primary read (the authors' inference, not a Russian statement) |
| GPS World analysis | Start 21:15 UTC; last satellite fixed 07:30 UTC April 2; errors up to ±200 km per coordinate; two satellites fixed after about one hour | https://www.gpsworld.com/the-system-glonass-in-april-what-went-wrong/ | secondary |
| Receiver effects | About 40% of roughly 60 receivers in a Swiss-area network stopped tracking GLONASS and GPS and needed a manual reset | same | secondary |
| No official notice | The event "was not reported through the official Russian channel"; no advisory was issued | same | secondary |
| Human-error account | Javad Ashjaee (JAVAD GNSS): "One engineer made a mistake and uploaded the wrong software." Said 11 hours to find and fix | same | secondary (industry figure, not an official statement) |
| IGS mail | "the uploaded navigation messages had an incorrect applicability times"; "The conclusion is that the IGS was not affected" | https://lists.igs.org/pipermail/igsmail/2014/000731.html (IGSMAIL-6897, N. Romero, Apr 12, 2014) | primary read |
| Second GLONASS failure, April 14, 2014 | Reported in trade press; not confirmed in any page I opened | (GPS World "GLONASS Fumbles Forward", not opened) | search snippet only |
| Roscosmos / official Russian statement | None found | — | not found |

---

#### 3. Galileo: July 2019 outage, plus November 2018 and December 14, 2020

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| Official cause wording (GSA, July 18, 2019) | "an equipment malfunction in the Galileo ground infrastructure, affecting the calculation of time and orbit predictions" | https://www.euspa.europa.eu/newsroom-events/news-archive/galileo-initial-services-have-now-been-restored | primary read |
| NAGU 2019025 (degradation) | Published 2019-07-11 14:45 UTC; event start 2019-07-11 01:00 UTC; all satellites; "USERS MAY EXPERIENCE SERVICE DEGRADATION ON ALL GALILEO SATELLITES" | https://www.gsc-europa.eu/notice-advisory-to-galileo-users-nagu-2019025 | primary read |
| NAGU 2019026 (outage) | Published 2019-07-13 20:15 UTC; event start 2019-07-12 01:50 UTC; "USERS EXPRIENCE A SERVICE OUTAGE. THE SIGNALS ARE NOT TO BE USED." [sic] | https://www.gsc-europa.eu/notice-advisory-to-galileo-users-nagu-2019026 | primary read |
| NAGU 2019027 (restored) | Published 2019-07-18 08:20 UTC; event start 2019-07-17 20:52 UTC; "THE SERVICE IS RESTORED. USERS MAY EXPERIENCE SERVICE INSTABILITY UNTIL FURTHER NOTICE." | https://www.gsc-europa.eu/notice-advisory-to-galileo-users-nagu-2019027 | primary read |
| Search and Rescue kept working | The SAR service "remains operational" | https://www.gsc-europa.eu/node/6817 | primary read |
| ESA account: when | "On 10 July 2019, during the system upgrade, a service incident occurred in the Galileo ground infrastructure." | https://airdrive.eventsair.com/eventsairwesteuprod/production-nikal-public/a61e38d06f884a608e128d4f730bd5f0 (ESA slide deck "Lessons Learned from the Galileo programme"; text extracted) | primary read (ESA-authored slides on a conference file host; event and date of the talk not shown, later than 2022) |
| ESA: length | "it resulted in a six-day interruption of the Galileo initial navigation and timing services" | same | primary read |
| ESA: three causes | "Mishandling on a temporary equipment installed for the sequential upgrade exercise"; "Technical anomaly on an important equipment to establish the Galileo reference time"; "Non-nominal configuration" of that equipment | same | primary read |
| ESA: needed three failures | "No single or double combination of failures would have resulted in a service interruption" | same | primary read |
| ESA: exact moment | "system losing capability of generating navigation messages on July 11, 0:50 UTC" | same | primary read |
| ESA: why recovery was slow | "Normal rapid recovery actions based on switching to redundant facilities were not successful" | same | primary read |
| ESA: why it took days | "Once the root cause of the incident was understood, any capacity of rapid system convergence had already elapsed" | same | primary read |
| ESA: reduced redundancy | "Due to this exercise, there was a temporary reduced redundancy of the control centers" | same | primary read |
| Inquiry board (summary via ESA) | Recommended to "improve service continuity, system stability and system resilience" and "ensure prompt and structured institutional communication" | same | primary read (ESA summary; the board's report itself was not found published) |
| Inquiry board announced | "We will set an Independent Inquiry Board to identify the root causes of the major incident." | https://www.euspa.europa.eu/newsroom-events/news-archive/galileo-initial-services-have-now-been-restored | primary read |
| Operator's statement | Incident "occurred on 10th July 2019 lasting for one week"; root cause detail "still under discretion of the EC" | https://spaceopal.com/galileoboard/ (Dec 23, 2019) | primary read (Spaceopal, the service operator) |
| Sites | Malfunction of "some equipment in the Galileo control centres" at Fucino, Italy, and Oberpfaffenhofen, Germany | https://www.dlr.de/en/latest/news/2019/03/20190719_european-galileo-satellite-navigation-systems-resumes-initial-services | primary read (DLR, July 19, 2019) |
| "Precise Timing Facilities" named as the failed element | Both PTFs (Fucino, Oberpfaffenhofen) said to be affected | https://www.gpsworld.com/galileo-picks-itself-up-and-moves-on/ | secondary (not in any official text I opened) |
| "Mistake of a single person" (Pierre Delsaux, EC) | Reported second-hand | https://berthub.eu/articles/posts/galileo-accident | secondary (blog citing GPS World) |
| Bonus: November 2018 Galileo incident | "Its clock was set to a date in 1994 after a reboot. A swap to the redundant facility led to the same malfunction." | ESA slide deck above | primary read |
| November 2018 cause | "the incident resulted from an integer overflow" in an SNTP equation; "only a few hours downtime" | same | primary read |
| Dec 14, 2020: NAGU 2020021 | Event 2020-12-14 00:00 to 06:12 UTC, all satellites; "ALL SATELLITES PROVIDING NOMINAL SIGNALS AS OF 2020.12.14 AT 06:55 UTC." | https://www.gsc-europa.eu/notice-advisory-to-galileo-users-nagu-2020021 | primary read |
| Dec 14, 2020: cause | "abnormal behaviour of a ground atomic clock in the time determination function" | https://gsc-europa.eu/node/7082 | primary read |

---

#### 4. Other real cases

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| **Jan 2010 ground upgrade (AEP 5.5C)**: date | "On January 11, 2010" the GPS Wing and 2 SOPS loaded AEP 5.5C; problems for "one manufacturer" of SAASM receivers | https://www.gpsworld.com/?p=10475 (Alan Cameron, Mar 1, 2010) | secondary |
| Air Force confirms the release touched user interfaces | "Unlike the January release, known as Architecture Evolution Plan 5.5C, this release, known as 5.5D, does not affect any user interfaces" (Col. David Buckman) | https://www.af.mil/News/Article-Display/Article/117431/global-positioning-system-continues-improvement-initiative/ (Mar 4, 2010) | primary read |
| Scale | "rendered as many as 10,000 U.S. military GPS receivers useless for days"; 8,000 to 10,000 "out of more than 800,000" | https://phys.org/news194621073.html (AP, Dan Elliott, June 1, 2010) | secondary |
| Recovery time | Air Force: "less than two weeks" to identify the cause and begin a temporary fix | same | secondary |
| Testing gap | Air Force "hadn't tested the affected receivers" before installing | same | secondary |
| System affected | Navy X-47B drone program affected; "caused no program delays" | same | secondary |
| No rollback | The GPS Wing did not revert to AEP 5.4 | https://www.gpsworld.com/?p=10475 | secondary |
| **Jan 1, 2004 SVN 23** | "1st January 2004 … PRN23 Atomic Clock failure … Major GPS failure in BT network … NANU2004001" | https://archive.gps.gov/cgsic/meetings/2016/curry.pdf | secondary (Chronos slide; no NANU or official analysis opened; size and duration of error NOT verified) |
| SVN 23 retired from PRN 23 | "GPS Satellite SVN23 (PRN23) was decommissioned from active service on JDAY 044 (13 Feb 04) as of 2200z." (NANU 2004021) | https://lists.igs.org/pipermail/igsmail/2004/006211.html | primary read (NANU text relayed on IGS mail) |
| **April 2019 week-number rollover**: time | Rollover occurred at "23:59:42 UTC on April 6, 2019" | https://www.gps.gov/news/gps-week-number-rollover | primary read |
| Next rollover | "next rollover on November 20, 2038" (legacy C/A signal) | same | primary read |
| NYC Wireless Network | "On April 6, 2019, the New York City Wireless Network (NYCWiN) experienced a networkwide service interruption. NYCWiN was not fully restored until April 17, 2019." | https://www.nyc.gov/assets/home/downloads/pdf/office-of-the-mayor/nycwin-incident-assessment.pdf (Gartner for City of New York, Apr 30, 2019) | primary read (PDF text extracted) |
| NYCWiN cause | "reportedly due to a GPS technology failure caused by the GPS Week Number Rollover"; "could have been prevented by the timely update of the GPS component firmware" | same | primary read |
| NYCWiN reach | "Approximately 10 City agencies, including those responsible for public safety" | same | primary read |
| Boeing 787s in China | "At least 15 Boeing 787 Dreamliners are grounded in China" | https://rntfnd.org/2019/04/09/multiple-boeing-787s-get-grounded-in-china-due-to-gps-issue-simple-flying/ | secondary, weak (RNTF repost of Simple Flying; no airline, Boeing or regulator source) |
| **June 2019 Collins Aerospace receivers**: what | GPS-4000S (P/N 822-2189-100) and GLU-2100 (P/N 822-2532-100) | https://www.aopa.org/news-and-media/all-news/2019/june/14/collins-aerospace-seeks-fix-for-gps-reception-problem ; https://nbaa.org/aircraft-operations/communications-navigation-surveillance-cns/global-positioning-system-gps/nbaa-actively-engaged-faa-collins-aerospace-resolve-gps-receiver-disruption/ | secondary (AOPA, NBAA) |
| Collins cause | "a software calculation of UTC time for the week of June 9, 2019 to June 15, 2019 causes a reset condition" | AOPA link above | secondary (AOPA quoting Collins) |
| Collins dates | From 00:00 UTC June 9; units could be powered again "after 00:10 UTC June 16" | AOPA link above | secondary |
| Flight effects | "briefly grounded entire fleets of regional jets"; FAA command center issued a blanket waiver June 9 | https://www.gpsworld.com/ads-b-problem-with-gps-stems-from-faulty-receiver/ (June 11, 2019) | secondary; no flight counts found |
| It was the receiver, not GPS | RNTF: a "bad update to a large class of aviation receivers" | same | secondary |

---

#### 5. How GPS control works

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| Operator | "GPS is operated and maintained by the U.S. Space Force." | https://www.gps.gov/control-segment | primary read |
| Squadron today | "2nd Navigation Warfare Squadron (2 NWS): Operates the Global Positioning System (GPS) satellite constellation" | https://www.ussf-cfc.spaceforce.mil/About-Us/Fact-Sheets/Display/Article/3878190/mission-delta-31-pnt-scn-integrated-mission-delta (current as of Oct 2025) | primary read |
| Mission Delta 31 | "The Delta was officially designated as Mission Delta 31 on Oct. 15, 2024." Provisional PNT Delta activated Oct. 13, 2023 | same | primary read |
| 2 SOPS became 2 NWS on Oct 15, 2024 | Wikipedia, via search summary | https://en.wikipedia.org/wiki/2nd_Navigation_Warfare_Squadron | search snippet only (the 2 NWS name itself is primary, row above) |
| Reserve partner | gps.gov names "2 NWS and 19 SOPS (Team Blackjack)" at Schriever Space Force Base, Colorado | https://www.gps.gov/control-segment | primary read |
| Master control station | "The MCS is located at Schriever Air Force Base, Colorado, and is the central control node for the GPS satellite constellation." 24/7 operation | https://archive.gps.gov/technical/ps/2020-SPS-performance-standard.pdf (SPS PS 5th ed., Apr 2020, §1.6) | primary read (PDF text extracted) |
| Alternate station | "alternate master control station at Vandenberg AFB California"; "Backed up by a fully operational alternate master control station" | https://archive.gps.gov/systems/gps/control/ ; https://www.gps.gov/control-segment | primary read |
| Monitor stations | Archive page: "16 sites: 6 from the Air Force" plus 10 NGA. Current page: "17 sites: 6 from the Air Force plus 11 from NGA" (its overview line still says 16) | same two pages | primary read (the two official pages disagree: 16 vs 17) |
| Ground antennas | "11 command and control antennas": 4 dedicated GPS antennas plus 7 Air Force Satellite Control Network tracking stations | same | primary read |
| Upload frequency | "During normal operations, each satellite in the constellation is uploaded at least once per day." | SPS PS 2020, §A.4.3.2 | primary read |
| Upload frequency (2) | "Under normal conditions, the CS will provide daily uploads to each SV" | https://archive.gps.gov/technical/icwg/IS-GPS-200N.pdf (IS-GPS-200N, Aug 1, 2022, §6.3.3.1) | primary read (PDF text extracted) |
| Satellites, official page | "a total of 31 operational satellites in the GPS constellation" as of July 3, 2023 | https://www.gps.gov/space-segment | primary read (figure is dated 2023) |
| Satellites, latest | NAVCEN status table lists 32 satellites (11 IIF, 4 IIR, 7 IIR-M, 10 GPS III) | https://www.navcen.uscg.gov/gps-constellation (opened 2026-12-27) | primary read (count made by the page-reading tool; recheck by eye before quoting) |
| Satellites, press | "The Space Force operates 32 GPS satellites, nine of which are GPS III models" | https://www.airandspaceforces.com/pentagon-eyes-canceling-troubled-gps-ground-system (Mar 27, 2026) | secondary |
| Orbit | "an altitude of approximately 20,200 km (12,550 miles)"; "Each satellite circles the Earth twice a day"; six planes; 24-slot baseline, effectively 27 | https://www.gps.gov/space-segment | primary read |
| Minimum promise | "at least 24 operational GPS satellites, 95% of the time" | same | primary read |
| **Without ground contact: 60 days** | "All SVs have the capability to support operation for at least 60 days without contact from the CS." | IS-GPS-200N, §20.3.2 | primary read |
| Block IIR/IIR-M | "capability of storing at least 60 days of navigation data … to provide positioning service without contact from the CS for that period" | IS-GPS-200N, §6.3.3.1 | primary read |
| Block IIF, GPS III | "These SVs will provide at least 60 days of positioning service without contact from the CS." | IS-GPS-200N, §6.2.2.2.5–6 | primary read |
| Accuracy degrades | "the user range error (URE) of the SV will increase, causing a positioning service accuracy degradation" | IS-GPS-200N, §6.3.3.1 | primary read |
| Guaranteed usable period | "All satellites will provide a usable (i.e., healthy or marginal) C/A-code signal for at least 14 days in the extended operations mode" | SPS PS 2020, §A.4.3.2 | primary read |
| How bad after 14 days | "388 m 95% Global Statistic URE during Extended Operations after 14 Days without Upload" (vs 7.0 m normal) | SPS PS 2020, Table 3.4-1 | primary read |
| "Graceful degradation" | Loss of uploads "could occur as the result of total loss of the Control Segment due to a natural or man-made disaster"; "the UERE will degrade gracefully over time" | SPS PS 2020, §A.4.3.1 | primary read |
| Whole-constellation extended operations | "the entire constellation is operating in extended operations mode (which has never happened)" | Kovach et al. 2016 (URL in section 1) | primary read |
| Block IIR "Autonav" 180 days | "Operate Autonomously for 180 days without Ground Contact in Autonav Mode"; "Operate Accurately for 14 Days in a 'Block II' (Non-Autonav) Mode" | https://web.stanford.edu/group/scpnt/pnt/PNT09/presentation_slides/5_Brodie_History_GPS_Payload.pdf (ITT Space Systems, the payload builder, Oct 2009) | primary read for the design figure. Whether Autonav is switched on in service: NOT verified, and IS-GPS-200N does not mention 180 days |
| Health flags | Four signal health states: "healthy", "marginal", "unhealthy" (and untrackable). A standard receiver "excludes marginal and unhealthy" signals | SPS PS 2020, §2.3.2 and §3 | primary read |
| Ground can pull a satellite | "the CS will respond to the failure by manually removing the satellite from service in a prompt manner" | SPS PS 2020, §1.6 | primary read |
| Fast kill switch ("SatZap") | Commanding the satellite to non-standard codes: "SatZap is a much quicker method of intervening" than an upload to set it unhealthy | SPS PS 2020, Appendix A | primary read |
| Contingency uploads | "an unscheduled contingency upload may be performed to refresh the satellite's NAV message data" | SPS PS 2020, §1.6 | primary read |
| RAIM | The standard discusses receiver autonomous integrity monitoring; test paradigm is a single-satellite fault | SPS PS 2020, Appendices A and B | primary read (my summary; RAIM is built for one bad satellite, not a fault common to all) |
| **OCX: canceled** | "program was cancelled by the Defense Acquisition Executive on April 17" (2026) | https://www.spaceforce.mil/News/Article-Display/Article/4465024/ussf-terminates-program-for-the-global-positioning-system-next-generation-opera/ (Apr 20, 2026) | primary read |
| OCX cost | "As of January 2026, the program cost was approximately $6.27 billion" | same | primary read |
| OCX reason | "We discovered problems across a broad range of capability areas that would put current GPS military and civilian capabilities at risk." (Col. Stephen Hobbs, Mission Delta 31) | same | primary read |
| What runs GPS now | Current system is "the Architecture Evolution Plan" (AEP); "we will continue enhancing the current control system" | same | primary read |
| GAO-27-107676 | "Precision Navigation Systems: Challenges Remain with Fielding New Capabilities," Oct 7, 2026. Original plan: ready "by June 2017"; accepted "in July 2025"; OUSD(A&S) "directed the Air Force to formally terminate the OCX program" in April 2026 | https://files.gao.gov/reports/GAO-27-107676/index.html | primary read |
| GAO-27-107676 finding | Space Force analysis: "completing OCX was a higher risk than modifying OCS-AEP"; replacement effort is AEP Modernization (AEP-M) | same | primary read |
| GAO-19-250 | May 21, 2019: OCX "already delayed approximately 5 years"; about $2.5 billion cost growth | https://www.gao.gov/products/gao-19-250 | primary read |
| GAO-24-106841 | Sept 9, 2024: ground segment had "multiple delays"; acceptance projected by December 2025 | https://www.gao.gov/products/gao-24-106841 | primary read |
| OCX original plan | RTX (Raytheon) selected 2010; expected 2016 at $3.7 billion; Nunn-McCurdy breach 2016 | https://www.airandspaceforces.com/pentagon-eyes-canceling-troubled-gps-ground-system | secondary |
| After cancellation | Lockheed Martin got a further $199 million for AEP-M; OCX "10 years late", cost rose "from $3.7 billion to $6.27 billion" | https://www.airandspaceforces.com/space-force-new-gps-ground-architecture-plan/ (Oct 7, 2026) | secondary |
| "12 years late, $10 billion" (GAO, June 2025, via Breaking Defense) | Not confirmed | — | search snippet only |

---

#### 6. What the US government promises (SPS Performance Standard, 5th edition, April 2020)

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| Edition in force | 5th Edition, Apr 2020: "is currently in effect and supersedes all prior versions" | https://archive.gps.gov/technical/ps/ | primary read |
| UTC accuracy | "30 ns 95% Global Statistic UTCOE during Normal Operations at Any AOD" (Table 3.4-4) | https://archive.gps.gov/technical/ps/2020-SPS-performance-standard.pdf | primary read |
| UTC integrity limit | "SPS SIS UTCOE NTE tolerance defined to be 120 ns"; probability 1x10^-5 per hour of exceeding it without a timely alert | same (Table 3.5-4) | primary read |
| In 2016 the limit was 40 ns | 4th edition (2008): "≤ 40 nsec 95% Global Average UTCOE" and ±120 ns integrity tolerance | Kovach et al. 2016 (section 1 URL) | primary read |
| Range accuracy | SIS URE ≤ 7.0 m 95% (normal operations, all ages of data) | https://archive.gps.gov/systems/gps/performance/ | primary read |
| Position accuracy | ≤ 8 m horizontal and ≤ 13 m vertical, 95%, global average; ≤ 30 ns time transfer 95% | same | primary read (table on the gps.gov performance page, citing SPS PS §3.8.3) |
| Real performance is far better | "Over the past 20 years GPS Time has been kept within 10 nanoseconds of UTC(USNO)" | Kovach et al. 2016 | primary read |
| Recent scorecard | "All the SPS PS assertions examined in this report were met in 2022." | https://archive.gps.gov/systems/gps/performance/ | primary read |

**How 13 µs compares (my arithmetic):** 13 µs = 13,000 ns. That is about 430 times the 30 ns promise of today, 325 times the 40 ns promise in force in 2016, and about 108 times the 120 ns integrity limit. Kovach et al. put it as "in disagreement by five orders of magnitude" against the normal few-nanosecond offset. Light travels about 3.9 km in 13 µs, but that comparison is misleading for this event because positions were not affected.

---

### Plausibility: could a bad upload make GPS unusable worldwide for a week?

Honest answer: **hours to a day or two is well supported by real events. A full week is a stretch for GPS and needs several things to go wrong together.** Facts that bear on it:

For a week being hard:

1. **Losing the ground does not stop GPS.** Satellites keep broadcasting stored data: "at least 60 days without contact" (IS-GPS-200N), usable signal guaranteed for 14 days, error growing to a 388 m bound after 14 days (SPS PS). A dead control center means slow decay, not a blackout.
2. **Bad data was replaced fast once noticed.** 2016: 15 satellites re-uploaded in about 1.5 hours ("10 uploads/hr"); about 5 h 20 min from USAF verification to fix; 13 h 45 min total. GLONASS 2014: about 10 to 11 hours with every satellite wrong.
3. **Operators have quicker tools than an upload**: set a satellite unhealthy, or "SatZap" it to a non-standard code so receivers drop it.
4. **There is a second control station** (Vandenberg), and receivers ignore unhealthy satellites.
5. **Most phones and newer receivers also use Galileo, GLONASS and BeiDou.** A GPS-only failure would hit GPS-only gear hardest (older timing receivers, much of aviation, military sets). In 2014 some multi-system receivers lost everything because bad GLONASS data crashed them; that cuts the other way.

For it being possible:

1. **Bad data spreads silently.** In 2016 the operators "were unaware of the problem until external user reports arrived." Fifteen satellites took the bad set over 8 hours. With one upload per satellite per day, a bad product reaches the whole constellation in roughly 24 hours if nobody catches it.
2. **A bad orbit upload is the dangerous kind.** GLONASS 2014: wrong by up to 200 km, all satellites at once, flagged as good.
3. **A week-long outage of a whole system has happened**: Galileo, July 2019, six days (ESA), "one week" (operator). It took three independent failures during an upgrade with reduced redundancy, and recovery was slow because by the time the cause was understood the system had to be restarted and re-converged from scratch.
4. **Both GPS control stations run the same software**, so a software fault is a common-mode risk (my inference, not a quoted source).
5. **Receiver-side damage outlasts the signal fault.** NYCWiN was down 11 days after the 2019 rollover; the 2010 military receivers took "less than two weeks" just to start a temporary fix; Chronos was still clearing alarms two days after the 13-hour 2016 event.
6. RAIM in receivers is designed around one faulty satellite, not all of them wrong the same way.

A defensible script framing: the signal-level fault is fixed in hours to a couple of days; the "week" is the tail, with receivers that crashed, locked up or lost trust needing manual resets and firmware. Or stack failures the way Galileo did (bad upload during an upgrade, backup site in a non-standard state, cause not understood until the stored data had aged out). Saying that a single bad upload alone blacks out GPS for a week would not survive an expert's review.

---

### Claims that turned out wrong or shaky

1. **"13.7 µs UTC error."** Half right. -13.7 µs is the raw A0 parameter in the bad data set. A receiver applying the full formula got about -13.0 µs. The USAF said "13 microseconds." Both numbers are real; "about 13 microseconds" is the safe wording.
2. **"Lasted about 12–13 hours."** Flawed data was on the air 13 h 45 min (23:26:18 UTC Jan 25 to 13:11:18 UTC Jan 26). No single satellite carried it longer than 13 h 30 min. "About 12 hours of problems" is Chronos's user-side figure. Chronos logged stray events until early Jan 28.
3. **"Pushed to satellites when SVN 23 was decommissioned."** Not instantly. SVN 23 was decommissioned at 22:00 UTC Jan 25; the first bad broadcast was 23:26:18, and the bad set then went up satellite by satellite over 8 hours with routine uploads. The SVN 23 link comes from the USAF release; the technical paper only says "a rare combination of events."
4. **"A timing error / satellites broadcast the wrong time."** GPS time itself was correct. Only the GPS-to-UTC conversion parameters were wrong, and only on the legacy message. Positioning was untouched. A correct data set was visible everywhere throughout.
5. **"Kovach et al." is not the NIST paper.** Two separate papers: Kovach, Mendicki, Powers, Renfro (Aerospace/USNO/ARL:UT, ION GNSS+ 2016) and Yao, Lombardi et al. (NIST, ION PTTI 2017).
6. **"15 of 31" / "half the constellation."** 15 is solid. The denominator varies: Kovach says "There are 30 SVs"; NIST says half the available constellation; press said 31.
7. **BBC date slip.** The BBC statement says SVN 23 was taken out of service "in the evening of 26 January"; the NANU times (via Chronos) are Jan 25 UTC. How long DAB radio was disrupted is not in any source I could open.
8. **Chronos's "SVNs 6, 9, 23 and 26"** are PRN numbers, not SVNs (they match PRNs in the Kovach table).
9. **GLONASS "bad upload" and "11 hours."** Duration about 10 to 11 hours depending on source (21:00/21:15 UTC to 07:00/07:30 UTC). Not all satellites for the whole time: seven were back before midnight UTC. There was **no official Russian statement**; "wrong upload by one engineer" is an industry figure's remark, and the IGS says only "probably caused by a software update."
10. **Galileo cause "equipment malfunction."** That was the July 2019 wording. ESA's later account is three stacked events, the first being human: "mishandling" of temporary equipment during an upgrade. "Precise Timing Facilities" appears only in trade press; ESA says equipment "to establish the Galileo reference time."
11. **Galileo dates "11–17 July."** Close. ESA: incident on July 10; navigation messages stopped July 11, 00:50 UTC; restored July 17, 20:52 UTC (notice published July 18). ESA calls it six days; the operator says one week. The inquiry board's report was never published in full, as far as I could find.
12. **2010 "ground software upgrade left receivers unable to lock on."** The date (Jan 11, 2010) and the scale (up to 10,000 of 800,000+) hold, but the fault was in one manufacturer's receivers, which had not been tested against the new ground software. It was an incompatibility exposed by the upgrade, not a bug in the upload. Count and "days" come from AP, not an Air Force page.
13. **Jan 1, 2004 SVN 23 clock failure.** Only confirmed by a Chronos slide ("Atomic Clock failure … NANU2004001"). No size, duration or official analysis verified. Do not give numbers.
14. **April 2019 rollover and June 2019 Collins** were receiver-side failures, not ground-segment mistakes. The 787 groundings in China rest on one weak source ("at least 15"). No count of canceled flights was found for Collins. The "leap second in the almanac" explanation for Collins appeared only in a search summary; AOPA's Collins quote says a "software calculation of UTC time."
15. **"2nd Space Operations Squadron operates GPS."** Outdated. Since Mission Delta 31 was designated (Oct 15, 2024) the operating unit is the **2nd Navigation Warfare Squadron (2 NWS)**. Use "2 SOPS" only for events up to 2024 (it is correct for 2010 and 2016).
16. **"OCX: years late and over budget, status 2025–2026."** Bigger news: **OCX was canceled on April 17, 2026**, after $6.27 billion. GPS still runs on the older AEP system, now being upgraded (AEP-M, Lockheed Martin). Cost figures in the press disagree ($6.27 billion spent per Space Force; "nearly $8 billion" estimate per Air & Space Forces in March 2026).
17. **"31 satellites."** That gps.gov figure is dated July 3, 2023. Current count is 32 per NAVCEN's table and trade press.
18. **"IIR/IIF autonomous navigation 60 or 180 days."** The interface spec says at least 60 days of stored data for every block. 180 days is the Block IIR Autonav design figure from the payload builder; I found no official statement that Autonav is used operationally. Usable signal is only guaranteed for 14 days, with large error growth.
19. **"UTC time transfer ≤ 30 ns"** is right for today (5th edition, 2020), but the limit in force during the 2016 event was 40 ns (4th edition, 2008).
20. **Monitor station count** differs between the two official gps.gov pages (16 vs 17).

### Could not open

- https://www.bbc.com/news/technology-35491962 (tool cannot fetch bbc.com; used RNTF excerpt)
- https://insidegnss.com/… (all articles: HTTP 403 / bot check), including the BBC/Chronos piece, "Lessons to Be Learned From Galileo Signal Outage," and the Dec 2020 Galileo piece
- https://lists.febo.com/pipermail/time-nuts/2016-January/095766.html and /2016-November/101506.html (404)
- https://www.unoosa.org/pdf/icg/2016/icg11/wgs/12.pdf (404)
- https://core.ac.uk/download/80718686.pdf (403)
- https://impacts.ucar.edu/… NIST paper mirror (403); the full NIST PTTI 2017 PDF was not found
- https://www.theregister.com/… (redirects to a paywall proxy; not followed)
- web.archive.org (blocked for the tool)
- Old gps.gov paths (404); reached instead through archive.gps.gov
- https://www.stratcom.mil/…/983791/… (403)
- https://www.spaceforce.mil/…/3744787/2nd-space-operations-squadron/ and the petersonschriever mirror (404, fact sheet removed)
- https://www.flightglobal.com/news/articles/collins-gps-outage-grounds-regional-flights-458819 (404)
- https://www.gsc-europa.eu/node/7076 (404)
- NANU 2016008 and NANU 2004001 originals on navcen.uscg.gov (not located)
- The European Commission's own summary of the Galileo inquiry board (not located; ESA slide summary used instead)
- Any Roscosmos statement on April 2014 (none found)

---

# Part B

## Original title: Research B: What really depends on GPS (worldwide one-week GPS outage, software cause)

Research date: 2026-12-27. Every row lists the URL actually opened in this session.

**"How far checked" key**
- **Primary read** = I read the text on the agency's/publisher's own page or PDF (PDFs were converted to text and read directly).
- **Primary read (via summary)** = opened the official page, but the text reached me through the fetch tool's summarizer; quotes are as the tool returned them. Re-check wording before putting on screen.
- **Secondary** = reliable press/trade/consultancy page opened.
- **Snippet only** = seen only in search-result excerpts; page not opened. Treat as unverified.

**Two framing facts that change the whole script**
1. The best single source for "what happens in a long GPS outage" (RTI for NIST, 2019) **assumed Galileo/GLONASS were also unavailable**. In a GPS-only failure, multi-constellation devices (phones especially) keep working. See sector 10.
2. US government sources disagree with the doom version: DHS (2020) says the grid "will continue to operate," finance experts told RTI trading "could continue largely uninterrupted," and the two real 24–33 hour GPS losses at Denver and Dallas airports (2022) produced no measurable flight disruption.

---

#### 1. Cell networks

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| Why TDD cells need time sync | 5G NR "cell phase synchronization is specified as 3µs" (i.e. about ±1.5 µs around a common reference), same as LTE-TDD; isolation needed "to prevent base-station-to-base-station and UE-to-UE radio frequency (RF) interference" | https://www.ericsson.com/en/reports-and-papers/ericsson-technology-review/articles/5g-synchronization-requirements-and-solutions | Primary read (via summary) – vendor (Ericsson) |
| 1.5 µs is the federal "baseline" number | "Cellular networks require timing accuracy of 1.5µs for 4G." 5G "may become more precise (~240 nanoseconds)" | https://www.cisa.gov/sites/default/files/publications/report-on-pnt-backup-complementary-capabilities-to-gps_508.pdf (DHS report to Congress, April 8, 2020, p. 6) | Primary read |
| UK view of same requirement | "LTE based on time division duplex modulation (TDD) requires time slot alignment of about 1.5 microseconds." | https://assets.publishing.service.gov.uk/government/uploads/system/uploads/attachment_data/file/676675/satellite-derived-time-and-position-blackett-review.pdf | Primary read |
| What holdover is | "If the GPS signal is lost, the oscillator will enter holdover, relying on stored data to maintain precise timing." Lasts "a few hours up to over a month" depending on oscillator | https://www.nist.gov/system/files/documents/2020/02/06/gps_finalreport618.pdf (RTI for NIST, June 2019, Box 2, p. 4-3) | Primary read |
| Base stations have the cheapest clocks | "most base stations have relatively low-quality holdover devices, making them more vulnerable to a GPS outage" | same RTI report, p. 4-4 | Primary read |
| How long towers hold (RTI expert panel) | "most wireless infrastructure is equipped with oscillators with sufficient holdover to run for 24 hours unaffected"; model assumed "24 to 48 hours before it begins to steadily degrade" | same RTI report, pp. 4-11, 4-16 | Primary read |
| LTE-TDD is the weak spot | LTE-TDD "is more heavily reliant on GPS and may begin to degrade more quickly" (experts thought TDD was a small share of US infrastructure in 2019; 5G mid-band is TDD, so this share has grown since – my note, not in source) | same RTI report, p. 4-16 | Primary read |
| TDD holdover in hours (vendor) | local oscillator covers GNSS loss "up to a few hours for a TDD base station, for example" | Ericsson URL above | Primary read (via summary) |
| What failure looks like: degraded, not instant death | After 48 h: "failure of handovers from one base station to another, increased call drops … a general slowdown in data speeds" | RTI report, p. 4-16 | Primary read |
| Later stage | "eventually, all handovers would fail and a user would have to remain stationary to have any hope of maintaining a connection" | RTI report, p. 4-16 | Primary read |
| Experts disagree on the end state | "One expert thought that wireless networks would fail completely after about 2 weeks, while several others thought that some service … would still remain at the end of 30 days." | RTI report, p. 4-16 | Primary read |
| RTI's own caveat | "such a catastrophic failure has never happened before, making the outcome unpredictable" | RTI report, p. 4-15 | Primary read |
| Older CDMA-era finding (2008) | "cell sites … will sustain operation for at least 24 hours. After this time period, the ability to hand calls off between cell sites will be affected, although calls can still be originated" | https://www.cisa.gov/sites/default/files/publications/NSTAC%20GPS%20Report_0.pdf (NSTAC, Feb 28, 2008, p. 15) | Primary read |
| Wireline/core survives much longer | Wireline elements "will sustain operation automatically for approximately 30 days"; rubidium "about thirty days", Stratum 3E crystal "seven to ten days" | same NSTAC report, pp. ES-2, 12 | Primary read |
| RTI agrees on wireline | "62% of experts … agreed that the wireline network would remain largely unaffected"; "all cesium clocks can provide well over 30 days of holdover" | RTI report, p. 4-15 | Primary read |
| 95% of telecom GPS receivers are at the wireless edge | "95% of GPS receiver equipment installed on telecom networks supports wireless infrastructure rather than wired infrastructure (ATIS, 2017)" | RTI report, p. 4-16 (citing ATIS-0900005) | Primary read of RTI; ATIS original not opened |
| DHS is far more optimistic than RTI | Telecom providers "deploy high-quality oscillators (clocks) that enable systems to operate without an external timing source for days, weeks, and potentially months before services are significantly degraded" | DHS report to Congress 2020, p. 13 (URL above) | Primary read |
| Industry statement | "Many wireless networks have an atomic clock that keeps accurate time for network synchronization if there is a GPS outage." "carriers can rely on highly precise internal networks to maintain services" | https://www.nist.gov/document/pnt-rfi-response-ctia (CTIA response to NIST, 2020) | Primary read |
| ATIS-0900005 exists, Aug 2017, and recommends eLoran | eLoran "should be developed and implemented in the U.S. to provide a near-term alternative to GPS" | https://atis.org/resources/gps-vulnerability/ (landing page; PDF is behind a form) and https://www.gpsworld.com/pnt-roundup-telecoms-cite-gnss-vulnerabilities/ | Landing page primary; quote is secondary (GPS World) |
| Real test, Jan 26 2016 (a software/data mistake in GPS itself) | "hundreds of timing equipment alarms went off in a UK telecom operator's national control centre"; holdover atomic clocks "meant that network operations were not disrupted"; "it still took four days to clear alarm logs" | Blackett review (URL above), box "A glitch in time" | Primary read |
| Real test, Denver Jan 2022 | "Many systems that detected the event had resilient alternate timing built in … and experienced minor or no degradation of services." | https://www.cisa.gov/sites/default/files/2023-02/CISA-Insights_GPS-Interference_508.pdf (CISA, Dec 2022) | Primary read |
| Telecom loss estimate, 30 days | Telecommunications $9,816 million of the $30.3 billion total | RTI report, Table 14-2 | Primary read |

**Bottom line for script:** wireless is the most exposed big sector, but the honest picture is "fine for about a day, then handoffs and data speeds degrade over days; landlines and core internet timing hold for weeks." Nobody has a measured answer for day 7; RTI's average curve shows fast degradation between day 2 and day 4, then slower.

---

#### 2. Power grid

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| The grid itself does not need GPS | "The basic functionality of the grid itself--synchronous generators interconnected with vast regional grids--does not directly rely on precise time in order to operate." | https://www.nist.gov/system/files/documents/2020/07/14/pnt-0038.pdf (DOE Office of Electricity response to NIST, July 10, 2020) | Primary read |
| DOE: grid keeps running | "The disruption of Global Positioning System (GPS) timing signals would not prevent today's grid from operating efficiently and reliably." | same | Primary read |
| …with messy records | "The grid will continue to function, albeit with the possibility of confusion and corrupted data logs" | same | Primary read |
| DHS says the same | "Should GPS signals become unavailable, the electric grid will continue to operate." "they have not created a dependence on GPS" | DHS report to Congress 2020, p. 7: https://www.cisa.gov/sites/default/files/publications/report-on-pnt-backup-complementary-capabilities-to-gps_508.pdf | Primary read |
| PMU 1 µs need is "not used for operations" | Table 1: "Electricity 1.0µs Phasor Measurement Unit*  *Currently not used for operations" | same, p. 6 | Primary read |
| What does use GPS time | PMUs ("highest timing accuracies (microsecond range)"), traveling-wave fault location, line current differential relays (when no direct fiber), sequence-of-events recorders, digital fault recorders, IEC 61850 substation LANs, TDM comms | DOE response (URL above) | Primary read |
| PMUs lose sync quickly | "If GPS synchronization is lost, they can rely on internal clocks for a short period of time." | same | Primary read |
| Real consequences DOE lists | Traveling-wave fault locators "will not be available"; "manual discovery of the location of the failed equipment would be required" → longer line outages | same | Primary read |
| Protection degrades, does not trip | Line differential relay: "the differential will be disabled until timing is restored. The line differential would utilize less secure protection schemes." | same | Primary read |
| DOE's own caution (same document) | "An extended loss or degradation of GPS timing signals today would threaten some aspects of the real-time operation of the U.S. electric grid." | same | Primary read |
| Post-event analysis gets slow | reconstruction "would become a process that occupied considerably more time (possibly months instead of days)" | same (citing PNNL-25984) | Primary read |
| Devices alarm rather than misbehave | "most power system devices will recognize that there is a disruption in timing and alarm as such … there isn't typically an adverse reaction" | same | Primary read |
| NERC fault-recorder clock rule | PRC-002-2 requires ±2 ms UTC accuracy for sequence-of-events/fault recording | search excerpt of NIST/NASPI documents | Snippet only |
| NERC whitepaper conclusion | NERC "Preliminary Special Reliability Assessment Whitepaper: Extended Loss of GPS Impact on Reliability": bulk power system operations and reliability "would not be affected" (search excerpt wording) | https://naspi.org/sites/default/files/2016-09/nerc_extended_loss_of_gps_impact_whitepaper.pdf | Could not open (404). Snippet only |
| UK is more worried about its own grid | National Grid clocks in holdover "drift relatively quickly (two milliseconds in a couple of hours being a typical value)"; "loss of GNSS timing could cause major disruption to power supplies unless we act" | Blackett review (URL in sector 1) | Primary read |
| UK manual fallback | "When GNSS is lost National Grid often has to manually staff affected substations" | same | Primary read |
| RTI 30-day loss, electricity | $275 million (small) | RTI report Table 14-2 | Primary read |

**Bottom line:** US official position (DOE 2020, DHS 2020, NERC per excerpt) is that lights stay on. What is lost: wide-area visibility (synchrophasors), precise fault location, some protection schemes fall back to less selective modes, and event forensics. The UK Blackett review is noticeably more alarmed than US sources; do not mix the two without saying which country.

---

#### 3. Finance

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| EU MiFID II RTS 25 (Reg. 2017/574): HFT | Annex Table 2, high frequency algorithmic trading: maximum divergence from UTC "100 microseconds", granularity "1 microsecond or better" | https://www.legislation.gov.uk/eur/2017/574/data.htm (UK-retained text of the EU regulation) | Primary read (via summary) |
| Same, venues | Gateway latency ≤ 1 ms → "100 microseconds"; > 1 ms → "1 millisecond" | same | Primary read (via summary) |
| RTS 25 does not require GPS | Clocks sync to UTC from timing centres; may also use UTC "disseminated by a satellite system" (optional). Text does not mention GPS by name | same | Primary read (via summary) |
| Status note | A June 2025 EU draft would replace 2017/574 | search excerpt | Snippet only – check EUR-Lex before stating as current |
| US FINRA Rule 4590 | computer clocks for NMS/OTC equities "must be synchronized within a 50-millisecond tolerance of the NIST clock"; otherwise "within a one second tolerance of the National Institute of Standards' (NIST) atomic clock" | https://www.finra.org/rules-guidance/rulebooks/finra-rules/4590 | Primary read (via summary) |
| CAT NMS Plan | Exchanges ("Participants"): "to within 100 microseconds of the time maintained by the NIST". Broker-dealers: "to within 50 milliseconds of the time maintained by the National Institute of Standards (NIST)" | https://www.catnmsplan.com/faq/r1 | Primary read (via summary) |
| GPS is finance's main time source (UK) | "GNSS, and specifically GPS, has become the primary time source in financial services." | Blackett review | Primary read |
| Exchanges have atomic holdover | "Most exchanges and sizable trading houses have rubidium or cesium clocks that can provide sufficient holdover to continue operations." | RTI report, sec. 7 summary | Primary read |
| 30-day outage: markets keep trading | "all experts agreed that the nation's financial operations would not be significantly affected, and trading on the markets could continue largely uninterrupted" | RTI report, sec. 7.5 | Primary read |
| Why | "GPS is an enhancing technology and not an enabling one." | same | Primary read |
| When it bites | "Sometime after the 30-day mark, even the best atomic clocks would start experiencing a drift of around 100 microseconds." | same | Primary read |
| Likely regulator response | time-stamp accuracy "would likely be relaxed as opposed to a drastic and costly decision to stop trading" | same | Primary read |
| Who is exposed | "some modest-sized HFTs may not necessarily own an atomic clock and may only have a small GPS antenna and receiver" | same | Primary read |
| RTI's finance loss figure | High-frequency trading: "Negligible" | RTI Table 14-2 | Primary read |
| US Treasury view (2013) | Treasury officials told GAO the sector primarily relies on atomic clocks, with GPS as a secondary timing source | https://www.gao.gov/assets/660/658803.txt (GAO-14-15, Nov 2013) | Primary read (via summary) |
| NIST clocks at exchange data centers | "installed at data centers near cities such as New York City, Chicago, London, Frankfurt and Tokyo" | https://www.nist.gov/atomic-clocks/a-technology-powerhouse/keeping-stock-trades-fair | Primary read (via summary) |
| **But that NIST service itself uses GPS** (common-view) | "at least one GPS satellite will be in view of both NIST and the stock exchange"; on failure the local clock goes to holdover | same; holdover detail from search excerpt of NIST paper | Primary read (via summary); holdover = snippet |
| NIST Time over Fiber (GPS-free) is real but a "Special Test" service | Created because EO 13905 called for "a source of precise Coordinated Universal Time (UTC) with no dependence on Global Navigation Satellite Systems (GNSS)"; offered at Boulder and Gaithersburg | https://www.nist.gov/node/1740631 | Primary read (via summary). Page does not mention NYSE or any exchange |

---

#### 4. Aviation

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| GPS/WAAS is the primary nav system in the US | GPS and WAAS "provide navigation for all Performance-Based Navigation (PBN) and Automated Dependent Surveillance-Broadcast (ADS-B)" | https://www.gps.gov/sites/default/files/2026-04/Lawrence%20CGSIC%20Apr%202026%20FAA%20Navigation%20Programs_Final.pdf (FAA Navigation Programs Update, D. Lawrence, April 21, 2026) | Primary read |
| ADS-B Out mandate | Compliance date "January 1, 2020"; Class A, B, C airspace (and more). Rule is performance-based: "Any ADS-B position source that meets the specified performance standards is acceptable." | https://www.govinfo.gov/content/pkg/FR-2010-05-28/html/2010-12645.htm (FAA final rule, 75 FR 30160) | Primary read (via summary, first 100k chars) |
| In practice that means GPS+WAAS | WAAS is "the only positioning service that provides the equivalent availability to radar" | same | Primary read (via summary) |
| Radar is kept as the ADS-B backup | "FAA retaining primary and secondary radars to provide resilient surveillance services during potential GPS disruptions and outages to … ADS-B" | FAA slides 2026 (URL above) | Primary read |
| LPV approaches now outnumber ILS about 4 to 1 | "1,290 ILS (CAT I) procedures while WAAS has 4,985 LPV/LP procedures published" (as of Mar 19, 2026) | same | Primary read |
| Backup 1: DME/DME | DME "provides an Area Navigation (RNAV) backup for high altitude enroute, departures, and arrivals for air carrier and commercial aircraft at the 62 busiest airports"; "adding approximately 123 new DMEs" | same | Primary read |
| Backup 2: VOR MON | "provides a conventional navigation backup for aircraft not equipped for DME navigation"; "MON airports host a conventional ILS or VOR approach within 100 nautical miles" | same | Primary read |
| VOR numbers | "215 out of the planned 303 VORs were discontinued"; sustainment slide refers to "700+ VORs"; program closes July 2026 and "Additional VORs will be retained" | same | Primary read. I did not find an official single "VORs retained" count; a 2021 FAA slide (snippet only) said 590 |
| MON purpose in the 2016 policy | goal that "at least one airport will be within 100 NM"; extra VORs for "coverage at 5000 ft AGL"; approach flown "without the necessity of GPS" | https://www.govinfo.gov/content/pkg/FR-2016-07-26/html/2016-17579.htm (FAA final policy, July 26, 2016) | Primary read (via summary) |
| Backup 3: ILS | "ILS retained at the busiest airports to provide vertically guided approach operations during GPS outages" | FAA slides 2026 | Primary read |
| Weak point: backups are old | "Most DME, VOR, and TACAN systems are 30+ years old"; "Procurement contracts are not available to replace VORs" | same | Primary read |
| **Software-bug precedent (best analog for the video): Collins, June 2019** | Collins: "a software calculation of UTC time for the week of June 9, 2019 to June 15, 2019 causes a reset condition, resulting in loss of the GPS function" | https://www.aopa.org/news-and-media/all-news/2019/june/14/collins-aerospace-seeks-fix-for-gps-reception-problem | Secondary (AOPA quoting Collins) |
| Collins: receivers and FAA response | GPS-4000S and GLU-2100; FAA "blanket exemptions" allowing flight on "traditional airways and/or navaids" or at/below FL280; issue ended when GPS week rolled over "June 16, 2019 at 0:00 UTC" | AOPA (above) and https://nbaa.org/aircraft-operations/communications-navigation-surveillance-cns/global-positioning-system-gps/nbaa-actively-engaged-faa-collins-aerospace-resolve-gps-receiver-disruption/ | Secondary |
| Collins: flights canceled | "cancellation of hundreds of flights"; Delta "more than 100" on June 8–9, mostly regional | FlightGlobal (search excerpt; article URL returned 404) | Snippet only |
| Denver, January 2022 | "a GPS interference event occurred over a thirty-three (33) hour period in the vicinity of Denver International Airport due to a transmitter errantly broadcasting in the GPS frequency" | https://www.cisa.gov/sites/default/files/2023-02/CISA-Insights_GPS-Interference_508.pdf | Primary read |
| Denver reach | "approximately 50 nautical mile radius on the ground"; "approximately 230 nautical miles" at "up to approximately 36,000 feet" | same | Primary read |
| Denver outcome | "No accidents or injuries occurred … However, several critical infrastructure sectors were degraded."; also hit "surface and rail traffic" and "communications towers" | same | Primary read |
| Dallas, October 2022 | Advisory issued 4:51 pm Oct 17; significant jamming "from 2:21pm on October 17th, to 2:10pm on October 18th, roughly 24 hours" (Stanford analysis); runway closed; "The source of interference was never identified" | https://rntfnd.org/wp-content/uploads/LE-RNTFND-Disruption-at-DEN-and-DFW-in-2022-FINAL29052024_PRINT.pdf (London Economics for RNT Foundation, May 2024) | Secondary, read in full text |
| Denver + Dallas: flights were NOT disrupted | "No effect of the GPS disruption could be observed at either airport, despite the closure of a runway at DFW." Aircraft "switched to backup systems such as … ILS … VOR … DME" | same | Secondary, read |
| Tartu, Estonia 2024 | "Finnair will suspend its daily flights between Helsinki and Tartu, Estonia, from April 29 to June 1"; "The approach methods currently used at Tartu Airport are based on a GPS signal." | https://www.finnair.com/in-en/flight-information/travel-updates/finnair-suspends-flights-to-tartu-for-a-month-3383256 | Primary read (via summary) |
| Tartu fix | "Starting from 1 June" it is possible to "use the Distance Measuring Equipment (DME) in addition to the usual GPS navigation solution" | https://eans.ee/en/uudised/tanasest-saab-tartu-lennuvaljal-maanduda-ka-dme-de-abil (Estonian Air Navigation Services) | Primary read (via summary) |
| Tartu resumption date | Flights resumed June 2, 2024 (heise, ERR, Aviation Week headlines) | search results | Snippet only |
| Terrain warning (EGPWS), runway-overrun warning, ADS-B listed as GPS-fed aircraft systems | table in London Economics report | LE report (URL above) | Secondary. EASA SIB 2022-02 (the primary list) could not be opened |
| RTI did not cost aviation | (aviation not among RTI's 10 sectors) | RTI report | Primary read |

**Bottom line:** US airliners can still fly and land in a GPS outage (DME/DME, VOR, ILS, radar), with lower capacity and efficiency. The real exposure is small airports whose only instrument approaches are GPS (the Tartu problem; the US has 4,985 LPV/LP vs 1,290 Cat I ILS procedures) and general aviation in bad weather.

---

#### 5. Shipping and ports

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| Big container ports depend on GPS in the yard | "GPS is critical for logging the location of a stacked container"; in automated yards "robotic equipment uses it to automatically establish its own position" | RTI report, sec. 9.4.3 (https://www.nist.gov/system/files/documents/2020/02/06/gps_finalreport618.pdf) | Primary read |
| Only the biggest ports | "only the top 10 largest ports in the United States that exceed the 500,000 TEUs threshold were included"; smaller ports work "through largely manual means" | same | Primary read |
| What happens in an outage | "ports would have to use manual means"; one expert: ports "temporarily shut down"; another: "efficiency of larger ports might drop by 50%" | same | Primary read |
| Maritime is RTI's biggest loss line | Maritime $10,411 million of $30.3 billion (30 days) | RTI Table 14-2 | Primary read |
| Ships themselves | impact on large vessels "much less significant, because professional mariners know how to navigate" by traditional means | RTI report, sec. 9 | Primary read |
| Real port case (East Coast, January, year not stated; reported 2015) | "a major East Coast intermodal shipping facility was degraded by a GPS disruption for more than seven hours." "Two ship-to-shore cranes ceased operation due to loss of position, and two others were degraded." | https://www.gpsworld.com/protecting-position-in-critical-operations/ (GPS World, Apr 30, 2015, reporting a Coast Guard Cyber Command official) | Secondary |
| AIS uses GNSS for position and slot timing | NAVCEN: position and timing "normally derived from an integral or external global navigation satellite system (e.g. GPS) receiver"; "2250 time slots established every 60 seconds" | https://navcen.uscg.gov/node/88 | Could not open (403). Snippet only |
| AIS fallback without GPS | stations can synchronize indirectly from other stations (ITU-R M.1371 sync states) | search excerpts (forum, patents) | Snippet only – unverified |
| **San Diego 2007: what really happened** | Navy "scheduled communications jamming training exercise in the Port of San Diego"; jamming about two hours; "it took NAVCEN and supporting agencies 72 hours to pinpoint the jamming source" | https://www.gpsworld.com/defensegps-insights-april-2007-8428/ (GPS World, April 2007) | Secondary (contemporary) |
| San Diego: affected | "telephone switches and cellular phone operations", "a hospital's mobile paging system", "General aviation GPS navigation equipment outages were reported" | same | Secondary |
| San Diego: Coast Guard's own correction | Rated the "chaos" story "Misleading". "Neither cell phone network operator reported any loss of cell service to their customers." One paging company down about 30 minutes. No ATC disruption. ATMs: could not be confirmed. | https://voiceofsandiego.org/2011/06/10/fact-check-mysterious-outage-unleashes-s-d-chaos/ (quotes Gene Schlechte, USCG Navigation Center) | Secondary, read |
| San Diego: "150 cell towers, two shut down" | attributed to a Coast Guard official in Fortune (2020) | https://fortune.com/2020/01/24/gps-outage-government-response/ | Snippet only |
| Newark trucker jammer | FCC proposed "thirty-one thousand eight hundred seventy-five dollars ($31,875)"; investigated "at Newark Airport on August 4, 2012"; jammer caused "harmful interference to a ground-based augmentation system"; used "to block the GPS-based vehicle tracking system that his employer installed" | https://transition.fcc.gov/eb/Orders/2013/FCC-13-106A1.html (FCC 13-106, released Aug 2, 2013) | Primary read (via summary) |
| Newark: later reduced | consent decree, about $2,360 | commlawblog / FCC DA 16-184 (search excerpt) | Snippet only |
| South Korea 2016 (North Korean jamming, 6 days) | "1,007 airplanes, 715 ships, and 1,786 cell phone base stations reported being jammed" | RTI report sec. 9 (citing Yonhap) | Primary read of RTI; underlying = press |

---

#### 6. Farming

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| Auto-steer/guidance acreage | "58.4 percent of acres planted to corn" (2016), "54.5 percent of soybean acres" (2018), "55.9 percent of winter wheat acres" (2017), "64.5 percent of cotton acres" (2019) | https://ers.usda.gov/amber-waves/2023/april/most-row-crop-acreage-managed-using-auto-steer-and-guidance-systems (USDA ERS, Apr 3, 2023) | Primary read (via summary). Data are 2016–2019 surveys; newest I found |
| Growth | 5.3% of corn acres in 2001 → 58% in 2016; 73% of the largest corn farms | ERS (search excerpt of EIB-248) | Snippet only |
| Planting-season outage is the expensive case | 30-day outage "could be as high as $45 billion" if "during critical planting seasons"; agriculture line $15,122 million | RTI report, sec. 14 and Table 14-2 | Primary read |
| NIST's phrasing | in planting season "the impacts could be as much as 50% higher" | https://www.nist.gov/news-events/news/2019/10/economic-benefits-global-positioning-system-us-private-sector-study | Primary read (via summary) |
| May 2024 solar storm (May 10–12) | NOAA SWPC's Shawn Dahl: "They were off by 10 feet. It was taking them in circles, doing weird things."; Deere: "The storm has affected all brands of GPS, not solely John Deere." | https://www.foxweather.com/earth-space/extreme-solar-storms-disrupted-us-crop-planting (June 2, 2024) | Secondary |
| What failed in May 2024 | centimeter-level RTK corrections, not basic GPS; farmers paused planting for hours to a day or two | same + Reuters coverage (snippet) | Secondary / snippet |

**Note:** tractors still drive without GPS; the farmer steers by hand with wider overlaps. Loss = efficiency and timing, not the crop. Many newer farm receivers are multi-constellation (not verified here).

---

#### 7. Emergency services

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| FCC E911 horizontal rule | carriers must deliver dispatchable location or "x/y location within 50 meters" for 40% of wireless 911 calls at 2 years, rising to 80% at 6 years | https://www.govinfo.gov/content/pkg/FR-2015-03-04/html/2015-04424.htm (FCC Fourth Report and Order, 80 FR 11806) | Primary read (via summary, first 100k chars) |
| GPS is the outdoor workhorse, weak indoors | 2013 test bed: indoor GPS fixes succeeded about 23% (urban), 11% (dense urban) | same | Primary read (via summary) |
| **FCC did not authorize foreign GNSS for 911** | "nothing in today's decision authorizes the use of any non-U.S. satellite system in conjunction with the 911 system" | same | Primary read (via summary) |
| Short GPS loss hits 911 location first | "short-term loss or disruption of GPS signals will affect the ability to determine accurate location information for wireless E911 purposes" | NSTAC 2008 report (URL in sector 1), p. ES-2 | Primary read |
| The 911 call itself still connects | calls "can still be originated from subscriber phones" (location degrades to cell/sector) | NSTAC 2008, p. 15 | Primary read |
| P25 radio uses GPS timing | "many P25 systems rely on GPS reference timing to support network synchronization" | https://www.cisa.gov/sites/default/files/2024-08/safecom_ncswic_gps_for_public_safety_24_0814_final_508c.pdf (CISA/SAFECOM/NCSWIC, 2024) | Primary read |
| Simulcast is the sensitive part | GPS disruptions may "cause synchronization timing deviation issues when transmitting RF signals in simulcast radio systems" | same | Primary read |
| GPS feeds CAD/AVL | location shown "via interfaces to computer-aided dispatch (CAD) systems"; AVL lets "dispatchers … have approximate" unit locations | same | Primary read |
| UK ambulance comms | mobile networks and TETRA: "These systems would not be resilient to a serious disruption of GNSS, which is a major concern." | Blackett review | Primary read |
| UK: emergency services are the biggest economic loss line | 7-day loss for emergency services £3,533.9m of £7.64bn total (2021 update, published Oct 2023) | London Economics for UK government (search excerpt of gov.uk summary) | Snippet only |
| How long P25 simulcast holds without GPS | no official figure found; vendor claims only | — | Unverified |

---

#### 8. Everyday life

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| Phones are multi-constellation | iPhone 16 Location: "GPS, GLONASS, Galileo, QZSS, and BeiDou" | https://www.apple.com/iphone-16/specs/ | Primary read (via summary) |
| Location-based services loss (if ALL GNSS gone) | $2,859 million over 30 days | RTI Table 14-2 | Primary read |
| Fleet/telematics | $4,137 million over 30 days | RTI Table 14-2 | Primary read |
| Surveying | $331 million; surveyors "putting more personnel in the field" | RTI Table 14-2 / sec. 12 | Primary read |
| Rail PTC uses GPS | transportation uses GPS for "rail positive train control" | https://www.gao.gov/assets/660/658803.txt (GAO-14-15) | Primary read (via summary) |
| PTC detail | I-ETMS (freight) locates the lead locomotive with GPS; Amtrak's Northeast Corridor ACSES uses track transponders | search excerpts (FRA overview, Railway Age) | Snippet only. FRA page returned 403 |
| Rail was affected at Denver 2022 | interference detected with "surface and rail traffic" | CISA Insights (URL in sector 4) | Primary read |
| What PTC does on loss of GPS | No FRA statement found. FRA rules require restricted/lower speeds when PTC is unavailable en route (49 CFR 236.1029) | search excerpts | Unverified |
| **ATMs / card payments** | UK review: "ATM networks need accurate time to provide a clear record of transaction and to aid in fraud investigations" (record-keeping, not operation) | Blackett review | Primary read |
| ATMs in San Diego 2007 | Coast Guard could not confirm any ATM effect | Voice of San Diego (URL in sector 5) | Secondary |
| Finance overall in 30-day outage | "would not be significantly affected" | RTI sec. 7.5 | Primary read |
| Internet time: NIST's service does not come from GPS | UTC(NIST) is "a steered ensemble of several commercial atomic clocks at NIST's campus in Boulder, Colorado"; "over 100 billion requests per day" | https://www.nist.gov/pml/time-and-frequency-division/time-distribution/internet-time-service-its | Primary read (via summary) |
| But many private NTP servers do use GPS | NTP "often rely on GPS signals to synchronize the network onto the same clock" | DOE response (URL in sector 2) | Primary read |
| NTP needs only milliseconds | so a GPS-fed NTP server in holdover stays usable for a long time (a clock drifting microseconds per day is fine for millisecond NTP) | my inference from holdover figures | Inference, not sourced |
| Digital broadcast | Communications uses of GNSS timing include "broadcast digital video and audio"; single-frequency networks make broadcasting "increasingly dependent on GNSS for accurate timing and frequency references" | Blackett review | Primary read |
| Weather forecasting (radio occultation) | COSMIC-2 measures bending of GNSS signals; "contributes to a 6-8% error reduction of the total forecast improvement impact"; page names GPS as the constellation in use, Galileo planned | https://www.nesdis.noaa.gov/news/cosmic-2-achieves-full-operational-capability | Primary read (via summary). The 6–8% wording is vague; do not restate as "forecasts 6–8% worse" |
| Total cost headline | "$1 billion per-day impact"; 30 days: "$30 billion impact (range: $16 billion to $35 billion)" | NIST news (URL in sector 6) and RTI sec. 14 | Primary read |
| RTI's own caveat on that number | "this estimate should be interpreted as a rough order of magnitude" | RTI sec. 14 | Primary read |
| UK cost headline | five-day GNSS loss ≈ £5.2bn (2017); seven days ≈ £7.64bn (2021 update) | London Economics (search excerpts) | Snippet only |

---

#### 9. Headline statements

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| "13 of 16 sectors" | **Not found in any DHS/CISA document I could open.** | — | Unverified – do not use |
| "11 of 16 sectors" | "DHS determined that the GPS timing signal alone is essential to 11 of 16 national critical infrastructure sectors" – appears in an RNT Foundation (advocacy group) fact sheet, March 2016, with no DHS citation | https://rntfnd.org/wp-content/uploads/RNT_FactSheet_Mar_16.pdf | Secondary read; DHS original not found |
| What GAO actually says | GPS "is used extensively in many infrastructure sectors, including most of the 16 sectors identified as critical" | https://www.gao.gov/assets/660/658803.txt (GAO-14-15, 2013) | Primary read (via summary) |
| What DHS actually lists (2020) | Sectors "heavily reliant on PNT … include communications, information technology, transportation, emergency services, energy, surveying and mapping, and financial services." (seven) | DHS report to Congress 2020 (URL in sector 1) | Primary read |
| DHS on why systems would fail | Systems "that would cease to operate due to GPS disruptions will do so because of design choices" | same | Primary read |
| DHS rejects a single national backup | steps "more effective than endorsing and investing in a single backup system" | same | Primary read |
| CISA wording, 2022 | "The national Position, Navigation and Timing (PNT) ecosystem heavily relies on GPS as the primary source" | CISA Insights Dec 2022 (URL in sector 4) | Primary read |
| DHS S&T wording | GPS "is the primary source of distributed and accurate timing information"; "Some critical infrastructure operators have thousands of GPS antennas and receivers" | https://www.dhs.gov/science-and-technology/news/2018/11/30/snapshot-st-working-address-gps-vulnerabilities | Primary read (via summary) |
| Executive Order 13905 (signed Feb 12, 2020) | PNT services "have become a largely invisible utility for technology and infrastructure" | https://www.govinfo.gov/content/pkg/FR-2020-02-18/html/2020-03337.htm | Primary read (via summary) |
| EO 13905 definition | "Responsible use of PNT services" = "the deliberate, risk-informed use of PNT services, including their acquisition, integration, and deployment" (… so that disruption "minimally affects national security, the economy, public health") | same; second half from DOE response quoting the EO | Primary read |
| GNSS devices worldwide | installed base "will reach almost 10 billion by 2034" | https://www.euspa.europa.eu/pressroom/press-releases/euspa-launches-new-eu-space-market-report (EUSPA, 26 May 2026) | Primary read (via summary) |
| Current device count | 5.8 billion GNSS devices in 2024 (EUSPA) | search excerpt | Snippet only |
| GNSS market | "approximately €260 billion in 2023 to nearly €580 billion in 2033" | https://www.euspa.europa.eu/sites/default/files/content/press_releases/euspa_market_report_pr_2024.pdf | Primary read |
| US economic benefit | "GPS has generated roughly $1.4 trillion in economic benefits (2017$)" | NIST news (URL in sector 6) | Primary read (via summary) |

---

#### 10. Multi-constellation: what keeps working if ONLY GPS fails

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| Phones | iPhone lists "GPS, GLONASS, Galileo, QZSS, and BeiDou" | https://www.apple.com/iphone-16/specs/ | Primary read (via summary) |
| FCC 2018 Galileo waiver | FCC "granted in part a request from the European Commission for a waiver of the FCC rules"; E1 and E5 allowed, E6 denied; Nov 15, 2018 | https://www.euspa.europa.eu/newsroom-events/news-archive/fcc-approves-use-galileo-us | Primary read (EU agency page; fcc.gov returned 403) |
| 911 location: GPS only by rule | 2015 order authorizes no "non-U.S. satellite system in conjunction with the 911 system"; a 2026 FCC document (DA 26-525) reportedly still says Galileo is not authorized for E911 | govinfo URL in sector 7; DA 26-525 = snippet | Primary (via summary) / snippet |
| US aviation: certified navigation is GPS + WAAS | GPS and WAAS "provide navigation for all" PBN and ADS-B; multi-constellation (DFMC) "Standards development progressing"; joint DFMC SBAS standard expected 2026 | FAA slides April 2026 (URL in sector 4) | Primary read. "Most US avionics are GPS-only" is my inference from this |
| US telecom timing receivers GPS-only? | Not verified. CTIA mentions carriers adding GPS L5 (still GPS). No operator statement found on Galileo/GLONASS use at US cell sites | CTIA response (URL in sector 1) | Unverified |
| The main outage study assumed no other GNSS | "We also assumed that other international global navigation satellite systems (GNSSs), such as GLONASS or Galileo, would also not be available" | RTI report sec. 3.3 | Primary read |
| DHS treats foreign GNSS as a possible alternate | example: "a primary timing system (GPS), an alternate timing system (foreign GNSS)" | DHS report 2020, p. 13 | Primary read |
| Weather satellites (COSMIC-2) | uses GPS now; Galileo capability planned | NESDIS page (sector 8) | Primary read (via summary) |
| Whole constellations HAVE gone down from ground-side errors | Galileo, July 2019: degradation from 11 July, outage announced 13 July, "Galileo Initial Services have now been restored" 18 July; cause "an equipment malfunction in the Galileo ground infrastructure" affecting time and orbit predictions | https://www.euspa.europa.eu/newsroom-events/news-archive/galileo-initial-services-have-now-been-restored | Primary read (via summary) |
| GLONASS, April 1–2, 2014 | all satellites broadcast corrupt data for about 11 hours; bad ephemeris upload (GPS World) | search excerpts | Snippet only |
| GPS, Jan 25–26, 2016 (ground software) | UTC offset errors "caused many thousands of GPS clocks to be in error by approximately -13 µs"; 15 satellites, "half of the available constellation" | https://www.nist.gov/node/1232761 (Yao, Lombardi et al., NIST, 2017) | Primary read (abstract, via summary) |
| GPS 2016: Air Force cause | an issue in the GPS ground software that "only affected the time on legacy L-band signals", triggered when SVN 23 was removed; fix by 6:10 a.m. MST | https://www.gpsworld.com/air-force-determines-cause-of-gps-timing-issue/ | Secondary (quoting USAF) |

**Who rides through a GPS-only failure:** phones and most consumer devices (maps, ride-hailing, delivery, if their software falls back cleanly); newer multi-GNSS ship, farm, and survey receivers. **Who does not:** US 911 location as certified, US certified avionics, WAAS/LPV approaches, ADS-B position sources, GPS-only timing receivers at cell sites and substations (extent unverified), older single-constellation equipment.

---

### Claims that turned out wrong or shaky

1. **"DHS says 13 of 16 critical sectors depend on GPS timing."** No DHS source found. The circulating figure is "11 of 16," and I could trace it only to an RNT Foundation advocacy fact sheet (2016), not to a DHS document. Safe wording: GAO's "most of the 16 sectors," or DHS's 2020 list of seven heavily reliant sectors.
2. **"The grid would go down."** Contradicted by DOE (2020) and DHS (2020): the grid "will continue to operate." What is lost is monitoring, fault location, some protection schemes, and forensics. (The UK Blackett review is more worried about the UK grid.)
3. **"Financial markets would stop."** RTI's experts unanimously said no; exchanges hold over on rubidium/cesium for 30 days or more, and regulators would more likely relax the timestamp rule. RTI's loss figure for finance is "Negligible."
4. **"ATMs and card payments stop."** No primary source supports this. The Blackett review ties ATM timing to transaction records and fraud investigation. In the 2007 San Diego case the Coast Guard could not confirm any ATM effect.
5. **San Diego 2007 "chaos" (cell phones down, air traffic control disrupted, harbor in chaos).** A Coast Guard Navigation Center official called this exaggerated: no customer cell service was lost (two carriers lost GPS timing at downtown towers and switched to backups), ATC was not disrupted, one paging company was down about 30 minutes. Duration of jamming about two hours (one source says reports continued four hours); 72 hours to find the source. The GPS World April 2007 column does not give the January date; the Voice of San Diego fact check does.
6. **"Dallas 2022 lasted 44 hours."** Early reports said 44; Stanford's analysis found about 24 hours of significant jamming. Denver's 33 hours is confirmed by CISA. And neither event measurably disrupted flights.
7. **"Newark jammer, 2009–2013."** The FCC case concerns interference investigated August 3–4, 2012; the fine was proposed August 2013 ($31,875, later settled for about $2,360 per trade press). I found no FCC support for a 2009 start. It hit a GBAS under test, not the airport's operations.
8. **"Cell towers die in hours."** Too strong for the network as a whole. Best evidence: about 24 hours unaffected, degradation from about 48 hours, experts split on whether any service remains at 30 days. But "TDD base stations hold only a few hours" is supported by Ericsson, and DHS's "days, weeks, and potentially months" looks optimistic for the wireless edge. Say plainly that sources disagree and nobody has tested it.
9. **"$1 billion a day."** Real (NIST/RTI), but it is a 30-day average, described by RTI as a "rough order of magnitude," excludes aviation, and assumes all GNSS is unavailable.
10. **"NIST feeds NYSE time over fiber."** Not as stated. NIST's long-standing service to exchange data centers uses GPS common-view (so it is not GPS-independent, though the on-site atomic clock holds over). The GPS-free "Time over Fiber" service exists but is a "Special Test" offering and its page names no exchange.
11. **"MiFID II requires GPS."** It requires traceability to UTC within 100 µs for HFT; satellite time is one permitted route, not mandated.
12. **"FAA keeps VORs so you can land within 100 nm."** Correct in substance (MON airport with ILS or VOR approach within 100 NM), but note it is the fallback for aircraft without DME/DME; airliners use DME/DME/IRU. No clean official "number retained" figure found: 215 of a planned 303 discontinued, "700+" still in the sustainment inventory, retention list being re-baselined in 2026.
13. **Collins June 2019 "leap second bug."** Collins' own wording is "a software calculation of UTC time for the week of June 9 … causes a reset condition." The leap-second/almanac explanation appears in trade press excerpts I could not open. The receiver fault cleared itself when the GPS week rolled over on June 16.

### Could not open

- NERC "Extended Loss of GPS Impact on Reliability" whitepaper – https://naspi.org/sites/default/files/2016-09/nerc_extended_loss_of_gps_impact_whitepaper.pdf (404)
- ATIS-0900005 full report (download form); ATIS tech report slides at tam.atis.org (timeout)
- Old gps.gov PDFs (404 after site reorganization): /cgsic/meetings/2023/dagle.pdf, /governance/advisory/meetings/2016-12/calabro.pdf, /systems/gps/performance/2016-UTC-offset-anomaly-impact.pdf, /governance/advisory/meetings/2019-06/hayward-williams.pdf (PTC), /news/2013/06/2013-06-NRE-public-summary.pdf
- faa.gov pages and PDFs (403): VOR MON presentations, GPS_Interference.pdf briefing, ADS-B airspace page
- fcc.gov pages (403): Galileo approval statement, Wireless Location Accuracy page
- navcen.uscg.gov AIS page (403)
- railroads.dot.gov PTC system information (403)
- eCFR and federalregister.gov (redirect to an "unblock" page): 14 CFR 91.225, 47 CFR 9.10, EO 13905 FR page (EO read on govinfo instead)
- EASA SIB 2022-02R3 (500/404)
- FlightGlobal Collins article (404); Yahoo/Reuters May 2024 farm story (404)
- DHS statement giving "13 of 16" or "11 of 16": not located
- EUSPA figure for current installed base (5.8 billion in 2024): seen only in search excerpt

---

# Part C

## Original title: Research C — GPS down for a week: costs, backups, real events

Researched 2026-12-27. Every row lists the URL actually opened in this session.

**How far checked — key**
- **Primary read** = read on the agency's/publisher's own page or PDF (PDFs were downloaded and text-extracted, quotes copied from the extracted text).
- **Secondary** = reliable press/trade page opened and read.
- **Snippet only** = seen only in a search-result summary of the named page; the page itself was not opened (or returned an error). Treat as a lead, not as verified.
- **Unverified** = could not confirm.

Quotes are exact and under 25 words. "£" replaces a garbled character in the 2017 London Economics PDF extraction.

---

### (a) Cost estimates

#### a1. RTI International / NIST, "Economic Benefits of the Global Positioning System (GPS)", June 2019

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| Title, date, sponsor | "June 2019 … Economic Benefits of the Global Positioning System (GPS) … Final Report … Sponsored by National Institute of Standards and Technology" | https://www.nist.gov/system/files/documents/2020/02/06/gps_finalreport618.pdf | Primary read (PDF text) |
| Headline outage cost | "We estimate that the loss of GPS service would have a $1 billion per-day impact." (Exec. Summary ES.4) | same PDF | Primary read |
| Planting season | "…during the critical planting season in April and May and lasted multiple weeks, the impacts could be as much as 50% higher" | same PDF | Primary read |
| It is an average over 30 days, not a day-one figure | "The impact on Day 1 of an outage would differ from the impact on Day 10 or Day 30. That averages out to about $1 billion in daily loss" | same PDF, Section 14 | Primary read |
| 30-day totals (Table 14-2) | $30,298 million excluding agriculture; agriculture $15,122 million if in planting season; $45,420 million including it. Note: "Range of potential losses is $16 to $35 billion" before agriculture | same PDF, Table 14-2 | Primary read |
| Sectors that dominate the 30-day loss (Table 14-2, $ million) | Maritime 10,411; Telecommunications 9,816; Telematics 4,137; Location-based services 2,859; Oil and gas 1,520; Mining 949; Surveying 331; Electricity 275; Finance "Negligible" (sums to 30,298) | same PDF | Primary read (table columns were shifted in text extraction; values re-matched to rows and the sum checks) |
| Maritime | "if GPS were lost, there could be more than $10 billion in losses over 30 days" | same PDF | Primary read |
| Caveat: order of magnitude | "this estimate should be interpreted as a rough order of magnitude" | same PDF, Section 14 | Primary read |
| Caveat: underestimate | "the summary results for the 30-day outage scenario should be interpreted as an underestimate of likely impacts" | same PDF, Section 1 | Primary read |
| Caveat: 30 days was chosen by the sponsor, not by a physical scenario | "it is not known whether a severe space weather event or nefarious activity by a bad actor would or could cause such a long disruption" | same PDF, ES.4 | Primary read |
| Assumption: other constellations also down | "Our analysis assumed that other global satellite navigation systems (e.g., GLONASS [Russia], Galileo [Europe], BeiDou [China]) would be disrupted as well." | same PDF, ES.4 | Primary read |
| Assumption: no Loran | "we assumed that neither Loran-C nor eLoran would be available as a backup. Neither one of these systems is operating today" | same PDF, 3.3 | Primary read |
| Timing drifts gradually; positioning stops at once | "Industries relying on precision positioning and navigation would be affected immediately." | same PDF, ES.4 | Primary read |
| Benefits total | "$1,354,830" million total; "We recommend interpreting the $1.4 trillion estimate as a rough order of magnitude… between $903 billion and $1.8 trillion." | same PDF, Table ES note | Primary read |
| Period and scope of benefits | U.S. private sector, 1984–2017, 2017 dollars; "roughly $1.4 trillion in economic benefits (2017$) since it was made available" for civilian use in the 1980s | https://www.rti.org/publication/economic-benefits-global-positioning-system-gps and https://www.nist.gov/news-events/news/2019/10/economic-benefits-global-positioning-system-us-private-sector-study | Primary read |
| Most benefit is recent | "About 90% of GPS's benefits have accrued since 2010" | RTI PDF, ES | Primary read |
| NIST's own wording | "the loss of GPS service would average a $1 billion per-day impact to the nation" | https://www.nist.gov/news-events/news/2019/10/economic-benefits-global-positioning-system-us-private-sector-study | Primary read |
| Any 2023–2026 update? | None found. A search summary says NIST re-cataloged the same 2019 report as "NIST GCR 25-062" (page updated Feb 2025) — a catalog entry, not new research | https://www.nist.gov/document/economic-benefits-global-positioning-system-gps-final-report (not opened) | Snippet only |

#### a2. UK — London Economics

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| 2017 report: headline | "The economic impact to the UK of a five-day disruption to GNSS has been estimated at £5.2bn." | https://londoneconomics.co.uk/wp-content/uploads/2017/10/LE-IUK-Economic-impact-to-UK-of-a-disruption-to-GNSS-SHOWCASE-PUBLISH-S2C190517.pdf | Primary read (PDF text) |
| 2017: make-up | "comprised of £1.7bn in lost GVA and £3.5bn in lost utility benefits (including damages)" | same | Primary read |
| 2017: sectors | "Applications in road, maritime, and emergency and justice services account for 88% of all impacts." Pie chart: Road 37%, Emergency and justice 30%, Maritime 21%, Surveying 7% | same | Primary read |
| 2017: roads | "Navigation devices for road applications would fail soon after losing signal." Transport network impact "substantial, at £2bn" | same | Primary read |
| 2017: emergency services | "Longer emergency calls, less efficient dispatch, navigation, and congested roads would mean a total estimated loss of £1.5bn." | same | Primary read |
| 2017: ports | "a five-day GNSS loss would disrupt all ports and the loading and unloading of containers… imposing £1.1bn in lost GVA" | same | Primary read |
| 2017: just-in-time | "factories relying on just-in-time delivery would likely run out of inputs on the first day" | same | Primary read |
| 2017: what does NOT fail in five days | "both the fixed and cellular telecommunications networks have sufficient holdover to maintain timing synchronisation throughout the five-day outage period" ; "financial services are resilient to a five-day loss of GNSS" | same | Primary read |
| 2017: no general backup | "there is currently no universally applicable alternative to GNSS for the case of positioning and navigation" | same | Primary read |
| 2017: date and client | Cover says "Showcase Report, April 2017"; commissioned by Innovate UK, UK Space Agency, Royal Institute of Navigation (logos; names per gov.uk). The 2023 report calls it "the June 2017 iteration" and gives the exact figure £5,153.5m | PDF above; https://www.gov.uk/government/publications/report-the-economic-impact-on-the-uk-of-a-disruption-to-gnss/the-economic-impact-on-the-uk-of-a-disruption-to-gnss-executive-summary | Primary read |
| 2023 update: 7 days | "The economic loss due to a GNSS outage for 7-days has been estimated at £7,644m." | gov.uk executive summary (URL above) | Primary read |
| 2023 update: 24 hours | £1,424m for a 24-hour UK-wide outage | same | Primary read (figure; sentence not captured verbatim) |
| 2023: sectors | Emergency services £3,533.9m (about 46%); Road £1,659.9m (about 22%); Maritime £1,500.2m (about 20%). "Applications in emergency services, maritime, and road together account for 87.6% of the total economic loss." | same | Primary read |
| 2023: how it bites | Emergency services "congestion would be severe"; roads "slowing traffic and increasing journey times"; ports: automatic cranes stop, delays and lost trade | same | Primary read (short quotes) |
| 2023: caveats | Evidence from March 2021, 2019 economic data; "the report is agnostic to the actual source of the considered disruption"; results "may therefore have short shelf-life" | same | Primary read |
| 2023: annual UK benefit of GNSS | about £13,622m a year | same | Primary read |
| Government rounding | "a 7-day outage costing the economy £7.6 billion"; "£1.4 billion loss to the UK economy"; three sectors "collectively representing 87.5% of the total losses" (published 18 October 2023) | https://www.gov.uk/government/news/critical-services-to-be-better-protected-from-satellite-data-disruptions-through-new-position-navigation-and-timing-framework | Primary read |
| Still quoted in Nov 2025 | "just a 24-hour outage of satellite navigation services could cost the UK economy, £1.4 billion" | https://www.gov.uk/government/news/landmark-government-investment-to-safeguard-the-essential-signals-we-all-rely-on | Primary read |

#### a3. Other official estimates

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| DHS (2020 report to Congress), as cited by the FCC | "DHS concluded that GPS disruptions would have negative impacts that would likely exceed $1 billion a day." | https://docs.fcc.gov/public/attachments/FCC-25-20A1_Rcd.pdf (FCC 25-20, para. 12) | Primary read of FCC text; the DHS report itself not opened |
| DHS funded the maritime part of the RTI outage analysis | "the Department of Homeland Security (DHS) provided additional funding for the maritime sector to be included in our 30-day outage analysis" | RTI PDF (a1) | Primary read |
| EU-wide official outage estimate | None found in this session | — | Unverified / not found |

---

### (b) Backups and fixes

#### b1. Loran-C and eLoran

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| U.S. Loran-C signal ended Feb 8, 2010 | Coast Guard "terminated broadcast of the North American Long Range Navigation-C signal at 3 p.m. Monday" (Feb. 8, 2010), "with the U.S. Coast Guard Navigation Center in Alexandria, Va., coordinating the shutdown" | https://www.dvidshub.net/news/45123/coast-guard-terminates-loran-c-signal | Primary read (Coast Guard release on DVIDS) |
| Federal Register notice | Coast Guard "intends to begin termination of the broadcast" on or about Feb 8, 2010; "Loran stations are expected to cease transmitting the Loran-C radionavigation signal by October 1, 2010." | https://www.govinfo.gov/content/pkg/FR-2010-01-07/html/2010-84.htm | Primary read |
| eLoran was considered and not chosen | Alternative listed: "Transfer Management of the Loran-C Program to Another Government Agency to Deploy an eLoran system" (not selected) | same | Primary read |
| A few stations under bilateral agreements (Canada, Russia) stayed on later in 2010 | Coast Guard alert mentions "five sites that are bound by bi-lateral agreements" | https://www.dco.uscg.mil/Portals/9/DCO%20Documents/5p/CG-5PC/INV/Alerts/0110.pdf (not opened) | Snippet only |
| RTI's line on Loran | "A system known as Loran once provided a two-dimensional positioning signal, but the signal was turned off in favor of GPS." | RTI PDF (a1) | Primary read |
| What eLoran is (FCC's description) | "a terrestrial radio navigation and timing system operating in the 90 kHz to 110 kHz range… designed to operate independently of GPS" | FCC 25-20, para. 27 (URL in a3) | Primary read |
| Why it is hard to jam | "eLoran signals are stronger and more resilient to jamming and spoofing as compared to GNSS signals" ; "better able to penetrate indoors, underwater, and underground" | FCC 25-20, para. 28 | Primary read |
| U.S. would have to build it | "would likely require the construction of additional larger, high-power transmitters" ; "Congress allowed the original Loran system to terminate rather than upgrading it to eLoran" | FCC 25-20, para. 28 | Primary read |
| U.S. today: R&D only | "Currently, the United States is primarily focused on eLoran research and development, e.g., a demonstration in early 2024 at an Air Force base in Idaho." | FCC 25-20, footnote 86 | Primary read |
| UK eLoran ended 2015 | GLA discontinued "the Initial Operational Capability (IOC) prototype/trials of Enhanced LORAN (eLORAN) in the UK and Ireland" "from 11.00 UTC on 31st December 2015" | https://www.trinityhouse.co.uk/notice-to-mariners/27-15-enhanced-loran-discontinued | Primary read |
| Why | "Signals from eLORAN transmitters in France and Norway will go off-air on 31st December 2015. Without these signals, eLORAN in the UK and Ireland will not provide maritime positioning" | same | Primary read |
| Anthorn (Cumbria) kept transmitting a timing-only signal after 2015 | Reported by RNT Foundation/Taviga and Wikipedia | https://rntfnd.org/2016/01/04/loran-off-air-in-most-of-europe-move-to-commercial-possible/ (not opened) | Snippet only |
| UK 2023 plan | Government will "develop a proposal for a resilient, terrestrial, and sovereign Enhanced Long-Range Navigation system"; also "develop a proposal for a National Timing Centre"; "retain and update a cross-government PNT Crisis Plan" (18 Oct 2023) | gov.uk press release (a2) | Primary read |
| UK Nov 2025 money | £155 million total (19 Nov 2025): "£71 million to begin work on a UK National Enhanced Long-Range Navigation (eLoran) programme"; "£68 million for further development of the National Timing Centre (NTC) programme"; "£13 million" for GNSS interference monitoring | https://www.gov.uk/government/news/landmark-government-investment-to-safeguard-the-essential-signals-we-all-rely-on | Primary read. No in-service date is given on the page |
| UK 2017 cost estimate for eLoran | "The cost of resurrecting (e)Loran to a usable level of three masts would be in the order of £50m over 15 years." | LE 2017 PDF (a2) | Primary read |
| China | Dunhuang long-wave timing station "has been completed and tested"; three new stations at Dunhuang, Korla, Nagqu; system "designed to operate independently of satellite navigation timing" (article 7 Oct 2024) | https://www.gpsworld.com/china-completes-national-eloran-network/ | Secondary (GPS World, relaying Chinese press; no independent confirmation of operational status) |
| South Korea | Three transmitters (Pohang, Gwangju, Socheong Island), built 2016–2020, plus reference stations; motivated by North Korean jamming | arXiv papers 2509.26020, 2409.13387; https://rntfnd.org/2025/12/02/republic-of-korea-rok-leading-global-collaboration-on-eloran-inside-gnss/ (none opened) | Snippet only. Operational status in 2026 not confirmed |
| Saudi Arabia | Upgrading its Loran-C to eLoran (2023 contract with UrsaNav) | https://rntfnd.org/2023/06/09/saudi-arabia-upgrading-to-eloran/ (not opened) | Snippet only |

#### b2. National Timing Resilience and Security Act of 2018 (49 U.S.C. 312)

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| The duty | Secretary of Transportation to establish a "resilient, and reliable alternative timing system" to complement and back up GPS timing | https://www.law.cornell.edu/uscode/text/49/312 | Primary read (U.S. Code text) |
| Deadline | "shall be in operation by not later than 2 years after the date of enactment" (Pub. L. 115-282, sec. 514, approved Dec. 4, 2018 → Dec. 2020) | same; enactment date from https://uscode.house.gov/ (snippet) | Primary read (deadline); snippet (date) |
| The escape hatch | Subsection (a) begins "Subject to the availability of appropriations" | same | Primary read |
| Required properties | "be wireless;" "be terrestrial;" "provide wide-area coverage;" "be resilient and extremely difficult to disrupt or degrade;" "be able to penetrate underground and inside buildings;" ; operate "not less than 20 years" | same | Primary read |
| Law was softened in 2022 | Pub. L. 117-103 struck "land-based," from subsection (a); "be terrestrial" now applies "to the maximum extent practicable" | same | Primary read |
| Was it built? No evidence that it was | GAO (Dec 2022, page updated Dec 2025): DOT is "working to identify potential GPS backups"; "the extent to which DOT's efforts have improved resilience is unclear" | https://www.gao.gov/products/GAO-23-105335 | Primary read (GAO does not mention the Act by name on this page) |
| Not built — advocacy source | "No administration has requested funds from Congress." ; "Congress has appropriated some funds but they have all been used for studies and trials." (27 June 2026) | https://rntfnd.org/?p=73168 | Secondary (RNT Foundation is an advocacy group) |
| DOT's own Jan 2021 NTRSA report to Congress | — | https://www.transportation.gov/sites/dot.gov/files/2021-01/NTRSA Report to Congress_Final_January 2021.pdf | Could not open (HTTP 403) |

#### b3. DOT demonstration and what followed

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| What was tested | Volpe "selected 11 candidate technologies to demonstrate positioning and/or timing functions in the absence of GPS"; demonstrations "in March 2020 at NASA's Langley Research Center (Hampton, VA)" and Joint Base Cape Cod (Bourne, MA) | https://rosap.ntl.bts.gov/view/dot/55765 | Primary read (DOT library abstract) |
| Conclusion | "the best strategy for achieving resilient PNT service is to pursue multiple technologies" | same | Primary read |
| Timing yes, positioning no single answer | DOT press release (15 Jan 2021): mature commercial technologies exist to back up GPS timing, but "none of the systems alone can universally back up the positioning and navigation capabilities provided by GPS" | https://www.transportation.gov/briefing-room/us-dot-releases-complementary-positioning-navigation-and-timing-pnt-and-gps-backup | Snippet only (page returned 403) |
| GAO recommendation closed | "DOT published its Positioning, Navigation, and Timing (PNT) Strategic Plan that aligns with these key standards" (December 2024) | https://www.gao.gov/products/GAO-23-105335 | Primary read |
| Rapid Phase I | Contracts to nine vendors, more than $7.2 million (DOT release 3 July 2024); testing completed June 2025; report delivered to DOT leadership March 2026 | https://www.transportation.gov/briefing-room/department-transportation-awards-7-million-complementary-positioning-navigation-and ; https://www.volpe.dot.gov/news/executing-rapid-phase-us-dot-complementary-positioning-navigation-and-timing-action-plan-one | Snippet only (both pages 403) |
| Rapid Phase II | Solicitation late 2024 (due 14 Jan 2025); trade report of five contracts, almost $5 million | https://www.transportation.gov/pnt/complementary-positioning-navigation-and-timing-cpnt-services-rapid-phase-ii (not opened) | Snippet only |
| FCC inquiry | Notice of Inquiry FCC 25-20, WT Docket No. 25-110, "Adopted: March 27, 2025 … Released: March 28, 2025" | https://docs.fcc.gov/public/attachments/FCC-25-20A1_Rcd.pdf | Primary read (PDF text) |
| FCC's framing — usable line | "relying on GPS alone as the primary source of PNT data leaves America exposed to a single point of failure" | same, para. 2 | Primary read |
| What the FCC asked about | eLoran, the broadcasters' Broadcast Positioning System (BPS), NextNav and others. No rule or order found after the inquiry | same | Primary read (inquiry); outcome unverified |

#### b4. Executive Order 13905 and NIST profile

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| EO 13905 | "Executive Order 13905, Strengthening National Resilience Through Responsible Use of Positioning, Navigation, and Timing Services, 85 Fed. Reg. 9359 (Feb. 12, 2020)" | FCC 25-20 footnote 2 (URL above); also a DOE memo citing "issued on February 12, 2020" | Primary read of the citations; the Federal Register page itself was blocked |
| NIST IR 8323 | "Foundational PNT Profile: Applying the Cybersecurity Framework"; original 11 Feb 2021; Rev. 1 dated 31 Jan 2023; NIST "produced this voluntary PNT Profile" | https://csrc.nist.gov/pubs/ir/8323/r1/final | Primary read |
| Point for the script | The federal answer since 2020 is guidance to users (voluntary), not a built backup | — | Inference from the two rows above |

#### b5. Other constellations

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| GPS size | "approximately 31 medium Earth orbiting satellites," at least 24 broadcasting | https://files.gao.gov/reports/GAO-27-107676/index.html (GAO, Oct 2026) | Primary read |
| GPS — Coast Guard table | 32 satellites listed (IIR 4, IIR-M 7, IIF 11, III 10); three Block III entries were flagged "UNUSABLE" on the day read | https://www.navcen.uscg.gov/gps-constellation | Primary read (27 Dec 2026). Say "about 31" on screen |
| Galileo, GLONASS, BeiDou counts | Secondary trackers give Galileo 26–27, GLONASS 23–24, BeiDou roughly 37 in service | search summaries of orbitalradar.com, newspaceeconomy.ca, NASA CDDIS (none opened) | Snippet only — do not state exact numbers without a further check |
| QZSS (Japan), NavIC (India) counts | Not found | — | Unverified |
| "Most modern phones use several constellations" | Not checked at a primary source in this session | — | Unverified (widely true, but needs a source before it goes in the script) |
| Relevant to the scenario | RTI's $1 billion/day assumed the other constellations were down too (a1). A GPS-only failure would be milder for multi-constellation receivers | RTI PDF | Primary read (assumption); the "milder" part is inference |
| A multi-constellation receiver rode through a whole-constellation failure | Broadcom: multi-GNSS receiver removed the bad GLONASS data during the April 2014 failure | https://insidegnss.com/glonass-suffers-temporary-systemwide-outage-multi-gnss-receiver-overcomes-problem-updated/ (not opened) | Snippet only |

#### b6. Timing backups in use

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| Holdover, in RTI's words | "The most basic holdover devices may maintain a stable timing signal for a few hours, while the most expensive atomic clocks (e.g., rubidium or cesium) may maintain stability from several weeks to over a month." | RTI PDF (a1), 4.2.3 | Primary read |
| Cell networks degrade after a day or two | "With respect to wireless networks, we assumed that service quality will be maintained for 24 to 48 hours before it begins to steadily degrade." | same | Primary read |
| Wireline holds | "we assumed that the wireline network would be relatively unaffected by a 30-day outage" | same | Primary read |
| UK view differs (more optimistic) | UK fixed and cellular networks "have sufficient holdover to maintain timing synchronisation throughout the five-day outage period" | LE 2017 PDF (a2) | Primary read. Note the U.S. and UK studies disagree on cell networks |
| PTP, fiber time, eLoran, STL named as alternatives | "Precision Time Protocols (PTP) or time-over fibre networks, like NPL Time, are two alternatives." ; "The most applicable mitigation strategies… are eLoran and Satelles Time and Location (STL)." | LE 2017 PDF | Primary read |
| Real event: backups worked | "Many systems that detected the event had resilient alternate timing built in for backup or fail-over timing and experienced minor or no degradation" (Denver 2022) | https://www.cisa.gov/sites/default/files/2023-02/CISA-Insights_GPS-Interference_508.pdf | Primary read (PDF text) |
| Iridium-based STL tested by NIST | NIST found STL "a reliable source of timing… independent from GPS"; later test under 80 ns to UTC(NIST) over 66 days with a rubidium oscillator | https://nist.gov/publications/long-term-timing-performance-satellite-time-and-location-receivers-utilizing-signals ; https://insidegnss.com/nist-confirms-stl-as-accurate-time-source-independent-of-gnss-and-indoors/ (not opened) | Snippet only |
| NIST Time over Fiber | NIST "launched a Special Test remote calibration service called Time over Fiber" (Boulder and Gaithersburg) | https://www.nist.gov/node/1740631 (not opened) | Snippet only |
| UK National Timing Centre (NPL) | Aim: move the UK "away from reliance on global navigation satellite system (GNSS)"; distributed atomic clock network; £62.7m to March 2025; £68m more in Nov 2025 | https://www.npl.co.uk/ntc (snippet); gov.uk Nov 2025 release (primary for the £68m) | Snippet only / Primary for £68m |
| Military timing backup | "Defense Regional Clocks function as an alternative source for the UTC time" | GAO-27-107676 (URL in b5) | Primary read |
| Chip-scale atomic clocks | Not checked | — | Unverified |

#### b7. Aviation and ships

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| Europe: keep old radio aids | "Aviation must retain a Minimum Operational Network (MON) of traditional navigation aids" (EASA/IATA, Cologne, January 26, 2024) | https://www.easa.europa.eu/en/newsroom-and-events/press-releases/easa-partners-iata-counter-aviation-safety-threat-gnss-spoofing | Primary read |
| EASA on the trend | "we have seen a sharp rise in attacks on these systems, which poses a safety risk" | same | Primary read |
| FAA VOR Minimum Operational Network | Purpose: backup during a GPS disruption. Phase 1 (FY2016–2020) 82 VORs discontinued; Phase 2 (FY2021–2030) 221 planned; about 590 retained (2021 slide) | FAA slide decks, e.g. https://www.faa.gov/sites/faa.gov/files/Sun-N-Fun%202024.pdf (not opened; one FAA PDF tried returned 403) | Snippet only. The "within 100 nautical miles" detail was NOT confirmed |
| Aviation is the best-protected sector | UK 2023 report: manned aircraft have several backup technologies, so aviation shows negligible loss in a 7-day outage | London Economics 2023 PDF https://assets.publishing.service.gov.uk/media/652eb0446b6fbf000db7584e/20231018_London_Economics_Report_GNSS.pdf (not opened) | Snippet only |
| DME/DME and inertial as airliner backups | Not checked at source | — | Unverified |
| Ships: old methods exist | "the use of clocks and sextants, and radar systems, to determine position at sea, or the use of paper maps on the road" …but "many of the traditional means of navigation might not be readily available or useable" | LE 2017 PDF | Primary read |
| U.S. Naval Academy brought back celestial navigation | "midshipmen studied celestial navigation more than a century, until 1998"; "the Class of 2017 will be the first to graduate with the reinstated instruction"; "it's only three hours of celestial navigation" | https://www.militarytimes.com/news/your-military/2015/11/01/naval-academy-reinstates-celestial-navigation/ (Capital Gazette story, Nov 2015) | Secondary |
| Navy's own article | Classroom instruction resumed in the summer session of 2015; says the Academy "removed it in 2006" | https://www.navy.mil/Press-Office/News-Stories/display-news/Article/2264003/charting-a-new-course-celestial-navigation-returns-to-usna/ | Could not open (403); snippet only. Date dropped is 1998 or 2006 depending on source |
| Navy automated star tracker today | "ACNS can automatically calculate a ship's position throughout the day" but "is limited by weather that obstructs visibility such as clouds" | GAO-27-107676 | Primary read |

#### b8. GPS's own modernization (brief)

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| OCX ground system was canceled in 2026 | "In 2026, after years of delays, DOD canceled the Next Generation Operational Control System ground control system" | https://www.gao.gov/products/gao-27-107676 | Primary read |
| Detail | DOD in April 2026 "directed the Air Force to formally terminate the OCX program"; "Space Force analysis determined that completing OCX was a higher risk than modifying OCS-AEP"; replacement effort "AEP Modernization (AEP-M)" | https://files.gao.gov/reports/GAO-27-107676/index.html | Primary read |
| Consequence | "this creates risks for the launch, checkout, and operation of new GPS satellites" | gao.gov product page | Primary read |
| M-code | "DOD is years away from fielding this capability after spending more than 2 decades and billions of dollars." | GAO full report | Primary read |
| GPS III | Ten GPS III satellites in the Coast Guard table; final one (SV10) launched April 21, 2026 | navcen.uscg.gov (primary for the count of 10); launch date from Lockheed/Space Force pages (403 / not opened) | Primary (count) / Snippet only (date) |
| GPS IIIF | First delivery "projected to occur in July 2027"; first launch planned 2028 | GAO full report | Primary read |

Note for the script: the scenario's cause (a ground-software mistake) sits squarely on the part of GPS that has just had its replacement program canceled. The old control system is the one that produced the January 2016 timing error (c7).

---

### (c) Real events

#### c1. Baltic region

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| Finnair–Tartu | "Finnair will suspend its daily flights to Tartu, Estonia, from April 29 to June 1, 2024." | https://www.finnair.com/be-en/flight-information/archived-travel-information/finnair-suspends-flights-between-helsinki-and-tartu-for-a-month-3383200 | Primary read |
| Why | "The approach methods currently used at Tartu Airport are based on a GPS signal." ; "GPS interference, which is quite common in the area, affects the usability of this approach method." | same | Primary read |
| The fix | Suspended "so that an alternative approach solution that doesn't require a GPS signal, can be put in place" | same | Primary read |
| Two flights turned back | Evening Helsinki–Tartu flights on 25 and 26 April 2024 abandoned the approach and returned | FlightGlobal and wire reports (not opened) | Snippet only |
| Sweden | Transport Agency (4 Sept 2025): reports arrive "almost daily" ("Nästan dagligen…"); interference "increased gradually since the end of 2023"; source "traced to Russia's territory" | https://www.transportstyrelsen.se/sv/om-oss/pressrum/nyhetsarkiv/2025/kraftig-okning-av-gps-storningar-i-ostersjon/ | Primary read (text has no counts; they are in a chart image) |
| Sweden's counts | 55 reports in 2023; 495 in 2024; 733 in January–August 2025 | Reuters-based press, e.g. https://www.themoscowtimes.com/2025/09/04/sweden-accuses-russia-of-widespread-gps-jamming-over-baltic-sea-a90427 (not opened) | Snippet only |
| Flights affected | About 123,000 flights, January–April 2025; over 27% of flights in the region in April 2025 (joint paper by six states) | press summaries (not opened) | Snippet only |
| ICAO | 3 Oct 2025: Assembly "condemned the DPRK and the Russian Federation for the infractions" over "recurring incidents of Global Navigation Satellite System (GNSS) Radio Frequency Interference (RFI)" | https://www.icao.int/news/icao-assembly-condemns-gnss-radio-frequency-interference-originating-dprk-and-russian | Primary read |
| ICAO Council, June 2025 | Council took up the six states' paper on 13 June 2025 and called on Russia to stop within 30 days | Lithuanian ministry summary https://sumin.lrv.lt/en/news/icao-condemns-russia-for-gnss-interference-undermining-global-aviation-safety-DAXU (not opened) | Snippet only |

#### c2. Maritime spoofing

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| Black Sea, June 2017 | U.S. Maritime Administration alert 2017-005A "Black Sea – GPS Interference", issued 22 June 2017; a ship's master reported GPS trouble off Novorossiysk | https://www.maritime.dot.gov/msci/2017-005a-black-sea-gps-interference | Could not open (403); snippet only |
| "About 20 ships" | "over 20 vessels" comes from a Maritime Executive article by Dana Goward (RNT Foundation), not from the MARAD text; ships' positions showed them inland at Gelendzhik airport | https://www.maritime-executive.com/editorials/mass-gps-spoofing-attack-in-black-sea (not opened) | Snippet only |
| Shanghai 2019 "crop circles" | MIT Technology Review, 15 Nov 2019, "Ghost ships, crop circles, and soft gold: A GPS mystery in Shanghai"; based on C4ADS analysis; U.S. container ship MV Manukai, July 2019, Huangpu River | https://www.technologyreview.com/2019/11/15/131940/ghost-ships-crop-circles-and-soft-gold-a-gps-mystery-in-shanghai/ (not opened) | Snippet only. Ship counts not verified |
| C4ADS "Above Us Only Stars" (March 2019) | "9,883 suspected instances across 10 locations that affected 1,311 civilian vessel navigation systems" — this report covers Russia, Crimea and Syria, NOT Shanghai | https://c4ads.org/reports/above-us-only-stars/ (not opened) | Snippet only |
| Eastern Mediterranean | Listed among OPSGROUP's spoofing regions (see c3); nothing more specific verified | ops.group (c3) | Primary read for the region list only |

#### c3. OPSGROUP GPS Spoofing report

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| Flights per day | "On average 1500 flights per day are now spoofed, versus 300 in Q1/Q2 of 2024." | https://ops.group/blog/gps-spoofing-final-report/ | Primary read |
| Date and size | "The Final Report of the GPS Spoofing WorkGroup has been published today, September 6th, 2024." ; "950 participants" | same | Primary read |
| Growth | "This year, a 500% increase in spoofing has been observed." | same | Primary read |
| Regions | Middle East, Black Sea, Russia and Baltics, India/Pakistan border, Western Ukraine, Mediterranean | same | Primary read |
| Earlier OPSGROUP figures differ | July 2024 update: about 200 daily in Jan–Mar rising to about 900 daily in Q2; peak days 1,350 | ops.group earlier posts (not opened) | Snippet only |

#### c4. South Korea

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| 2010–2013 total | Jamming caused "disruptions for a total of 1,402 South Korean aircraft and ships" | https://www.upi.com/Top_News/World-News/2016/03/31/North-Korea-jamming-GPS-signals-in-South-can-affect-planes-cellphones/2551459443059/ | Secondary |
| 2016 | Event 31 March–5 April 2016; "five different locations along the border" identified; one "only 30 km from Inchon International Airport" | https://www.gpsworld.com/north-korea-spoofing-aircraft-and-ships/ | Secondary |
| 2024, official count | "by May 31 at 17:00 (KST), 201 airplanes and 731 ships had experienced GPS problems" (Ministry of Science and ICT, via GPS World) | same | Secondary |
| 2024, duration | By 3 June the interference "has… entered its fifth consecutive day" | same | Secondary |
| 2024, later total | About 500 planes and hundreds of ships, 29 May–2 June | wire reports (not opened) | Snippet only |
| ICAO | Named the DPRK in its October 2025 Assembly condemnation (c1) | icao.int | Primary read |

#### c5. San Diego, January 2007

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| It happened | Coast Guard official confirmed "the Navy did accidentally jam the GPS system around downtown San Diego in January 2007" | https://voiceofsandiego.org/2011/06/10/fact-check-mysterious-outage-unleashes-s-d-chaos/ | Secondary (fact check citing the Coast Guard) |
| What actually failed | A paging company's service was down about 30 minutes; "Coast Guard vessels did report a loss of GPS service"; two cell operators lost GPS at downtown towers but switched to other synchronization | same | Secondary |
| What did not fail | "there was no disruption to air traffic control" ; "Neither cell phone network operator reported any loss of cell service to their customers." | same | Secondary |
| Verdict on the popular version | "the story is Misleading, because it's exaggerated" | same | Secondary |
| Date, duration, search time | 22 January 2007; two Navy ships; about two hours; 72 hours to find the source | GPS World "Defense/GPS Insights April 2007" and others (not opened); the Coast Guard slide deck returned 404 | Snippet only |

#### c6. Newark Liberty jammer

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| The FCC action | Notice of Apparent Liability FCC 13-106, "Adopted: August 1, 2013 Released: August 2, 2013"; Gary Bojczak "apparently liable for a forfeiture in the amount of… ($31,875)" | https://transition.fcc.gov/eb/Orders/2013/FCC-13-106A1.html | Primary read |
| What was hit | Jammer "caused harmful interference to a ground-based augmentation system operated by the Port Authority" at Newark | same | Primary read |
| When | "An agent from the Bureau's New York Office investigated the matter at Newark Airport on August 4, 2012." | same | Primary read |
| Why | "to block the GPS-based vehicle tracking system that his employer installed in the vehicle" | same | Primary read |
| Vehicle | "red Ford F-150 pickup truck with New Jersey license plates" | same | Primary read |
| Outcome | 2016 consent decree after he showed inability to pay; reported reduced to $2,360 | https://transition.fcc.gov/eb/Orders/2016/DA-16-184A1.html ; commlawblog.com (not opened) | Snippet only |

#### c7. Multi-day or system-level disruptions (closest matches to a software-caused outage)

| Fact | Exact quote or figure | Source URL | How far checked |
|---|---|---|---|
| **GPS itself, 26 Jan 2016 — ground-software error** | Air Force: "an issue in the Global Positioning System ground software which only affected the time on legacy L-band signals" | https://www.gpsworld.com/air-force-determines-cause-of-gps-timing-issue/ (opened). The same Air Force statement, in full, is in a Chronos Technology case study PDF, "GPS Anomaly Event - 26 January 2016", which the search tool saved and I text-extracted; its web address was not recorded, so find it again before citing | Secondary (two sources carry the same statement) |
| 2016: trigger | "This change occurred when the oldest vehicle, SVN 23, was removed from the constellation." | same | Secondary |
| 2016: size | "the coordinated universal time timing signal was off by 13 microseconds which exceeded the design specifications" | same | Secondary |
| 2016: duration | Verified by operators at 12:49 a.m. MST; "resolved at 6:10 a.m. MST, however global users may have experienced GPS timing issues for several hours" | same | Secondary |
| 2016: not an attack | "the timing error is not attributable to any type of outside interference such as jamming or spoofing" | same | Secondary |
| 2016: effect on a telecom operator | "Over the next 12 hours the GPS anomaly affected approximately two thirds" of one customer's GPS timing units; dozens of sites went into holdover | Chronos case study PDF (web address not recorded) | Secondary (vendor) |
| 2016: official impact paper | — | https://www.gps.gov/systems/gps/performance/2016-UTC-offset-anomaly-impact.pdf | Could not open (404) |
| **Galileo, July 2019 — about six days** | Cause: "an equipment malfunction in the Galileo ground infrastructure" affecting the calculation of time and orbit predictions; "Galileo Initial Services have now been restored" (18 July 2019) | https://www.euspa.europa.eu/newsroom-events/news-archive/galileo-initial-services-have-now-been-restored | Primary read |
| Galileo timeline | Degradation notice 11 July 2019 14:45; outage notice 13 July 20:15; recovery 18 July 08:20 (UTC) | same | Primary read |
| Why nobody noticed | Receivers fell back on GPS and other constellations (general explanation in press) | hackaday.com etc. (not opened) | Snippet only |
| **GLONASS, 1–2 April 2014 — whole constellation, about 10–11 hours** | "On April 1, 2014, at 21:15 UTC, all GLONASS satellites started to transmit wrong Broadcast Messages" ; positions "wrong by up to ± 200 kilometers" ; "up to 10 hours" | https://www.gpsworld.com/the-system-glonass-in-april-what-went-wrong/ | Secondary |
| GLONASS cause (one engineer's account) | "One engineer made a mistake and uploaded the wrong software." (Javad Ashjaee, quoted) | same | Secondary — an industry figure's claim, not an official finding |
| **New York City, April 2019 — 11 days** | "On April 6, 2019, the New York City Wireless Network (NYCWiN) experienced a networkwide service interruption. NYCWiN was not fully restored until April 17, 2019." | https://www.nyc.gov/assets/home/downloads/pdf/office-of-the-mayor/nycwin-incident-assessment.pdf | Primary read (PDF text) |
| NYC cause | "a GPS technology failure caused by the GPS Week Number Rollover (WNRO) event"; "could have been prevented by the timely update of the GPS component firmware" | same | Primary read |
| NYC scope | "Approximately 10 City agencies… were impacted" | same | Primary read |
| NYC detail | Remote control of traffic lights at about 13,000 intersections, water-meter reading, some police license-plate readers | Daily News / Inside GNSS (not opened) | Snippet only |
| **Denver, January 2022 — 33 hours** | "a GPS interference event occurred over a thirty-three (33) hour period in the vicinity of Denver International Airport due to a transmitter errantly broadcasting in the GPS frequency" | https://www.cisa.gov/sites/default/files/2023-02/CISA-Insights_GPS-Interference_508.pdf | Primary read (PDF text) |
| Denver effects | Interference with "(1) surface and rail traffic and (2) communications towers and services using GPS timing signals"; "approximately 50 nautical mile radius on the ground"; "No accidents or injuries occurred" | same | Primary read |
| Dallas–Fort Worth, October 2022 | About 24 hours of significant interference (Stanford analysis) to 44–46 hours (early reports); one runway closed; source never identified | Bloomberg, GPS World (not opened) | Snippet only; durations conflict |

### Incidents involving deaths — flagged so we avoid them

| Incident | Note | Source URL | How far checked |
|---|---|---|---|
| Azerbaijan Airlines Flight 8243, 25 Dec 2024 | Crew lost GPS near Grozny; aircraft later crashed near Aktau; 38 of 67 aboard died; damage attributed to external objects. Do not use as a "GPS loss" example | https://en.wikipedia.org/wiki/Azerbaijan_Airlines_Flight_8243 and press (not opened) | Snippet only |

---

### Claims that turned out wrong or shaky

1. **"$1.5 billion a day in planting season" is not in the RTI report.** The report says "as much as 50% higher." The $1.5 billion figure is arithmetic from Table 14-2 ($45.4 billion over 30 days). Safe wording: "about a billion dollars a day, and up to half again as much during spring planting." A "45% higher" figure seen elsewhere is not in the report either.
2. **The $1 billion/day is a 30-day average, for the U.S. private sector, in ten industries only.** It is not a week-one figure. RTI says the early days differ from later days, calls the number a "rough order of magnitude," and says it is likely an underestimate. Do not present it as "a week costs $7 billion" without that caveat.
3. **RTI assumed Galileo, GLONASS and BeiDou were down too.** Our scenario (a GPS software mistake) leaves them up. That makes RTI's number a ceiling-style reference for our case, not a forecast.
4. **Which sectors dominate (RTI):** maritime ($10.4 billion) and telecommunications ($9.8 billion) lead the 30-day loss, then telematics; agriculture only if it is planting season. Finance is "Negligible" and electricity small ($275 million) — the popular "banks and the grid go down" framing is not supported by this study.
5. **"$1.4 trillion since the 1980s":** correct, but it is 1984–2017, 2017 dollars, U.S. private sector, with a stated range of $903 billion to $1.8 trillion, and about 90% of it since 2010.
6. **UK 2017 date and client:** the cover says April 2017 (the 2023 report calls it the June 2017 iteration). The exact figure is £5,153.5 million, rounded to £5.2 billion.
7. **UK 2023 share:** the report says 87.6%, the government press release says 87.5%. The executive summary gives £7,644m for seven days; the reading tool also reported a £7,625.3m figure elsewhere on the same page — an internal inconsistency I could not resolve. Use "£7.6 billion."
8. **UK 2023 ranking changed:** in 2017 roads were the largest loss (37%); in the update emergency services are largest (about 46%).
9. **U.S. vs UK on cell networks:** RTI assumes U.S. wireless service holds 24–48 hours then degrades; London Economics found UK telecom holdover sufficient for five days. Do not state flatly that "phones die on day two."
10. **Loran-C "shut down Feb 8, 2010":** correct for the U.S. signal (3 p.m., per the Coast Guard). The Federal Register notice says termination would *begin* about that date, with all stations off by October 1, 2010; a handful under agreements with Canada and Russia ran later (snippet only).
11. **UK eLoran "ended 2015":** what ended was a prototype/trial service (Initial Operational Capability), and it ended because the French and Norwegian transmitters went off the air, not by UK choice alone.
12. **The 2018 Act:** the two-year deadline was always "subject to the availability of appropriations," and in 2022 Congress deleted the words "land-based." I found no official statement that the system exists; GAO describes DOT as still "researching potential GPS backups." The plain "it was never built" line rests on GAO's description plus the RNT Foundation (advocacy). DOT's own 2021 report could not be opened.
13. **OCX:** not "delayed" any more — DOD canceled it in April 2026 (GAO, October 2026).
14. **San Diego 2007:** the popular version (cell phones, air traffic control, ATMs, harbor chaos) is exaggerated. The Coast Guard account: a paging company down about 30 minutes, Coast Guard vessels lost GPS, two cell operators lost GPS at towers with no loss of customer service, no air traffic disruption.
15. **Newark:** it was a *proposed* fine (Notice of Apparent Liability), $31,875, released August 2, 2013, for an incident investigated August 4, 2012. The driver was in a company Ford F-150 pickup, not a tractor-trailer; "trucker" overstates it. The final settlement was reportedly far smaller.
16. **Black Sea 2017:** the "20 ships" figure is from a trade-press article, not the U.S. Maritime Administration alert.
17. **Shanghai 2019:** C4ADS's report "Above Us Only Stars" is about Russia and Syria. The Shanghai "crop circles" work is a separate C4ADS analysis reported by MIT Technology Review.
18. **North Korea numbers:** the totals I was given as leads (about 1,016 aircraft and 254 ships) were not found. What I found: 1,402 aircraft and ships for 2010–2013 (UPI), and 201 airplanes and 731 ships by May 31, 2024 (GPS World citing the Korean ministry).
19. **Naval Academy:** reinstated in 2015 (class of 2017 first) — confirmed. But it is only three hours of instruction, and the year it was dropped is 1998 in the Capital Gazette story and 2006 in the Navy's own article.
20. **FAA VOR network "within 100 nautical miles":** not confirmed in this session.
21. **"Finnair flights affected" numbers:** Finnair's own page gives no count; it suspended one daily route for about a month.

### Could not open

| What | URL | Result |
|---|---|---|
| DOT NTRSA report to Congress, Jan 2021 | https://www.transportation.gov/sites/dot.gov/files/2021-01/NTRSA Report to Congress_Final_January 2021.pdf | HTTP 403 |
| DOT press release on the demonstration report | https://www.transportation.gov/briefing-room/us-dot-releases-complementary-positioning-navigation-and-timing-pnt-and-gps-backup | HTTP 403 |
| Volpe Rapid Phase update | https://www.volpe.dot.gov/news/executing-rapid-phase-us-dot-complementary-positioning-navigation-and-timing-action-plan-one | HTTP 403 |
| MARAD alert 2017-005A | https://www.maritime.dot.gov/msci/2017-005a-black-sea-gps-interference | HTTP 403 |
| Executive Order 13905 in the Federal Register | https://www.federalregister.gov/documents/2020/02/18/2020-03337/ | Redirected to a block page |
| Coast Guard Navigation Center Loran page (archive) | https://webarchive.library.unt.edu/web/20100603185617/http:/www.navcen.uscg.gov/loran/default.htm | Empty page |
| Coast Guard slides on the San Diego incident | https://www.gps.gov/cgsic/international/2008/toulouse/dubay.pdf | HTTP 404 |
| GPS.gov paper on the 2016 timing anomaly | https://www.gps.gov/systems/gps/performance/2016-UTC-offset-anomaly-impact.pdf | HTTP 404 |
| Navy article on celestial navigation | https://www.navy.mil/Press-Office/News-Stories/display-news/Article/2264003/ | HTTP 403 |
| FAA VOR MON briefing (2025) | https://www.faa.gov/about/officeorg/headquartersoffices/ato/navigation-programs/vor-mon-outreach-presentations/2025-oshkosh-vor-mon-nextgen-dme-programs.pdf | HTTP 403 |
| Space Force / Air University GPS III launch articles | https://www.spaceforce.mil/News/Article-Display/Article/4466812/gps-iii-8-launch | HTTP 403 |
| Inside GNSS articles (eLoran, UK £155M) | https://insidegnss.com/eloran-surging-as-protection-for-gnss-and-users/ | HTTP 403 |

Not attempted or not found: an EU-wide outage cost estimate; exact satellite counts for Galileo, GLONASS, BeiDou, QZSS, NavIC from their operators; a source for "most phones use several constellations"; chip-scale atomic clocks; DME/DME and inertial navigation; South Korea's eLoran operational status.

---
