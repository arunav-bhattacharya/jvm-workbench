package workbench.kotlin.l06.demo;

import kotlinx.serialization.SerializationException;
import kotlinx.serialization.json.Json;

/** Java twin of OldReaderDemo.kt. Java uses the same generated serializers, and asks each class for its own one. */
public class OldReaderDemoJava {
    public static void main(String[] args) {
        String newText = Json.Default.encodeToString(EventV2.Companion.serializer(), new PrintedV2("job-7", 12, "2"));
        System.out.println("new text: " + newText);

        try {
            Json.Default.decodeFromString(EventV1.Companion.serializer(), newText);
        } catch (SerializationException e) {
            System.out.println("strict old reader: " + OldReaderDemoKt.firstLine(e));
        }
        EventV1 event = OldReaderDemoKt.getTolerant().decodeFromString(EventV1.Companion.serializer(), newText);
        System.out.println("tolerant old reader: " + event);
    }
}
