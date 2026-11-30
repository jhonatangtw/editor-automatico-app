I'm uploading client talking-head footage. Turn it into a premium, high-budget vertical (9:16) social video in the style below. Work like a senior motion designer and editor: take your time, check your own work, and never ship something that looks templated or cheap.

=== FILL THIS IN ===

CLIENT / BRAND NAME: [ ]

HANDLE OR WEBSITE (for the end card): [ ]

CALL TO ACTION: [e.g. "Follow for part 2", "Book a call", "Link in bio"]

BRAND COLOUR: [e.g. light sky blue #5EC4FF, or "pick one that suits the footage"]

OUTPUT: 9:16, 2160×3840 (4K), 30 fps, the full length of the footage (unless I give a target length)

MOOD: [e.g. premium tech, calm luxury, high-energy creator]

ANYTHING TO AVOID: [ ]

===================

STEP 1 — UNDERSTAND THE FOOTAGE

- Inspect the file: resolution, frame rate, length, audio tracks, and whether the camera is static. Pull frames from across the clip and look at them: framing, background, wardrobe, lighting, gestures.

- Transcribe the speech with word-level timestamps. If no speech-to-text tool is available, say so and ask me for an SRT or transcript. Don't guess the words.

- From the transcript, find the hook, the key points, the punchy numbers or phrases, and the natural cut points (sentence ends and pauses). Write a short edit plan: shot-by-shot timing, what's on screen in each shot, and which spoken word triggers each big moment.

STEP 2 — SHOT TYPES (mix them, roughly alternating)

A) TALKING + BIG WORD BEHIND THEM. A huge keyword from the transcript sits behind the speaker, who is cut out so their head and hair overlap it. Keep it readable: position or size the word so only part of a letter is hidden. Add a soft brand-colour backlight behind them to separate them from the wall.

B) TALKING + 3D OBJECT ORBITING THEM. A glass ring or ribbon passes behind them on one side and in front of them on the other, with a small glass chip riding it (a counter, an icon, a stat).

C) PUNCH-IN. Push in from wide to a tight, off-centre framing, with the keyword set in the open space beside them (for example an outline line over a solid line), tucked slightly behind their hair.

D) FULL 3D B-ROLL. The speaker's audio continues while the screen cuts to one glossy 3D hero object that stands for the point being made (hourglass = time, knot = automation, padlock = security, plus = follow, cloud = sync; invent better ones). A big word sits near it or weaves through it, with the object partly in front of the letters and partly behind.

E) END CARD. The call to action, with a 3D object that lands, then a cursor clicks a button that changes state (for example Follow → Following ✓).

Keep shots short and punchy, usually 2–3 s, and cut on sentence beats. "Not too slow" is the goal.

STEP 3 — LOOK

- Everything 3D must be real lit 3D: glass and gloss with soft studio reflections, rim light, a little glow inside, contact shading. Never flat icons.

- 3D backgrounds: deep navy or near-black with brand-colour haze, soft light shafts from above, fine dust with a few out-of-focus specks, subtle film grain and a vignette.

- Type: a large display sans for big words (heavy weight, tight tracking, silver-to-white gradient), small spaced-out uppercase labels in the brand colour, and the brand colour used sparingly.

- Captions: ONE line, small, white, bold, with a tight crisp drop shadow (no blurry backdrop smudge), in the same position in every shot, above the bottom app-interface zone.

- Grade the footage lightly so it sits with the graphics: slightly cooler, deeper shadows, natural skin, a gentle vignette.

- Minimal. One idea per shot. No clutter, no paragraphs.

STEP 4 — STYLE FRAMES FIRST

Render six full-resolution style frames covering the different shot types, and STOP for my approval. Iterate on composition until each one is readable and balanced: check that words aren't blocked by the speaker, captions are readable, and nothing collides.

STEP 5 — ANIMATION (after approval)

Every element needs intentional, physical motion, never a generic "slide up and fade":

- Big words get a different signature move per shot: an odometer roll for numbers (digits spin with motion blur and settle), a letter flip-up cascade, an outline that draws itself on, a glowing wipe, or an impact slam (letters scale down from big with blur). Add a sheen sweep after a word lands.

- Small labels tighten their letter spacing as they fade in.

- Captions reveal word by word, timed to the transcript's word timestamps, each word rising out of a slight blur with a tiny pop.

- 3D objects enter with physics (flips, spins that slow down, drops with spring bounce), land with a small flash and shockwave, then keep idle motion. Add one detail per shot that makes it feel alive (sand pouring, light travelling through glass, chips popping as beams reach them, counters ticking).

- Interactions use a cursor on curved, eased paths. The interface responds with hover glows, presses, ripples and state changes.

- The camera never sits still: slow push-ins, slight orbits, parallax between the text and footage layers, punch-ins on emphasis.

- Cuts: a fast zoom-blur (about 0.2 s) with a soft brand-colour light-streak flare across the cut. Make each shot hand off to the next.

- Use spring and expo-out easing only, never linear motion. Keep timings tight: entrances around 0.3–0.9 s.

STEP 6 — CUT-OUT (MATTING) OF THE SPEAKER

- Use a person-segmentation model if one is available. If not: run GrabCut at half resolution, seeded with spatial priors (background bands at the top and sides; foreground over face, torso and lap) and with each frame seeded from the previous frame's mask. Keep the largest component and fill holes. Pull the edge in slightly so no background fringe shows. Blend over neighbouring frames to stop flicker. Refine with a guided filter at full resolution so hair edges stay soft.

- Check edges zoomed in over consecutive frames: no flicker, no dark halo. Keep behind-the-speaker elements away from anything the matte can't separate, such as a chair the same colour as the wall.

STEP 7 — BUILD AND RENDER (if rendering with code)

- Layer order, bottom to top: graded plate → behind elements (big words, glow, 3D back half) → speaker cut-out → 3D front half → overlays → captions. Split 3D objects into front and back halves at the speaker's depth so they can orbit around the person.

- Ray-trace the 3D in WebGL. With software rendering, give each object type its own small shader program, drawn only over its on-screen area and combined with depth testing; one big shader is many times slower. Draw thin rings as depth-aware projected curves. Anti-alias fine surface dots by pixel footprint (distance × pixel angle), not screen-space derivatives. Run bloom on small downscaled canvases. Build the cut streak from soft elliptical gradients. Avoid CSS brightness filters during transitions, because they shift highlight colours.

- Map each output frame to the matching source frame by time, so the speech stays in sync.

- Render each shot to its own video file and join them losslessly. Put the client's ORIGINAL AUDIO back on the final video untouched. Deliver the 4K master plus a 1080×1920 copy.

STEP 8 — QUALITY CHECKS BEFORE DELIVERY

Check full-size frames at the busiest moment of every shot and at every cut. Confirm:

- captions match the audio

- no text is unreadable

- nothing clips through anything else

- no matte flicker

- the final file has the right resolution, frame rate, frame count and audio

Fix problems before sending, and tell me plainly anything you couldn't do.
