# Inkwell Boulevard — style guide

The look in one line: **drawn ink characters living in a fully rendered, sunny 3D city.** Flat, cartoon people; a
detailed, lit, real-feeling world around them. Everything below is what we tested and kept.

## Characters
- **Head:** a slightly wide disc (about 1.15 wide for 1 high), white or a desaturated skin tone, matte, with a deep-plum
  ink outline. No neck: the head sits into the body.
- **Body:** a cel-shaded bean, one flat colour plus a printed front (shirt details, prints). **Limbs:** plain plum lines.
  **Hands:** plum dots. Shoes are small two-tone beans.
- **Face:** one eye design for everyone — small dark ovals with one catch-light. Thick brows that do the acting. Mouths
  open to teeth. No extra eye whites for some skin tones only; one design for all.
- **Hair and hats** are simple solid shapes with the same outline; hair never covers the face in any view (top and back
  only, a narrow band under caps). Hats can be oversized for comedy.
- **Silhouette first:** every character must be recognisable as a black shape at thumbnail size: a hat, hair shape,
  body shape or prop that breaks the circle.
- **Signature prop:** each character carries one thing that tells you who they are, held in a visible hand.
- **Colour:** pastel and mid-value clothes. Never near-black clothes or hair: they swallow the ink line.
- **Representation:** spread ages, bodies, skin tones and genders across all kinds of roles; no stereotype shortcuts.

## Motion
- **Nothing ever freezes.** Breathing, weight shifts, small head moves and blinks run under every pose.
- **Walks** have character: stride, swagger, bob and lean per person. Turn along smooth curves, never on the spot.
- **Accents** land on words: a head snap, eyes going wide, a jolt — eased in 5-9 frames with a small overshoot.
- **Smooth, not smeared:** motion blur shutter about 0.22; no motion that flips direction every frame (it aliases).
- Physics when things fall (bottles, bills): real rigid bodies, baked once per shot.

## Light
- A **camera-relative rig** on the cast: a warm key from camera-left above, a soft cool fill from camera-right, a rim
  from behind. The set keeps its own sun, sky and practical lights.
- **Day:** bright sun, blue sky with puffy clouds. **Golden:** a low warm sun, long shadows, warm rim. **Night:** a
  small crisp moon, dark sky, the scene lit by practicals (neon, windows, lamps, pools); night is clearly darker than
  day and nothing clips to white.
- Heads take a little of the scene's hue, so characters never look like stickers.

## World
- A sunny, pastel, coastal city: art-deco hotels, palms, beaches, marinas, swamps, motels, 80s-style pastel cars.
- **Dense:** 15-40 props in every framing; fill the lower third with things that belong there; no bare floors or empty
  skies filling the frame.
- **Made-up words only** on every sign, label and plate. No real brands, logos, car models, agencies, insignia or
  landmarks drawn faithfully. Check every new name with a web search before using it.
- Materials are painted-real (textures with variation), not plastic.

## Camera (vertical 9:16)
- Three framings per set: **wide** (the place; the hero's head ≥ 5 % of frame height), **medium** (knees up; head
  11-15 %), **close** (chest up; head 25-30 %).
- **The camera never rests:** a slow push-in plus a slight sway or orbit on every hold.
- **Cut** on the words, about every 1.5-2 s; short dissolves (8 frames) between beats, hard cuts for jokes and shocks.
- The face always sits **above the caption band** (the bottom 30 % of the frame) and is never cut by the frame.
- Keep geography readable: screen direction stays consistent across cuts; establish the place before tight shots.

## Captions
- 1-2 words per card, exactly as spoken (case and punctuation kept).
- White heavy geometric sans (Montserrat ExtraBold, OFL) with a dark stroke and soft shadow, centred at 70 % of the
  frame height; each card switches on its word's onset; no pop or bounce animation.

## Sound
- Voice-over first; music and effects ducked under it. Master to **-14 LUFS integrated (±0.5), true peak <= -1 dBTP** (`assemble.py` does it on any voice-over).
- The voice is timed so the first word starts on frame 0 and every cut and accent sits on a word.

## Story formula
- A one-line premise said straight ("In this city, you can…"), three quick escalating examples, a twist, a punchline
  on the last word. 20-40 seconds.
