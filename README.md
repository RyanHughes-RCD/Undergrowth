# Undergrowth (working title)

A cozy top-down pixel-art garden in a forest clearing, framed by a shrub treeline, with a little pool and its streams at the centre. The design for the garden (plant, grow overnight, harvest) is in `design/garden_rework.md`.

The rework was built in phases:

1. Removed the old systems: creatures, geodes, relic fields, wild spawning and the Spirit Well.
2. Added the core loop: soil, seed packets, growth, harvest, coins and the morning check.
3. Added companions, decor that does something, relic ornaments and garden beauty.
4. Added long-term goals: collections, cross-pollinated colours, commissions and daily orders, visitors drawn by plants, and Room to grow for coins.
5. Replaced the Old Log with water (first a spring, now a 2×2 pool) and its streams, plus weather, the moon, soil spread by the tides, soil maturity and digging channels.
6. Visitors who stay: mementos instead of tracks, residents who live in the garden while their conditions hold, and the Stump, which takes offerings.
7. Epic and Legendary seeds, and the wishing well.
8. Landscape: trees, water, large plants and structures that make their own soil. Soil bags are retired.
9. The orchard: four tiers of crop plant per school, whose regrowing crops are the currency for the next tier.

## Running it

`web/` is a dependency-free JavaScript game. It reads all its data from `Resources/` (`tuning.json`, `Content/*.json`, `Sprites/`).

```bash
python3 tools/build_web.py
```
```bash
python3 -m http.server -d dist 8000
```

Then open <http://localhost:8000>.

- **Live:** the workflow `.github/workflows/pages.yml` builds and deploys it to GitHub Pages on every push that touches `web/`, `Resources/` or the build script. One-time setup: repo **Settings → Pages → Source: GitHub Actions**.
- **On iPhone:** open the Pages URL in Safari, tap Share, then *Add to Home Screen*. It launches full-screen like an app.
- **iOS:** the native iOS app and its Swift package were retired with the garden rework; the web game is the only version. (They're in git history before this change if a native port is wanted later.)
- **Saves:** stored in the browser's `localStorage` (`undergrowth.forest.v1`). Safari may clear them after a long period without visiting.

## Saves from before the garden

The garden is a new game, so older forests aren't carried over:

- A version 7 garden is upgraded in place to version 9: the Old Log becomes the pool (the emptiest 2×2 block around it), streams are laid around it (only over open ground), and existing soil starts at level 2 (Settled).
- A version 8 garden had a spring landmark at the head of its streams. It becomes the pool: the emptiest 2×2 block around the spring's tile turns to water, whatever was on it (decor goes back to the Bag).
- When the game loads a save older than version 7, it copies it, untouched, to `undergrowth.forest.v1.archive.v<old version>` (for example `…archive.v6`) and starts a fresh garden.
- The fresh garden keeps the old save's **Field Guide discoveries**. A card says so once ("A fresh garden").
- Developer test saves do the same under their own key.
- A save from a newer version is kept aside as `….newer`; one that can't be read is kept as `….corrupt`.

## The garden (web)

- **The clearing:** a small 5×8 clearing in the middle of the 40×56 forest (`tuning.json` → `grid`, `clearing`). After the pool, its streams and the edge debris that leaves about 30 open tiles, so the starter kit and the first few days of buying fill it and Room to grow matters.
  - At full zoom-out the whole clearing and a thin treeline border fit the play area both ways (`visuals.viewBorderTiles`), at a crisp whole-pixel scale. Spare room shows more treeline.
  - Drag to look around; pinch to zoom in.
- **The pool:** the river rises from a 2×2 block of water at the centre of a new garden (`state.pool`). The only landmark is the Stump, found later (see Room to grow). The neighbours' board and the Store are under **Notes** in the bottom bar.
- **Streams** (`tuning.json` → `water`): the pool sends out 6–7 water tiles in at least two distinct streams, either leaving in different directions or forking. They meander at random (deterministic from the garden seed) and never touch except where they fork. Water can't be planted, amended or decorated. Tap any water for its card and the forecast.
- **Weather and the moon** (`weather`, `moon`): each local day is Clear, Cloudy, Rain or Storm, drawn from the garden seed (it tends to repeat yesterday's). The moon is the real moon's phase that day, one of eight. The **weather button** in the HUD (and a water tile's card) shows the forecast: today and tomorrow, with the **water level** for each and what it means for the soil at each tide that day.
- **Seasons** (`seasons`): the real calendar's season, by local month (meteorological: winter is December to February; `seasons.hemisphere` can be `south`). The weather button shows it, and the forecast card says what it means. Developer mode can pin a season.
  - **Weather:** each season has its own odds (`weather.seasons`): showery springs, clear summers with the odd storm, grey wet autumns, and snow, which only falls in winter and keeps the water low.
  - **Treeline:** its shrubs and floor change colour (`visuals.seasons`, palette swaps): blossom in spring, as drawn in summer, red, orange and gold in autumn, snow in winter.
  - **Seasonal plants** (plants.json `season`): two per season, only in the mystery-seed mix in their season (Crocus and Fiddlehead Fern in spring, Sunflower and Wild Strawberry in summer, Aster and Chicken of the Woods in autumn, Frost Cap and Winterberry in winter). They aren't part of a school's Field Guide set, so a set never waits a year.
  - **Seasonal visitors** (visitors.json `season`): the Robin (spring, Fiddlehead Fern), Dragonfly (summer, Sunflower), Hedgehog (autumn, Chicken of the Woods) and Stoat (winter, Winterberry). Out of season they don't come and their interest holds; one living here leaves when its season ends (a `season` stay condition) and may come back the next year.
  - Their art was drawn with PixelLab; the pictures are in `design/art/seasons/` and `tools/import_season_art.py` turns them into sprites.
- **Water level** (`water.levels`): the day's power (weather + moon, below) sets the water Low, Normal, High or Flood. Low water sits well inside its channel and shows a strip of bank (the grass or soil beside it) with a dark wet edge; Normal shows a thin strip; High fills the channel; a Flood spills a little over the banks. The water tile card names today's level, and developer mode can pin the level shown.
- **Tides** (`tides`): every six hours (local 00:00, 06:00, 12:00 and 18:00) the tide turns and soil spreads from every patch that touches the water, so there's something new at every visit. The day's power is its weather power plus the moon's (a storm on a full moon is 3.7; a clear new-moon day is 0); the spread uses power + 0.6 (`basePower`), so even a still day moves a little. Time away catches up, up to 28 tides (a week).
  - **Patches:** a patch is soil of one school joined side by side or corner to corner (never across water). If even one of its tiles is on a bank (touching water), the whole patch can spread, from any of its tiles, in any direction. A patch with no tile on a bank (an island) stays its size: it never grows, though a watered patch next to it can still eat into it.
  - Outward: each tile of a watered patch may spread to an open neighbour that isn't already its soil (20% × (power + 0.6), at most 80%).
  - Along the bank: its bank tiles may also spread to a neighbouring bank tile, so it grows up or down the stream (55% × (power + 0.6), at most 80%).
  - In a simulation, one Shimmer tile on a bank covered nearly a whole three-expansion garden in about six days.
  - Never through the water: a step to a corner tile is only allowed when neither tile beside it is water, so soil can't slip across a bend. Soils on opposite banks stay apart, **unless the water is High or in Flood**: then each bank tile with soil has a 10% (High) or 25% (Flood) chance to carry it straight across to the far bank.
  - A tile resists another school's soil by its maturity, and more with a plant on it: it holds with chance resist / (resist + 1.6), where resist = its level (0 for plain) + 1.5 with a plant. A Deep tile holds about 71% of the time (about 77% with a plant), a little softer than before (`hold` was 1.2), so borders between schools keep shifting slowly. The return card reports the tides since your last visit: how many tiles changed, any crossings and how much soil matured.
  - A plant whose tile changed school keeps growing, slowly (`garden.soil.wrong`, 35%).
- **Soil maturity** (`garden.soil.levels`): soil is Fresh, Settled, Rich or Deep (levels 1–4). Each tide a tile keeps its soil, it has a 50% chance to go up a level (`tides.matureChance`), so about a level every 12 hours: Deep in under two days. On a plant's own soil each level above 1 adds 6% growth speed, and from Rich it gives +1 produce. Each level looks more strongly of its school, with deeper colour and darker shadows, and grows more little details (`visuals.soilDetails`: a tile has one with an 8%, 20%, 40% or 65% chance by level): tufts and clover on Verdure, wildflowers on Bloom, tiny caps and puffballs on Spore, glowing moss and foxfire on Glow, crystal shards and glinting pebbles on Shimmer, ghost-flowers and little cairns on Spirit. Details stay put on their tile and hide under anything standing there. A tile card shows the level.
- **Digging channels** (`water.dig`): tap an empty tile beside the water and choose *Dig a channel*. It becomes water and its soil is lost. It costs 15 coins, then 5 more for each channel dug before. New banks let the tides reach new ground.
- **The opening** (no guided tutorial, no instructions):
  - The clearing is a little grotto: mossy rocks, ferns and roots along its edge (`start.scenery`). This debris blocks its tile; tap it and choose **Clear it away** (free) to open the ground. Wild features from Room to grow can't be cleared.
  - An old seed tin waits by the log (`start.tin`). Tapping it shows the words on its lid, then five quiet questions with four answers each (`Content/opening.json`). No answer names a school or a mechanic. Each answer adds weight to one or two schools.
  - The highest total chooses the garden's starting school, and the runner-up adds a little. The tin holds a starter set (`garden.starterSet`):
    - 4 Common seeds of that school and 2 Common seeds of the runner-up;
    - landscape pieces: a tree and a large plant of the school, and a large plant of the runner-up (`starterSet.landscape`). Placing them is how a garden gets its first soil.
  - A new garden also starts with 20 coins (`garden.startCoins`).
  - `python3 tools/check_opening.py` checks the weights: every school can be chosen, and over every possible set of answers the shares are 13–19%.
- **The foraging patch** (`tuning.json` → `forage`, on by default): plain finds turn up by chance on the clearing's outer ring, by the treeline. They are Brown Button Cap, Clover, Sorrel and Meadow Daisy.
  - Every hour of game time has a 30% chance of one, up to 3 waiting at once.
  - Away time counts (up to 48 hours).
  - Which hour gets a find, its tile and the item are hashed from the garden seed and the hour, so it's deterministic.
  - Tap one to pick it. `forage.enabled: false` turns the patch off.
- **Decor:** props bought in the Store go in the Bag under Decor. Place one on an open tile, then tap it to move it, recolour it or put it away.
- **Room to grow:** a line of Store upgrades (`expansion`). Each purchase clears **one side the player chooses**: top, bottom, left or right.
  - That side's trees step back 3 rows (`sideTiles`). A side already at the forest's edge can't be chosen.
  - On the 5×8 start, the top or bottom gives 15 tiles and a side gives 24.
  - **The new ground isn't empty.** Along the old edge it uncovers a 4-tile patch of one school's soil (`wildSoilTiles`), a different school each time in an order shuffled by the garden seed. Beside it is that school's **wild feature**: Mossy stone, Glowing flowers, Wild flowers, Old oak, Crystal outcrop or Misty pine.
  - **The second purchase also finds the wishing well:** a 2×2 well on the new ground, beside that tier's feature (see The wishing well). Gardens that had already bought it twice get the well on four free tiles with no soil.
  - **The first purchase finds the Stump instead of a feature:** a 2×2 stump on the new ground, beside the soil patch (see Visitors who stay). That school's feature turns up later in the cycle. Gardens that had already bought Room to grow get the Stump on four free tiles with no soil, near the clearing's edge.
  - Features can't be moved or bought, and add 3–4 beauty each. Tap one to see what it is. A card names what was found, and the new soil is highlighted.
  - **The river follows.** A point on the newly revealed outer edge is picked at random; from the water tile nearest it, a stream winds out to that edge, through a random bend midway. It takes the cheapest route: around plants, decor, features and the tin where it can, through them where it must (their soil is lost, plants and debris are gone, decor goes back to the Bag). The new water is highlighted and the card says so.
  - The foraging patch moves out with the treeline on its own.
  - It's deterministic from the garden seed and the purchase.
- **Field Guide:** tabs for Plants and Mushrooms (the Plant & Fungi Catalogue), Colours and Visitors. Unfound entries are silhouettes. An entry you can grow also has its growing notes (soil, grow time, price, where its seeds come from, its set, good neighbours), and while unfound it hints at where to look (a sparkle). Plants and Mushrooms open with the collections. (There used to be a separate Garden tab with just the growable plants; its notes now live on these entries.)
- **Time:** the real local clock (`tuning.json` → `clock`). Everything runs on timestamps, so the garden catches up when the game reopens.

## Landscape (web)

Trees, water, large plants and structures (`Content/landscape.json`, `tuning.landscape`): 61 pieces, about ten per school plus neutral paths and crossings. They're the main way to shape the garden, and the only way to make soil.

- **Buying and placing:** the Store's **Landscape** tab (first) lists every piece by kind (Trees, Water, Large plants, Structures), with a school filter and a Paths filter. Bigger pieces open with the beauty tier (`beauty` on a piece). A piece goes into the Bag; **Place** it, then tap a lit tile. The footprint is centred on the tap (just above-left of it for even sizes).
- **Footprints are reserved:** a piece takes its final footprint (`size`) from the day it's placed. A sapling that will become a 3×3 giant claims all nine tiles at once, so it never runs out of room. Nothing else can go on those tiles.
- **Growth** follows the piece's `plan`, by real time since it was placed:

  | Plan | Stages (hours after placing) | Used by |
  |---|---|---|
  | tree | sapling 0 · young 18 · grown 60 | 1×1 and 2×2 trees |
  | giant | sapling 0 · young 24 · grown 96 · ancient 336 (14 days) | one 3×3 tree per school: Shelfback Elm, Lantern Willow, Petalfall Tree, Old Oak, Crystal Birch, Weeping Yew |
  | plant | young 0 · grown 18 | large plants |
  | slow | young 0 · grown 48 · ancient 168 | the Toadstool Circle (3×3) |
  | fixed | built 0 | water, structures, the Fallen Giant |

- **Making soil:** a piece with a school turns its footprint to that soil when placed. Then at every tide it spreads it: each of its `tries` has a 50% chance (`tryChance`) to turn the nearest tile within `aura` tiles of its footprint that isn't that soil yet. The tile resists by its maturity and any plant on it, as with the tides.
  - Aura and tries grow with the stage: 1 and 1 for a sapling or young piece, 2 and 2 grown, 3 and 3 for an ancient giant.
  - Pieces of different schools near each other compete for the tiles between them.
  - Soil a piece made stays if the piece is dug up.
- **Water pieces count as water** (basins, seeps, troughs, pools, springs, barrels, fountains): tiles beside them are banks for the tides, so a patch touching them spreads like one touching the stream. They can't be dug from, though: channels still lead only from the river.
- **Crossings** (Footbridge, Stepping-stone Ford) go on water tiles. **Paths, walls and the swing** have no school and make no soil.
- **Beauty:** each piece adds its stage's `beauty` (a sapling 1, an ancient giant 10).
- **Tap a piece** (on its own tiles; a canopy over the row above lets taps through) for its page: stage, when it grows on, the soil it spreads, and **Dig it up** (back to the Bag; its growth is lost).
- **The Field Guide's Landscape tab** fills in as you place each piece.
- The river avoids pieces where it can. If Room to grow's stream must cross one, the piece goes back to the Bag.
- Placeholder art for every stage (`landscape.<id>.<stage>`) comes from `tools/gen_landscape_sprites.py`.

## The orchard (web)

Crop plants (`Content/landscape.json` kind `crop`, `tuning.orchard`): four tiers per school, 24 in all. They're placed like landscape pieces and bear a crop over and over. Each crop is a currency.

| School | Tier 1 (1×1) | Tier 2 (1×1) | Tier 3 (2×2 tree) | Tier 4 (2×2 tree) |
|---|---|---|---|---|
| Spore | Button Patch → Button Caps | Oyster Log → Oyster Mushrooms | Truffle Oak → Truffles | Morel Elm → Golden Morels |
| Glow | Glowberry Bush → Glowberries | Lantern Gourd Vine → Lantern Gourds | Moonplum Tree → Moonplums | Starfruit Willow → Starfruit |
| Bloom | Berry Bramble → Wildberries | Rosehip Shrub → Rosehips | Honey Pear Tree → Honey Pears | Sunpeach Tree → Sunpeaches |
| Verdure | Mint Patch → Mint Sprigs | Pea Arbour → Peapods | Apple Tree → Apples | Walnut Tree → Walnuts |
| Shimmer | Sugar-crystal Reeds → Sugar Crystals | Prism Grape Vine → Prism Grapes | Glass Cherry Tree → Glass Cherries | Rainbow Fig Tree → Rainbow Figs |
| Spirit | Mist Currant Bush → Mist Currants | Ghost Gooseberry → Ghost Gooseberries | Elderberry Tree → Elderberries | Dreamplum Tree → Dreamplums |

- **A currency ladder:** the Store's **Orchard** tab sells tier 1 for 15 coins. Each higher tier costs the crop of the tier below, of the same school: 20, 40 and 60. Each row shows how much of its price you have.
- **Own soil only:** a crop plant can only be placed where every tile of its footprint is its school's soil, so the landscape comes first. Its footprint is reserved like any landscape piece, and the tides and other pieces never change the soil under it.
- **Growing and bearing:**

  | Tier | First crop | Then | Crop per pick | Sells for |
  |---|---|---|---|---|
  | 1 | 6 hours | every 4 hours | 3 | 2 |
  | 2 | 1 day | every 8 hours | 2 | 5 |
  | 3 | 3 days | every 12 hours | 2 | 12 |
  | 4 | 5 days | every 24 hours | 2 | 30 |

  A ripe plant shows its fruit and sparkles: it's drawn as its grown sprite with a fruit overlay on top (`landscape.<id>.fruit`, only the fruit, same size and anchor), so the fruit can be redrawn on its own. **Tap it to pick**; the next crop starts then.
  - **Half come up mirrored:** each crop plant has a 50% chance (`orchard.mirrorChance`) of being placed flipped left to right, fruit and all, for variety. A crop waits on the plant until picked (nothing spoils), but doesn't stack up.
- **Tier 4 is a long climb.** With one plant per tier, going from a tier-1 plant to buying tier 4 takes about 26 days. Three plants per tier takes about two weeks. Even twelve tier-1 plants and eight of each higher tier, which needs a lot of soil, space and coins, takes about ten days.
- **Crops** (`produce.<school>.<tier>`) go into the Bag under Orchard crops. They sell to the Store, and the wishing well takes them; they count for their school's focus.
- The morning card says how many crop plants have a crop waiting. Developer mode's *Grow all plants now* ripens them too.
- A crop plant's page shows when its next crop comes and has a **Pick** button. Digging it up returns it to the Bag (its growth is lost).
- Placeholder art (each stage, a ripe `fruit` sprite, and a crop icon) comes from `tools/gen_landscape_sprites.py`.

## Growing things (web)

The core loop: choose a seed packet, plant it on a tile you choose, watch it grow through its stages, harvest it (produce, and usually seeds back), sell the produce, and decide what to plant next. Plants are defined in `Resources/Content/plants.json` (kept by hand) and every number is in `tuning.json` → `garden`.

- **Why a hand-kept JSON file:** a plant has a nested shape (companions, varieties) and there are only about twenty, so one readable file is easier to edit and review than spreadsheet columns.
  - The art, names and Field Guide text come from the Plant & Fungi Catalogue: each plant names the catalogue item it yields (`item`).
  - Numbers live only in tuning, keyed by plant id.
- **Soil:** every clearing tile has one soil: plain, or one of the six schools (saved as `state.soil`; plain isn't stored).
  - **Soil comes from the landscape.** Trees, water, large plants and structures each make their school's soil (see Landscape). The tides spread it further, and Room to grow uncovers a wild patch of soil with each purchase.
  - **Soil bags are retired.** The Store no longer sells them, and the tin no longer holds them. Bags left in an older save are traded back for coins when it loads: 20 per school bag and 2 per Garden loam (`garden.amendments`). A card says so once.
  - The tile shows its soil: plain is grass, and a school's soil is its ground tile (`tile.<school>.3a/b`).
- **Growing well:**
  - On its own school's soil a plant grows at normal speed (`soil.preferred` 1).
  - On plain soil it grows at 0.6× (`soil.plain`): a 3-hour Marigold takes 5 hours, still inside a six-hour visit.
  - **On another school's soil it can't be planted.** A plant that crawls along at a third of its speed looks broken, and refusing teaches the rule at once. In planting mode its own soil glows brightly, plain ground faintly and other soil not at all. Tapping a wrong tile says which soil the plant likes.
- **Stages:** seed, sprout, bud, then ready (at 15% and 45% of its growth, `garden.stages`).
  - Seed and sprout share the generic art, and the bud is the plant's own (`plant.bud.<key>`; fungi got buds too).
  - **A plant only flowers when it's ready to pick:** it shows its bud until then, and the plant itself (in its colour) once it's ready. Everything that looks for blooming plants (visitors' interest, beauty, cross-pollination partners, self-seeding) looks for ready ones.
  - A ready plant sparkles and bobs. It waits there for as long as it takes: nothing wilts or dies.
- **Timing is deterministic:**
  - Each plant stores `grown` (ms of normal-speed growth), `since` and `rate`. Its progress at time t is `(grown + (t − since) × rate) / need`.
  - Rates only change through player actions (planting, harvesting, soil, decor). Before any of them every plant banks its growth (`Game.rebase`), so time away is a straight line.
  - Reloading gives the same times.
- **Harvest:** tap a ready plant.
  - You get `yield` produce (the catalogue item) and seed packets: `seeds: [always, chance of one more]`.
  - Every plant leaves its tile when it's picked; nothing regrows in place. Plant again from the seeds it gives back.
  - The first harvest of each plant adds it to the Field Guide's **Garden** tab.
- **Coins:** the one currency.
  - The Store's **Sell** tab buys produce (each plant's `sell` price) and anything foraged (`garden.sellByRarity`), one at a time or everything at once.
  - Coins buy seed packets (**Seeds**), the day's soil (**Soil**), decor (**Decor**) and **Room to grow**.
- **The morning check:** on opening after 4 hours or more of real time away (`garden.morning.minAwayHours`), a short card names everything ready to harvest and when the next plant will be. Ready plants are highlighted.
  - At most one small surprise per local day (`surpriseChance` 0.7), chosen from the garden seed and the day, among what's possible right now.
  - **A self-seeded seedling:** a blooming plant seeds a neighbouring open tile it can grow in, and a sprout appears there.
  - **A visitor's gift:** a resident leaves its gift seeds in the Bag.
  - **A rare colour:** a ready plant turns out to be one of its colour varieties, just this once.
  - The weights are 3, 4 and 2 (`morning.weights`).
  - Developer time skips don't trigger the card; **Come back after…** does.

### Seeds are blind pulls

Seed packets are named only by school and tier: "Common Bloom seeds", "Uncommon Shimmer seeds", "Rare Spirit seeds", "Epic Glow seeds", "Legendary Verdure seeds" (`seeds.<school>.<tier>`, `garden.packets`). Each is its own item in the Store: one row per packet, with its own art (plain paper, green trim, gold foil, violet with a seal, an iridescent border), grouped by tier, with a filter by school.

- **Planting rolls the plant.**
  - First a tier is drawn by the packet's odds, then a plant evenly among that school's seed plants of that tier. A tier with none steps down.
  - Better packets have better odds, never a sure thing: every packet keeps a chance of a common plant, and none is certain of any tier.
  - The seedling stays a mystery ("Bloom seedling, what will it be?") until its bud shows. Its card gives only when it buds, since the ready time would give it away.

  | Packet | Price | On the shelf | Common | Uncommon | Rare | Epic | Legendary |
  |---|---|---|---|---|---|---|---|
  | Common | 5 | from the start | 80% | 17% | 3% | | |
  | Uncommon | 12 | Tended | 40% | 48% | 12% | | |
  | Rare | 28 | Pleasant | 15% | 45% | 40% | | |
  | Epic | 60 | Lovely | 8% | 27% | 40% | 23% | 2% |
  | Legendary | 120 | Charming | 4% | 14% | 32% | 38% | 12% |

  - Only Spore and Verdure have a Legendary plant, so elsewhere a Legendary pull steps down to Epic.

- **Harvests return seeds of the plant's own school and tier.** A rare plant gives Rare seeds, so lucky pulls compound slowly.
- **Every seed is a mystery seed:** there are no named packets. The former gift-only plants (Spore Lantern, Moonpetal, Foxglove, Canopy Bells, Prismbell, Wispwillow) are Rare plants in their school's packets. Visitors give mystery packets, and colour varieties breed back to mystery seeds of their plant's school and tier. Named packets left in an older save become mystery packets of the same school and tier when it loads.
- **The plants**, by school and tier (`plants.json` `tier`):

  | School | Common | Uncommon | Rare |
  |---|---|---|---|
  | Spore | Ink Cap (2h) | Velvet Shank (4h) | Morel (9h) |
  | Glow | Foxfire Button (4h), Honey Mushroom (4h) | Lantern Flower (8h) | Glowcap (9h) |
  | Bloom | Marigold (3h), Cornflower (6h) | Lavender (6h) | Anemone (8h) |
  | Verdure | Wood Sorrel (3h) | Hosta (6h) | Hellebore (10h) |
  | Shimmer | Jewelweed (5h) | Glassbell (5h) | Prism Rose (9h) |
  | Spirit | Wisp Cap (5h) | Mistbell (6h) | Ancestor's Lace (9h) |

  - Grow times are on the plant's own soil. Commons and uncommons are ready within 6 hours, so a visit every six hours always finds something; rares take 8–10.
  - Commons sell for 3–7 coins, uncommons for 6–11 and rares for 13–16.
  - Commons and uncommons return 1 seed plus a 50% chance of another; rares return a 50% chance of one; the former gift plants 1 plus a 25% chance. Seeds come back as mystery seeds of the plant's school and tier.
  - **Epic and Legendary plants** are the catalogue's Very rare and Legendary finds, with their own art and buds:

    | School | Epic | Legendary |
    |---|---|---|
    | Spore | Ring Morel, Crown Puffball | Ancient Sporecrown |
    | Glow | Moonlight Morel, Starlight Bonnet, Starspore | |
    | Bloom | Dawn Peony, Petalwhirl | |
    | Verdure | Greenheart Vine, Heartleaf Canopy | Heartwood Sapling |
    | Shimmer | Rainbow Eucalyptus, Opaline Shelf | |
    | Spirit | Cave Lily, Ghost Orchid, Deeproot Lantern, Corpse Flower, Amethyst Deceiver | |

    Epics grow in 12h, yield 3, sell for 22 and return a 35% chance of Epic seeds. Legendaries grow in 16h, yield 4, sell for 40 and return a 20% chance of Legendary seeds. They aren't part of the Field Guide collections, so the sets (and the relics) are as before.
  - Every plant's numbers are in `tuning.json` → `garden.plants`.
- **The first morning:** the tin's 6 packets fill 6 tiles. The first harvests sell for about 30–60 coins, enough for the next round of Common seeds or a bag of the day's soil.

## Companions, decor and beauty (web)

- **Companion planting:** each plant has two neighbour rules (`companions` in `plants.json`). When the named plant grows in one of its 8 neighbouring tiles, at any stage:
  - a **speed** rule makes it grow ×1.25 (`garden.companions.speed`; several stack, up to ×1.5);
  - a **yield** rule adds 1 produce at harvest.
  - Rules pair plants across schools on purpose (Marigold and Cornflower, Ink Cap and Wisp Cap, Lantern Flower and Foxfire Button…), so planning a mixed bed pays.
  - **Discovery:** a rule is found the first time it's active at a harvest. A toast says so, and the plant's Field Guide page then lists it under "Good neighbours"; unfound rules stay hidden there.
  - Before that, a plant's card only says "It seems happy here."
- **Decor does something** (by kind, `garden.decor.kinds`; the kind is a column in the Offerings sheet):

  | Kind | Pieces | Beauty | What else |
  |---|---|---|---|
  | path | Stepping stones, Gravel path | 1 | lies flat; things are drawn over it |
  | fence | Twig fence | 1 | |
  | bed | Raised bed | 2 | holds a plant (plant in it like a tile; its soil is the tile's) and gives +1 produce |
  | planter | Flower planter | 3 | |
  | lantern | Glow lantern, Crystal lamp, Mushroom lamp | 2 | glows at dusk and through the night |
  | bench | Mossy bench, Log stool | 2 | |
  | feature | Birdbath, Fairy ring, Wind chime, Root arch, Pebble cairn | 3 | |
  | ornament | the six relics | 4 | plants of its school in the 3×3 around it grow ×1.2 |

  - Decor is placed, moved and put away by hand. A raised bed with a plant in it stays put until it's harvested or dug up.
  - Tapping a placed piece says what it does.
- **Relics are ornaments now:** the six relics (`Content/relics.json`, one per school) are decor of kind `ornament`. They're earned by completing a school's collection (phase 4); developer mode can give them.
- **Garden beauty** (`garden.beauty`): 3 × each distinct plant growing + 1 × each plant in bloom (ready to pick) + every placed decor's beauty.
  - It's never shown as a number: the HUD shows a named tier with a leaf meter. The tiers are Bare, Tended (8), Pleasant (20), Lovely (36), Charming (56) and Enchanting (80).
  - The best tier ever reached is kept (`state.beautyBest`) and never relocks.
  - Reaching a tier shows a gentle card naming what it put in the Store. Tiers open better seed packets (Uncommon at Tended, Rare at Pleasant) and some decor ('Needs beauty tier' in the Offerings sheet): Flower planter and Wind chime at Tended, Birdbath and Mushroom lamp at Pleasant, Fairy ring and Crystal lamp at Lovely, Root arch at Charming.
  - Locked items show in the Store as silhouettes ("Opens with a lovely garden").
  - A first bed of two or three kinds with a bench reaches Tended on day one. Pleasant takes about five kinds or a few pieces of decor, Lovely most of the clearing, and Charming or Enchanting need Room to grow.

## Long-term goals (web)

- **Field Guide collections:** each school's set is its seed plants and its gift plant (Spore 4, Glow 5, Bloom 5, Verdure 4, Shimmer 4, Spirit 4).
  - Harvest every plant in a set once to complete it. The reward is that school's relic ornament (the only way to earn one) and 150 coins (`garden.collections`).
  - The Field Guide's Plants and Mushrooms tabs open with each set's progress and the relic as a silhouette until earned. A set member's page says whether you've grown it.
- **Cross-pollination and colour varieties** (`plants.json` varieties, `garden.varieties`):
  - Harvest a plant while a blooming (ready) plant of the same family is in one of its 8 neighbours. The same kind counts, and the families are caps, daisies, bells, clovers, spikes and willows.
  - With a hidden chance (12%) you also get one of its colour varieties itself (the produce, worth double and collected in the Colours tab), one not yet found first.
  - There are 14 varieties, one per common and uncommon plant: Lemon Marigold, Pink Cornflower, Lavender Ink Cap, Golden Hosta and so on.
  - A variety grows like its plant and breeds true. Its produce sells for twice as much and has its own entry in the Field Guide's **Colours** tab (a hint shows until found).
  - Variety colours are palette swaps computed at load: every vivid, non-green colour of the plant's sprite takes the variety's hue, and the greens too for leafy varieties (`varietySwap` in `core.js`), so no extra art is needed.
  - In a simulation, a bed of seven Marigolds harvested daily gave a Lemon Marigold packet on about 1 in 9 harvests.
- **The Notes board** (the old Old Log board) has two kinds of request (Offerings sheet). Its button sparkles when something there can be delivered.
  - **Commissions** (`commission`) are ten one-off requests for things you grow, paying 40–300 coins. Some open Store items: "A basket for the log" opens the Raised bed, "Something blue" the Birdbath, "Lantern-light" the Glow lantern. Later ones need a beauty tier, colour varieties or gift plants.
  - **Daily orders** (`order`) are two small orders each local day, at about 1.5× the sell price. They're chosen from the garden seed and the day among orders for produce you've already harvested (`garden.orders.perDay`).
- **Visitors who stay** (`Content/visitors.json`, `tuning.visitors`, design notes in `design/visitor_residency.md`): fifteen animals in three tiers. They leave **mementos** while they court the garden, then **move in** and live there for as long as their conditions hold.
  - **Interest:** every 30 minutes of game time (time away counts), a visitor's interest rises by 1.5 while every plant it likes is in bloom (ready to pick), and falls by 0.5 otherwise.
  - **Mementos:** in its time window, at 10 interest it makes its first visit, and later visits need 20 (early), 40 (settled) or 60 (mystical). A visit has a 35% chance per check, at most once a day. Visits are never seen: each leaves the next of its mementos (1 for early visitors, 3 settled, 4 mystical). Each memento hints at one of the conditions it needs to stay, in its own words, and never names a number.
  - **Moving in:** on the visit after its last memento, it moves in if every condition holds. If not, it leaves a plainer hint about one condition that isn't met.
  - **Staying:** a resident stays while every condition holds and leaves at the first check where one doesn't (strictly, no grace period). It leaves a parting memento that names what broke. Coming back takes one visit with the conditions met again.
  - **Conditions** (`stays`):
    - **soil:** a patch of a school's soil at a maturity level: 4 tiles joined side by side (`tiles`) or a full 3×3 (`shape`). **One soil tile counts for one resident only:** moving in claims the patch, and other residents can't count those tiles. If a patch breaks but another unclaimed one fits, the resident moves to it.
    - **bed:** a raised bed with a named plant in it, at any stage. Plants never wilt, so a ready plant left unharvested holds the condition. Harvesting it ends it.
    - **beauty:** the garden's beauty tier now (not the best ever reached).
    - **resident:** another visitor living there.
  - **What residents bring:** 2 mystery packets of their school the first time they move in (Uncommon from early visitors, Rare from settled, Epic from mystical), the morning card's gift surprise, and **a buff for the whole forest** while they live here (`visitors.json` `buff`):

    | Visitor | Buff |
    |---|---|
    | Woodlouse, Firefly, Bumblebee, Mossback Hare, Glasswing Butterfly, Will-o'-Wisp Fox | their school's plants grow 10% faster everywhere |
    | Cave Salamander | soil matures faster at every tide (+15%) |
    | Glowmoth | orchard crops regrow 20% faster |
    | Ruby-throated Hummingbird | rare colours turn up 1.5× as often |
    | Red Squirrel | harvests have a 25% chance of an extra seed packet |
    | Prism Moth | wishes at the well are luckier |
    | Barn Owl | landscape spreads its soil faster (+15% per try) |
    | Lanternback Stag | every plant grows 10% faster |
    | Mirrorshell Tortoise | the tides spread soil 25% further |
    | Mist Crane | orchard plants give 1 more crop per pick |

    Buffs stack. An orchard crop's regrow time is fixed when it's picked, so a resident leaving never un-ripens a crop. The Field Guide's Visitors tab opens with what your residents give the forest, and each visitor's page names its buff once it has lived with you.
  - **Residents roam:** in their own time of day they wander the forest, never blocking a tile: every 40 seconds of game time they set off for a new spot (`visitors.roam`), walk there over 14 seconds facing the way they're going, and linger. Most spots (70%) are within two tiles of what drew them: their own soil patches, the plants they like and the plants their raised beds need. About 10% are out among the trees just past the clearing, and the rest anywhere in the garden. Visitors with `flies` (insects and birds) glide without hopping and may cross water. The rest of the day they rest on their patch. Tap one for its Field Guide page.
  - **News:** mementos, arrivals and departures appear on the morning card, or on their own card when there's no morning card.
  - **The Field Guide's Visitors tab** shows a silhouette until a visitor has lived in the garden. Its page lists every memento it has left, then the plainer hints and partings since. A sparkle marks a silhouette that has left mementos.
  - Old saves: tracks are gone. A befriended visitor has already left all its mementos (and its gift), so it moves in at its next visit if it can stay.
  - Everything is seeded from the garden, the visitor and the time, so it's deterministic.

  | Visitor | Tier | School | Courted by (blooming) | Time | Stays while |
  |---|---|---|---|---|---|
  | Woodlouse | early | Spore | Ink Cap | day | 4 joined Spore tiles, Settled+ |
  | Firefly | early | Glow | Foxfire Button | dusk | 4 joined Glow tiles, Settled+ |
  | Bumblebee | early | Bloom | Marigold, Cornflower | day | 4 joined Bloom tiles, Settled+ |
  | Mossback Hare | early | Verdure | Wood Sorrel | dawn | 4 joined Verdure tiles, Settled+ |
  | Glasswing Butterfly | early | Shimmer | Jewelweed | day | 4 joined Shimmer tiles, Settled+ |
  | Will-o'-Wisp Fox | early | Spirit | Wisp Cap | dawn | 4 joined Spirit tiles, Settled+ |
  | Cave Salamander | settled | Spore | Velvet Shank, Ink Cap | night | 3×3 Spore, Rich+ · bed with Velvet Shank · Woodlouse lives here |
  | Glowmoth | settled | Glow | Lantern Flower, Honey Mushroom | night | 3×3 Glow, Rich+ · bed with Lantern Flower · Firefly lives here |
  | Ruby-throated Hummingbird | settled | Bloom | Lavender | dawn | 3×3 Bloom, Rich+ · bed with Lavender · Tended+ |
  | Red Squirrel | settled | Verdure | Hosta, Wood Sorrel | day | 3×3 Verdure, Rich+ · bed with Hosta · Mossback Hare lives here |
  | Prism Moth | settled | Shimmer | Glassbell, Jewelweed | dusk | 3×3 Shimmer, Rich+ · bed with Glassbell · Glasswing lives here |
  | Barn Owl | settled | Spirit | Mistbell, Wisp Cap | night | 3×3 Spirit, Rich+ · bed with Mistbell · Tended+ |
  | Lanternback Stag | mystical | Glow + Verdure | Glowcap, Hellebore | dusk | 3×3 Deep Glow · 3×3 Deep Verdure · beds with Glowcap and Hellebore · Lovely+ · Glowmoth and Red Squirrel live here |
  | Mirrorshell Tortoise | mystical | Shimmer + Spore | Prism Rose, Morel | day | 3×3 Deep Shimmer · 3×3 Deep Spore · beds with Prism Rose and Morel · Lovely+ · Prism Moth and Cave Salamander live here |
  | Mist Crane | mystical | Bloom + Spirit | Anemone, Ancestor's Lace | dawn | 3×3 Deep Bloom · 3×3 Deep Spirit · beds with Anemone and Ancestor's Lace · Lovely+ · Hummingbird and Barn Owl live here |

  - Gifts are mystery packets of the visitor's school: Uncommon from early visitors, Rare from settled ones, Epic from mystical ones.
  - Sprites were drawn with PixelLab (`design/art/visitors/`, imported by `tools/import_visitor_art.py`). Small animals are 16×16; the tortoise is 20 and the stag and crane 24 tall. Fliers hover on two frames. All face left; the game mirrors them when they walk right.
  - **Memento icons:** each visitor has a keepsake icon (`memento.<id>`, from `design/art/mementos/`) for the thing its first memento describes: a shell, a shed skin, a feather, pollen, a pawprint and so on. Memento news shows the keepsake instead of the visitor's silhouette, and the visitor's Field Guide page shows it beside its first memento.
- **The Stump** (`landmarks.json` `landmark.stump`, `tuning.visitors.tribute`): found by the first Room to grow. It takes up 2×2 tiles, can't be cleared or moved, and the river goes around it.
  - Tap it to leave one gathered item (garden produce or a forage find). It sits on the stump until the next nightfall; until then you can take it back.
  - From nightfall it works for 24 hours, for visitors of the item's school and of a tier its own tier reaches: common items reach early visitors, uncommon ones settled visitors too, rare ones all. For them, interest rises 2×, 3× or 4× as fast (by the item's tier), and rises at half the normal rate even when their plants aren't blooming. A plant a visitor likes doubles its chance of visiting.
  - It never leaves a memento itself. When its day is over, the Stump answers on the next card: something lingered (a visitor it reached came), the offering was moved (it reached someone) or it was barely touched. The Stump's page shows the last answer.
  - One offering at a time.
- **The wishing well** (`landmarks.json` `landmark.well`, `tuning.well`): found by the second Room to grow. It takes up 2×2 tiles, can't be cleared or moved, and the river goes around it.
  - **Its focus:** each six-hour block (00:00, 06:00, 12:00, 18:00, like the tides) it's drawn to one of eight things: one of the six schools, all flora (plants) or all fungi (mushrooms). They come round in a shuffled order, each once per eight blocks, never the same twice in a row. Its page says what it wants and when that changes.
  - **A wish:** tap it, choose any handful of grown or foraged things (each with − / + / All), and drop them in. The handful's worth is each item's sell price, ×2.5 for what the well wants. The page shows how lucky it feels in words (a pebble's worth, a ripple, a stir, a swell, a surge, a wave), never as a number.
  - **The reward** is one of three. Luck (from the worth) makes the last two likelier, and nothing is ever certain:
    - **Coins:** 60–90% of the handful's worth, so a wish the well wants pays better than selling.
    - **A blessing** for 6 hours: one school (sometimes two, likelier with more luck) grows 1.5× as fast, and can be planted on any soil at full speed. Afterwards a plant left on the wrong soil crawls (as when a tide changes its tile). Blessings don't stack: blessing a school again only makes it last longer. The HUD shows a pill while one is on.
    - **A seed packet** of the focus school (or of what the handful was mostly), from Common to Legendary. More luck makes the rarer tiers likelier, but a Common packet is always possible.
  - In a simulation: one Marigold gives coins about 74% of the time. A handful of 40 rare mushrooms gives coins a third of the time, and about half its packets are Legendary.
- **The former gift plants** (now Rare plants in their school's packets) grow 9–11h and sell for 13–16.
- **Room to grow** is bought with coins in the Store: eighteen purchases, 100, 150, 200 … 850 coins for the first ten, then 1,000, 1,170, 1,360, 1,570, 1,800, 2,050, 2,320 and 2,600 (`expand-1`…`expand-18` in the Offerings spreadsheet), each clearing 3 rows on the side you choose.

## The Plant & Fungi Catalogue

`design/Undergrowth_Catalogue.xlsx` lists every plant and fungus: name, category (Mushroom or Plant), rarity, school (blank = plain ground) and a Field Guide description. It replaces the old spawn table, whose creatures, geodes, gems and spawn rules were removed.

```bash
pip install openpyxl
```
```bash
python3 tools/import_catalogue.py
```

This writes `Resources/Content/items.json` (127 entries; ids `<category>.<slug>`, sprites `item.<id>`). Re-running it with an unedited spreadsheet changes nothing. Then regenerate any new art with `python3 tools/gen_placeholders.py`.

## Offerings: the Store and the Old Log (`design/Undergrowth_Offerings.xlsx`)

- **Requests:** one row per Store listing or Old Log request.
  - **Kind:** `shop` (bought with coins, again and again), `upgrade` (bought once, chained: Room to grow), `commission` (a one-off request at the Old Log) or `order` (the pool of daily orders).
  - **Coins:** the price.
  - Up to four items with counts (seed packets included).
  - **Reward:** `cosmetic`, `item`, `unlock` = `expansion`, or `coins`.
  - **Gating:** Field Guide entries, another request done first, a beauty tier, a garden day.
  - Decor costs 15–80 coins. Room to grow costs 100, 150, 200, 260, 330, 410, 500, 600, 720 and 850.
- **Cosmetics:** decor props: id, name, sprite, size, **kind** (path, fence, bed, planter, lantern, bench, ornament or feature), colours (`Name #hex`, the first is the art's own), text.
- **How to use** and **Lists** (valid ids for the Check formulas).
- `python3 tools/import_offerings_table.py` writes `requests.json` and `cosmetics.json`.
  - `--check` previews; `--stubs` writes placeholder sprites for new decor.
  - Only "In game" rows are exported.
  - Re-running it changes nothing: JSON is only rewritten when it changes, and the workbook only when its Lists sheet or Check formulas are out of date.
- `tools/gen_offerings_sprites.py` draws the placeholder decor, the relic ornaments and the board icon.

## Developer mode (web)

A separate test garden for trying anything without touching your real save.

- **Turn it on:** tap 🐞 (top right), then **Enter developer mode** (or **…with a copy of my garden**). Opening the game with `?dev=1` in the URL also turns it on, and `?dev=0` turns it off. It stays on across reloads until you turn it off. While it's on, the 🐞 button is orange with a **DEV** tag.
- **Save isolation:**
  - The real garden lives in `undergrowth.forest.v1` and the test garden in `undergrowth.forest.dev`.
  - Entering developer mode saves the real garden and keeps a backup copy (`undergrowth.forest.v1.backup`).
  - Test gardens are marked (`state.dev`), and saving one over the real garden is refused.
- **Tools:**
  - **Garden:** grow all plants now; +100 or +1000 coins; give any blind or named seed packet, or 5 of each; one of every landscape piece; age every placed piece a day or a week.
  - **Plant timers:** tap a plant to see its exact progress, rate, time to ready and stage times.
  - The six relic ornaments; see the beauty score and set the best beauty tier reached.
  - **Visitors:** set a visitor's interest (ready for a memento, ready to visit, reset), make it visit now (its next memento, or moving in if it can stay), move it in regardless, or see which of its conditions hold. Also give 2 of every colour (variety produce).
  - Fill the Field Guide; open the whole forest; give any item or decor.
  - Complete or reset Store listings; open the seed tin as any school.
  - Grow forage finds now; save and load named setups.
- **Time** (both modes): time speed (1×, 60×, 600×, 3600×), skip ahead, and **Come back after…** 2, 10 or 24 hours. The last one counts as real time away.

## Project layout

```
web/                            the web game
  js/core.js                    game rules and state (no DOM)
  js/render.js                  canvas renderer, camera, touch input, lighting and canopy
  js/ui.js                      HUD, sheets (Bag, Store, Old Log, Field Guide, developer tools), cards
  js/main.js                    boot, clock, saving (and the old-save archive), taps and actions
  js/sprites.js                 sprite data → canvases
Resources/                      all game data
  tuning.json                   every number the web game uses
  Content/*.json                catalogue items, Old Log, opening, visitors, relics, Store, decor, story text
  Sprites/**/*.json             one sprite per file; Sprites/Palettes/ for shared palettes
design/                         spreadsheets, design notes, source pictures
tools/
  build_web.py                  bundles Resources/ into dist/content.json
  import_catalogue.py           Plant & Fungi Catalogue → items.json
  import_offerings_table.py     Offerings → requests.json, cosmetics.json
  check_opening.py              checks the opening questions' weights
  gen_placeholders.py           regenerates the placeholder art (calls gen_topdown, gen_content_sprites,
                                gen_ui and gen_terrain); gen_offerings_sprites.py
                                for decor and relics; gen_canopy.py, gen_app_icon.py,
                                gen_numeral_font.py for the canopy, icons and number font
```

## Data formats

### Sprites (`Resources/Sprites/**/<id>.json`)

```json
{
  "id": "item.plant.marigold",
  "size": [16, 16],
  "anchor": [8, 15],
  "palette": ["transparent", "#22181a", "#3b6821", "..."],
  "frames": [ { "duration": 0.6, "rows": ["......1111......", "..."] } ],
  "tags": ["item"]
}
```

- **Rows** are written one character per pixel. Each character is a palette index in base-62 (`0-9a-zA-Z`), and `.` means index 0 (transparent). A palette can hold up to 62 colours, as `#RRGGBB` or `#RRGGBBAA`.
- **`paletteRef`** can replace `palette` to point at a shared palette in `Sprites/Palettes/`. The grass tiles use `pal.ground`.
- **`anchor`** is measured in pixel-edge coordinates from the top-left. Objects anchor at their feet; ground tiles at their centre.
- **Missing sprite ids** render as a magenta "?" instead of crashing.
- **Placeholder art:** `python3 tools/gen_placeholders.py` regenerates every placeholder sprite. Re-running it reproduces the committed sprites exactly.
  - **Hand-made sprites are never overwritten:** ids listed in `design/art/handmade_sprites.json` (sprites redrawn in the Sprite Bench, or by hand) are skipped by every generator, since they all write through `gen_placeholders.write()`. Remove an id there to let its generator draw it again.
  - Visitor animals (`visitor.<id>`, two frames each) come from `gen_visitor_sprites.py`.
  - **Garden art (PixelLab):** every flower, mushroom and bud (`item.*`, `plant.bud.*`), every garden plant, crop and tree in the world at each stage (`landscape.*`), the crop fruit overlays (`landscape.<id>.fruit`), the produce icons (`produce.*`), the decor (`decor.*`), the seed tin, the Stump and the wishing well were redrawn with PixelLab's Pixen model, cut out, trimmed and reduced to an indexed palette. They are all listed in `handmade_sprites.json`, so the generators leave them alone. Decor keeps its material tones at palette indices 2–4 so colour variants still work. Fruit overlays are drawn procedurally on the grown sprite's canopy in the produce colour, with the same size and anchor. The forest (treeline, ground, UI, packets) is unchanged.
  - **Visitors and mementos (PixelLab):** the 15 visitors and their memento icons were drawn with Pixen at their in-game size. `python3 tools/import_visitor_art.py` (needs Pillow) turns the pictures in `design/art/visitors/` and `design/art/mementos/` into sprites; their ids are on the hand-made list.
  - The Stump and the wishing well (`landmark.stump` 32×30, `landmark.well` 36×47) stand on their 2×2 footprint; the well's roof leans over the row above, and only its own tiles open it. `python3 tools/import_sprite_image.py` (needs Pillow) can still import drawn art from `design/art/` over them once their ids are taken off the hand-made list.
  - Mystery seed packets (`packet.<school>.<tier>`: a question mark, plain, green-trimmed, gold, violet with a seal or iridescent), amendment sacks (`amend.<school>`), the seed tin (`garden.tin`) and the coin come from `gen_garden_sprites.py`.
  - Catalogue items and their bud stages (`plant.bud.<key>`; fungi get a small closed button) come from `gen_content_sprites.py`.
  - School soil tiles (`tile.<school>.<1–4>a/b`), and water come from `gen_terrain.py`.
  - Grass, the treeline floor and shrubs come from `gen_topdown.py`.
  - UI icons come from `gen_ui.py`.

### Content (`Resources/Content/`)

| File | What it holds |
|---|---|
| `items.json` | The Plant & Fungi Catalogue (from the spreadsheet): id, category, name, rarity, sprite, school, description. |
| `plants.json` | Garden plants (kept by hand): id, the catalogue item it yields, school, kind, family, source (`seeds`: every plant comes from mystery packets), tier (common, uncommon, rare, epic, legendary), companions, varieties. Numbers: `tuning.json` → `garden.plants`. Mystery packets (`seeds.<school>.<tier>`) are built from the schools; there are no named packets. |
| `amendments.json` | Retired soil amendments (kept so old saves' bags can be refunded). |
| `landscape.json` | Landscape pieces and crop plants (kept by hand): id, name, school (null for paths and crossings), kind (tree, water, plant, structure, crop; crops also have tier and produce: id, name, look, colour), plan (growth stages, `tuning.landscape.plans`), size (final footprint), look (placeholder shape), price, beauty (tier that opens it), text; flags water (counts as water), onWater (goes on water), ground (drawn flat). |
| `landmarks.json` | Landmarks: the Stump and the wishing well (`footprint` 2×2; `discovery` firstExpansion / secondExpansion: placed by Room to grow, not at the start; `tapFootprint`: only taps on its own tiles open it, so the well's roof doesn't catch taps meant for the row above). |
| `opening.json` | The seed tin's card, the questions and their school weights, and what each school's tin holds. |
| `visitors.json` | The forest animals: name, sprite, `flies` (insects and birds glide and cross water), tier (early, settled, mystical), school (and `schools` for two), likes (`plants` that must be blooming, `time` window), `stays` (conditions: soil, bed, beauty, resident), `mementos` (text, and which conditions each `hint`s at), `restate` and `parting` (a line per condition), `perk` (growth, tideHold), Field Guide text and gift (a seed packet id). |
| `relics.json` | One relic per school (kept by hand), for the relic ornaments. |
| `requests.json`, `cosmetics.json` | Store listings, Old Log requests and decor (from the Offerings spreadsheet). |
| `story.json` | Story and hint text. |
| `nameParts.json` | Words for naming the garden after its soils. |

## Look and feel (web)

- **Font:** all text uses Pixelify Sans (SIL OFL), self-hosted in `web/fonts/` with its licence. The sizes are `--t-title` / `--t-head` / `--t-body` / `--t-small` / `--t-tiny` in `style.css`.
- **Numbers:** UG Numerals (`tools/gen_numeral_font.py`) is a tiny pixel font on Pixelify Sans' grid. It covers only digits and number punctuation, so counters and timers don't shift.
- **Pixel frames:** panels, buttons, tabs and cards use stepped, notched-corner frames built from box-shadows. There are no rounded corners or blur effects.
- **Icons:** pixel sprites in the registry (`ui.icon.*`, `ui.burst`), drawn by `tools/gen_ui.py`. There are no emoji.
- **Treeline:** the edge bushes and the ground under them use deep, shadowed greens (`tools/gen_topdown.py`), so the clearing has a clear dark border.
- **Water:** water tiles (`tile.water.a/b`) come from `tools/gen_terrain.py`; the renderer cuts each water tile to today's level (a strip of bank, a dark wet edge, rounded outer corners and points of land in bends) and draws gentle waves over it: little crests that rise, rock a pixel side to side and fade, more and livelier the higher the water, plus the odd glint. A flood spills a translucent sheet over the banks. The waves hold still with reduced motion. Weather and moon icons (`ui.icon.sun/cloud/rain/storm`, `ui.icon.moon.0–7`) come from `gen_ui.py`, and rain or a storm draws falling rain over the garden.
- **Soil:** each school's soil is the grass tile with its greens moved toward the school's colour plus a few motif specks at four strengths, one per maturity level (`tile.<school>.<level>a/b`), with darker shadows at each level. Soil details (`detail.<school>.a/b`) are drawn by `tools/gen_terrain.py` from small pixel maps. A soil change fades in over `visuals.overlayFadeSeconds`.
  - **Clipped corners:** a soil tile's corner is clipped a little unless the tile above or below or the tile beside that corner has the same soil. Edges between matching tiles stay solid, so patches join up with slightly rounded outer corners.
  - A clipped corner shows the ground most common around the tile, whether grass or another soil.
  - The rounding has a 4-pixel radius and softens over its last 2 pixels in two alpha steps (`visuals.softCorners`; `ForestView.softTile` in `render.js`, cached per tile and corner mask).
- **Tree shadows (canopy):**
  - `design/shadow_overlay_v2.webp` is turned by `tools/gen_canopy.py` into `web/img/canopy.png`, a seamless light mask.
  - It's drawn world-anchored with a slow sway, plus soft light shafts (`visuals.canopy`).
- **Day and night:** the real local clock (`clock` in `tuning.json`): dawn 5:00–7:00, day 7:00–17:00, dusk 17:00–19:00, night 19:00–5:00, blended across 50 minutes.
  - Each state sets the canopy's shade and light, an ambient tint and fireflies (`visuals.lighting.states`).
  - Fireflies are a pure function of tile and time, so nothing runs while the app is hidden.
