# Visual style guide: Ariane 5 Flight 501

Same channel look as the earlier videos: low-poly 3D with flat toon shading and dark outlines, 2D overlays on top, parchment callout labels, black monospace data box, navy grid cards, subtle vignette. This one is a **software post-mortem**: the rocket, the launch site and the debris carry the drama; code, number boxes and the timeline carry the explanation.

## Tone
- Nobody was hurt. Dry humor about the engineering, the reused code, the skipped test and the paperwork is fine throughout.
- The explosion is shown in full in 3D (a cloud of debris over the coast), but stylized: toon smoke puffs and fragments, no realistic fireball.

## Palette
- Shared: navy `#0b1329`, parchment `#dcd3b8`, ink `#1a1a1a`, red `#c0392b`, orange `#d97706`, gold `#d4a23a`.
- Ariane 5-specific:
  - **Rocket:** white body `#eef1f4` with light-gray panels `#c9d0d8`; the two solid boosters white with a dark band; nozzles dark gray `#3a3f47`; a small ESA-style blue `#1f4f9c` stripe (generic, no logos).
  - **Kourou:** tropical green jungle `#2f6b3a` / `#4f8a4a`, red-brown laterite earth `#9a4f2c`, the Atlantic coast teal `#2a7f8f`, hazy blue sky `#a9cde6`; humid morning light.
  - **Exhaust and smoke:** cream-white plumes `#f3ecdc`, booster flame orange-yellow `#ffb43a`.
  - **Software and data:** a terminal look for code: near-black `#0f1419` panel, green monospace `#7ee787` for normal values, amber `#e3b341` for warnings, red `#ff5f56` for OPERAND ERROR.
  - **Number boxes:** the 64-bit box a wide gold `#d4a23a` container, the 16-bit box a narrow one; the overflowing value spills out in red.
  - **Two SRI boxes:** gray avionics boxes, status LEDs green → red; "ACTIVE" and "BACKUP" tags.

## Shots (rough mix)
- ~35% 3D: Ariane 5 on the pad at Kourou (jungle, coast, launch tower); liftoff with booster plumes; a chase camera on the climb; the pitch-over sideways with nozzles swinging; break-up and the debris cloud over the coast; the debris field over swamp and savanna; Ariane 4 on its pad for comparison; the rocket on the pad at sunrise for the end card.
- ~35% 2D explainers: the 64-bit vs. 16-bit box with 32,767 as the limit; the seven variables (four protected with a check mark, three not); the 80% workload bar; BH as a sideways-speed needle that grows past the limit; Ariane 4 vs. Ariane 5 flight-path curves; the inertial reference box diagram (gyroscopes, accelerometers, small computer → flight computer → nozzles); the two identical boxes failing a twentieth of a second apart; the diagnostic message read as flight data (an error report turning into a wrong arrow); the alignment function timeline (40 s into flight, 45-minute restart, "used once, 1989").
- ~15% documents: a parchment-style requirements sheet with no Ariane 5 trajectory on it; the 1992 test-plan change (real boxes crossed out, "COMPUTER MODEL" stamped); the inquiry report cover (plain text, no real logos) with the July 19, 1996 date; the 14 recommendations with R1 highlighted; the five-symptom diagnosis cards.
- ~15% aftermath: Flight 502 (1997), a counter running to 117 flights, the James Webb launch (Christmas 2021), the four Cluster satellites flying in formation (2000), archival photos where they help.

## Key visuals to build once and reuse
- `Ariane5` (3D): low-poly rocket with core stage, two boosters, swiveling nozzles (prop for deflection angle), exhaust plumes; break-up into a few large pieces plus fragments.
- `LaunchPad` (3D): Kourou pad with tower, jungle ring and the coastline.
- `NumberBox`: the 64-bit / 16-bit containers with a counter and the overflow spill.
- `SriBox`: the inertial reference box (two instances, active and backup) with LEDs and a status line.
- `Terminal`: the code panel for OPERAND ERROR and the diagnostic message.
- `FlightClock`: a monospace T+ timer for the 37-second chapter (H0 + 00:00 → 00:39), top-left.
- `Stamp`, `DataBox`, `Label`, `ChapterCard`, `ArchivePhoto`: reuse from the earlier videos.
- `LikeSubscribe`: reuse for both reminders.

## On-screen text
- American spelling. Digits on screen ("32,767", "16-BIT", "64-BIT", "80%", "T+37 S", "~4 KM / 2.5 MI", "$370M"), words in narration.
- A date and place tag top-left in the launch chapter: "KOUROU, FRENCH GUIANA · JUNE 4, 1996".
- Cost shown as "~$370 MILLION (ROCKET + PAYLOAD, OFTEN-QUOTED ESTIMATE)" once, small print on the second line.
- Captions on, bottom-center; labels and data boxes stay in the top two-thirds.

## Sound (to propose to the owner before generating)
- Jungle morning ambience at the pad, countdown room murmur, engine ignition and booster roar (distant), a computer error beep for each SRI shutdown (two, a twentieth of a second apart), the airframe groan, the self-destruct crack and a low rumble, debris falling into swamp water, a rubber stamp thump, paper sliding for the report.
- Music: Kevin MacLeod, "Echoes of Time v2", same levels as before, looped at 276.4 s.

## Real photos
- Commons and ESA where licenses allow: Ariane 5 on the pad and at liftoff (other flights, labeled as such), the Guiana Space Centre, an Ariane 4, the James Webb launch (NASA, public domain), Cluster II satellites, Jacques-Louis Lions. Check licenses and credit every one; never present a photo of another flight as Flight 501.
