// Shared materials: things that are the same stuff in real life count as the same stuff here, whichever mod they are from.
// The recipes that use these tags are in recipes.js next to this file.
ServerEvents.tags('item', event => {
    let add = (tag, items) => items.forEach(i => { if (Item.exists(i)) event.add(tag, i); else console.warn('[integrations] no item ' + i + ' for ' + tag) })

    // --- cloth, cordage and wood
    add('gearwrights:textile_fiber', ['immersiveengineering:hemp_fiber', 'supplementaries:flax', 'rusticdelight:cotton_boll', 'environmental:yak_hair', 'environmental:cattail_fluff'])
    add('gearwrights:sailcloth', ['immersiveengineering:hemp_fabric', 'farmersdelight:canvas'])
    add('gearwrights:cordage', ['minecraft:string', 'supplementaries:rope', 'farmersdelight:rope'])
    add('gearwrights:pinecones', ['environmental:pinecone', 'windswept:pinecone'])
    add('gearwrights:pine_logs', ['environmental:pine_log', 'windswept:pine_log', 'windswept:weathered_pine_log', 'regions_unexplored:pine_log'])
    add('gearwrights:treated_planks', ['immersiveengineering:treated_wood_horizontal', 'immersiveengineering:treated_wood_vertical', 'immersiveengineering:treated_wood_packaged', 'creativeengineering:treated_planks'])
    add('create:pulpifiable', ['farmersdelight:tree_bark', 'immersiveengineering:dust_wood', 'farmersdelight:straw'])

    // --- fats, waxes and sticky things
    add('c:tallow', ['incision:tallow'])
    add('tarbound:candle_wax', ['incision:tallow'])
    add('c:wax/paraffin', ['creativeengineering:paraffin_wax'])
    add('c:wax', ['creativeengineering:paraffin_wax'])
    add('c:slime_balls', ['autumnity:snail_goo'])
    add('c:clumps/resin', ['createpropulsion:pine_resin'])
    add('c:asphalt', ['creativeengineering:asphalt'])
    add('creativeengineering:asphalt_aggregate', ['immersiveengineering:slag'])

    // --- larder: two mods' venison is still venison
    add('gearwrights:venison', ['environmental:venison', 'naturalist:venison'])
    add('gearwrights:cooked_venison', ['environmental:cooked_venison', 'naturalist:cooked_venison'])
    add('gearwrights:duck', ['environmental:duck', 'naturalist:duck'])
    add('gearwrights:cooked_duck', ['environmental:cooked_duck', 'naturalist:cooked_duck'])
    add('gearwrights:syrup', ['autumnity:syrup_bottle', 'rusticdelight:syrup'])
    add('c:foods/raw_venison', ['naturalist:venison'])
    add('c:foods/raw_duck', ['naturalist:duck'])
    add('gearwrights:wine_fruit', ['environmental:cherries', 'environmental:plum', 'atmospheric:currant', 'atmospheric:passion_fruit', 'atmospheric:dragon_fruit', 'atmospheric:orange', 'atmospheric:blood_orange',
        'windswept:wild_berries', 'windswept:holly_berries', 'autumnity:foul_berries'])

    // --- Ender IO's vat reads its own lists; let it accept the rest of the world
    add('enderio:meat', ['naturalist:bushmeat', 'naturalist:venison', 'naturalist:duck', 'naturalist:drumstick', 'naturalist:mammoth_meat', 'naturalist:lizard_tail', 'naturalist:crab_meat', 'naturalist:clam_meat', 'incision:carrion'])
    add('enderio:crops', ['supplementaries:flax', 'rusticdelight:cotton_boll', 'immersiveengineering:hemp_fiber', 'atmospheric:yucca_fruit', 'atmospheric:dragon_fruit', 'windswept:ginger_root', 'windswept:chestnuts'])
    add('enderio:natural_lights', ['naturalist:glow_goop', 'windswept:fairy_light', 'atmospheric:golden_growths'])
    add('enderio:cloud_cold', ['windswept:icicle_block', 'windswept:ice_sheet', 'windswept:frozen_branch'])
})

ServerEvents.tags('fluid', event => {
    event.add('c:turpentine', 'createpropulsion:turpentine')
    event.add('c:rocket_fuel', 'enderio:fluid_rocket_fuel_still')
    event.add('c:ethanol', 'enderio:fluid_hootch_still')
    event.add('c:tar', 'tarbound:tar')
})
