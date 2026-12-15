package workbench.kotlin.l06.demo

import kotlinx.serialization.SerialName
import kotlinx.serialization.SerializationException
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

/** Version 1 of the event. The label printer still has it. */
@Serializable
sealed interface EventV1

@Serializable
@SerialName("printed")
data class PrintedV1(val jobId: String, val pages: Int) : EventV1

/** Version 2, in the new app. The new field has a default value. */
@Serializable
sealed interface EventV2

@Serializable
@SerialName("printed")
data class PrintedV2(val jobId: String, val pages: Int, val tray: String? = null) : EventV2

val tolerant = Json { ignoreUnknownKeys = true }

fun firstLine(e: SerializationException) = e.message!!.lineSequence().first()

fun main() {
    val newText = Json.encodeToString<EventV2>(PrintedV2("job-7", 12, tray = "2"))
    val oldText = Json.encodeToString<EventV1>(PrintedV1("job-6", 8))
    println("new text: $newText")

    try { Json.decodeFromString<EventV1>(newText) } catch (e: SerializationException) { println("strict old reader: ${firstLine(e)}") }
    println("tolerant old reader: ${tolerant.decodeFromString<EventV1>(newText)}")
    println("new reader, old text: ${Json.decodeFromString<EventV2>(oldText)}")

    val unknownType = """{"type":"recycled","jobId":"job-8"}"""
    try { tolerant.decodeFromString<EventV1>(unknownType) } catch (e: SerializationException) { println("unknown type: ${firstLine(e)}") }
}
