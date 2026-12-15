package workbench.kotlin.l01.demo

/** The library print-tools. FrozenCopyDemo uses it as version 1, and then as a new jar with version 2. */
inline fun stampInline(text: () -> String): String = "v1 " + text()

fun stampPlain(text: () -> String): String = "v1 " + text()
