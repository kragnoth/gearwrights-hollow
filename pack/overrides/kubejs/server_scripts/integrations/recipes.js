// Links between the pack's mods, so a material found in one is useful in the others.
// Rules kept throughout: no recipe returns more metal than it cost, and nothing opens brass, steel or Ender IO early.
// Every recipe is guarded: if an item it names doesn't exist, that one recipe is skipped with a warning.
ServerEvents.recipes(event => {
    let n = 0, skipped = 0
    let ids = (o, out) => { if (o === null || o === undefined) return; if (Array.isArray(o)) { o.forEach(x => ids(x, out)); return } if (typeof o == 'object') { Object.keys(o).forEach(k => { if ((k == 'item' || k == 'id') && typeof o[k] == 'string') { if (o.amount === undefined) out.push(o[k]) } else ids(o[k], out) }) } }
    let add = (name, json) => {
        let need = []; ids(json, need)
        let missing = need.filter(i => !Item.exists(i))
        if (missing.length) { skipped++; console.warn('[integrations] skipped ' + name + ': no item ' + missing.join(', ')); return }
        event.custom(json).id('gearwrights:integration/' + name); n++
    }
    let I = i => i.charAt(0) == '#' ? { tag: i.substring(1) } : { item: i }
    let O = (i, c, chance) => { let o = { id: i, count: c || 1 }; if (chance) o.chance = chance; return o }
    let F = (tag, mb) => ({ type: 'neoforge:tag', tag: tag, amount: mb })
    let FS = (fluid, mb) => ({ type: 'neoforge:single', fluid: fluid, amount: mb })
    let list = x => Array.isArray(x) ? x : [x]
    let create = (type, name, input, results, extra) => { let j = { type: 'create:' + type, ingredients: list(input).map(x => typeof x == 'string' ? I(x) : x), results: list(results) }; if (extra) Object.keys(extra).forEach(k => { j[k] = extra[k] }); add(type + '/' + name, j) }
    let shapeless = (name, inputs, out, c) => add('craft/' + name, { type: 'minecraft:crafting_shapeless', category: 'misc', ingredients: inputs.map(I), result: { id: out, count: c || 1 } })
    let shaped = (name, pattern, key, out, c) => { let k = {}; Object.keys(key).forEach(x => { k[x] = I(key[x]) }); add('craft/' + name, { type: 'minecraft:crafting_shaped', category: 'misc', pattern: pattern, key: k, result: { id: out, count: c || 1 } }) }
    let crusher = (name, input, out, c, second, chance) => add('ie_crusher/' + name, { type: 'immersiveengineering:crusher', energy: 3200, input: I(input), result: { id: out, count: c }, secondaries: second ? [{ chance: chance, output: { id: second } }] : [] })
    let squeeze = (name, input, mb) => add('ie_squeezer/' + name, { type: 'immersiveengineering:squeezer', energy: 6400, fluid: { id: 'immersiveengineering:plantoil', amount: mb }, input: I(input) })

    // ============ 1. Metalwork: any ingot a Mechanical Press flattens, the Engineer's Hammer and the Metal Press flatten too
    // Read from the press recipes themselves, so a new metal is picked up on its own.
    // (Duplicate zinc, andesite and industrial iron sheets are merged by Almost Unified: config/almostunified.)
    let plates = {}, hammered = {}, pressed = {}
    let resultId = j => { let r = j.result || (j.results && j.results[0]); if (!r) return ''; return String(r.id || (r.item && r.item.id) || r.item || '') }
    let isIngot = i => i && ((i.tag && String(i.tag).indexOf('c:ingots/') == 0) || (i.item && /(_ingot|:andesite_alloy)$/.test(String(i.item))))
    event.forEachRecipe({ type: 'create:pressing' }, r => {
        let j = JSON.parse(String(r.json)), i = j.ingredients && j.ingredients[0], o = resultId(j)
        if (isIngot(i) && o != '' && /(sheet|plate_)/.test(o)) plates[o] = i
    })
    event.forEachRecipe({ type: 'minecraft:crafting_shapeless' }, r => { let s = String(r.json); if (s.indexOf('"immersiveengineering:hammer"') > 0) hammered[resultId(JSON.parse(s))] = true })
    event.forEachRecipe({ type: 'immersiveengineering:metal_press' }, r => { let j = JSON.parse(String(r.json)); if (String(j.mold) == 'immersiveengineering:mold_plate') { pressed[resultId(j)] = true; if (j.input && j.input.tag) pressed['#' + j.input.tag] = true } })
    Object.keys(plates).forEach(o => {
        let id = o.replace(':', '_'), ing = plates[o].tag ? '#' + plates[o].tag : String(plates[o].item)
        if (!hammered[o]) shapeless('hammer_' + id, [ing, 'immersiveengineering:hammer'], o)
        if (!pressed[o] && !pressed[ing]) add('ie_metal_press/' + id, { type: 'immersiveengineering:metal_press', energy: 2400, input: I(ing), mold: 'immersiveengineering:mold_plate', result: { id: o, count: 1 } })
    })
    ;[['iron', 'stick_iron'], ['steel', 'stick_steel'], ['aluminum', 'stick_aluminum'], ['netherite', 'stick_netherite']].forEach(m => create('cutting', 'rod_' + m[0], '#c:ingots/' + m[0], O('immersiveengineering:' + m[1], 2), { processing_time: 80 }))

    // Crushed tin smelts like the other crushed ores (its crushing, washing and SAG milling come from create/almost_unified_processing.js)
    ;[['smelting', 200], ['blasting', 100]].forEach(t => add(t[0] + '/crushed_raw_tin', { type: 'minecraft:' + t[0], category: 'misc', ingredient: I('create:crushed_raw_tin'), result: { id: 'caverns_and_chasms:tin_ingot', count: 1 }, experience: 0.1, cookingtime: t[1] }))

    // ============ 2. Rust and salvage: ruins are a scrap yard. Always returns less iron than the piece cost.
    // A plating costs two nuggets. Casings and salvaged blocks cost under one and a half, beams are cut two from a plating.
    ;['rusted_plating', 'riveted_rusted_plating', 'rusted_girder', 'rusted_truss', 'corrugated_rusted_metal', 'red_oxide_plating', 'rust_through_plating'].forEach(b => {
        create('crushing', 'scrap_' + b, 'rustandrebar:' + b, [O('minecraft:iron_nugget'), O('minecraft:iron_nugget', 1, 0.5)], { processing_time: 150 })
        crusher('scrap_' + b, 'rustandrebar:' + b, 'minecraft:iron_nugget', 1, 'minecraft:iron_nugget', 0.5)
    })
    ;['rusted_casing', 'salvaged_steel_block'].forEach(b => {
        create('crushing', 'scrap_' + b, 'rustandrebar:' + b, O('minecraft:iron_nugget'), { processing_time: 150 })
        crusher('scrap_' + b, 'rustandrebar:' + b, 'minecraft:iron_nugget', 1)
    })
    create('crushing', 'scrap_rusted_beam', 'rustandrebar:rusted_beam', O('minecraft:iron_nugget', 1, 0.75), { processing_time: 150 })
    create('milling', 'scrap_rebar', 'rustandrebar:rusted_rebar', O('minecraft:iron_nugget', 1, 0.5), { processing_time: 80 })
    create('splashing', 'rust_iron_sheet', '#c:plates/iron', O('rustandrebar:rusted_plating', 4))
    create('filling', 'rebar_concrete', ['rustandrebar:rusted_rebar', F('c:concrete', 500)], O('rustandrebar:rebar_concrete', 4))
    shapeless('slag_breeze_block', ['#c:slag', '#c:slag', 'minecraft:gray_concrete', 'minecraft:gray_concrete'], 'rustandrebar:breeze_block', 6)

    // ============ 3. Tar, bitumen and pitch
    create('filling', 'tar_soaked_planks', ['#minecraft:planks', F('c:tar', 100)], O('tarbound:tar_soaked_planks'))
    create('mixing', 'asphalt_from_bitumen', ['#c:bitumen', '#creativeengineering:asphalt_aggregate', '#creativeengineering:asphalt_aggregate', '#c:sands'], O('creativeengineering:asphalt', 4), { heat_requirement: 'heated' })
    create('mixing', 'conduit_binder_from_bitumen', ['#c:bitumen', '#c:gravels', '#c:sands', 'minecraft:clay_ball'], O('enderio:conduit_binder_composite', 6))

    // ============ 4. Treated timber: both creosote trades make the same boards
    event.remove({ id: 'creativeengineering:filling/treated_planks' })    // same planks + creosote as IE's spout recipe
    add('stonecut/treated_ie_to_ce', { type: 'minecraft:stonecutting', ingredient: I('immersiveengineering:treated_wood_horizontal'), result: { id: 'creativeengineering:treated_planks', count: 1 } })
    add('stonecut/treated_ce_to_ie', { type: 'minecraft:stonecutting', ingredient: I('creativeengineering:treated_planks'), result: { id: 'immersiveengineering:treated_wood_horizontal', count: 1 } })
    ;['pine_logs', 'pinecones'].forEach(t => create('crushing', 'resin_' + t, '#gearwrights:' + t, O('createpropulsion:pine_resin', 1, t == 'pinecones' ? 0.25 : 0.6), { processing_time: 150 }))
    create('compacting', 'resin_clump', ['createpropulsion:pine_resin', 'createpropulsion:pine_resin'], O('minecraft:resin_clump'))
    create('milling', 'bark_to_sawdust', 'farmersdelight:tree_bark', O('immersiveengineering:dust_wood'), { processing_time: 60 })

    // ============ 5. Cloth, rope and leather
    event.replaceInput({ id: 'immersiveengineering:crafting/hemp_fabric' }, '#c:fiber_hemp', '#gearwrights:textile_fiber')
    shaped('sail_from_cloth', ['WS', 'SA'], { W: '#gearwrights:sailcloth', S: '#c:rods/wooden', A: 'create:andesite_alloy' }, 'create:white_sail', 2)
    shaped('envelope_from_hemp', ['WS', 'SW'], { W: 'immersiveengineering:hemp_fabric', S: 'minecraft:stick' }, 'aeronautics:white_envelope', 4)
    ;['hooked:wood_hook', 'naturalist:capture_net'].forEach(r => event.replaceInput({ id: r }, 'minecraft:string', '#gearwrights:cordage'))
    ;['environmental:yak_hair', 'naturalist:fur', 'incision:intestine'].forEach(f => create('milling', 'string_from_' + f.split(':')[1], f, O('minecraft:string'), { processing_time: 80 }))
    // oak-bark tanning: better than drying a hide in a furnace (one leather each)
    create('mixing', 'tan_hide', ['naturalist:hide', 'naturalist:hide', 'farmersdelight:tree_bark', 'farmersdelight:tree_bark', FS('minecraft:water', 250)], O('minecraft:leather', 3))
    create('mixing', 'tan_rabbit_hide', ['minecraft:rabbit_hide', 'minecraft:rabbit_hide', 'farmersdelight:tree_bark', FS('minecraft:water', 250)], O('minecraft:leather'))

    // ============ 6. Tallow works: grease before there is oil
    ;['smelting', 'smoking', 'campfire_cooking'].forEach(t => add(t + '/tallow_from_fat', { type: 'minecraft:' + t, category: 'misc', ingredient: I('naturalist:fat'), result: { id: 'tarbound:tallow', count: 1 }, experience: 0.1, cookingtime: t == 'smelting' ? 200 : t == 'smoking' ? 100 : 600 }))
    create('mixing', 'render_fat', ['naturalist:fat', 'naturalist:fat'], O('tarbound:tallow', 3), { heat_requirement: 'heated' })
    create('mixing', 'tallow_lubricant', ['#c:tallow', '#c:tallow', F('c:plantoil', 100)], { id: 'creativeengineering:lubricant', amount: 100 }, { heat_requirement: 'heated' })
    squeeze('tallow', '#c:tallow', 60)

    // ============ 7. Bones, shells and what the Incursion leaves behind
    create('milling', 'tooth', 'naturalist:tooth', O('minecraft:bone_meal'), { processing_time: 80 })
    create('milling', 'antler', 'naturalist:antler', [O('minecraft:bone_meal', 3), O('minecraft:bone_meal', 1, 0.5)], { processing_time: 120 })
    ;['naturalist:snail_shell', 'autumnity:snail_shell_piece'].forEach(f => create('milling', f.replace(':', '_'), f, O('create_aquatic_ambitions:calcium_rich_powder'), { processing_time: 80 }))
    ;['red', 'orange', 'blue', 'purple'].forEach(c => create('milling', c + '_starfish', 'naturalist:' + c + '_starfish', [O('minecraft:' + c + '_dye', 2), O('create_aquatic_ambitions:calcium_rich_powder', 1, 0.25)], { processing_time: 80 }))
    crusher('antler', 'naturalist:antler', 'minecraft:bone_meal', 4)
    create('crushing', 'carrion', 'incision:carrion', [O('minecraft:rotten_flesh', 2), O('minecraft:bone', 1, 0.25)], { processing_time: 100 })
    create('mixing', 'redstone_acid', ['incision:congealed_acid', '#c:dusts/redstone', FS('minecraft:water', 500)], { id: 'immersiveengineering:redstone_acid', amount: 500 })
    add('ara_vitae/carrion', { type: 'neovitae:ara_vitae_recipe', bloodNeeded: 250, craftSpeed: 5, drainSpeed: 5, input: I('minecraft:netherrack'), minTier: 0, output: { id: 'incision:carrion', count: 1 } })
    let bones = 0
    Ingredient.of('@realmrpg_skeletons').itemIds.forEach(i => { let id = String(i); create('crushing', 'skeleton_' + id.split(':')[1], id, [O('minecraft:bone', 2), O('minecraft:bone_meal', 2, 0.5)], { processing_time: 150 }); bones++ })

    // ============ 8. Light
    create('mixing', 'lumisene_from_glow_goop', ['naturalist:glow_goop', 'naturalist:glow_goop', FS('minecraft:water', 250)], { id: 'supplementaries:lumisene', amount: 250 })

    // ============ 9. Cellar and oil press: orchards from every biome feed the same vats
    add('fermenting/wine', { type: 'creativeengineering:fermenting', ingredients: [{ tag: 'gearwrights:wine_fruit', count: 8 }], fluid: { fluid: 'minecraft:water', amount: 250 }, result: { id: 'creativeengineering:wine', amount: 250 }, time: 400 })
    add('ie_fermenter/wine_fruit', { type: 'immersiveengineering:fermenter', energy: 6400, fluid: { id: 'immersiveengineering:ethanol', amount: 60 }, input: { tag: 'gearwrights:wine_fruit' } })
    ;['atmospheric:yucca_fruit', 'atmospheric:agave'].forEach(f => add('fermenting/hooch_' + f.split(':')[1], { type: 'creativeengineering:fermenting', ingredients: [{ item: f, count: 4 }], fluid: { fluid: 'minecraft:water', amount: 250 }, result: { id: 'creativeengineering:hooch', amount: 250 }, time: 400 }))
    ;[['rusticdelight:cotton_seeds', 80], ['supplementaries:flax_seeds', 100], ['windswept:chestnuts', 100], ['rusticdelight:bell_pepper_seeds', 60]].forEach(s => squeeze(s[0].split(':')[1], s[0], s[1]))
    create('filling', 'cooking_oil', ['minecraft:glass_bottle', F('c:plantoil', 250)], O('rusticdelight:cooking_oil'))
    ;['farmersdelight:cooking', 'farmersdelight:cutting', 'minecraft:crafting_shaped', 'minecraft:crafting_shapeless'].forEach(t => {
        ;[['environmental:venison', 'venison'], ['environmental:cooked_venison', 'cooked_venison'], ['environmental:duck', 'duck'], ['environmental:cooked_duck', 'cooked_duck'], ['autumnity:syrup_bottle', 'syrup'], ['rusticdelight:syrup', 'syrup']].forEach(x => event.replaceInput({ type: t, input: x[0] }, x[0], '#gearwrights:' + x[1]))
    })

    // ============ 10. Fields: soil goods from one mod feed another mod's cloche
    ;[['cultivar:compost', 1.4], ['farmersdelight:organic_compost', 1.35], ['cultivar:agricultural_lime', 1.15], ['cultivar:seed_meal', 1.1]].forEach(f => add('ie_fertilizer/' + f[0].split(':')[1], { type: 'immersiveengineering:fertilizer', growthModifier: f[1], input: I(f[0]) }))

    // ============ 11. Engines and heat
    add('ie_generator/turpentine', { type: 'immersiveengineering:generator_fuel', burnTime: 120, fluidTag: 'c:turpentine' })
    add('ie_generator/rocket_fuel', { type: 'immersiveengineering:generator_fuel', burnTime: 400, fluidTag: 'c:rocket_fuel' })
    add('ie_thermoelectric/icicle_block', { type: 'immersiveengineering:thermoelectric_source', singleBlock: 'windswept:icicle_block', tempKelvin: 250 })
    add('ie_thermoelectric/solid_corium', { type: 'immersiveengineering:thermoelectric_source', singleBlock: 'create_new_age:solid_corium', tempKelvin: 1800 })

    // ============ 12. Aircraft built from workshop parts. The plain recipes stay; these reward having a workshop.
    let A = 'immersive_aircraft:'
    shaped('aircraft_hull', ['TTT', 'PPP', 'TTT'], { T: '#gearwrights:treated_planks', P: '#c:plates/iron' }, A + 'hull')
    shaped('aircraft_sail', ['FFR', 'FFR'], { F: '#gearwrights:sailcloth', R: '#c:ropes' }, A + 'sail')
    shaped('aircraft_sail_from_envelope', ['EER', 'EER'], { E: '#aeronautics:shaftless_envelope', R: '#c:ropes' }, A + 'sail')
    shapeless('aircraft_propeller', ['create:propeller', '#c:plates/iron'], A + 'propeller')
    shaped('aircraft_boiler', ['P', 'T', 'F'], { P: '#c:plates/copper', T: 'create:fluid_tank', F: 'minecraft:furnace' }, A + 'boiler')
    shaped('aircraft_engine', [' G ', 'PCP', ' B '], { G: '#c:gears/iron', P: 'minecraft:piston', C: 'create:andesite_casing', B: A + 'boiler' }, A + 'engine')
    shapeless('aircraft_industrial_gears', ['#c:gears/iron', 'create:cogwheel', 'create:large_cogwheel', '#c:plates/copper'], A + 'industrial_gears')
    shaped('aircraft_sturdy_pipes', ['  P', ' I ', 'P  '], { P: 'create:fluid_pipe', I: '#c:rods/iron' }, A + 'sturdy_pipes')
    shaped('aircraft_steel_boiler', ['SSS', 'SBS', 'SFS'], { S: '#c:plates/steel', B: A + 'boiler', F: 'minecraft:blast_furnace' }, A + 'steel_boiler')
    shaped('aircraft_hull_reinforcement', ['PRP', 'HHH', 'PRP'], { P: '#c:plates/iron', R: 'creativeengineering:rivet', H: A + 'hull' }, A + 'hull_reinforcement')

    console.info('[integrations] ' + n + ' links added, ' + skipped + ' skipped, ' + Object.keys(plates).length + ' sheet metals, ' + bones + ' skeletons')
})
