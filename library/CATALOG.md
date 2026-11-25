# Library catalogue

Pick a cast and a set for any story. Everything here is our own design, in the same family as the core cast (Ray,
Nova, the Clerk, the Cop, extra1-3): disc heads with the plum ink outline, bean bodies, line limbs, facegen faces, the
same pose()/walk/acting layer, light rig and grade. Regenerate this file with `code/tools/lib_catalog.py`.

**Built:** 56 characters (52 library + 4 core) + 3 extras · 6 animals · 26 sets (20 new + the 6 film sets with a time switch), each in day / golden / night with 3 tested cameras.

Contact sheets: [`contact_cast.jpg`](contact_cast.jpg) (all characters and animals) · [`contact_sets.jpg`](contact_sets.jpg) (every set and time).

## How to use
```python
import bpy, char, sets, libprops, animals
info = sets.load("marina", time="golden")            # day | golden | night (also the 6 film sets)
fig = char.Figure.from_library("small_boss")         # library/cast/small_boss.json
sp = info["spots"]["dock_main"]
fig.pose(loc=sp["loc"], yaw=sp["yaw"], weight=0.6, hands={"R": "rest", "L": "hip"})
sig = fig.spec["lib"]["signature"]["prop"]            # the signature prop, held in the right hand
prop = libprops.make(sig, "sig", None); grip, rot = libprops.hold(sig)
fig.pose(loc=sp["loc"], yaw=sp["yaw"], hands={"R": fig.M["body"] @ grip, "L": "hip"}, hand_props={"R": (prop, rot)})
dog = animals.Animal.from_library("small_dog").pose(loc=(1, 2, 0), yaw=0.3, walk=0.25, t=frame)
sets.camera(bpy.context.scene, info, "medium")       # wide | medium | close (tested)
```
New character: write `library/cast/<id>.json` → `code/tools/libgen.py <id>` (faces, hair map, clothing, prints) →
`code/engine/lib_sheet.py -- <id>` + `code/tools/lib_compose.py cast <id>` (sheet) → `code/engine/lib_check.py -- --render <id>`
(checks + 2 s walk at 30 fps) → `code/tools/lib_walkvideo.py <id>`. Line-up: `code/engine/lib_lineup.py` (animals: `anim:<id>`).

Checks run on every character over 60 walk frames: no limb through the body, no floating or buried hand, every
visible part outlined, no hair through a hat (all clean; rerun with `code/engine/lib_check.py -- <id>`, add `--render` and
`code/tools/lib_walkvideo.py <id>` for a 2 s walk test video). Same-show proof, shipped in [`proofs/`](proofs/):
`proofs/lineup_01..10_day.jpg` (every library character, 5 at a time, next to Ray and Nova on the beach boulevard),
`proofs/lineup_11_day.jpg` (the animals) and `proofs/regression_short07.jpg` (Short 07 frames before | after a
library change: unchanged).

## CORE CAST (4) + EXTRAS (3)

The cast of the Short 07 example, defined in `code/engine/char.py` (`CAST`), catalogue data in `library/core/<id>.json`.
Load them like any library character: `char.Figure.from_library("ray")` (or `shortkit.cast("ray")` in a shot module).

| Sheet | id | Name | Role | Personality | Look |
|---|---|---|---|---|---|
| ![](sheets/ray.jpg) | `ray` | Ray | the lead | Charming, a little lazy, always one bad idea from trouble. | man, 20s, backwards cap, thin mustache, mint shirt, gold chain |
| ![](sheets/nova.jpg) | `nova` | Nova | the partner | Sweet until you leave her on read. | woman, 20s, curls, pink cap, pink jacket, bangles |
| ![](sheets/clerk.jpg) | `clerk` | The Clerk | store clerk | Sweats first, asks questions later. | man, 40s, round glasses, name tag, blue polo |
| ![](sheets/cop.jpg) | `cop` | The Cop | patrol officer | Big mustache, bigger patience (generic uniform, no insignia). | man, 40s, patrol cap, big mustache, navy uniform, radio |
| ![](sheets/extra1.jpg) | `extra1` | Extra 1 | background extra | Fills a crowd, a queue or a beach towel. | pink shirt, blond hair |
| ![](sheets/extra2.jpg) | `extra2` | Extra 2 | background extra | Fills a crowd, a queue or a beach towel. | yellow shirt, orange cap |
| ![](sheets/extra3.jpg) | `extra3` | Extra 3 | background extra | Fills a crowd, a queue or a beach towel. | blue shirt, grey hair |

## STREET (10)

| Sheet | id | Name | Role | Personality | Look | Signature |
|---|---|---|---|---|---|---|
| ![](sheets/bouncer.jpg) | `bouncer` | Big Teo | bouncer | Says no in four languages. | club, 30s, very wide, shaved head, sunglasses, dark-teal beanie, purple suit | a coil of red velvet rope |
| ![](sheets/getaway_driver.jpg) | `getaway_driver` | Lu Vance | getaway driver | Calm, chews gum, never takes off the driving gloves. | driver, 30s, high ponytail, racing jacket, driving goggles | car keys on a big ring |
| ![](sheets/hustler.jpg) | `hustler` | Dez Morrow | hustler | Sells you the same watch twice and calls it a discount. | hustler, 20s, lanky, bucket hat, track jacket | a pink fanny pack full of 'watches', worn |
| ![](sheets/lookout_kid.jpg) | `lookout_kid` | Pip | lookout on a bike | Whistles at everything. | kid, teen, small, striped tee, bike helmet | a small teal BMX bike |
| ![](sheets/mechanic.jpg) | `mechanic` | Gus Ortiga | mechanic | Fixes it, then tells you why it was your fault. | garage, 40s, overalls, bandana | a giant red-handled wrench |
| ![](sheets/pawn_owner.jpg) | `pawn_owner` | Morty Pell | pawn shop owner | Every object is worth less than you think. | shop, 60s, tall, thin, glasses, bald | a camera he is appraising (worth less than you think) |
| ![](sheets/small_boss.jpg) | `small_boss` | Benny Gold | small-time boss | Thinks he runs the block; runs one laundromat. | boss, gold, suit, sunglasses, 40s, round | a fat gold chain with a medal, worn |
| ![](sheets/sneaker_reseller.jpg) | `sneaker_reseller` | Jojo Box | sneaker reseller | Never wears the shoes he sells. | reseller, teen, hoodie, beanie | a stack of three shoe boxes |
| ![](sheets/street_racer.jpg) | `street_racer` | Kira Volt | street racer | Talks in lap times. | racer, 20s, spiky hair, cropped jacket | an orange racing helmet under the arm |
| ![](sheets/tattoo_artist.jpg) | `tattoo_artist` | Rosa Quill | tattoo artist | Deadpan; judges your design. | artist, 30s, black bob, flash print | a tattoo machine with its cord |

## BEACH / GYM (8)

| Sheet | id | Name | Role | Personality | Look | Signature |
|---|---|---|---|---|---|---|
| ![](sheets/beach_vendor.jpg) | `beach_vendor` | Dale Cooler | beach vendor | Sells cold drinks and hotter gossip. | beach, vendor, 50s, bucket hat, cooler on a strap, sunburn | a cooler box on a strap |
| ![](sheets/bodybuilder.jpg) | `bodybuilder` | Rex Hammond | bodybuilder | Flexes at mirrors, windows and spoons. | beach, gym, 30s, V-shaped, tank top, headband | a teal protein shaker |
| ![](sheets/detector_walt.jpg) | `detector_walt` | Old Walt | old man with a metal detector | Sure the treasure is right here. Every time. | beach, old, 70s, thin, hat, beard | a metal detector, swept low; headphones round the neck |
| ![](sheets/lifeguard.jpg) | `lifeguard` | Coral Reyes | lifeguard | Vigilant; whistles at the sea itself. | beach, lifeguard, 20s, athletic, visor, ponytail | a red rescue float; a whistle on a cord |
| ![](sheets/surfer.jpg) | `surfer` | Kai Drift | surfer | The waves will tell him. | beach, surfer, 20s, board shorts, shell necklace, wild sun-bleached hair | a yellow surfboard with a pink stripe |
| ![](sheets/tourist_dad.jpg) | `tourist_dad` | Gary Pruitt | tourist (dad) | Over-prepared; reads the map upside down. | beach, tourist, 50s, neck-flap cap, camera, map, big belly | a folded map; a camera round the neck |
| ![](sheets/tourist_mom.jpg) | `tourist_mom` | Linda Pruitt | tourist (mom) | Sunscreen evangelist. | beach, tourist, 50s, sundress, sunglasses, pink straw hat tipped back | a beach tote; a giant floppy sun hat |
| ![](sheets/yoga_teacher.jpg) | `yoga_teacher` | Sunny Vale | yoga instructor | So calm it is unsettling. | beach, yoga, 30s, slim, top bun | a rolled lilac yoga mat |

## CITY (10)

| Sheet | id | Name | Role | Personality | Look | Signature |
|---|---|---|---|---|---|---|
| ![](sheets/bartender.jpg) | `bartender` | Mila Shaker | bartender | Knows everyone's secrets, tells none. | bar, 30s, vest, bow tie, red mohawk, teal vest | a steel cocktail shaker |
| ![](sheets/builder.jpg) | `builder` | Bruno Beam | construction worker | Eats lunch at 9:30. | construction, 40s, big, hard hat, hi-vis | a blue lunch box; a yellow hard hat |
| ![](sheets/delivery_rider.jpg) | `delivery_rider` | Zip Ochoa | delivery rider | Always five minutes late, always running. | delivery, 20s, helmet, windbreaker, backpack | a kraft food bag with a rolled top; an insulated box on the back |
| ![](sheets/dj.jpg) | `dj` | DJ Kilo | DJ | Volume is a personality. | club, 20s, afro, bomber, sunglasses | a vinyl record; headphones round the neck |
| ![](sheets/gas_attendant.jpg) | `gas_attendant` | Rudy Pump | gas station attendant | Polite, bored, cleans windscreens nobody asked for. | gas station, teen, uniform polo, backwards cap | a squeegee |
| ![](sheets/icecream_man.jpg) | `icecream_man` | Freddy Swirl | ice-cream truck driver | Too cheerful for the heat. | ice cream, 40s, round, mint striped shirt, pink visor, apron | a double-scoop cone; a paper hat |
| ![](sheets/motel_manager.jpg) | `motel_manager` | Mrs. Faye | motel manager | Nosy; sees everything from the office window. | motel, 60s, curlers, housecoat, glasses | a ring of room keys; hair curlers |
| ![](sheets/nurse.jpg) | `nurse` | Ada Mensah | nurse | Tired, kind, unshockable. | hospital, 40s, scrubs, big puff | a clipboard; a stethoscope round the neck |
| ![](sheets/taxi_driver.jpg) | `taxi_driver` | Lenny Meter | taxi driver | Knows a shortcut that is longer. | taxi, 50s, bald with a fringe, round belly, coffee | a paper coffee cup; a toothpick |
| ![](sheets/waitress.jpg) | `waitress` | Dot Hart | waitress | Chirpy; calls everyone sugar; refills before you ask. | diner, 30s, beehive, dress | a glass coffee pot, always half full |

## LAW (generic uniforms, no insignia) (6)

| Sheet | id | Name | Role | Personality | Look | Signature |
|---|---|---|---|---|---|---|
| ![](sheets/cop_dana.jpg) | `cop_dana` | Officer Dana Steele | cop (generic uniform) | No-nonsense; one raised eyebrow does the talking. | police, 40s, braid, navy uniform, aviators | a radio; mirrored aviators |
| ![](sheets/guard.jpg) | `guard` | Gerald Moss | security guard | Takes the mall very seriously. | security, 50s, heavy, grey uniform, cap | a big flashlight |
| ![](sheets/lawyer.jpg) | `lawyer` | Vivian Cross | lawyer | Smooth; bills by the sentence. | lawyer, 40s, pantsuit, bob, glasses | a leather briefcase |
| ![](sheets/rookie_cop.jpg) | `rookie_cop` | Officer Benji Park | rookie cop (generic uniform) | Eager; writes everything down. | police, 20s, thin, light-blue shirt, too-big cap | an oversized notepad |
| ![](sheets/swamp_sheriff.jpg) | `swamp_sheriff` | Sheriff Boone | swamp sheriff | Slow drawl, slower driving, sees everything from under the hat. | uniform, hat, 50s, heavy, mustache | a wide campaign hat with a pinched peak; a toothpick |
| ![](sheets/trooper.jpg) | `trooper` | Trooper Clay | highway patrolman (generic uniform) | Speaks like a manual. | highway, 40s, tall, olive uniform, flat-top | a traffic cone carried by its tip |

## SWAMP / MARINA (6)

| Sheet | id | Name | Role | Personality | Look | Signature |
|---|---|---|---|---|---|---|
| ![](sheets/airboat_captain.jpg) | `airboat_captain` | Cap'n Rusty | airboat captain | Tall tales about gators, each one longer. | swamp, airboat, 50s, beard, flannel, trucker cap | orange ear defenders |
| ![](sheets/boat_mechanic.jpg) | `boat_mechanic` | Marisol Tide | boat mechanic | Practical; swears at engines in three languages; never wrong about a motor. | marina, mechanic, 30s, top-knot, coveralls, strong | a bronze boat propeller carried like a trophy |
| ![](sheets/fisherman.jpg) | `fisherman` | Hank Reel | fisherman | Patient; smells of bait. | marina, fisherman, 60s, visor, mustache, bib overalls | a fishing rod with its line |
| ![](sheets/fishing_guide.jpg) | `fishing_guide` | Wade Cast | fishing guide | Never stops talking. | marina, guide, 30s, khaki shirt, teal cap, braid | a green tackle box |
| ![](sheets/swamp_hermit.jpg) | `swamp_hermit` | Mae Wiggins | bait shop owner | Runs the bait shop; knows everyone's business. | swamp, bait shop, 70s, yellow rain jacket, bucket hat, grey bun | a yellow bait bucket |
| ![](sheets/yacht_owner.jpg) | `yacht_owner` | Preston Vail | yacht owner | Smug; calls the boat 'she'. | marina, rich, 50s, salmon polo, sweater on shoulders, silver hair | a champagne flute; a sweater tied on the shoulders |

## RICH / PARTY (6)

| Sheet | id | Name | Role | Personality | Look | Signature |
|---|---|---|---|---|---|---|
| ![](sheets/club_owner.jpg) | `club_owner` | Rico Velour | club owner | Silky; always the last to leave. | rich, club, 40s, maroon blazer, top knot, tall | a champagne bottle |
| ![](sheets/golfer.jpg) | `golfer` | Chip Fairway | golfer | Competitive at everything, including breakfast. | rich, golf, 50s, argyle vest, white visor over an afro | a golf club |
| ![](sheets/influencer.jpg) | `influencer` | Lexi Glow | influencer | Performs every moment; narrates her lunch to the ring light. | rich, party, 20s, platinum ponytail, phone, tall | a ring light on a pole with her phone in the middle |
| ![](sheets/party_host.jpg) | `party_host` | Tasha Fizz | party host | Life of the party, owner of the playlist. | rich, party, 30s, sequin dress, curly bob, hoops | a party popper; sequins |
| ![](sheets/realtor.jpg) | `realtor` | Tammy Deed | real estate agent | Her smile never turns off. | rich, realtor, 40s, red blazer, long blonde hair | a 'SOLD-ISH!' sign on a stake |
| ![](sheets/rich_lady.jpg) | `rich_lady` | Pearl Ashby | rich old lady | Imperious; the dog is the boss. | rich, 70s, lilac-silver curls, pink suit, pearls, tiny dog | a tiny dog in her arms; pearls |

## CROWD (6)

| Sheet | id | Name | Role | Personality | Look | Signature |
|---|---|---|---|---|---|---|
| ![](sheets/crowd_jogger.jpg) | `crowd_jogger` | Lane Stride | jogger | Jogs in place at every red light. | jogger, 30s, tall thin, tank top, running shorts | a squeeze water bottle; earbuds |
| ![](sheets/crowd_office.jpg) | `crowd_office` | Glen Memo | office worker | On a call that should have been an email. | office, 30s, shirt and tie, lanyard, slick hair | a folded newspaper; a lanyard |
| ![](sheets/crowd_parent.jpg) | `crowd_parent` | Becca Tote | parent | Has snacks for everyone; patience for no one. | parent, 30s, messy top bun, cardigan, balloon | a balloon on a string (the kid let go of it once already) |
| ![](sheets/crowd_retiree.jpg) | `crowd_retiree` | Walt Benchley | retiree | Feeds the gulls; regrets it. | retiree, 70s, short, bald with a fringe, cardigan, stooped | a walking stick; square glasses |
| ![](sheets/crowd_shopper.jpg) | `crowd_shopper` | Doreen Haul | shopper | Here for the sale, leaving with three bags. | shopper, 50s, sandy bob, sage cardigan | a shopping bag |
| ![](sheets/crowd_student.jpg) | `crowd_student` | Priya Notes | student | Always late, always holding coffee. | student, 19, two small buns, hoodie, red square glasses, backpack | an iced coffee; a big backpack |

## ANIMALS (6)

`code/engine/animals.py`: `Animal.from_library(id).pose(loc, yaw, walk=phase|None, t=frame, head_turn)`.
The small dog is also a held prop (`libprops.make("small_dog")`, Pearl Ashby's signature).

| Sheet | id | Name | Kind | Personality |
|---|---|---|---|---|
| ![](sheets/anim_flamingo.jpg) | `flamingo` | Fifi | flamingo | Stands on one leg out of spite. |
| ![](sheets/anim_gator.jpg) | `gator` | Big Earl | gator | Lazy until there are snacks. |
| ![](sheets/anim_gull.jpg) | `gull` | Mrs. Squawk | gull | Screams at nothing, constantly. |
| ![](sheets/anim_pelican.jpg) | `pelican` | Gulpy | pelican | Steals sandwiches; swallows them whole. |
| ![](sheets/anim_small_dog.jpg) | `small_dog` | Biscuit | small_dog | The real boss of Pearl Ashby. |
| ![](sheets/anim_stray_cat.jpg) | `stray_cat` | Alley | stray_cat | Judges everyone from the dumpster. |

## SETS (20 new)

`sets.load(id, time)`; every set has marked spots (`info['spots']`, MAIN = the spot the checker uses) and 3 cameras
checked at day, golden and night (`code/engine/set_check.py`: lens blocked, head cut, head hidden, face above the caption
band). Render time per frame at 50 % (Eevee, 16 samples, this PC; first frame of a run includes shader compile).

| Sheets (wide / medium / close: day · golden · night) | id | Reads as | Spots | Render s / frame at 50 % |
|---|---|---|---|---|
| ![](sheets/set_marina_day.jpg) ![](sheets/set_marina_golden.jpg) ![](sheets/set_marina_night.jpg) | `marina` | The marina: a main dock along the shore (y in [0, 2.5]) with three finger piers into the water (+Y), pastel boats moored bow-in in the slips (their bows, cabins and windscreens face the cameras), two sailboats with tall masts, pilings with dozing pelicans, a bait shack and a fuel pump with our own signs, the promenade (y < 0) with palms and lamps, the far shore skyline across the water (lit windows at night). The cameras look north-west over the slips (the night sky's moon glow sits to the north-east, out of every frame). Made-up words only. | dock_main, dock_left, dock_right, pier_end, fuel_pump, bait_counter, crate_sit, boat_deck, walk_in, walk_out | wide 1.1-100.7 s · medium 1.2-103.3 s · close 1.0-98.4 s |
| ![](sheets/set_gas_station_day.jpg) ![](sheets/set_gas_station_golden.jpg) ![](sheets/set_gas_station_night.jpg) | `gas_station` | A gas station (ours): forecourt under a canopy with two pump islands, a deco mini-mart behind (y 9-16), a price pylon with our own brand word, the road in front (y < -6). Made-up words only. | pump_front, pump_back, car_door, store_door, ice_chest, air_pump, curb_sit, walk_in, walk_out | wide 2.3-117.3 s · medium 1.4-88.5 s · close 1.1-111.2 s |
| ![](sheets/set_beach_boulevard_day.jpg) ![](sheets/set_beach_boulevard_golden.jpg) ![](sheets/set_beach_boulevard_night.jpg) | `beach_boulevard` | The beach boulevard (ours): the sand and the sea (y < -3), a low seawall with benches, the palm promenade (y -2.5 .. 4), the boulevard road (y 4 .. 11), a row of pastel deco hotels with made-up names (y 13+) with cafe storefronts on their ground floors. The wide stands back on the sand (towels, umbrellas, a sandcastle in front) and looks across the promenade at the hotels; the medium and close look past the main spot at the promenade dressing (a shave-ice cart, a planter, a surf sign, a bench) and the cafes across the road. Seven line-up spots on the promenade; the line-up camera (lib_lineup.py: (0, -2.35, 1.15) -> (0, 1.4, 0.92)) sees nothing between itself and the spots. |  | wide 3.7-130.9 s · medium 18.8-137.4 s · close 71.9-104.4 s |
| ![](sheets/set_airboat_dock_day.jpg) ![](sheets/set_airboat_dock_golden.jpg) ![](sheets/set_airboat_dock_night.jpg) | `airboat_dock` | The swamp airboat dock (ours): a weathered wooden dock along a muddy bank (land y < 0, dock y 0 .. 3.4), our "GATOR GLIDE" rental shack on the dock's east end, two airboats with big caged fans moored behind it (y 4.5 .. 7), dark green water with lily pads, bald cypress trees with hanging moss, and a toon alligator (eyes + snout above the water) lurking behind the main spot. Made-up words only. | dock_main, dock_left, pier_shack, boat_seat, cooler_sit, bank_edge, walk_in, walk_out | wide 77.5-101.6 s · medium 128.9-167.0 s · close 123.5-146.5 s |
| ![](sheets/set_pawn_shop_day.jpg) ![](sheets/set_pawn_shop_golden.jpg) ![](sheets/set_pawn_shop_night.jpg) | `pawn_shop` | Inside the Golden Gator pawn shop (ours): a long glass display case across the room (watches, rings, cameras on velvet trays, chains on velvet busts, a bell and a loupe on top), a side case on the right wall, guitars and amps on the back-left wall, a wall of TVs on the back-right, a barred window to the sunny street on the left wall, a ceiling fan, pendant lamps over the case, merchandise on the floor, price tags everywhere, our own shop name and posters. Room x in [-3.8, 3.8], y in [0, 6.4], ceiling 3.0; the cameras look toward +Y. Made-up words only. | case_front, behind_counter, stool_sit, guitar_wall, window_look, camera_case, walk_in, walk_out | wide 119.4-222.0 s · medium 53.1-189.5 s · close 44.2-133.6 s |
| ![](sheets/set_motel_pool_day_day.jpg) ![](sheets/set_motel_pool_day_golden.jpg) ![](sheets/set_motel_pool_day_night.jpg) | `motel_pool_day` | The Pelican Palms motel courtyard by day (ours): a turquoise pool with floats in the middle of a pastel two-storey motel, loungers with striped towels, umbrellas, a towel cart, an ice machine and a pop machine under the stairs, palms, the motel doors and the upstairs walkway railing behind, our own name on the roof and on a pole sign. Pool x in [-4, 4], y in [1.8, 5.8]; deck z = 0; the motel front at y = 9.5 (walkway y 7.7..9.5 at z 3.3); the cameras stand on the near deck and look toward +Y. Made-up words only. | pool_edge, lounger_sit, towel_cart, room_door, balcony, ice_machine, far_deck, walk_in, walk_out | wide 3.4-129.6 s · medium 1.1-145.0 s · close 19.5-123.1 s |
| ![](sheets/set_hotel_lobby_day.jpg) ![](sheets/set_hotel_lobby_golden.jpg) ![](sheets/set_hotel_lobby_night.jpg) | `hotel_lobby` | The lobby of the Coral Crown hotel (ours), art deco: a terrazzo floor with a brass-and-pastel inlaid star, a curved reception desk with a bell, a guest book and key cubbies behind, our own name in brass letters with a sunburst, a lift with a floor dial, potted palms in brass urns, ceiling fans in a coffered ceiling, stepped deco wall lamps, velvet club chairs round a table, a brass luggage cart with suitcases, tall windows on the left wall to the sunny street. Room x in [-5, 5], y in [0, 9], ceiling 3.8; the cameras look toward +Y. Made-up words only. | desk_front, clerk, lift_wait, lift_out, armchair_sit, luggage_cart, window, walk_in | wide 32.4-169.4 s · medium 29.2-159.3 s · close 14.0-64.2 s |
| ![](sheets/set_diner_day.jpg) ![](sheets/set_diner_golden.jpg) ![](sheets/set_diner_night.jpg) | `diner` | Inside Rocket Rosie's, a 50s-style diner (ours): a black-and-cream checkered floor, red vinyl booths under the street windows on the left wall, a long counter with chrome stools, a pie case and a cake stand on the counter, a milkshake machine, a coffee urn and soda taps on the back bar, a menu board with our own words and prices, our own jukebox (Spinwave) with bubble tubes, neon trim, pendant lamps and fans. Room x in [-4.5, 4.5], y in [0, 8], ceiling 3.0; the cameras look toward +Y. Made-up words only. | counter_front, stool_sit, booth_sit, waitress, jukebox, booth_aisle, walk_in, walk_out | wide 38.8-207.8 s · medium 11.4-140.3 s · close 16.7-34.6 s |
| ![](sheets/set_nightclub_day.jpg) ![](sheets/set_nightclub_golden.jpg) ![](sheets/set_nightclub_night.jpg) | `nightclub` | Inside the Club Pinkapple (ours): an LED dance floor (centre, y 2.25-8.65) under a mirror ball and a lighting truss, the DJ booth on a riser at the back (y 10.5-14) with decks, a mixer and speaker stacks under the Pinkapple wall sign, the bar along the right wall (x 4.6-8) with backlit bottle shelves and stools, the VIP booth on the left (x -8 .. -4.8) behind a velvet rope, high-top tables near the entrance (y 0-2). Room x in [-8, 8], y in [0, 14], ceiling 4.6 m. Day / golden: house lights up + some colour (a club before opening, a soundcheck); night: house down, coloured beams in the haze, the floor and the shelves glowing. Made-up words only. | dance_main, dance_left, dance_right, dj_booth, bar_lean, bar_stool, bartender, vip_sit, vip_rope, walk_in | wide 52.9-175.4 s · medium 9.1-189.4 s · close 21.6-50.4 s |
| ![](sheets/set_car_interior_day.jpg) ![](sheets/set_car_interior_golden.jpg) ![](sheets/set_car_interior_night.jpg) | `car_interior` | The front seats of the 'Sundrift' (ours: a seafoam 80s convertible, no real model), seen from inside, cruising up a palm boulevard. The car stands still at the origin facing +Y (driver on the left, x = -0.42); the whole outside world (road, lane dashes, a palm median, sidewalks, lamps, parked cars, deco blocks, billboards) is parented to the empty "WorldMover" and slides toward -Y every frame (ambient.add, like shots07's WorldMover), wrapping on a 36 m period so it can run forever. Static on a still: dashes, palms and the car ahead are placed so it still reads as driving. Car floor (footwell) z = 0.45; seat cushions at z 0.83. Sit spots: loc = the floor point under the hips (the footwell level), plus `sit` (hip height above loc) and `feet_z` for Figure.pose(loc=..., yaw=..., sit=..., feet_z=...). Made-up words only. | driver_seat, passenger_seat, back_left, back_right, back_middle, back_stand, curb_wave | wide 19.9-128.1 s · medium 20.3-136.5 s · close 19.1-102.5 s |
| ![](sheets/set_apartment_day.jpg) ![](sheets/set_apartment_golden.jpg) ![](sheets/set_apartment_night.jpg) | `apartment` | A second-floor living room (ours): a coral couch facing the camera (sitcom style) on a geometric rug with a coffee table, an armchair, an 80s TV on a media console angled from the right wall, a kitchen at the back (counters, uppers, a pastel fridge, an island with stools), a big window on the back-left wall over a sunny street (palms, a deco block across), a bookshelf, lamps, plants, a ceiling fan, framed posters with our own words. Room x in [-3.8, 3.8], y in [0, 8], ceiling 2.9 m; the street is 4 m below the floor. Made-up words only. | room_main, couch_left, couch_right, armchair, kitchen, island_stool, window_look, tv_front, walk_in | wide 8.7-63.2 s · medium 33.0-67.3 s · close 20.6-51.8 s |
| ![](sheets/set_rooftop_party_day.jpg) ![](sheets/set_rooftop_party_golden.jpg) ![](sheets/set_rooftop_party_night.jpg) | `rooftop_party` | A rooftop pool party (ours): a wooden roof deck (x -9 .. 9, y -4 .. 14) with a turquoise pool (x -6.4 .. -0.6, y 3.6 .. 10.4) and floats, loungers with towels and umbrellas along its right side, a chrome bar cart, a DJ table with speakers under a 'SPLASH' banner at the back right, a stair bulkhead with a 'SKY DECK' sign at the back left, potted palms and planters, string lights on poles, a glass railing, and our own skyline beyond (building tops, water towers, a deco crown with our own name). Made-up words only. | deck_main, pool_edge, lounger_a, lounger_b, bar_cart, dj, railing_lean, in_pool, walk_in | wide 21.7-52.5 s · medium 23.6-38.4 s · close 19.3-37.6 s |
| ![](sheets/set_police_station_day.jpg) ![](sheets/set_police_station_golden.jpg) ![](sheets/set_police_station_night.jpg) | `police_station` | Inside a generic station front room (ours, no insignia, badges, seals or agency words): the raised front desk with a counter and a bell across the middle (y 5.0 - 5.9), waiting chairs and a water cooler in front of it, four work desks with old beige computers and paper behind it, a holding cell with a bench and a height chart behind bars on the right, filing cabinets and a notice board with our own posters on the back wall (y = 12), slatted windows on the left wall (x = -6) with the street outside. Room x in [-6, 6], y in [0, 12], ceiling 3.3. Made-up words only. | front_desk, desk_clerk, waiting_chair, holding_bench, work_desk, water_cooler, notice_board, walk_in, walk_out | wide 34.5-57.7 s · medium 29.6-42.6 s · close 38.0-56.2 s |
| ![](sheets/set_bank_lobby_day.jpg) ![](sheets/set_bank_lobby_golden.jpg) ![](sheets/set_bank_lobby_night.jpg) | `bank_lobby` | The lobby of our own bank, ZOLDORO SAVINGS (a made-up name): pink-and-cream marble floor, a teller line across the room (y 7.3 - 7.8, x -0.5 .. 6) with glass windows, brass numbers and pens on chains, a velvet-rope queue with brass stanchions in front of it, a writing island with deposit slips, marble columns, potted palms, a wall clock and the big round vault door on the back wall (y = 12) behind a brass gate. Tall arched windows on the left wall (x = -6) let the sun in. Room x in [-6, 6], y in [0, 12], ceiling 4.2. Made-up words only. | queue_head, queue_mid, teller_window, teller_behind, writing_desk, vault_door, bench_sit, walk_in, walk_out | wide 32.5-43.9 s · medium 25.2-36.4 s · close 17.1-34.7 s |
| ![](sheets/set_mansion_pool_day.jpg) ![](sheets/set_mansion_pool_golden.jpg) ![](sheets/set_mansion_pool_night.jpg) | `mansion_pool` | A mansion terrace by the sea (ours): travertine pavers, a big pool (x -5 .. 4, y 0.4 .. 5.4) with floats, a white streamline-moderne house on the left (front face y = 9, rounded corner at x = -1) with tall sliding glass doors and a lit living room behind them, loungers and umbrellas, a brass bar cart, statues of our own design (marble flamingos, a gold bust of a round-headed tycoon in sunglasses, a big ring sculpture), palms, hedges and topiary, and a glass balustrade at y = 12 with the open sea beyond. Made-up words only. | pool_edge, bar_cart, lounger_sit, glass_doors, balustrade, statue, coping_sit, walk_in, walk_out | wide 12.9-51.5 s · medium 29.2-40.8 s · close 25.8-35.4 s |
| ![](sheets/set_stripmall_lot_day.jpg) ![](sheets/set_stripmall_lot_golden.jpg) ![](sheets/set_stripmall_lot_night.jpg) | `stripmall_lot` | A strip-mall parking lot (ours): PELICAN PLAZA, a row of five shop fronts under a tiled mansard (front face y = 14, x -15 .. 15): LATHERLOO laundromat, NAIL IT! salon, DONUT DISCO (a spinning mirror ball on the roof), BUZZOWL FIX phone repair and TAXES & RELAX, a covered walkway (y 11 .. 14), the lot with painted stalls (row A y 5.8 .. 11, aisle, row B y -5.2 .. 0), parked cars (kit.car), shopping carts and a cart corral, tall lot lamps, palm islands and the pylon sign with our own words. The street is at y < -6. Made-up words only. | lot_main, car_door, cart_corral, donut_door, laundro_bench, pylon, curb_sit, walk_in, walk_out | wide 1.8-2.0 s · medium 1.0-1.1 s · close 1.0-5.1 s |
| ![](sheets/set_beach_court_day.jpg) ![](sheets/set_beach_court_golden.jpg) ![](sheets/set_beach_court_night.jpg) | `beach_court` | The beach court (ours): a fenced half-court on the sand (slab x -7.5 .. 7.5, y 0 .. 15, top z 0.12) with a hoop at the far baseline facing the camera, painted lines and a coral key, benches along the sidelines, a water fountain, our own "SHORELINE HOOPS" scoreboard, palms outside the fence, the beach and the sea beyond (y > 30). Made-up words only. | key_top, wing_left, under_hoop, sideline, bench_sit, fountain, walk_in, walk_out | wide 6.6-36.2 s · medium 2.7-18.7 s · close 3.0-27.7 s |
| ![](sheets/set_icecream_street_day.jpg) ![](sheets/set_icecream_street_golden.jpg) ![](sheets/set_icecream_street_night.jpg) | `icecream_street` | The ice-cream street (ours): a pastel residential street running along +Y (road x -4 .. 4), sidewalks, lawns and small ranch houses on both sides (right fronts at x = 11, left at x = -11), our "FROSTY FLAMINGO" ice-cream truck parked at the right curb with its serving window toward the sidewalk, kids' bikes, a sprinkler, mailboxes, palms. Made-up words only. | truck_window, queue_back, curb_sit, lawn_sprinkler, mailbox, porch, walk_in, walk_out | wide 4.1-30.9 s · medium 14.6-27.1 s · close 9.3-23.3 s |
| ![](sheets/set_trailer_park_day.jpg) ![](sheets/set_trailer_park_golden.jpg) ![](sheets/set_trailer_park_night.jpg) | `trailer_park` | The trailer park (ours): a sunny gravel lane running along +Y (x -2.2 .. 2.2), pastel single-wide trailers on both sides with decks, awnings, lawn chairs, plastic flamingos, a kettle grill, laundry lines and a picnic table in the yards, a wooden fence around the lot, palms, and our "WOBBLY PELICAN" office trailer closing the end of the lane (y ~ 31). Made-up words only. | yard_main, lane_mid, deck_door, lawn_chair, picnic_sit, laundry, office_door, walk_in, walk_out | wide 19.5-37.1 s · medium 19.4-54.3 s · close 5.4-34.2 s |
| ![](sheets/set_garage_day.jpg) ![](sheets/set_garage_golden.jpg) ![](sheets/set_garage_night.jpg) | `garage` | The mechanic's garage (ours): "GREASE PALM AUTO", a concrete bay (x -7 .. 7, y 0 .. 13, ceiling 5 m) with a car up on a two-post lift, red tool chests, stacked tyres, oil drums, a workbench with a pegboard, steel shelves of parts, posters with our own words, fluorescent tubes, and a big roll-up door in the back wall (x 0.4 .. 5.6) open to the sunny street. Made-up words only. | lift_side, under_car, workbench, tool_chest, doorway, tyre_sit, walk_in, walk_out | wide 16.5-29.3 s · medium 27.0-38.2 s · close 30.7-43.6 s |

## FILM SETS with the time switch (6)

The Short 07 sets, wrapped by `code/engine/sets/film_sets.py` (their own modules are untouched).

| Sheets | id | Spots | Render s / frame at 50 % |
|---|---|---|---|
| ![](sheets/set_liquor_day_day.jpg) ![](sheets/set_liquor_day_golden.jpg) ![](sheets/set_liquor_day_night.jpg) | `liquor_day` | sidewalk_main, stand, stand, stand | wide 1.1-1.7 s · medium 0.8-0.9 s · close 0.7-0.8 s |
| ![](sheets/set_liquor_interior_day.jpg) ![](sheets/set_liquor_interior_golden.jpg) ![](sheets/set_liquor_interior_night.jpg) | `liquor_interior` | counter_customer, stand, stand, stand | wide 8.8-62.4 s · medium 2.2-48.6 s · close 1.8-53.7 s |
| ![](sheets/set_beach_gym_day.jpg) ![](sheets/set_beach_gym_golden.jpg) ![](sheets/set_beach_gym_night.jpg) | `beach_gym` | gym_floor, stand, stand | wide 0.5-1.2 s · medium 0.3-0.4 s · close 0.3 s |
| ![](sheets/set_beach_extra_day.jpg) ![](sheets/set_beach_extra_golden.jpg) ![](sheets/set_beach_extra_night.jpg) | `beach_extra` | bar_front, stand, sit, sit, stand, sit | wide 0.7-1.5 s · medium 0.6 s · close 0.5-0.6 s |
| ![](sheets/set_causeway_day.jpg) ![](sheets/set_causeway_golden.jpg) ![](sheets/set_causeway_night.jpg) | `causeway` | shoulder, stand | wide 2.2-24.0 s · medium 3.6-19.3 s · close 2.4-18.1 s |
| ![](sheets/set_motel_night_day.jpg) ![](sheets/set_motel_night_golden.jpg) ![](sheets/set_motel_night_night.jpg) | `motel_night` | pool_deck, stand, sit | wide 1.5-36.8 s · medium 1.2-27.3 s · close 1.4-13.4 s |

## Size on disk (as shipped in the kit)

| Part | Size | Notes |
|---|---|---|
| `library/` total | **43 MB** | everything below |
| `library/cast/` + `library/core/` + `library/animals/` | 0.1 MB | 52 + 7 + 6 JSON files: the characters themselves |
| `library/_gen/` | 22 MB | faces, hair maps, clothing fronts and prints made by `code/tools/libgen.py` (rebuildable from the JSON) |
| `library/sheets/` | 12 MB | 143 sheets: 59 characters, 6 animals, 78 set sheets (26 sets × day / golden / night) |
| `library/proofs/` | 5.1 MB | 11 line-ups and the Short 07 regression image |
| contact sheets + Markdown | 3.9 MB | `contact_cast.jpg`, `contact_sets.jpg`, CATALOG, LIST, SET_GUIDE |
| library code in `code/engine/` | 0.8 MB | 26 set modules, parts, props, animals, time of day |
| `assets/cc0/` (shared with the film) | 136 MB | Poly Haven CC0 assets, logged in `assets/cc0/LICENSES.md` |

No meshes are stored for characters or sets: everything is procedural and rebuilt from code and JSON.
