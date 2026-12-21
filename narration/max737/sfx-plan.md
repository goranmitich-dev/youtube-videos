# 737 MAX: sound-effects plan (approved 2026-12-21: all sounds)

Built in `src/max737/sfxCues.ts`. Changes from the proposal: the three new sounds cost 8 credits each (24, not 51); shot 53 uses an ink-stamp for the CAN WAIT stamp instead of the typewriter; shot 120's BREACHED? stamp got an ink-stamp; shot 103 uses only trim-stop (the wheel doesn't spin there).

Reuse the library first (ASSETS.md). Nothing is generated until the owner says yes.
Sensitivity: no crash, impact, alarm, siren or stick-shaker sounds anywhere. The two flight-end map lines (shots 4, 86, 107) and the "189 / 157 PEOPLE" cards (87, 108) stay music-only. The stick-shaker shots (73, 99) show the shake, but there is no sound for it.
Stamps use `ink-stamp` with its hit 14 frames into the file, placed in a pause. `stamp.mp3` is never used.

## A. Library sounds (0 credits)

| # | Where | Sound (library file) | Level |
|---|---|---|---|
| 1 | Shot 1–3: dawn climb-out over the sea | `wind` (quiet bed under the open) | 0.08 |
| 2 | Shot 10: pen writes PROJECT: 737 MAX | `pen` | 0.2 |
| 3 | Shot 14: the order book flips open | `pages` | 0.2 |
| 4 | Shot 16 beat: CHOSEN stamp | `ink-stamp` | 0.28 |
| 5 | Shot 20: the promise card's three lines | `flap` ×3 | 0.18 |
| 6 | Shot 21: contract page slides in | `folder` | 0.2 |
| 7 | Shot 26: nacelle slides forward and up | `servo` | 0.15 |
| 8 | Shot 31: the FIX A $$$ tag, then the FIX B chip | `coins` | 0.18 |
| 9 | Shot 32: the long name types on | `typewriter` | 0.18 |
| 10 | Shot 33 and the other trim-gauge moves (37, 39, 76) | `servo` (short) | 0.12 |
| 11 | Shot 39: version tag flips v1 → v2 | `flap` | 0.2 |
| 12 | Shot 41: the analysis page stays stamped v1 | `ink-stamp` | 0.28 |
| 13 | Shot 47: the binder's MCAS page slides out | `pages` | 0.2 |
| 14 | Shot 47 beat: APPROVED stamp | `ink-stamp` | 0.28 |
| 15 | Shot 49: the PFD message appears | `blips` (short) | 0.12 |
| 16 | Shot 53: the ticket is written | `typewriter` | 0.15 |
| 17 | Shot 56: reminder clicks (LIKE / SUBSCRIBE / bell) | `click` ×3 | 0.35 |
| 18 | Shot 60–61: wrench / parts box at Bali | `drawer` | 0.18 |
| 19 | Shot 66: two CUTOUT switches flip | `breaker` ×2 (quiet) | 0.2 |
| 20 | Shot 68: the logbook entry is written | `pen` | 0.2 |
| 21 | Shot 71: night hangar | `construction` (low, short) | 0.06 |
| 22 | Shot 88: bulletin slides out; operator dots on the map | `folder`, then `ping` | 0.2 / 0.12 |
| 23 | Shot 90: the IN WORK bar | `blips` | 0.1 |
| 24 | Shot 101 beat, 105: the CUTOUT switches flip | `breaker` | 0.2 |
| 25 | Shot 109: the report covers slide in | `folder` | 0.2 |
| 26 | Shot 110–111: countries turn red | `flap` (soft, staggered ×3) | 0.12 |
| 27 | Shot 112: desert storage rows | `wind` | 0.08 |
| 28 | Shot 116: CEO box grays | `breaker` | 0.15 |
| 29 | Shot 117: court drawing | `gavel` | 0.22 |
| 30 | Shot 117: the $2.5 billion card | `coins` | 0.18 |
| 31 | Shot 120–124: the case timeline steps | `flap` ×4 | 0.15 |
| 32 | Shot 125: taxiing back into service | N1 below, quiet (no sound if N1 is declined) | 0.06 |
| 33 | Shot 131: five $ tags | `coins` | 0.15 |
| 34 | Shot 133: DIAGNOSIS title types on | `typewriter` | 0.15 |
| 35 | Shot 135 beat: SPEC stamp | `ink-stamp` | 0.28 |
| 36 | Shot 145: the two signatures | `pen` ×2 | 0.2 |
| 37 | Shot 148: reminder clicks (like / subscribe / helps) | `click` ×3 | 0.35 |
| 38 | Shot 149: end card, dawn sea | `surf` (very low, fades out with the picture) | 0.06 |

## B. Optional new sounds (ElevenLabs, about 17 credits each)

| # | Sound | Where | Cost |
|---|---|---|---|
| N1 | Jet engines spooling up for a takeoff roll, heard from outside at a distance, no music, no voices, about 6 seconds | Shots 72 and 96 (takeoff rolls), shot 3 under the climb-out | ~17 credits |
| N2 | A mechanical trim wheel spinning with a ratcheting clack, cockpit, no music, no voices, about 4 seconds | Shots 33, 67, 92, 103 (trim wheel) | ~17 credits |
| N3 | A trim wheel straining to a stop, a heavy mechanical clunk, no music, no voices, about 2 seconds | Shot 94 and 103 beat (wheel locks) | ~17 credits |

**Cost:** A = 0 credits. B = about 51 credits (≈ $0.01). Music + SFX so far: 0 of the 2,000 cap; total spend would go from 6,062 to about 6,113 of 15,000.
