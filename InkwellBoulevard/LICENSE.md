# Licences in this kit: a one-page map

This kit has four kinds of parts, and each part has its own licence. They are kept in separate folders on purpose.

| Folder | Licence | Why |
|---|---|---|
| `code/` (engine, sets, pipeline tools, voice tools, example shot files) | **GPL-3.0-or-later** (full text: `code/COPYING`) | These scripts run inside Blender and call its Python API. Blender's licence FAQ says such scripts must be GPL when they are shared or sold. So you get the full source and every GPL right, including changing it and passing it on. |
| `library/`, `assets/faces/`, `assets/tex/`, `SKILL.md`, `references/`, `examples/` (text, images, video; the one script there, `make_voice.ps1`, is GPL) | **Library licence** by Mr Miro (`library/LICENSE-LIBRARY.md`) | This is our own creative work, kept as data the code reads (JSON, images, Markdown), with no code in it. You may use it in your own videos, monetised ones included, but you may not resell, share or publish the library itself. |
| Root files: `install.ps1`; `examples/ex03_hold_hands/make_voice.ps1` | **GPL-3.0-or-later** (SPDX header at the top of each file; full text: `code/COPYING`) | The installer and the voice script are code, so they are under the same licence as `code/`. |
| Root files: `README.md`, `INSTALL.md`, `CLAUDE.md` | **Library licence** (`library/LICENSE-LIBRARY.md`) | Our own documentation, like `SKILL.md` and `references/`. |
| Root files: `requirements.txt`, `.env.example`, `LICENSE.md`, `THIRD_PARTY_NOTICES.md` | Information (no licence needed) | A list of package versions, an empty settings template and the licence notices themselves. |
| `assets/cc0/` (Poly Haven models and textures) | **CC0 1.0** (public domain) | Third-party assets from polyhaven.com, listed one by one with their source links in `assets/cc0/LICENSES.md`. |
| `assets/fonts/` (Bungee, Montserrat, Pacifico) | **SIL Open Font License 1.1** (texts next to the fonts) | The OFL allows redistribution and use in videos; the fonts can't be sold on their own. |
| `tools/blender/` (empty in the zip) | **Blender's own licence** (GPL) | Blender is never inside this kit. The installer downloads the official Blender 5.2.4 from download.blender.org, checks its SHA-256 against blender.org's published checksum, and unpacks it here. You get Blender from blender.org under Blender's licence. |
| Python packages, ffmpeg | Their own licences (listed in `THIRD_PARTY_NOTICES.md`) | Not bundled. `install.ps1` installs the pinned versions from `requirements.txt` into a local venv and installs ffmpeg with winget. |
| Text-to-speech service | The service's own terms | Not included. You bring your own account and API key (see `.env.example`). |

## What you make is yours
What you create with Blender and this kit (renders, videos, `.blend` files, your own scripts and data) is yours. Blender's FAQ says
so for Blender's output, and the library licence lets you use the characters and sets in your own videos.

## How we read Blender's FAQ (not legal advice)
This map is how we read Blender's licence FAQ, not legal advice. If in doubt, read the sources:
- Blender licence: https://www.blender.org/about/license/
- Blender FAQ (the page this map is based on): https://www.blender.org/support/faq/
- GNU GPL v3: https://www.gnu.org/licenses/gpl-3.0.html
- SIL Open Font License 1.1: https://openfontlicense.org
- CC0 1.0: https://creativecommons.org/publicdomain/zero/1.0/

Copyright (C) 2026 Mr Miro.
