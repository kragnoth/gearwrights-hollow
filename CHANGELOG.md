# Changelog

## Unreleased (beta/blended-biomes)
Needs a new world. Everything in beta/worldbuilding, plus:
- Biomes from different mods run into each other. 96 biomes borrow plants, shrubs and ground cover from similar biomes of other mods, in drifts rather than evenly, and trees spill a chunk or two over a shared border. Marshes, tundra and snowy plains borrow no trees.
- Grass and leaf colours fade over a wider strip between biomes (biome blend 5).
- Made by tools/worldgen/blend_biomes.py; run it again after adding or updating biome mods.

## Unreleased (beta/worldbuilding)
- Kragnoth's mods updated: Blightworks 1.3.0.1, Cog & Cultivar 0.2.28, Hallmarked 1.26.1, Skill Perks 1.9.0, Mob Rules 0.7.2, Rust & Rebar 3.6.2.4, Tarbound 0.68.0, Wasteland Visions 0.24.7, Workbench Wisdom 2.0.6 (all from CurseForge; Skill Perks as a jar until 1.9.0 is there).
- Eight skill trees instead of one: Bulwark, Warpath, Deadeye, Pathfinder, Foreman, Occult, Industry and the Hollow Wheel. Each is drawn as what it is about (a shield, a sword, a bow, a compass...) on its own pixel art, and has its own levels and points, earned by doing what it teaches. Every skill is kept. In an existing world your spent points come back to the matching trees at login, to pick again.
- Every quest chapter has a pixel art scene, and its quests stand in it: the stove quests on the stove, the Dragonslayer on the dragon. Over 30 quests that only showed their chapter's icon have their own.
- Three thief skills after Shadow Walk (Pathfinder). Sneak and right-click a mob with an empty hand to steal something it wears or holds: 20%, 60%, then 90%. If you fail, it attacks.
- Marks of the Maker: the inlay, Seal and Ashen Altar quests now say what to use, on which gear and at what odds; four new quests (two inlays, armour inlays, tempering, sealing). Inlays, Unappraised finds and tempering complete by doing them instead of ticking a box.
- Bad gear can be fixed: one Smith's Stamp in the Assay Anvil replaces a bad mark (Forsaken, Rusted, Broken...) and a Shoddy grade, at the same price for any gear. Its tooltip says so.
- JEI now documents all of Hallmarked: press U on the Assay Anvil for marks, grades, affixes, charms, sets and uniques, on a grindstone for salvage, on a Mountebank's Coffer for parcels and prices.
- Two new quests in Marks of the Maker, The Gear Handbook and Set It Right.
- The Ashen Altar has its own screen, so it works with two-handed weapons. It lays its offerings out on a green cloth, in the screen and on the block, and shows the odds for your piece before you strike.
- Seed and Sprocket: quest text matches Cog & Cultivar 0.2.28 (cross conditions, lucky weeds, seeds from hand harvests, hidden values). Kelp's cross takes watery ground or wetter.
- New quest chapter, The Night Shift (Industry): 15 Blightworks quests from the first bottle of Witherbile to a wither skeleton farm in a Nether foundry. Soil, lens, belt, seasoned loam and grinder kills complete by doing them; the hundred-kill quest counts blighted mobs ground up within 48 blocks of you.
- Three Skulls now names the foundry; this pack has no Nether fortresses.
- Hallmarked: held weapons, tools and bows no longer change max health, so swapping away from one never costs hearts. *of Vigor* gives 2-6% life steal on weapons and tools and 5-15% more healing on bows; *Leeching* can now roll on bows; *Bloodbound* and *Ash-Strung* cost 20% healing instead of a heart; the Blackguard, Free Lance, Frostwarden and Stonewarden set bonuses give life steal instead of health. Gear you already own follows the new values. Armour, trinkets and shields keep their health.
- Mods work together (about 160 new recipes and shared materials; scripts in kubejs/server_scripts/integrations):
  - Metal: the Engineer's Hammer flattens every ingot a Mechanical Press can, brass included, and the Metal Press does the same. Tin now goes through crushing wheels, washing, the SAG Mill and grinding like every other ore. The saw cuts metal rods. Zinc, andesite and industrial iron each have one sheet instead of two.
  - Salvage: Rust & Rebar's rusted metal crushes back to iron nuggets, washing an iron sheet rusts it, IE concrete fills rebar.
  - Timber, tar and cloth: all pines give resin, tar soaks planks, bitumen makes asphalt and conduit binder, the two treated planks convert in a stonecutter; hemp, flax, cotton, yak hair and cattail all weave; bark tans hides into more leather.
  - Animals and the Incursion: fat renders to tallow for candles, lubricant and plant oil; teeth, antlers, shells, starfish, carrion and decorative skeletons all grind into something useful.
  - Table and cellar: venison, duck and syrup from any mod work in any recipe; fruit from every biome makes wine; plant oil fills cooking oil bottles; compost and lime feed the Garden Cloche.
  - Aircraft: hulls, sails, engines and boilers can be built from Create, Immersive Engineering and Aeronautics parts. Turpentine and rocket fuel run the Diesel Generator.
- Buildings: 797 slabs that left chains, lanterns or pots floating half a block away now meet them; loose chains and moss on stairs tidied.

## 1.0.0 Beta (2026-11-30)
First beta. All of Kragnoth's mods in the pack are now released on CurseForge.
- Added Blightworks (Create-powered mob farms) and Kragnoth's Creative Engineering.
- Updated Cog & Cultivar 0.2.21 and Kragnoth's Skill Perks 1.3.1.
- Quest fixes: Tar and Spirits' Someone Was Here, A Coin for the Box, Dead Air and The Sexton's Count now complete on
  reaching the structure (they waited for Tarbound advancements whose structures this pack replaces); Derelict
  Conservatory can be completed again (Cog & Cultivar's conservatories generate, new chunks only).
- Configs from the beta playtest instance; Neko's Deer Creeper resource pack enabled.
- Neko's Deer Creeper gets an Excalibur-style recolour (kubejs/assets).
- Crop Growth perk now also speeds Cog & Cultivar trellis crops, My Nether's Delight crops and fungus colonies (kskills_perks growable tag, in kubejs/data).
- Incision: Eroded Yard replaced by Crimson Forest (needs kskills_perks 1.3.0); its gore growths now appear as flesh pockets in Crimson Forest and Soul Sand Valley with Purger/See/Seer. No more roof-piercing pillars, Thumps or Mooch.
- Cog & Cultivar 0.2.17. Hallmarked: appraisal on. Tarbound anti-magnet radius 4. Champion/elite mobs drop Hallmarked parcels.
- Nether research stations now stand on cavern floors instead of inside or on top of the netherrack.
- Nether foundry no longer leaves invisible structure-void blocks in the world.

## 1.0.7 Alpha (2026-11-26)
- Terrain: old terrain-overhaul leftovers removed; vanilla terrain softened (lower mountains, fewer cliffs/overhangs). New chunks only.
- Villages and abandoned villages no longer generate in steep biomes.
- Houses: no terrain inside rooms/attics; village and stronghold houses stand on a stone foundation (no air gaps on slopes).

## 1.0.6 Alpha (2026-11-26)
- Updated Cog & Cultivar 0.2.16, Hallmarked 1.20.3, Wasteland Visions 0.24.5.
- Creative Engineering left out for now.
- New stack script: most items stack to 64 (not tools, armour or filled buckets).
- Cultivar weeds on; Occult Foundry vision spawns less often; worldgen data cleanup.

Earlier history: https://github.com/kragnoth/dying_world (PROGRESS.md).
