Make a premium 4K (3840×2160), 30 fps SaaS launch video. It should look like it came from a big, well-funded design team.

=== FILL THIS IN ===

PRODUCT NAME: [e.g. BlueBud]

ONE-LINE DESCRIPTION: [what it does, e.g. "your AI teammate in the cloud"]

BRAND COLOUR: [e.g. light sky blue #5EC4FF] (use it as a glowing accent; nearly everything else should be neutral)

BACKGROUND: [dark (deep navy / near-black) OR light (soft white / pale tint)]

HERO SYMBOL: [the 3D object that represents the brand, e.g. a glossy cloud, a leaf, a droplet, a gem, a spark]

HERO ENVIRONMENT: [the big shape the hero sits on or over, e.g. a sea of clouds, rolling dunes, ocean waves, mountain ridges]

THREE FEATURES, each with a 3D object (or write "you choose"):

  1. [feature, e.g. "Syncs everything"] → [object, e.g. glass file tiles floating up to the hero]

  2. [feature, e.g. "Automates the busywork"] → [object, e.g. an iridescent glass knot]

  3. [feature, e.g. "Secure by default"] → [object, e.g. a glass-and-chrome padlock]

TAGLINE: [e.g. "Your work, lighter."]

CALL TO ACTION + WEBSITE: [e.g. "Start free" + yourapp.com]

UI ICONS: [list the icons for chips and buttons, or say "match the features"]

===================

Reference images are attached (optional). Study them for mood, then design something original. Don't copy any layout.

LOOK

- Every 3D object must look physically real. Lit glass, gloss or chrome with soft studio reflections, a rim light, a little glow inside, and contact shading in the creases. Never flat icons.

- Give the hero symbol a little character. If it's made of rounded lobes (a cloud, say), keep each lobe clearly defined with tight creases, not one blobby lump.

- Make the hero environment a large dark glass surface with a fine, regular dot texture and glowing edges, rising from the bottom of the frame. Reflections should appear only along its edges, so the faces stay clean.

- Use lighting to add atmosphere: soft light shafts from above, drifting dust with a few out-of-focus specks, faint background wave lines, light film grain and a vignette.

- Type: a large display sans for headlines, with a silver gradient and the brand colour on the key word. A crisp sans for UI labels. A wordmark made of a light weight plus a bold weight in the brand colour, plus a coloured dot.

- Keep it minimal. In each feature scene, the object is centred and is the hero, with a one-line headline above it and at most two small glass chips. No paragraphs.

STORYBOARD (about 43 s, six scenes)

1. Wake up: light particles stream inward. The hero symbol assembles piece by piece, each piece popping in with a spring bounce, then flashes with a shockwave. A neon line draws itself in, orbit rings spring into place, a few stats count up, and the camera pushes into the symbol.

2. Hero: the environment rises from below and keeps moving gently. The product name assembles letter by letter out of a blur. Light arcs draw between points on the environment. Feature chips pop in and float. A cursor clicks the main button.

3–5. One scene per feature. Each object enters with real physics (dropping, springing, swinging or unfolding) and keeps a slow idle motion. Then one interaction, driven by the cursor, proves the feature, for example uploads flowing up, a counter ticking, or a lock snapping shut with a ripple across a background pattern.

6. Outro: the environment rises like a horizon, the hero symbol rises above it, the wordmark assembles and its dot bounces in last, then the buttons pop in. The cursor clicks the call to action and everything fades to black.

MOTION RULES

- Something is always moving, but nothing feels busy. Use eased or spring curves only, never linear motion.

- Text glides up out of a blur with a staggered start, letter by letter for titles and word by word for lines.

- Widgets spring in with a slight overshoot, then float gently. Numbers count up when something happens.

- The camera is always slowly drifting or orbiting, so everything shows real depth.

- The cursor moves along curved, eased paths. The interface reacts with hover glows, button presses, ripples and changes of state.

- Scene changes: the camera pushes forward and blurs out, a soft horizontal light streak in the brand colour flares at the cut, and the next scene resolves out of it. Every scene should hand off to the next.

MAKE IT YOUR OWN

Don't just follow a template. For each feature scene, invent one signature detail that isn't listed here. Examples: light travelling through a glass object, a pattern that rippples outward from an impact, parts that rearrange themselves, a material that shifts colour as it turns. Choose your own camera angles and composition for each scene too.

PROCESS

1. Break down any references and write the storyboard.

2. Render six full-resolution 4K style frames, one per scene, and STOP for my approval before animating.

3. After approval, animate. Before the full render, check full-size frames at the busiest moments and at every cut.

4. Render each scene to its own video file, join them losslessly, then deliver the 4K master plus a 1080p preview.

TECHNICAL NOTES (for rendering with code)

- Ray-trace the 3D objects in WebGL, layered under HTML/CSS for the glass UI and type, and capture frames with a headless browser.

- With software rendering, give each object type its own small shader program, drawn only over that object's on-screen area, and combine them with depth testing.

- For shapes built from many blended spheres, bound each sphere separately, so the march starts right at the surface.

- Anti-alias fine surface dots by pixel footprint (distance × pixel angle), not by screen-space derivatives. Derivatives turn noisy and the dots smear to grey.

- Draw thin rings as depth-aware projected curves with flat ends.

- Build the transition streak from soft elliptical gradients, not rectangles. Don't use a CSS brightness filter during transitions, because it shifts highlight colours.

- Run the bloom blur on small downscaled canvases.
