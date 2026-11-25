# The critic loop

Every render round is reviewed by **independent critics** (fresh agents with no shared context), not by the author.
One critic's score moves ±1-2 points between rounds on an unchanged film, so use **two critics per round** and track
their mean; never chase a single ±1 swing.

## The packet (only our own material)
- 20 frames spread over the film at full resolution (the key frame of every shot, plus accents), the contact sheet of
  each shot every 4 frames, the script with word timings, `out/qa.json`.
- `references/STYLE.md` as the target. Never put third-party frames, other creators' videos or their names in a packet.

## The brief (give it unchanged every round)
You are a strict reviewer of a vertical animated Short. Find problems, don't praise. Score 1-10 for: story/timing,
characters (on model, readable at phone size), motion (smooth, never frozen, no jitter), light, world (density, made-up
words, no real brands), camera (framing, face above the caption band, geography), captions, sound. For every problem
give the shot, the frame, what is wrong and a concrete fix. Hard fails: any real brand, logo, car model, agency,
insignia, real landmark, celebrity or game-character lookalike; a face cut by the frame or covered by captions; frozen
holds. End with the five most important fixes and a line `SCORES: story=N chars=N motion=N light=N world=N camera=N
captions=N sound=N`.

## Rules learned over 24 rounds
1. Fix the critics' shared notes first; check every fix on a **test frame** before any full render.
2. Render rounds at half resolution and 16 samples; render the critic's frames at full resolution.
3. Change one approach at a time; if something fails three times, drop it (e.g. a cut-in that read as a jump cut).
4. A fix that adds cuts can lower the score: keep cuts about every 1.5-2 s.
5. After about 10 rounds the scores plateau (~7/10); stop and show the owner instead of spending renders on ±1 swings.
6. Re-run the frame checks (faces in frame, above captions, not hidden) and the loudness check on every round.
7. Assembly caches graded frames: pass a re-grade after re-rendering shots, and check frames extracted from the MP4.
