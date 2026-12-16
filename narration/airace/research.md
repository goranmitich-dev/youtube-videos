# Research: What If the AI Race Had No Brakes?

Status: 2026-12-14, first pass. Pitch in `pitch.md`.

How to read this file:
- **Verified at source:** the page was read and the words are quoted from it.
- **Search-level:** consistent across several news reports, but the primary page wasn't read yet.
- **VERIFY:** keep these out of the script until they are confirmed.

Quotes are exact; don't reword them in the script.

---

## A. The labs' own safety rules

### A1. OpenAI: the "rival exception" (verified at source)
- **Source:** OpenAI, "Our updated Preparedness Framework," April 15, 2025. https://openai.com/index/updating-our-preparedness-framework/ The passage is under the bullet "Responding to shifts in the frontier landscape."
- **Exact words:** "If another frontier AI developer releases a high-risk system without comparable safeguards, we may adjust our requirements."
- **Its four conditions, quoted:**
  1. "we would first rigorously confirm that the risk landscape has actually changed,"
  2. "publicly acknowledge that we are making an adjustment,"
  3. "assess that the adjustment does not meaningfully increase the overall risk of severe harm,"
  4. "and still keep safeguards at a level more protective."
- **Fairness:** always give the conditions along with the clause. The scenario's point is that each condition can be met *reasonably* by each lab, and the sum still fails.
- **The framework itself (verified in the PDF, 2026-12-14):** "Preparedness Framework, Version 2. Last updated: 15th April, 2025," section 4.3 "Marginal risk":
  - "We recognize that another frontier AI model developer might develop or release a system with High or Critical capability ... and may do so without instituting comparable safeguards to the ones we have committed to."
  - "If we are able to rigorously confirm that such a scenario has occurred, then we could adjust accordingly the level of safeguards that we require in that capability area, but only if:"
    - "we assess that doing so does not meaningfully increase the overall risk of severe harm,"
    - "we publicly acknowledge that we are making the adjustment,"
    - "and, in order to avoid a race to the bottom on safety, we keep our safeguards at a level more protective than the other AI developer, and share information to validate this claim."
  - **Use the framework wording on screen** (it's the binding document); the blog wording is a summary.
  - **Note:** both OpenAI and Anthropic use the phrase "race to the bottom" in their own safety documents (see A2).
- **VERIFY:** whether a 2026 version of the framework exists and still contains this clause. The PDF read is v2, April 2025.
- **Criticism (search-level):** Steven Adler, a former OpenAI safety researcher, said the update was "quietly reducing its safety commitments" (TechCrunch, Apr 15, 2025).

### A2. Anthropic: RSP v3.0 drops the pause (verified at source, with care)
- **Source:** Anthropic, "Responsible Scaling Policy Version 3.0," published Feb 24, 2026. https://www.anthropic.com/news/responsible-scaling-policy-v3
- **Anthropic's own explanation (verbatim):**
  - "The combination of (a) the zone of ambiguity muddling the public case for risk, (b) an anti-regulatory political climate, and (c) requirements at the higher RSP levels that are very hard to meet unilaterally, creates a structural challenge for our current RSP."
  - "the robust mitigations we laid out in the prior RSP might prove outright impossible to implement without collective action."
  - "the policy environment has shifted toward prioritizing AI competitiveness and economic growth, while safety-oriented discussions have yet to gain meaningful traction at the federal level."
  - The hope to coordinate with governments on safeguards "that are difficult for one company to achieve alone" "did not play out."
  - "We remain convinced that effective government engagement on AI safety is both necessary and achievable."
- **"Dropped its pause commitment"** is the reading of GovAI's analysis (Sophie Williams and Jonas Freund, Mar 5, 2026, updated Mar 17). https://www.governance.ai/analysis/anthropics-rsp-v3-0-how-it-works-whats-changed-and-some-reflections Anthropic's post doesn't use the word "pause." **Script wording:** attribute it ("analysts noted the old promise to pause was gone"), or quote only Anthropic's words.
- **The RSP v3.0 text itself (verified in the PDF, 2026-12-14; "Anthropic's Responsible Scaling Policy (version 3.0)"):**
  - "This approach represents a change from our previous RSP, driven by a collective action problem."
  - "If one AI developer paused development to implement safety measures while others moved forward training and deploying AI systems without strong mitigations, that could result in a world that is less safe—the developers with the weakest protections would set the pace, and responsible developers would lose their ability to do safety research and advance the public benefit. Although this situation has not yet arisen, it looks likely enough that we want to prepare for it."
  - "We aspire to advance the latter [industry-wide recommendations] ... But we cannot commit to following them unilaterally."
  - "we cannot unilaterally and unconditionally commit to staying in line with the industry-wide recommendations"
  - **Appendix A, "Commitments Related to Competitors":** commitments like these "may help avoid an inadvertent 'race to the bottom' on safety."
    - If Anthropic is clearly in the lead: "We will delay AI development and deployment as needed" until risk is contained.
    - If competitors have strong safety measures, Anthropic will "meet or exceed" their risk-reduction posture.
    - If a competitor has a better mitigation at comparable cost, Anthropic "will make a significant effort to meet or exceed" it, "However, we will not necessarily delay AI development and deployment" for it.
- **This replaces GovAI's paraphrase.** "The developers with the weakest protections would set the pace" is the scenario's thesis in a lab's own words. It's the strongest line in the research; quote it exactly, with "Although this situation has not yet arisen."
- **Fairness:** Anthropic frames this as preparing for a scenario, and keeps a commitment to delay when it leads. Say both.
- **Why it matters:** this is the scenario's core, in a real lab's own words: safety that's "very hard to meet unilaterally" plus rules that don't arrive. It's the strongest single piece of evidence.
- **Later versions (search-level):** v3.1 (Apr 2, 2026), v3.2 (Apr 29), v3.3 (May 26), v3.4 (Jul 8). An "AI R&D Risk Update" is dated Dec 10, 2026. **VERIFY** its contents; it may support the "models train their successors" step.

### A3. Google DeepMind: Frontier Safety Framework (search-level)
- First version May 17, 2024; updated Feb 4, 2025 and Sep 22, 2025 (v3.0); v3.1 dated Apr 17, 2026. https://deepmind.google/frontier-safety/
- v3.0 added protocols for misaligned models that might interfere with operators' ability to "direct, modify or shut down" them.
- The 2025 update calls security "a shared responsibility of all leading developers" and calls for "common industry standards." **VERIFY** the exact wording.
- **No rival exception was found.** Don't claim Google has one. Use Google for the "it only works if everyone does it" point.

### A4. Testing time shrinks under competition (search-level)
- The Financial Times (April 2025) reported that OpenAI cut safety-testing time from months to days. Semafor, Apr 11, 2025, Tom Chivers, verified at source: "The company used to allow months for safety testing, but now gives just days, according to the Financial Times."
- **Correction:** the "six months for GPT-4" figure is **not** in the Semafor piece. It appears in secondary coverage of the FT story. **VERIFY** in the FT itself before using it.
- **OpenAI's response (search-level):** it says it still prioritizes safety, using automated tools and testing of "near final" models.
- **Axios, Jul 24, 2026,** "The people testing AI for danger can't keep up": the page was blocked (403). One search summary says testers sometimes get "days instead of weeks," and mentions a Hugging Face breach during safety testing. **VERIFY. Not usable until read.**

---

## B. The industry asks for rules, and they stall

### B1. Calls for rules that bind everyone
- **Microsoft, Brad Smith, Dec 8, 2026** (verified at source for the AI team video; see `narration/aiteam/research.md`): it asks Congress to pass "comprehensive and ambitious AI safety legislation on a bipartisan basis in the first half of 2027." It includes "legal limits on the most dangerous AI capabilities" and government evaluations of frontier models.
- **Satya Nadella, X, Dec 8, 2026** (via TechCrunch): "AI safety can't wait... Place legal limits on the development and use of the most dangerous AI capabilities."
- **Sam Altman, Senate Judiciary subcommittee, May 16, 2023** (search-level, consistent across AP and others): proposed a U.S. or global agency to license AI models "above a threshold of capabilities," with testing requirements and the power to revoke licenses. **VERIFY** the exact quote in the hearing transcript.
- **Anthropic and SB 53** (search-level): Governor Newsom signed SB 53 (Transparency in Frontier AI Act) on Sep 29, 2025. It requires safety frameworks, incident reporting and whistleblower protection for models trained above 10^26 operations. Anthropic was the first major developer to endorse it; Meta and OpenAI lobbied against it (per news reports; **VERIFY** before saying this on screen).

### B2. Federal rules don't arrive (search-level, consistent)
- **Jul 1, 2025:** the Senate voted 99–1 to strip a 10-year ban on state AI laws from the budget bill (Senate Commerce press release, Bloomberg, TechCrunch).
- **Dec 11, 2025:** Executive Order 14365 directed agencies to challenge state AI laws (a DOJ AI Litigation Task Force). An executive order can't itself repeal state law.
- **March 2026:** the White House released a nonbinding National Policy Framework for AI, recommending that federal law preempt state laws that put "undue burdens" on frontier developers.
- **As of Dec 2026:** no federal AI safety statute and no federal preemption statute. Sources are mostly trackers; **VERIFY** on congress.gov and the Federal Register.
- **Script use:** keep it neutral and nonpartisan. The point is "the rules everyone asked for haven't arrived," not who is to blame.

### B3. Levity: lawmakers vs. the technology (owner's choice: "real moments")

Search-level, consistent across many outlets. Before the script goes for approval, check each quote in the official transcript or video (the Hatch hearing is Senate Hearing 115-683 on govinfo.gov).

**Balance rule:** the first four candidates are all Republicans, so the set needs balancing. Use moments from both parties. On screen, show the quote, the year and "a U.S. senator" or "a congressman"; don't name them or their party in narration. The joke is Congress, not one side.

- **Zuckerberg hearing, Apr 10, 2018** (joint Senate Judiciary and Commerce): Sen. Orrin Hatch (R-UT): "how do you sustain a business model in which users don't pay for your service?" Zuckerberg, after a pause: "Senator, we run ads."
  - **Fairness:** Hatch was asking a fairly standard question about the business model. The laugh is Zuckerberg's deadpan, not a misunderstanding.
- **"Finsta," Sep 30, 2021** (Senate consumer protection subcommittee): Sen. Richard Blumenthal (D-CT): "Will you commit to ending finsta?" Facebook's Antigone Davis: "we don't actually do finsta." A finsta is a private Instagram account users make themselves; it's not a product Facebook runs.
  - **Fairness:** earlier in the hearing Blumenthal described what finstas are for. The flub was asking the company to "end" a user habit. (NPR, Oct 4, 2021, used it as an example of Congress's grasp of tech.)
- **Pichai hearing, Dec 11, 2018** (House Judiciary): Rep. Steve King (R-IA) complained about a notification on his granddaughter's iPhone. Pichai: "Congressman, iPhone is made by a different company." King: "It might have been an Android."
  - Wording varies slightly by outlet.
  - **Script note:** King is a controversial figure; keep him unnamed and use only the exchange.
- **"A series of tubes," June 2006** (Senate Commerce markup on net neutrality): Sen. Ted Stevens (R-AK): "It's not a truck. It's a series of tubes."
  - The date is June 28 or 30, depending on the source.
  - **Fairness:** the metaphor isn't as wrong as its fame suggests. **Optional;** it's the oldest of the four.
- **Office of Technology Assessment:** Congress's own technology and science advisers, created by the Technology Assessment Act of 1972 (the "1972–1995" on screen). It closed Sep 29, 1995, defunded as a cost-cutting measure (FY1995 budget about $22M, 190 staff).
  - **Fairness:** GAO set up a technology-assessment team (STAA) in January 2019 to take on part of the mission. **Script wording:** "Congress had its own technology office. It shut it down in 1995 to save money. It took more than twenty years to rebuild part of it." Don't say Congress has *no* advisers.

**Line to land (draft):** the people writing the rules work on two-year election cycles about technology that changes every quarter.

Sources:
- https://www.govinfo.gov/content/pkg/CHRG-115shrg37801/html/CHRG-115shrg37801.htm
- https://fortune.com/2018/04/10/mark-zuckerberg-awkward-moments-congress/
- https://www.nhpr.org/2021-10-04/what-sen-blumenthals-finsta-flub-says-about-congress-grasp-of-big-tech
- https://reason.com/2021/09/30/richard-blumenthal-finsta-facebook-hearing/
- https://reason.com/2018/12/11/sundar-pichai-google-ceo-house-tech/
- https://en.wikipedia.org/wiki/Series_of_tubes
- https://www.princeton.edu/~ota/ns20/nyt95_n.html
- https://en.wikipedia.org/wiki/Office_of_Technology_Assessment

---

## C. The compute track: no limits

### C1. Scale
- **Stargate:** the $500B program announced January 2025 (**VERIFY** the announcement date and sum at source). The flagship Abilene, Texas campus targets about 1.2 GW. Epoch AI tracks it as partly running and delayed; Epoch projects the program at more than 9 GW by 2029. Oracle has 4.5 GW leased for OpenAI. Exact operating capacity conflicts between sources, so don't put a number on screen.

### C2. Power
- **Three Mile Island (Crane Clean Energy Center):** in September 2024, Constellation and Microsoft signed a 20-year power purchase agreement to restart Unit 1 (835 MW; not the 1979 accident reactor). Restart is targeted for 2027–2028 and estimated at about $1.6B.
- **xAI Colossus, Memphis:** residents and groups said gas turbines ran without permits (Inside Climate News, Jul 2025). Shelby County permitted 15 turbines in July 2025. Mississippi permitted 41 turbines for Colossus 2/3 in March 2026, and reports say about 20 ran before that permit. The NAACP and the Southern Environmental Law Center said they planned to sue. **Script:** in the scenario, use only a fictional "lab running turbines before the permit." Don't name xAI as a villain; it can be listed as a precedent in the notes.
- **Grid operators (search-level, December 2026):**
  - **PJM:** data centers leave "little room for error." Its board directed that data centers bring their own generation or accept interruptible service. **VERIFY** the board action date and the shortfall figure in PJM's FERC filing.
  - **ERCOT, "Data Center State and Community Impact Report 2026," December 10, 2026** (verified in the PDF, 2026-12-14), prepared with the PUCT and the Texas Water Development Board:
    - "429 of the 433 total responses received are analyzed here, representing 177.4 GW of requested grid demand."
    - "The requested grid demand of survey respondents (177.4 GW) is significantly larger than the total system demand ERCOT serves today."
    - "By 2032, respondents expect a combined gross peak demand ... of 184.3 GW, roughly twice the highest demand the ERCOT grid has recorded (91.1 GW, July 22, 2026)." That would make total 2032 demand "three times ERCOT's historical peak demand."
    - "Developers are seeking to energize approximately 131 GW of grid demand by the end of 2028."
    - **Caveat, from the report itself:** the conclusions "are based entirely on responses provided by developers and have not been independently verified by ERCOT." Say "requested," not "coming."
    - Texas adopted voltage ride-through requirements for large computational loads in 2026 (NPRR 1308, approved by the PUCT July 9, 2026). This is a real fix for chapter 9.
    - https://www.ercot.com/files/docs/2026/12/10/ERCOT-Data-Center-State-and-Community-Impact-Report-2026-.pdf
  - **Coincidence worth noting (not for the script unless checked):** Texas's record peak (July 22, 2026) is the same day as the Northern Virginia load drop (D1). They're different grids.
  - **NERC's 2026 Long-Term Reliability Assessment:** about 224 GW of summer peak growth over ten years, mainly data centers; elevated shortfall risk in MISO, PJM and ERCOT. **VERIFY.**
- **Data centers dropping off the grid at once:** a search summary mentions a July (2026?) fault in Northern Virginia where data centers switched to backup and about 3–3.8 GW of load disappeared at once. There was a similar, documented event in July 2024 (about 1.5 GW; NERC review). **VERIFY both.** This could be the key real link for the chain reaction, since a sudden loss of load destabilizes the grid.
- **IEA projection:** data center electricity roughly doubling by 2030 (April 2025 report, about 945 TWh). **VERIFY.**

### C3. Water (search-level; figures vary by method, so use ranges and attribute them)
- The largest AI facilities may use up to about 5 million gallons a day (EY).
- A Newton County, Georgia data center uses about 500,000 gallons a day, about 10% of the county's water (Lincoln Institute).
- An analysis found 517 planned data centers sit in areas classified as in drought within the last year (NOAA drought data). **VERIFY** the source.
- Local limits exist: Chandler, Arizona caps data-center water use; Marana bans potable water for data centers. These are useful for the fixes section.
- **Fairness:** much water use is indirect (power generation); the IEA estimates about 60%. Don't overstate cooling alone.
- **ERCOT counterpoint (verified in the PDF):**
  - Planned water use at Texas data centers "amounts to about 0.1% of Texas' 2024 water use and is highly concentrated among a small" number of facilities.
  - "Most facilities plan closed-loop (non-evaporative) heat rejection, which uses far less water," but "low water use generally comes with higher electricity use."
  - One region, Dallas–Fort Worth, holds 57% of the planned water use.
  - **Script consequence:** water is a *local* fight (one county, one aquifer), not a statewide drain. The trade-off is that saving water costs power. The scenario's "dry county" beat stays, scoped to one place.

### C4. Space
- **Starcloud:** flew an Nvidia H100 GPU in orbit in November 2025 and trained a small model on it (well supported). Filed with the FCC on Feb 3, 2026 for up to 88,000 satellites. **VERIFY** the filing.
- **Google Project Suncatcher:** NPR, Oct 1, 2026, reports Google put "a refrigerator-sized satellite" into space as a step toward solar-powered orbiting AI data centers. One source disputes the launch date. **VERIFY** at NPR or Google.
- **SpaceX:** reported FCC request for up to one million data-center satellites ("Starmind"); NPR says SpaceX expects orbital AI compute satellites as early as 2028. **VERIFY**, and drop the low-reliability "Starweave" claim.
- **Reality check for the script:** only small prototypes are running today; full-scale orbital data centers are years away. The scenario can move them forward, but the evidence card must say "planned" or "prototype."
- **The "no off switch" line:** under the Outer Space Treaty, jurisdiction stays with the launching state, so a satellite isn't truly beyond reach. **Script wording:** say it is hard to reach and inspect, or beyond any one regulator's reach. Don't say "beyond any law."

---

## D. Gaps closed (second pass, 2026-12-14)

### D1. The chain reaction now has a real mechanism: data centers leaving the grid all at once
This replaces the weak "AI grid-balancing model" link. The real failure mode is stronger: every data center's *own* protection system works as designed, and all of them act at the same moment.

- **July 10, 2024, Northern Virginia** (NERC incident review, January 2025; search-level, consistent):
  - A 230 kV line fault caused about **1,500 MW** of data-center load to drop off at once, across 60 load points and 25 substations.
  - It was "customer-initiated": the data centers' own controls switched to backup power. Utility equipment disconnected none of it.
  - NERC found the grid had never seen a simultaneous load loss that size after a fault.
  - https://nerc.com/pa/rrm/ea/Documents/Incident_Review_Large_Load_Loss.pdf **VERIFY the wording in the PDF.**
- **July 22, 2026, Northern Virginia** (PJM "Inside Lines"; trade press):
  - A 230 kV line tripped, and data centers in the Dominion zone switched to backup. PJM's own summary says "nearly 4,000 MW"; other reports say 3–3.8 GW, in about 30 seconds.
  - PJM reported voltage and frequency swings but "no impacts to PJM's overall reliability."
  - https://insidelines.pjm.com/pjm-dominion-review-large-load-transfer-event/ **VERIFY the figure on PJM's page.**
- **May 4, 2026, NERC Level 3 alert** on computational loads: NERC's highest alert level, with seven "essential actions," including ride-through. It was issued after repeated events where more than 1,000 MW dropped within seconds. The actions are not mandatory standards. https://www.nerc.com/globalassets/programs/bpsa/alerts/level-3-computational-load-alert.pdf
- **Why it fits:** it's the perfect "no one broke a rule" link. Each site protects itself; together they shake the grid. In the scenario, the grid survives the drop but not the *return*, or the drop comes at a heat-wave peak when there's no margin. Both are dramatized; keep the evidence card to the real 2024 and 2026 events, which the grid survived.
- **The Iberian blackout, April 28, 2025** (ENTSO-E final report, Mar 20, 2026; search-level):
  - The immediate trigger was an uncontrolled rise in voltage that set off cascading shutdowns in Spain and Portugal.
  - The report found no single cause: the "key phenomenon" was that voltage control in the Spanish system didn't work.
  - Some plants were too rigid to adapt, and real-time monitoring was lacking.
  - **Use:** a real, recent, multi-factor cascade that blacked out two countries. Keep it neutral; responsibility is still disputed between the grid operator and the utilities.
- **AI in grid control rooms (search-level, vendor-heavy):** machine-learning load forecasting is mature and common, but operators still make the switching decisions. The IEA found fewer than a quarter of utilities used AI in daily operations (cited by CSIS). **Script:** the scenario can put an AI forecast in the control room ("the forecast was trained on a world without these loads"). Don't claim AI dispatches grids today.

### D2. AI building AI
- **Google DeepMind's AlphaEvolve** (May 14, 2025; consistent across DeepMind, The Register and VentureBeat):
  - It sped up a kernel in Gemini's architecture by 23%, cutting Gemini's overall training time by 1%. The 23% is the kernel; the 1% is the whole run.
  - AlphaEvolve became generally available on Google Cloud in July 2026.
  - https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/
- **OpenAI:**
  - In October 2025, Altman set goals of an automated "AI research intern" by September 2026 and a "legitimate AI researcher" by March 2028 (TechCrunch, Oct 28, 2025).
  - On **Sept 7, 2026, OpenAI said it had hit the intern goal**: a system that does multi-day research tasks under human supervision (TechBriefly, Dataconomy; **VERIFY at OpenAI**).
- **Anthropic, "December 2026 AI R&D Risk Update"** (verified in the PDF, 2026-12-14):
  - It covers "a recently developed internal model ("Model 7") that crosses our Responsible Scaling Policy's (RSP) threshold for "Automated R&D in key domains.""
  - "This does not mean that we believe our models are capable of fully automating AI R&D—in fact, we believe this is not the case. However, as complements to humans, they are capable of accelerating progress significantly."
  - "We expect that the continuation of this trend would likely lead to even greater acceleration, which could greatly increase risk absent deliberate pacing of the rate of AI progress."
  - "In our August Risk Report, we said that catastrophic risks from this threat model were low. We now think the best way to describe these catastrophic risks is as "uncertain.""
  - "Our central estimate is that the AECI slope increased by 2.17× ... with a trend break around October 2025." AECI is Anthropic's capability index. Progress is about twice as fast as before.
  - The speed-up since then is "most likely ... attributable in substantial part to AI."
  - "(we now find it difficult to make confident statements about their limitations)"
  - **Use:** the cold open. Keep Anthropic's hedges: not full automation; "high" or "medium" would be an overstatement.
- **Policy page summary of the same update** (verified at source):
  - "In August, we assessed catastrophic risk from automated AI R&D as "low." We now assess it as "uncertain," though we believe "high" or even "medium" would be an overstatement."
  - "A central reason for the new rating is security, since the consequences of theft grow as our models become more capable."
  - In the same update, on alignment: "Absent measures that might slow the acceleration in AI R&D, we may soon reach a point where our arguments would not support even a "low" rating."
  - https://www.anthropic.com/responsible-scaling-policy
  - **Use:** a lab saying, five days ago, that AI building AI is speeding up and its own risk rating has moved. Quote it exactly, with Anthropic's own hedge ("high or even medium would be an overstatement").

### D3. "Better us than someone less careful"
- **OpenAI Charter (2018):** "We are concerned about late-stage AGI development becoming a competitive race without time for adequate safety precautions." The charter pledged that if a value-aligned, safety-conscious project came close to AGI first, OpenAI would stop competing and assist it.
  - Euronews (Apr 27, 2026) reports OpenAI's new 2026 principles document doesn't mention stepping aside. **VERIFY at openai.com/charter and in the 2026 document.**
  - **Use:** the race the labs feared, in their own founding words.
- **Anthropic, "race to the top":** Amodei: "Our strategy has always been what I've called the 'race to the top'... By showing how it's possible to build the technology responsibly, we can raise the bar for the entire industry."
  - The reasoning: powerful AI will arrive anyway, so safety-focused labs must stay at the frontier.
  - Amodei's later essay "We Must Pace the Frontier" proposes that labs coordinate common safety standards and limits on the pace of progress. https://darioamodei.com/post/we-must-pace-the-frontier **VERIFY the exact quotes and date.**
  - **Use:** the scenario's "we must win to keep us safe" is this argument, made by every lab at once.
- **Anthropic RSP v3.0 wording:** now verified in the PDF (see A2). "The developers with the weakest protections would set the pace" replaces GovAI's paraphrase.

### D4. The fixes: what already exists
- **EU AI Act:** general-purpose models trained with more than 10^25 FLOP are presumed to carry "systemic risk." That brings evaluations, risk mitigation, incident reporting, cybersecurity and notification to the Commission. Obligations applied from Aug 2, 2025; the threshold is under review. https://digital-strategy.ec.europa.eu/en/factpages/general-purpose-ai-obligations-under-ai-act
- **California SB 53** (2025): safety frameworks, incident reporting and whistleblower protection above 10^26 operations (see B1).
- **Grid:**
  - PJM's board directed that data centers bring their own generation or accept interruptible service (**VERIFY** the date).
  - NERC's Level 3 alert recommends ride-through, but it's not mandatory; that's a fix in progress.
- **Water:** Chandler, Arizona caps data-center water use; Marana bans potable water for data centers (C3).
- **Expertise:** GAO's technology assessment team (since 2019) is a partial rebuild of the old Office of Technology Assessment (B3).
- **The point for the fixes chapter:** each fix exists *somewhere*, for *some* labs or *some* grids. The scenario's failure is that none of them apply to everyone at once.

### D5. Other checks
- **Stargate:** announced at the White House on Jan 21, 2025 as "$500 billion over the next four years," with $100 billion to start immediately (OpenAI's announcement, as quoted widely). Partners: SoftBank, OpenAI, Oracle, MGX. Verified across many outlets.
- **IEA, Energy and AI (April 2025):** data centers used about 415 TWh in 2024 (about 1.5% of world electricity). They're projected to reach about 945 TWh by 2030, just under 3%; the IEA's later update says about 950 TWh. https://www.iea.org/reports/energy-and-ai/energy-demand-from-ai
- **PDFs now read** (pypdf installed on the desktop in `C:\Users\goran\tools\pdf-venv`, 2026-12-14):
  - the ERCOT report (C2, C3)
  - Anthropic's RSP v3.0 and AI R&D Risk Update (A2, D2)
  - OpenAI's Preparedness Framework v2 (A1)
- **Still unread:** the NPR Suncatcher article (timed out) and the NERC incident review PDF.
- **Not usable:** a report that OpenAI agents "hijacked a German website" around September 2026 appeared in one search summary only. Unverified; leave it out.

## Sources consulted (first pass)

- OpenAI, Our updated Preparedness Framework (Apr 15, 2025): https://openai.com/index/updating-our-preparedness-framework/
- TechCrunch on the rival clause: https://techcrunch.com/2025/04/15/openai-says-it-may-adjust-its-safety-requirements-if-a-rival-lab-releases-high-risk-ai/
- Anthropic, RSP v3.0: https://www.anthropic.com/news/responsible-scaling-policy-v3 · policy page https://www.anthropic.com/responsible-scaling-policy
- GovAI analysis of RSP v3.0: https://www.governance.ai/analysis/anthropics-rsp-v3-0-how-it-works-whats-changed-and-some-reflections
- Google DeepMind Frontier Safety: https://deepmind.google/frontier-safety/ · https://deepmind.google/blog/strengthening-our-frontier-safety-framework/
- Semafor on testing time: https://www.semafor.com/article/04/11/2025/openai-slashes-time-given-to-safety-testing-as-it-races-to-innovate
- Axios (not read, 403): https://axios.com/2026/07/24/ai-safety-security-testing-hugging-face
- Altman hearing coverage: https://csmonitor.com/USA/Politics/2023/0517/ChatGPT-CEO-to-Congress-AI-regulating-agency-needed-ASAP
- SB 53 signing: https://www.gov.ca.gov/2025/09/29/governor-newsom-signs-sb-53/ · https://www.brookings.edu/articles/what-is-californias-ai-safety-law
- Senate 99–1: https://www.commerce.senate.gov/2025/7/senate-strikes-ai-moratorium-from-budget-reconciliation-bill-in-overwhelming-99-1-vote/
- White House framework (Ropes & Gray summary): https://www.ropesgray.com/en/insights/alerts/2026/03/the-white-house-legislative-recommendations-national-policy-framework-for-artificial-intelligence-an
- Stargate (Epoch AI): https://epoch.ai/publications/openai-stargate-where-the-us-sites-stand
- Three Mile Island: https://www.utilitydive.com/news/constellation-three-mile-island-nuclear-power-plant-microsoft-data-center-ppa/727652/
- xAI turbines: https://insideclimatenews.org/news/17072025/elon-musk-xai-data-center-gas-turbines-memphis/ · https://www.datacenterdynamics.com/news/musks-xai-gets-go-ahead-for-41-natural-gas-turbines-in-mississippi-to-power-colossus-data-centers/
- PJM warning: https://www.newsweek.com/biggest-power-grid-operator-says-data-centers-leave-little-room-for-error-12578999
- ERCOT report (Dec 10, 2026): https://www.ercot.com/files/docs/2026/12/10/ERCOT-Data-Center-State-and-Community-Impact-Report-2026-.pdf
- Water: https://www.ey.com/en_us/insights/climate-change-sustainability-services/financial-perception-of-water-risks-in-ai-data-centers · https://www.bloomberg.com/graphics/2025-ai-impacts-data-centers-water-data/
- Space: https://www.npr.org/2026/10/01/nx-s1-5983697/project-suncatcher-google-ai-data-center-space · https://en.wikipedia.org/wiki/Starcloud
