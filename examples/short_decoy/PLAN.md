# Short Decoy — Shot Plan (anchored to `examples/short_decoy/words.json`, 30 fps)

- **Audio:** `/voice.wav` (`60.793 s`, 44.1 kHz mono 16-bit PCM) mastered to `-14 LUFS / <= -1 dBTP` in Step 7.
- **Words & Captions:** `212` words from `/voice.srt` (`0.04 s` → `60.68 s`, `210 WPM`), `1–2` words per card (`Montserrat ExtraBold`, 70% height).
- **Picture:** `1,824` frames (`60.800 s` at `30 fps`), `37` shots averaging **`1.64 s`** (`1.10 s–2.17 s` range), **100% of cuts locked to exact word onsets** (`0` frame delta).
- **Lighting Arc:** `night` mystery hook (`marina`) → `day` Allied planning & forgery (`police_station`, `pawn_shop`) + `night` Rival HQ contrast (`bank_lobby`) → `night` ocean drop (`marina`, `airboat_dock`) → `golden` dawn discovery (`marina`) → `golden` fake-panic cables (`police_station`) vs `night` Rival triumph (`bank_lobby`) → `day` Allied reveal (`police_station`) → `golden` empty-beach punchline (`beach_boulevard`).
- **Transitions:** `8`-frame cross-dissolve on place/time shifts; hard cuts on same-scene beats and rapid escalations. Camera drifts/pushes continuously in every shot (never frozen; motion blur shutter `0.22`).

---

## Verified Library Cast, Animals, Props & Sets (`library/CATALOG.md`)

- **Allied Planners (warm HQ, generic uniforms & suit — zero real insignia):**
  - `cop_dana` (Officer Dana Steele — navy generic uniform, aviators, `walkie`) — Lead Strategist
  - `rookie_cop` (Officer Benji Park — light-blue shirt, cap, `notepad`) — Forger / Radio Clerk
  - `lawyer` (Vivian Cross — pantsuit, glasses, `briefcase`) — Intelligence Planner & Briefcase Handler
- **Uniformed Decoy ("Laash / Officer", bloodless Inkwell Boulevard toon style):**
  - `guard` (Gerald Moss — grey generic uniform & cap, eyes shut, limp pose)
- **Fisherman ("Machhuaara"):**
  - `fisherman` (Hank Reel — bib overalls, visor, mustache, `fishing_rod`)
- **Rival Command ("Dushman / German afsar", distinct olive/hat silhouettes — zero real insignia):**
  - `trooper` (Trooper Clay — tall olive generic uniform, flat-top) — Rival Senior Officer
  - `swamp_sheriff` (Sheriff Boone — heavy build, campaign hat, thick mustache) — Rival Commander
  - `crowd_office` (Glen Memo — shirt & tie, `newspaper`/`notepad`) — Rival Signals Courier
  - `bouncer` (Big Teo) + `extra1` — Rival Extra Squad deployed to the wrong beach
- **Coastal Animals (`library/animals/`):** `pelican` (Gulpy), `gull` (Mrs. Squawk)
- **Held Props (`code/engine/libprops*.py` & `props.py`):** `briefcase`, `map`, `notepad`, `order_pad`, `clipboard`, `walkie`, `fishing_rod`, `coffee_cup`, `newspaper`, `bill`
- **Sets (`code/engine/sets/`):** `marina`, `police_station`, `pawn_shop`, `bank_lobby`, `airboat_dock`, `beach_boulevard`

---

## Shot-by-Shot Table (37 Shots)

| # | Time (s) [Frames] | Word (Cut Onset) | Place (Set / Light) | Framing | Who | What They Do (Props & Acting) | In |
|---|---|---|---|---|---|---|---|
| **S01** | `0.00–2.17` [`0–65`] | **Angrezon** *"ne ek laash ko uniform pehnaakar"* | `marina` (`night`) | Medium | `cop_dana`, `rookie_cop`, `guard` | On `dock_main`, Dana & Benji straighten the collar and cap on limp, eyes-shut `guard`; slow camera push-in. | — |
| **S02** | `2.17–3.37` [`65–101`] | **samandar** *"mein chhod diya."* | `marina` (`night`) | Wide | `cop_dana`, `rookie_cop`, `guard`, `pelican` | Wide over the dark slip as `guard` drifts gently into the moonlit water past a dozing `pelican` on the piling; camera pulls/drifts back. | cut |
| **S03** | `3.37–4.73` [`101–142`] | **Dekho,** *"Doosre World War mein"* | `police_station` (`day`) | Wide | `cop_dana`, `lawyer`, `rookie_cop` | Establish bright Allied HQ (`front_desk`): Dana & Vivian lean over a folded `map` while Benji scribbles on his `notepad`. | dissolve |
| **S04** | `4.73–6.50` [`142–195`] | **Angrez** *"aur unke saathi ek island par"* | `police_station` (`day`) | Medium | `cop_dana`, `lawyer`, `rookie_cop` | Medium over the desk: Dana points decisively at the coastal route on the `map` (accent on **"island"** `f179`); Vivian nods intently. | cut |
| **S05** | `6.50–7.97` [`195–239`] | **hamla** *"karne waale the."* | `police_station` (`day`) | Close | `cop_dana`, `lawyer` | Tight two-shot push-in: Dana taps the target point firmly with determined brows while Vivian grips her `clipboard`. | cut |
| **S06** | `7.97–9.73` [`239–292`] | **Magar** *"dushman ko pehle pata chal jaata,"* | `bank_lobby` (`night`) | Medium | `trooper`, `swamp_sheriff` | Rival HQ at `writing_desk`: Boone & Clay lean suspiciously over plans in cool marble night light; Boone narrows his eyes. | dissolve |
| **S07** | `9.73–10.93` [`292–328`] | **toh** *"woh wahin taiyaar milta."* | `beach_boulevard` (`day`) | Wide | `trooper`, `swamp_sheriff`, `bouncer`, `extra1` | Sunny promenade (`lineup_b..e`): Rival squad stands arms-crossed glaring out to sea—already braced for an attack. | cut |
| **S08** | `10.93–12.30` [`328–369`] | **Isliye** *"unhone ek laash ko"* | `pawn_shop` (`day`) | Wide | `cop_dana`, `rookie_cop`, `guard` | Cluttered prep room (`case_front`): Dana gestures to slumped `guard` seated on `stool_sit` while Benji spreads blank papers across the glass counter. | dissolve |
| **S09** | `12.30–14.27` [`369–428`] | **naya** *"naam diya, uski ID banaayi."* | `pawn_shop` (`day`) | Medium | `rookie_cop`, `cop_dana` | Benji sketches a brand-new ID on his `notepad` and holds it up with a proud grin; Dana inspects it closely through her aviators. | cut |
| **S10** | `14.27–16.13` [`428–484`] | **Par** *"ek bhi cheez nakli lagti,"* | `pawn_shop` (`day`) | Close | `cop_dana` | Tight close-up on Dana: raises one sharp warning eyebrow and wags a finger on **"nakli"** (`f457`)—zero mistakes allowed. | cut |
| **S11** | `16.13–17.67` [`484–530`] | **toh** *"poore plan par paani fir jaata."* | `pawn_shop` (`day`) | Medium | `rookie_cop`, `lawyer` | Benji gulps nervously clutching his `notepad` (`brows="sad"`) while Vivian checks her watch/taps impatiently beside the counter. | cut |
| **S12** | `17.67–19.30` [`530–579`] | **Isliye** *"jeb mein love letters,"* | `pawn_shop` (`day`) | Close | `rookie_cop`, `guard` | Pocket beat 1: Benji tucks a folded `order_pad` (love letter note) neatly into `guard`'s chest pocket with an amused smile. | cut |
| **S13** | `19.30–20.40` [`579–612`] | **theatre** *"ke tickets, aur"* | `pawn_shop` (`day`) | Medium | `lawyer`, `guard` | Pocket beat 2: Vivian slips crisp ticket stubs (`bill`) into `guard`'s side pocket with surgical precision. | cut |
| **S14** | `20.40–22.13` [`612–664`] | **darzi** *"ka bill tak rakh diya..."* | `pawn_shop` (`day`) | Close | `cop_dana`, `guard` | Pocket beat 3: Dana holds up a crinkled unpaid tailor's `bill` with a dry smirk and tucks it into the lapel. | cut |
| **S15** | `22.13–23.60` [`664–708`] | **jiske** *"paise abhi tak baaki the."* | `pawn_shop` (`day`) | Medium | `cop_dana`, `rookie_cop` | Comedic pause: Dana & Benji share a knowing grin on **"baaki"** (`f692`), admiring their over-detailed handiwork. | cut |
| **S16** | `23.60–25.30` [`708–759`] | **Phir** *"uske saath hamle ke papers waala"* | `marina` (`night`) | Medium | `lawyer`, `cop_dana`, `guard` | Dark `dock_main`: Vivian slides the folded invasion `map` into her brown leather `briefcase` and snaps it shut. | dissolve |
| **S17** | `25.30–26.47` [`759–794`] | **briefcase** *"baandha, aur"* | `marina` (`night`) | Close | `cop_dana`, `guard` | Tight frame: Dana fastens the `briefcase` handle securely into `guard`'s limp right hand, tugging once to test the grip. | cut |
| **S18** | `26.47–27.87` [`794–836`] | **laash** *"samandar mein chhod di."* | `marina` (`night`) | Wide | `cop_dana`, `lawyer`, `guard` | Wide from `pier_end`: Dana & Vivian watch from the dimly lit dock as `guard` and the `briefcase` float silently into the night sea. | cut |
| **S19** | `27.87–29.93` [`836–898`] | **Dekhne** *"waale ko lagna chahiye tha ki yeh"* | `airboat_dock` (`night`) | Medium | `guard` | Moody night water at `bank_edge`: slow horizontal drift past the floating uniformed decoy, leather `briefcase` bobbing at his wrist. | dissolve |
| **S20** | `29.93–31.30` [`898–939`] | **officer** *"ek plane crash ke baad"* | `airboat_dock` (`night`) | Close | `guard` | Close-up on the uniformed officer's calm, eyes-closed face and tilted cap under moonlight—selling the staged crash story. | cut |
| **S21** | `31.30–32.57` [`939–977`] | **samandar** *"mein doob gaya tha."* | `marina` (`night`) | Wide | `guard`, `pelican` | Quiet wide horizon across the dark marina bay: tiny silhouette drifting toward shore as dawn nears. | cut |
| **S22** | `32.57–33.90` [`977–1017`] | **Ek** *"machhuaare ko laash mili."* | `marina` (`golden`) | Wide | `fisherman`, `guard`, `gull` | Golden sunrise! Hank (`fisherman`) walks down `dock_main` holding his `fishing_rod`, spots `guard` by the pier edge, and freezes on **"laash"** (`f999`). | dissolve |
| **S23** | `33.90–36.03` [`1017–1081`] | **Briefcase** *"khula, aur papers ki copies seedha"* | `marina` (`golden`) | Close | `fisherman` | Tight shot at `crate_sit`: Hank pops open the `briefcase` and pulls out the crisp folded `map`/papers with huge wide eyes. | cut |
| **S24** | `36.03–37.67` [`1081–1130`] | **German** *"afsaron tak pahunch gayin."* | `bank_lobby` (`night`) | Wide | `crowd_office`, `trooper`, `swamp_sheriff` | Rival HQ (`queue_head`): courier Glen (`crowd_office`) rushes up handing the copied `newspaper`/papers straight to Clay & Boone by the vault door. | dissolve |
| **S25** | `37.67–39.00` [`1130–1170`] | **Udhar** *"Angrez apne afsaron ko"* | `police_station` (`golden`) | Wide | `cop_dana`, `rookie_cop`, `lawyer` | Allied HQ (`front_desk`, warm golden light): Dana grabs her `walkie` while Benji and Vivian put on a theatrical "emergency" scramble. | dissolve |
| **S26** | `39.00–40.77` [`1170–1223`] | **message** *"bhejne lage ki woh secret"* | `police_station` (`golden`) | Close | `cop_dana` | Close-up on Dana barking urgently into the `walkie`, brows furrowed in mock distress; quick camera push. | cut |
| **S27** | `40.77–42.27` [`1223–1268`] | **papers** *"turant waapas chahiye."* | `police_station` (`golden`) | Medium | `rookie_cop`, `lawyer` | Benji furiously jots coded dispatches on his `notepad` while Vivian waves her hands in mock panic behind the desk. | cut |
| **S28** | `42.27–44.43` [`1268–1333`] | **Aur** *"message bheja bhi usi code mein, jise"* | `police_station` (`golden`) | Close | `cop_dana` | Right on **"code"** (`f1309`), Dana lowers the `walkie` and drops the fake panic into a slow, razor-sharp smirk. | cut |
| **S29** | `44.43–46.50` [`1333–1395`] | **Germans** *"pehle hi samajh chuke the."* | `bank_lobby` (`night`) | Medium | `crowd_office`, `trooper` | Rival HQ (`writing_desk`): Glen listens intently on a `walkie`, scribbles on his `notepad`, and flashes a triumphant grin to Clay. | dissolve |
| **S30** | `46.50–48.40` [`1395–1452`] | **Dushman** *"ko lag raha tha ki unke haath"* | `bank_lobby` (`night`) | Close | `trooper`, `swamp_sheriff` | Close two-shot: Clay & Boone lean together grinning smugly (`mouth="grin"`, `brows="cocky"`), totally hooked on the bait. | cut |
| **S31** | `48.40–50.47` [`1452–1514`] | **Angrezon** *"ka chhupa hua secret lag gaya."* | `bank_lobby` (`night`) | Wide | `swamp_sheriff`, `trooper`, `crowd_office` | Wide triumph before the marble vault: Boone holds the stolen `map` high like a trophy while Clay pumps a fist. | cut |
| **S32** | `50.47–52.37` [`1514–1571`] | **Lekin** *"un papers mein hamle ki"* | `police_station` (`day`) | Close | `cop_dana`, `lawyer` | Crisp daylight reveal: Dana & Vivian clink `coffee_cup`s calmly at `front_desk` with effortless smirks. | dissolve |
| **S33** | `52.37–54.50` [`1571–1635`] | **jagah** *"jaanboojhkar galat likhi thi."* | `police_station` (`day`) | Medium | `rookie_cop`, `cop_dana` | Benji holds up the decoy `map` and cheekily points the exact opposite direction on **"galat"** (`f1606`) as Dana laughs. | cut |
| **S34** | `54.50–56.30` [`1635–1689`] | **German** *"afsaron ne unhe sach maana..."* | `bank_lobby` (`night`) | Close | `swamp_sheriff`, `trooper` | Rival HQ: Boone nods with solemn confidence and points forward to give the march order; Clay snaps notes onto his `clipboard`. | dissolve |
| **S35** | `56.30–57.87` [`1689–1736`] | **aur** *"apni extra fauj unhi"* | `beach_boulevard` (`golden`) | Medium | `trooper`, `swamp_sheriff`, `bouncer`, `extra1` | Golden promenade: Rival squad marches briskly (`K.walk`) into position along the wrong coastline, dead serious. | dissolve |
| **S36** | `57.87–59.23` [`1736–1777`] | **galat** *"jagahon par bhej di"* | `beach_boulevard` (`golden`) | Wide | `trooper`, `swamp_sheriff`, `bouncer`, `extra1`, `gull` | Wide pull-back across the sunny, completely empty beach: the entire extra squad stands guard facing nothing but calm waves and a perched `gull`. | cut |
| **S37** | `59.23–60.80` [`1777–1824`] | **jahan** *"kabhi hamla hua hi nahi."* | `beach_boulevard` (`golden`) | Close | `swamp_sheriff`, `trooper`, `pelican` | **Punchline:** Slow push-in on Boone & Clay squinting left and right across the empty beach as `pelican` waddles calmly past; on **"nahi."** (`f1813`) both drop to deadpan frowns. | cut |
