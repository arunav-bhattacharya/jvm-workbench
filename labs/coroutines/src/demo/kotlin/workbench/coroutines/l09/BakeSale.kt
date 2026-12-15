package workbench.coroutines.l09

import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.channels.produce
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.joinAll
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlin.system.measureTimeMillis

private const val BOX = 12 // cookies in one box, and also the places in the oven

/** The slow step: one cookie needs 20 ms in the oven. */
private suspend fun bake(ball: Int): Int { delay(20); return ball }

/** One loop: the oven bakes one cookie at a time. Returns the number of full boxes. */
private suspend fun oneLoop(cookies: Int): Int {
    var inBox = 0
    var boxes = 0
    for (ball in 1..cookies) {
        bake(ball)
        if (++inBox == BOX) { boxes++; inBox = 0 }
    }
    return boxes
}

/** Three stations with a channel between each pair. [packMs] is the time of the packer for one cookie. */
@OptIn(ExperimentalCoroutinesApi::class) // produce is experimental
private suspend fun threeStations(cookies: Int, packMs: Long): Pair<Int, Int> = coroutineScope {
    var shaped = 0
    var packed = 0
    var most = 0 // the largest number of cookies between the dough and a box
    // 1. shape: one coroutine, and room for 24 balls
    val balls = produce(capacity = 24) {
        for (ball in 1..cookies) { send(ball); shaped++; most = maxOf(most, shaped - packed) }
    }
    // 2. bake: 12 coroutines, because the oven has 12 places
    val baked = Channel<Int>(capacity = 48)
    val bakers = List(BOX) { launch { for (ball in balls) baked.send(bake(ball)) } }
    launch { bakers.joinAll(); baked.close() }
    // 3. pack: one coroutine, boxes of 12
    var inBox = 0
    var boxes = 0
    for (cookie in baked) {
        delay(packMs)
        packed++
        if (++inBox == BOX) { boxes++; inBox = 0 }
    }
    boxes to most
}

fun main(args: Array<String>) = runBlocking {
    if (args.firstOrNull() == "slow") {
        // a slow packer: 5 ms for each cookie. How many of the 600 cookies wait between the stations?
        val (boxes, most) = threeStations(cookies = 600, packMs = 5)
        println("slow packer: $boxes boxes, at most $most of 600 cookies between the dough and a box")
    } else {
        var boxes = 0
        val loop = measureTimeMillis { boxes = oneLoop(cookies = 120) }
        println("one loop:                  $boxes boxes of 12 in $loop ms")
        val stations = measureTimeMillis { boxes = threeStations(cookies = 120, packMs = 0).first }
        println("three stations, 12 bakers: $boxes boxes of 12 in $stations ms")
    }
}
