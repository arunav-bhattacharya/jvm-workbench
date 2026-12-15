package workbench.functional.l07.demo

import arrow.core.Either
import java.net.SocketTimeoutException
import kotlin.coroutines.cancellation.CancellationException

data object ShopClosed

/** The client of the shop is a Java library, so it throws. Here it throws the exception that you give. */
fun post(problem: Throwable?): String { if (problem != null) throw problem; return "basket-1" }

/** Only the timeout becomes a value. Each other exception goes on to the caller. */
fun reserve(problem: Throwable?): Either<ShopClosed, String> =
    Either.catch { post(problem) }
        .mapLeft { if (it is SocketTimeoutException) ShopClosed else throw it }

/** Runs the block, and says if the exception came out of it. */
fun outcome(block: () -> Any): String =
    try { "a value: ${block()}" } catch (e: Throwable) { "thrown:  ${e::class.simpleName}" }

fun main() {
    val problems = listOf(
        SocketTimeoutException("no answer"), IllegalStateException("a bug"),
        CancellationException("stop"), OutOfMemoryError("not a real one"),
    )
    for (p in problems) {
        println(p::class.simpleName)
        println("  runCatching    ${outcome { runCatching { post(p) } }}")
        println("  Either.catch   ${outcome { Either.catch { post(p) } }}")
        println("  reserve        ${outcome { reserve(p) }}")
    }
    println("no problem:      ${reserve(null)}")
}
