package workbench.memory.l07;

import jdk.jfr.Recording;
import jdk.jfr.consumer.RecordedEvent;
import jdk.jfr.consumer.RecordedObject;
import jdk.jfr.consumer.RecordingFile;
import workbench.memory.Jvm;

import java.lang.reflect.Modifier;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.UUID;

/**
 * Who holds the pixels? Java Flight Recorder takes samples of objects that stay alive, and finds the path from a GC root
 * to each one. The demo fills the cache of LeakDemo and prints one path, from the byte array up to the static field.
 */
public class LeakPathDemo {
    public static void main(String[] args) throws Exception {
        if (args.length == 0) {
            Jvm.run(List.of("-Xmx256m", "-Xlog:jfr*=off"), LeakPathDemo.class.getName(), "child");
            return;
        }
        Path file = Files.createTempFile("leak", ".jfr");
        try (Recording recording = new Recording()) {
            recording.enable("jdk.OldObjectSample").with("cutoff", "infinity");
            recording.start();
            for (int i = 0; i < 20_000; i++) LeakDemo.handle(UUID.randomUUID().toString());
            recording.stop();
            recording.dump(file);
        }
        for (RecordedEvent event : RecordingFile.readAllEvents(file)) {
            if (!event.getEventType().getName().equals("jdk.OldObjectSample")) continue;
            RecordedObject object = event.getValue("object");
            if (!object.getClass("type").getName().equals("[B") || !path(object).contains("pixels")) continue;
            System.out.println(path(object));
            break;                                                     // one path is enough: the other ones look the same
        }
        Files.delete(file);
    }

    /** One line for each step: the class of an object, and the field that holds the object of the line before. */
    static String path(RecordedObject object) {
        StringBuilder text = new StringBuilder("byte[]  the pixels");
        for (RecordedObject ref = object.getValue("referrer"); ref != null; ) {
            RecordedObject holder = ref.getValue("object");
            if (holder == null) break;
            RecordedObject field = ref.getValue("field"), array = ref.getValue("array");
            text.append("\n  held by ").append(holder.getClass("type").getName());
            boolean isStatic = field != null && Modifier.isStatic(field.getShort("modifiers"));
            if (field != null) text.append(isStatic ? ", static field " : ", field ").append(field.getString("name"));
            if (isStatic) break;                                       // a static field: this is the root that you look for
            if (array != null) text.append(", one of ").append(array.getInt("size")).append(" places");
            ref = holder.getValue("referrer");
        }
        return text.toString();
    }
}
