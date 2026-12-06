# Visual style guide: Gimli Glider (Air Canada Flight 143)

Same channel look as the Vasa video (`narration/vasa/style-guide.md`): low-poly 3D with flat toon shading and dark outlines, 2D overlays on top, parchment labels, black monospace data box, navy grid cards, subtle vignette. Only the subject-specific parts change.

## Palette
- Shared: navy `#0b1329`, parchment `#dcd3b8`, ink `#1a1a1a`, red `#8b0000` / `#c0392b`, orange `#d97706`, gold `#d4a23a`.
- Gimli-specific:
  - **Sky:** high-altitude deep blue fading to pale at the horizon; evening light (the emergency was just after 8 p.m. CDT in July), so warm sunset tones near the ground for the landing.
  - **Aircraft:** 1983 Air Canada-style livery *suggested, not copied*: white fuselage, red tail, gray belly. No airline logo or wordmark.
  - **Prairie and Lake Winnipeg:** flat green-gold farmland, blue-gray lake.
  - **Instruments:** black panels, amber/green CRT glow for the EICAS screens, red for warnings.
  - **Units:** kilograms in **teal** `#2a9d8f`, pounds in **orange** `#d97706`, so the mix-up is visible as color on every number card.

## Shots (rough mix)
- ~45% 3D exteriors: the 767 at cruise, the dark cockpit from outside, the ram air turbine dropping, the glide over the prairie, the forward slip, the touchdown and sparks, the stop near the crowd.
- ~25% 2D math and diagrams: the drip stick, the fuel calculation as a worked sum (units in color), the bar of fuel needed vs fuel on board, the glide ratio triangle (5,000 ft per 10 nm), the fuel quantity system with two channels.
- ~15% 3D "inside": cockpit panels going dark, the backup instruments, the fuel gauges blank, the circuit breaker with its tag.
- ~15% 2D maps and cards: Canada map with Montreal → Ottawa → Edmonton, Red Lake, Winnipeg vs Gimli glide circle; date box; chapter cards; inquiry quote cards; end card.

## Key visuals to build once and reuse
- `Jet767`: low-poly 767-200 (two engines, low wing, T-less conventional tail), toon materials, gear up/down states, nose gear collapse, RAT, engine spool-down (fan stops).
- `Cockpit`: simplified panel with six EICAS/EFIS screens that can go dark, three fuel gauges (blank), standby instruments.
- `FuelSum`: animated worked calculation; each number arrives on its word, units colored; the wrong unit gets a red ellipse later.
- `FuelBar`: needed 22,300 kg vs on board ~10,100 kg.
- `GlideMap`: map with a shrinking glide range circle, Winnipeg outside it, Gimli inside.
- `Runway`: Gimli's old runway with the drag strip, guardrail, cars, campers and people at the far end.

## On-screen text
- American spelling. Digits on screen ("7,682 L", "× 1.77", "22,300 kg"), words in narration.
- Data box (top-left) during the flight: altitude, fuel on board, engines running (2 → 1 → 0), time since fuel ran out.
- Captions on, bottom-center, as in Vasa.

## Sound (to propose to the owner before generating)
- Cabin hum and jet engine at cruise; EICAS chime; engine spool-down; the "all engines out" bong (a synthesized tone, not a recording); wind over a silent airframe; RAT whine; gear thunk; tire bursts; metal scraping on concrete; crowd and car engines at the drag strip; evacuation slides.
- Music: Kevin MacLeod, "Echoes of Time v2", same levels as Vasa, unless the owner picks another track.

## Archival photos
- Look for public-domain or CC-licensed photos of C-GAUN on Commons (the aircraft at Gimli after the landing, the aircraft in later service, the Gimli runway today, the 767 cockpit). Check licenses and credit every one (playbook §9).
