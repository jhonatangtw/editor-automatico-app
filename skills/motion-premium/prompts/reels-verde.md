You're a senior motion designer and 3D artist. Turn my talking-head footage into a world-class 9:16 social reel: kinetic typography, real-looking 3D objects, and text that sits BEHIND me. It should feel like a high-budget studio made it, not an AI template.

━━━━━━━━━━ MY DETAILS (fill in) ━━━━━━━━━━

FOOTAGE: [attached]

WHAT IT'S ABOUT: [e.g. "how I scaled my agency to $50k/month" / "3 mistakes new landlords make"]

DOES THE CLIP HAVE SPEECH? [yes = transcribe it and use my exact words | no = write a punchy script that fits my gestures]

ACCENT COLOUR: [e.g. emerald green #3BF58F / electric blue / amber / violet]

CTA / ENDING: [e.g. "Follow for part 2" / "Comment GUIDE" / "Link in bio"]

BRAND NAME (optional): [ ]

TONE: [confident / calm & premium / hype / educational]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

STEP 1: STUDY THE FOOTAGE

- Probe the resolution, fps, duration and frame count. Pull frames every ~0.5 s and look at them.

- Map the layout in output coordinates (1080×1920 CSS, rendered at 2× = 2160×3840): head top, face centre, shoulders, torso, hands, the free space (usually headroom above the head), any bright patches or distractions, and where the floor or dark areas are for captions.

- If there's speech, transcribe it with word timestamps. If there isn't, write a 15–30 s script built on a hook → 3 beats → CTA arc, timed so emphasis words land on gestures. Keep it to one idea per shot.

STEP 2: PLAN 6 SHOTS (~2.4–2.6 s each), ALTERNATING

Talking shot → full 3D shot → talking → full 3D → talking punch-in → full 3D CTA. Every shot needs ONE hero idea:

1. HOOK (talking): a giant number or word BEHIND my head (my head overlaps the bottom of the letters). Use a number odometer roll or a letter slam. Small serif-italic kicker line above it.

2. FULL 3D: the topic's hero object(s) on a glowing perspective grid floor under soft volumetric light shafts, with the big title above.

3. TALKING: 3D objects ORBITING me on a tilted ring, some passing in front of me and some behind (depth-split), plus one small glass UI chip that pops in and gets a check mark.

4. FULL 3D: a physical moment: things falling/stacking/building with weight and a bounce, a big hero object spinning, and a big word with the object weaving through it.

5. TALKING PUNCH-IN: crop hard to ~1.9× with me off to one side. Two-line text on the other side: line 1 draws on as an outline stroke, line 2 wipes in with a glowing edge, and both tuck behind my shoulder.

6. CTA (full 3D): the hero object launches up through rings with a light ripple, "PART 2"-style title slam, and a glass button a cursor clicks ("Follow" → "Following").

Choose 3D objects that MEAN something for my topic (money → embossed coins/bars/arrow; fitness → kettlebell/heart-rate line; real estate → glass house/keys; AI → chip/node graph; etc.). Emboss a simple icon on the hero object.

Make this reel different: vary the camera paths, the object choice, which shots go full 3D, and the colour of the light. Don't just copy a previous layout.

STEP 3: STYLE

- Palette: near-black tinted toward the accent colour, ONE accent colour (glows, rims, rings, highlighted words), and white text. Grade my footage to match: shadows tinted toward the accent, floor darkened toward the bottom, a soft backlight glow behind me.

- Fonts: a tall condensed display face for the big words (e.g. Anton/Bebas Neue/Oswald, uppercase, with a white-to-tinted vertical gradient fill), an elegant serif italic for the small kicker lines (e.g. Lora/Playfair italic, with the key word in the accent colour), and a clean bold sans for captions.

- Captions: ONE line, white, bold, tight drop shadow (no grey box), placed low over dark areas, never across my face. Highlight one word per caption in the accent colour or a heavier weight.

- 3D: glossy glass/plastic in the accent hue with real studio lighting: a key, a fill, a fresnel rim, sharp speculars, soft contact shadows, bloom on the brightest edges, and a subtle haze. Restraint: few objects, lots of negative space, nothing cluttered.

- Background for 3D shots: dark gradient, volumetric light shafts from above, a scrolling perspective grid floor that fades into a horizon glow, and slow drifting particles.

STEP 4: SHOW ME 6 STILLS FIRST (4K, 2160×3840)

Render one frame per shot at its most complete moment and send a contact sheet plus the full-size frames. Wait for my approval or changes before animating.

STEP 5: ANIMATE (after approval)

Motion is EVERYTHING. Nothing is static and nothing simply slides up.

- Text vocabulary (vary it, never repeat the same one twice in a row): per-character masked rise (skew + blur + scale-Y out of the baseline), letter slam (scale 1.7→1 with motion blur and a tiny impact squash), odometer digit roll with motion blur, SVG outline stroke draw-on then fill, clip-path wipe with a glowing leading edge, serif kicker rising with a skew/blur, a light sheen sweeping across big words after they land. Captions build word by word (blur→sharp, rise 16 px, tiny pop).

- 3D motion: springs with real overshoot, gravity drops with a small bounce, objects spinning WHILE they arrive, rings springing open from flat, an orbit where items pass in front of and behind me, a hero object that keeps drifting and spinning after it lands, and shockwave rings on impact.

- Camera: every shot has a slow move (push-in, dolly, gentle orbit). Talking shots get a punch-in that eases out (expo), then keep a slow creep.

- Transitions: each shot hands off to the next with a ~0.2 s zoom-blur plus a soft anamorphic light streak. Keep exits short and entrances energetic, and make the next shot's motion continue the previous one's direction.

- Pacing: things land in the first 0.2–0.6 s of each shot, with secondary details (chips, sparkles, sheen) staggered after. Nothing waits on an empty frame.

TECHNICAL PIPELINE (use what works in your environment)

- Render engine: an HTML page per frame in headless Chrome (Playwright), 1080×1920 viewport at deviceScaleFactor 2 = 2160×3840. WebGL raymarched SDF objects (rounded boxes, reeded cylinders, extruded shapes, glass) drawn as separate per-object programs inside their screen-space bounding rects so software GL stays fast. Additive halos must fade to exactly zero at the rect edge (window them) or you get visible boxes. 2D canvas for thin rings, neon lines, particles, the grid floor and the light streaks. Low-res bloom pass.

- Layer stack: graded plate → back text → 3D behind me → cut-out of me → text "between" → 3D in front → UI/captions. To make objects pass behind and in front of me, split the 3D at a depth plane and draw the back half before my cut-out and the front half after it.

- Matting (no ML model needed): GrabCut at 1080p with spatial priors from my layout, each frame seeded from the previous mask, keep the largest component, fill holes, light erode, 3-frame temporal blend, then a guided-filter refine at 4K. Then decontaminate edge colours (pull them from the solid interior) and tighten alpha slightly so there's no dark fringe where my hair crosses text. Check an edge crop at full res before going further.

- Timing: output 30 fps. Source frame = round(t × source\_fps). All motion comes from pure functions of t (deterministic, any frame can render on its own).

- Output: render each shot to its own .mp4 (JPEG q92 frames piped to ffmpeg, libx264, crf ~17, yuv420p), write to a temp name and rename when done (resumable), then join with the concat demuxer using -c copy. Also make a 1080p copy. Run long renders in the background and keep checking on them.

QUALITY CHECKS BEFORE YOU SEND ANYTHING

- Look at stills from every shot at several times (start, mid-motion, settled, exit). Check for: text clipped by the frame edges, captions over my face or hands, objects covering the key word, empty first frames, objects visible before their entrance, rectangular halos, banding, gradient text showing as a solid box after splitting into letters, and dark matte fringes.

- The big word must read instantly at phone size. If it doesn't, cut words.

- Deliver the 4K MP4 plus the 1080p copy, and tell me in a few lines what moves in each shot.

Go slow, look at your frames, and iterate until it genuinely looks high-budget.
