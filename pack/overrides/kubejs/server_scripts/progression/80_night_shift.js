// The Night Shift (Blightworks quests). A Grinder Head kills through a fake player, so no advancement or FTB task sees
// it. This counts blighted mobs ground up near a player and gives the two advancements the quests wait for.
const NIGHT_SHIFT_RANGE = 48
const NIGHT_SHIFT_QUOTA = 100

EntityEvents.death(event => {
  const entity = event.entity
  if (!entity.tags.contains('blightworks.blighted')) return
  const killer = event.source.actual
  if (!killer || String(killer.username) != '[Blightworks Grinder]') return
  event.server.playerList.players.forEach(player => {
    if (player.level.dimension != entity.level.dimension || player.distanceToSqr(entity) > NIGHT_SHIFT_RANGE * NIGHT_SHIFT_RANGE) return
    const data = player.persistentData
    const n = data.getInt('gh_night_shift') + 1
    if (n > NIGHT_SHIFT_QUOTA) return
    data.putInt('gh_night_shift', n)
    if (n == 1) player.unlockAdvancement('gearwrights:night_shift/first_shift')
    if (n == NIGHT_SHIFT_QUOTA) player.unlockAdvancement('gearwrights:night_shift/quota')
    else if (n % 25 == 0) player.statusMessage = Text.of(`The Night Shift: ${n} of ${NIGHT_SHIFT_QUOTA}`)
  })
})
