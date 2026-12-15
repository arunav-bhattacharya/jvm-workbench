package workbench.generics.l02.demo

/** A small cache. get() returns null for "no entry". Is that always true? */
class Cache<K, V> {
    private val entries = HashMap<K, V>()
    fun put(key: K, value: V) { entries[key] = value }
    fun get(key: K): V? = entries[key]
}

/** The same cache with the bound Any: no type argument can be a nullable type. */
class SafeCache<K : Any, V : Any> {
    private val entries = HashMap<K, V>()
    fun put(key: K, value: V) { entries[key] = value }
    fun get(key: K): V? = entries[key]     // null has one meaning here: no entry
}

/** T? goes in and T comes out. The difference has a meaning only because T is not nullable. */
fun <T : Any> orElse(value: T?, fallback: T): T = value ?: fallback

fun main() {
    // V = String? is allowed, because the default bound of V is Any?
    val problems = Cache<String, String?>()
    problems.put("apples", null)          // "we checked the apples: no problem"
    println("apples -> ${problems.get("apples")}")     // a stored null
    println("figs -> ${problems.get("figs")}")         // no entry

    val safe = SafeCache<String, String>()
    safe.put("apples", "none")
    println("apples -> ${safe.get("apples")}")
    println("figs -> ${safe.get("figs")}")

    val variety: String = orElse(null, "Gala")         // String, and not String?
    println("orElse -> $variety")

    // Wrong moves. Uncomment ONE at a time, predict the error, then run.
    // val bad = SafeCache<String, String?>()
    // safe.put("pears", null)
}
