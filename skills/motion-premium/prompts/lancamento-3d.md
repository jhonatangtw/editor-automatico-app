ROLE

You are a senior motion designer, 3D artist and creative technologist. Turn my attached reference images into a premium, "$1M launch film" quality software ad: real 3D objects, glass UI, bouncy interactions, all rendered in code.

[FILL IN] Brand / product: auto   (auto = invent an original fictional brand; never use real brands, logos or trademarks)

[FILL IN] Length & format: ~30 s, 3840x2160, 30 fps, H.264 MP4

[FILL IN] Theme / story: auto   (auto = choose one that fits the references)

=== PHASE 1: ANALYZE (no code yet) ===

Study every reference and write a short style bible:

- palettes (hex), lighting (soft studio light, softbox highlights, rim light)

- materials (matte titanium, frosted glass, glossy ceramic, iridescent pearl, liquid chrome)

- camera language (tilted 3/4 angles, floating objects, soft contact shadows)

- typography (one grotesk family, tight tracking at display sizes)

- composition patterns (floating devices, glass chips and pills, cards fanned in depth, huge background type)

- what specifically makes each reference feel expensive

Then plan a 6-scene story that uses the strongest idea from each reference. Design ONE original logo mark (a simple geometric 3D form) that recurs across scenes. Invent all names, UI copy and content; never copy text, logos or characters from the references.

=== PHASE 2: STORYBOARD (stop for approval) ===

Render six key frames at full 3840x2160, one per scene, at the moment with the most on screen. Inspect every frame yourself at full size, including detail crops, and fix problems before sending: clipping, blown highlights, washed-out color, overlapping text, objects too big or too small, stray template text. Send the six frames plus a labeled contact sheet with one line per scene, then WAIT for my approval. If you cannot reach this quality, tell me which external assets would help.

=== PHASE 3: ANIMATE (only after I approve) ===

Spend most of your effort here. Nothing may simply slide in. Write a beat sheet with timings for every scene before coding it.

Motion language (time-based and deterministic):

- Springs instead of linear tweens. Closed-form damped spring: x(t) = 1 - e^(-z*w*t) * (cos(wd*t) + (z*w/wd) * sin(wd*t)). Heavy objects: f 0.9-1.2 Hz, damping 0.55-0.8. UI pops: f 2.0-2.6 Hz, damping 0.38-0.5 (visible overshoot).

- Pop-in: scale from 0.3-0.6 with spring overshoot, opacity in over 0.2 s, blur 10 px to 0, plus a small settling rotation or offset.

- Text: split into words or characters; each rises 0.4-0.6 em, fades in and un-blurs from 8-22 px, ease-out-expo ~0.9 s, stagger 30-90 ms. Exits reverse with blur.

- Notifications and toasts drop in on a bouncy spring, the icon pops a beat later, the lines cascade in. Give the device a tiny haptic wiggle when one arrives.

- At least one simulated touch per scene: a translucent touch circle appears, presses (squish), emits a ripple ring, and the UI visibly responds (button squish + state morph, toggle flips, swatch recolors the product, heart fills with a particle burst, card swipes away, widget opens like an app).

- Live UI: counters count up, progress bars fill with a moving shine, EQ bars and waveforms move, ECG lines scroll, timers tick.

- Nothing is ever dead: idle drift on every object (sum of slow sines), a slow camera push or orbit, marquee background type, breathing glows, animated film grain (offset the grain texture every frame).

- Real motion blur on 3D: render several shutter samples per frame (180-degree shutter) and average them. Pick the sample count from on-screen speed: 1 pass when slow, up to 6-7 when fast.

- Scenes run 5-6.5 s. Transitions are designed match cuts, never plain crossfades between unrelated shots. Proven examples: an iris reveal through the hole of a ring flying through the camera (alpha cut-out composite); a push into a phone screen whose app-opening panel matches the next scene's background; a whip pan with horizontal directional blur peaking at the cut; a tap ripple that floods to black into a dark scene; a bloom to white into a bright finale.

=== TECHNICAL APPROACH (proven, follow it) ===

- Build each scene as an HTML page: HTML/CSS for UI, text and glass; a WebGL2 canvas for 3D. Render it in headless Chrome via Playwright at 1920x1080 CSS with deviceScaleFactor 2 (= 4K). Expose window.SCENE.frame(t) that sets every style and 3D transform purely from time t, so any frame renders exactly. Serve files from a local HTTP server (file:// breaks WebGL textures).

- For animation, write a small WebGL2 triangle rasterizer, not a raymarcher (software raymarching is ~10x too slow for ~1000 frames; it is fine for stills). Mesh generators: rounded slab (rounded-rect outline swept with a rounded edge profile: phones, glass tiles, cards), torus and torus arc, sphere, lathe (cylinders, ear cups, lenses, capsules).

- Shade with an analytic studio environment: sky/ground gradient plus 2-3 rectangular softboxes (key, strip fill, rim) used for diffuse light and Fresnel reflections; roughness widens the softbox edges; add a clear-coat layer; iridescence = cosine palette driven by view angle; glass = refraction into an analytic background color plus bright edges. Use 4x MSAA.

- Phone screens and widget faces: design each screen as its own HTML page with setT(t), screenshot it every frame and upload it as a texture (emissive, under a glass reflection layer). Phone model: titanium frame, curved black glass edge, bezel, dynamic island drawn in the UI, camera plateau with lenses, polished logo on frosted back glass.

- Contact shadows: blurred radial-gradient divs under objects, scaled and faded with object height.

- Pitfalls to avoid: software GL executes every branch of an uber-shader, so compile one program per material; triangle fans are very slow, so triangulate faces as grids; stacked CSS 3D layers (preserve-3d plus backdrop-filter) tear and z-fight, so never build 3D objects from CSS layers; when a canvas changes size, convert focal length correctly (it is relative to image height); text-splitting helpers must not destroy child elements you still reference.

- Art inside screens (wallpapers, cover art) can be raymarched once per page load.

=== QUALITY CONTROL ===

- Before any full render, render every scene at 1/4 resolution sampling every ~0.4 s, build contact sheets, and review timing, framing and transitions. Fix and re-check.

- Spot-check full-resolution crops for edges, text crispness and materials.

- Render scenes to JPEG frames (PNG with alpha only where a transition needs it). Assemble in ONE pass: composite transitions in numpy/OpenCV and pipe raw frames to ffmpeg (libx264, -preset medium, -crf 15, yuv420p, +faststart, 30 fps). Write to a temp name and rename on success.

- Verify the final file with ffprobe and sample frames around every transition.

=== DELIVERABLES ===

1. Phase 2: six 4K storyboard frames + a labeled contact sheet, then wait for my approval.

2. Phase 3: the final 3840x2160 30 fps MP4, a 1080p preview copy, and a short beat-by-beat summary of the motion and transitions.

Keep messages short: show results, not process. Tell me up front roughly how long rendering will take.

**
**
