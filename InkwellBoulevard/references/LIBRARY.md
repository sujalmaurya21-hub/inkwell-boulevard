# Using and extending the library

- **What's in it:** `library/CATALOG.md`: 56 characters + 3 extras — 52 library characters in 7 groups
  (street, beach/gym, city, law with generic uniforms, swamp/marina, rich/party, crowd) plus the core cast (Ray, Nova,
  the Clerk, the Cop; `library/core/`, built from `code/engine/char.py`) and extra1-3 — 6 animals, 20 sets plus the 6 film sets, each set in day / golden /
  night with 3 tested cameras. Pictures: `library/contact_cast.jpg`, `library/contact_sets.jpg`, `library/sheets/`.
- **Proofs:** `library/proofs/lineup_01..11_day.jpg`: every character and animal next to the two leads, Ray and Nova.
- **A character is data:** one JSON in `library/cast/` (body, skin, face, hair, outfit, hat, worn parts, walk style,
  default expression, signature prop, tags). Its textures (`library/_gen/<id>/`) are generated from the JSON by
  `code/tools/libgen.py`, so editing a colour is: edit the JSON → re-run libgen → re-render its sheet.
- **Rules for new characters** (from the critics): a silhouette that breaks the circle (hat, hair, body or prop); one
  eye design for all; pastel or mid-value clothes (never near-black); a signature prop held in a visible hand; no
  stereotypes; no lookalikes of real people or game characters; spread skin tones across all roles.
- **Checks:** `code/engine/lib_check.py` over a 2 s walk: no limb through the body, no floating or buried hand, every
  visible part outlined, no hair through a hat. Must be clean before a character is used.
- **Sets:** one module each in `code/engine/sets/` with `SUN`, `MAIN`, `SPOTS`, `CAMS` and `build(sc, time)`;
  authoring rules in `library/SET_GUIDE.md`. Night must be darker than day and lit by practicals; 15-40 props per
  framing; made-up words only (search every new name first).
