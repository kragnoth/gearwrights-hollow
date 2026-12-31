// requires: immersivepetroleum
// Immersive Petroleum oil fields, recorded without its worldgen feature.
//
// The mod's own feature (immersivepetroleum:reservoir) takes a global lock on a worldgen thread, then asks the server
// thread for a chunk. If the server thread is itself waiting for that chunk, the game freezes for good, without a crash report.
// kubejs/data/immersivepetroleum/neoforge/biome_modifier/reservoir.json switches the feature off, and this script runs the
// mod's own scan for every newly generated chunk instead, on the server thread, where it can't lock up.
// The feature places no blocks (it only records oil fields), so nothing else changes, and existing fields stay.
// Keep both files together: without this script new land has no oil, without the JSON the freeze is back.
(() => {
  let $Feature = Java.loadClass('flaxbeard.immersivepetroleum.common.world.FeatureReservoir')
  let $Handler = Java.loadClass('flaxbeard.immersivepetroleum.api.reservoir.ReservoirHandler')
  let $WorldgenRandom = Java.loadClass('net.minecraft.world.level.levelgen.WorldgenRandom')
  let $LegacyRandom = Java.loadClass('net.minecraft.world.level.levelgen.LegacyRandomSource')
  let $Queue = Java.loadClass('java.util.concurrent.ConcurrentLinkedQueue')
  let $Future = Java.loadClass('java.util.concurrent.CompletableFuture')
  let $Runnable = Java.loadClass('java.lang.Runnable')
  let $Executor = Java.loadClass('java.util.concurrent.Executor')

  // An uncaught error in a native listener stops the server, and try/catch misses many Java errors. This catches them all.
  let here = new $Executor({ execute: job => job.run() })
  let attempt = (what, fn) => {
    let done = $Future.runAsync(new $Runnable({ run: fn }), here)
    if (done.isCompletedExceptionally()) console.warn('Oil fields, ' + what + ' failed: ' + done.exceptionNow())
  }

  let pending = new $Queue()

  let scan = job => {
    let random = new $WorldgenRandom(new $LegacyRandom(0))
    random.setLargeFeatureSeed(job.level.getSeed(), job.pos.x, job.pos.z)
    $Handler.initGenerator(job.level)
    $Feature.scanChunkForNewReservoirs(job.level, job.pos, random)
  }

  let next = () => {
    let job = pending.poll()
    if (job == null) return false
    attempt('chunk ' + job.pos, () => scan(job))
    return true
  }
  let drain = () => { while (next()) { } }

  NativeEvents.onEvent('net.neoforged.neoforge.event.level.ChunkEvent$Load', e => attempt('chunk load', () => {
    if (e.isNewChunk() && !e.getLevel().isClientSide()) pending.add({ level: e.getLevel(), pos: e.getChunk().getPos() })
  }))
  NativeEvents.onEvent('net.neoforged.neoforge.event.tick.ServerTickEvent$Post', e => { if (!pending.isEmpty()) attempt('tick', drain) })
  NativeEvents.onEvent('net.neoforged.neoforge.event.server.ServerStoppingEvent', e => attempt('stop', drain))
})()
