package workbench.startup.l02.demo

import workbench.startup.l01.demo.warmUpClient

/**
 * Makes two AOT caches for the parcel service (JDK 25). The first training run only starts and stops the service.
 * The second one also sends requests. Then it compares the first request of a new start.
 */
fun main() {
    val jar = serviceJar()
    val start = jar.resolveSibling("start-only-kt.aot")
    val real = jar.resolveSibling("with-requests-kt.aot")
    warmUpClient()
    train(jar, "-XX:AOTCacheOutput=$start", requests = 0)
    train(jar, "-XX:AOTCacheOutput=$real", requests = 2)
    measure(jar, linkedMapOf(
        "no AOT cache" to emptyList(),
        "trained: start and stop" to listOf("-XX:AOTCache=$start"),
        "trained: with requests" to listOf("-XX:AOTCache=$real"),
    ))
}
