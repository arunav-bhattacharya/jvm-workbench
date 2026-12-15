package workbench.memory.l07

import jdk.jfr.Recording
import jdk.jfr.consumer.RecordedObject
import jdk.jfr.consumer.RecordingFile
import workbench.memory.Jvm
import java.lang.reflect.Modifier
import java.util.UUID
import kotlin.io.path.createTempFile
import kotlin.io.path.deleteExisting

/** One line for each step: the class of an object, and the field that holds the object of the line before. */
private fun path(sample: RecordedObject): String = buildString {
    append("byte[]  the pixels")
    var ref: RecordedObject? = sample.getValue("referrer")
    while (ref != null) {
        val holder: RecordedObject = ref.getValue("object") ?: break
        val field: RecordedObject? = ref.getValue("field")
        val array: RecordedObject? = ref.getValue("array")
        append("\n  held by ").append(holder.getClass("type").name)
        val isStatic = field != null && Modifier.isStatic(field.getShort("modifiers").toInt())
        if (field != null) append(if (isStatic) ", static field " else ", field ").append(field.getString("name"))
        if (isStatic) break                                            // a static field: this is the root that you look for
        if (array != null) append(", one of ").append(array.getInt("size")).append(" places")
        ref = holder.getValue("referrer")
    }
}

/**
 * Who holds the pixels? Java Flight Recorder takes samples of objects that stay alive, and finds the path from a GC root
 * to each one. The demo fills the cache of LeakDemo and prints one path, from the byte array up to the static field.
 */
fun main(args: Array<String>) {
    if (args.isEmpty()) {
        Jvm.run(listOf("-Xmx256m", "-Xlog:jfr*=off"), "workbench.memory.l07.LeakPathDemoKt", "child")
        return
    }
    val file = createTempFile("leak", ".jfr")
    Recording().use { recording ->
        recording.enable("jdk.OldObjectSample").with("cutoff", "infinity")
        recording.start()
        repeat(20_000) { handle(UUID.randomUUID().toString()) }
        recording.stop()
        recording.dump(file)
    }
    RecordingFile.readAllEvents(file).asSequence()
        .filter { it.eventType.name == "jdk.OldObjectSample" }
        .map { it.getValue<RecordedObject>("object") }
        .filter { it.getClass("type").name == "[B" }
        .map(::path)
        .firstOrNull { "pixels\n" in it && "field pixels" in it }      // one path is enough: the other ones look the same
        ?.let(::println)
    file.deleteExisting()
}
