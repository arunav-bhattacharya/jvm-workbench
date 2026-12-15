package workbench.functional.l02.demo

import java.util.concurrent.Callable
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors
import java.util.concurrent.atomic.LongAdder

/** A fake recipe book. It saves each recipe, and refuses each recipe with the number 0 at its end. */
fun save(recipe: Int): Boolean = recipe % 10 != 0

/** The bug: each task adds to one captured `var`. */
fun importShared(recipes: List<Int>, pool: ExecutorService): Int {
    var saved = 0
    val tasks = recipes.chunked(50_000).map { chunk ->
        pool.submit { chunk.forEach { r -> if (save(r)) saved += 1 } }
    }
    tasks.forEach { it.get() }
    return saved
}

/** The fix: each task returns its own count, and the calling thread adds the counts. */
fun importAll(recipes: List<Int>, pool: ExecutorService): Int {
    val tasks = recipes.chunked(50_000).map { chunk -> pool.submit(Callable { chunk.count { r -> save(r) } }) }
    return tasks.sumOf { it.get() }
}

/** When a progress bar must read the number during the import, share a LongAdder through a `val`. */
fun importWithProgress(recipes: List<Int>, pool: ExecutorService, savedSoFar: LongAdder) {
    val tasks = recipes.chunked(50_000).map { chunk ->
        pool.submit { chunk.forEach { r -> if (save(r)) savedSoFar.increment() } }
    }
    tasks.forEach { it.get() }
}

fun main() {
    val pool = Executors.newFixedThreadPool(4)
    val recipes = List(1_000_000) { it }
    println("correct count:  900000")
    println("one shared var: ${List(5) { importShared(recipes, pool) }}")
    println("own counts:     ${List(5) { importAll(recipes, pool) }}")
    val progress = LongAdder()
    importWithProgress(recipes, pool, progress)
    println("LongAdder:      ${progress.sum()}")
    pool.shutdown()
}
