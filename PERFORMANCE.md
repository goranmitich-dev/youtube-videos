# Performance log

How the videos do on YouTube, so we learn what works on this channel, not just what renders cleanly. **Refresh at each new release and about 7 and 28 days after each release**, then add a line to "What we're learning".

**How to refresh (about 15 vidIQ credits):**
- `vidiq_channel_analytics`, channel `UCBRdq3VAbz4eSQIw-cxE1ZA`, `report: "top_videos"`, metrics `views, engagedViews, estimatedMinutesWatched, averageViewPercentage, averageViewDuration, subscribersGained, likes`, `startDate` = channel start (2026-11-01).
- Retention curve for one video: `report: "audience_retention"`, `filters: "video==<ID>"` (find the drop-off points and match them to the storyboard times).
- Click-through rate (impressions CTR) isn't in the API report; read it in YouTube Studio (Analytics → Reach) and note it here by hand.
- Use **engaged views** to compare across dates (YouTube changed how views count on 2026-08-27).

## Snapshot 2026-12-14 (lifetime to date)

Long-form:

| Video | Released | Views | Engaged views | Avg % viewed | Avg view (s) | Subs gained | Likes | CTR (Studio) |
|---|---|---|---|---|---|---|---|---|
| hyatt `I_mMKYTJAdU` | 12-08 | 308 | 79 | 34.7% | 207 | 1 | 4 | |
| aiteam `x16UrejKOXY` | 12-09 | 146 | 45 | 35.8% | 215 | 1 | 2 | |
| grid `CxKvVUHmYQA` | 12-08 | 134 | 52 | 33.4% | 288 | 1 | 1 | |
| vasa `owHWa0I0_Ok` | 12-08 | 116 | 44 | 37.5% | 188 | 0 | 3 | |
| orbit `ylHHjsZZRbs` | 12-08 | 79 | 22 | 31.7% | 219 | 0 | 2 | |
| gimli `_hPK_vYy4KU` | 12-08 | 69 | 62 | 11.4% | 65 | 0 | 3 | |
| ariane5 `dP5TOJwD1Ok` | 12-11 | 13 | 8 | 20.5% | 116 | 0 | 1 | |
| surfside `tBEicTu6E-M` | 12-13 | 4 (view count) | | | | | | |

Shorts (public):

| Short | Views | Engaged views | Avg % viewed | Likes |
|---|---|---|---|---|
| aiteam `LMFqc43WAbU` "Microsoft Warns: AI Agents Are Talking in a Language We Can't Read" | 934–961 | 503 | 65.3% | 18–19 |
| aiteam `CPR3IZe7zw4` "An AI Agent Deleted a Company's Database in 9 Seconds" | 840 (view count) | | | 7 |
| aiteam `Aes2LDjaykQ` "8 AI Models Were Asked to Grade Each Other…" | 418 (view count) | | | 5 |
| aiteam `rczUA6f86V8` "AI Agents Invented a Secret Code… Then a Price Cartel" | 262 | 130 | 65.6% | 3 |

## What we're learning

- **2026-12-29 (search check, one week after the Key Bridge and Surfside retitles of 12-22): no change yet, and too early to judge.**
  - YouTube Analytics had reported only through 12-26 (12-27 to 12-29 missing), so "after" is 5 days (12-22 to 12-26) against 9 days "before" (12-13 to 12-21). All numbers are tiny: hints, not proof.
  - Key Bridge `dpqQYMlmeJA`: search views 0 before, 0 after. All sources: 4 views (3 engaged) before, 0 after.
  - Surfside `tBEicTu6E-M`: search 4 views (2 engaged, 20 s average) before, 3 views (1 engaged, 4 s average) after. All sources: 15 views (9 engaged, about 16 s average) before, 6 views (2 engaged, about 12 s average) after. The average view did not improve.
  - Search terms that found the channel since 12-22: "engineering failures" (1 view) and "project epoch" (1 view). None of the targets ("key bridge collapse", "baltimore bridge collapse", "surfside collapse", "surfside condo collapse") appear. YouTube hides terms with very few views, so Surfside's 3 search views aren't named.
  - Reading: the new titles alone haven't made YouTube show these videos for the big event searches. Those terms are crowded, and a video that people leave after about 15 seconds is unlikely to rank. Check again around 2027-01-19 (28 days).

- **2026-12-14 (first week, small numbers, treat as hints):**
  - The AI Shorts are the channel's biggest reach so far (about 2,500 views across four), far more than any long video. News-style hooks naming a real company ("Microsoft warns", "deleted a company's database") did best.
  - Long videos hold about a third of viewers on average (31–37%, about 3–5 minutes). Gimli is the outlier at 11% (65 s average): check its retention curve for an early drop, likely in the hook.
  - Hyatt leads the long videos on views: a concrete title naming the place and "engineering mistake".
  - Not yet measured: click-through rate by title and thumbnail (read it in Studio), and whether Shorts send viewers to the full videos.
