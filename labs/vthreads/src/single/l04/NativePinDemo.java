import jdk.jfr.Recording;
import jdk.jfr.consumer.RecordedEvent;
import jdk.jfr.consumer.RecordingFile;

import java.lang.foreign.Arena;
import java.lang.foreign.FunctionDescriptor;
import java.lang.foreign.Linker;
import java.lang.foreign.MemorySegment;
import java.lang.foreign.ValueLayout;
import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * A virtual thread calls the C function qsort, and qsort calls a Java comparator that sleeps 100 ms.
 * The frame of qsort is a native frame on the stack of the virtual thread, so the sleep pins.
 * One carrier, and a ticker that ticks every 50 ms, as in PinningDemo.
 *
 * The Foreign Function and Memory API is final since JDK 22, and the labs compile for JDK 21, so
 * Gradle does not compile this file. Run it as a single-file program from the labs folder (JDK 22
 * or later; tested on JDK 25):
 *
 *   java --enable-native-access=ALL-UNNAMED vthreads/src/single/l04/NativePinDemo.java
 */
public class NativePinDemo {
    static int compare(MemorySegment a, MemorySegment b) {
        try {
            Thread.sleep(100);                           // a blocking call below a native frame
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        return Integer.compare(a.get(ValueLayout.JAVA_INT, 0), b.get(ValueLayout.JAVA_INT, 0));
    }

    public static void main(String[] args) throws Throwable {
        System.setProperty("jdk.virtualThreadScheduler.parallelism", "1");   // one carrier makes a pin easy to see
        System.out.println("JDK " + Runtime.version() + ", 1 carrier thread");

        // void qsort(void* base, size_t count, size_t size, int (*compare)(const void*, const void*))
        Linker linker = Linker.nativeLinker();
        MethodHandle qsort = linker.downcallHandle(linker.defaultLookup().find("qsort").orElseThrow(),
                FunctionDescriptor.ofVoid(ValueLayout.ADDRESS, ValueLayout.JAVA_LONG, ValueLayout.JAVA_LONG, ValueLayout.ADDRESS));
        MethodHandle compare = MethodHandles.lookup().findStatic(NativePinDemo.class, "compare",
                MethodType.methodType(int.class, MemorySegment.class, MemorySegment.class));
        var intPointer = ValueLayout.ADDRESS.withTargetLayout(ValueLayout.JAVA_INT);

        Path file = Files.createTempFile("native-pin", ".jfr");
        try (Arena arena = Arena.ofShared(); Recording rec = new Recording()) {
            MemorySegment callback = linker.upcallStub(compare, FunctionDescriptor.of(ValueLayout.JAVA_INT, intPointer, intPointer), arena);
            MemorySegment numbers = arena.allocateFrom(ValueLayout.JAVA_INT, 2, 1);
            rec.enable("jdk.VirtualThreadPinned").withThreshold(Duration.ofMillis(20));
            rec.start();

            List<Long> ticks = Collections.synchronizedList(new ArrayList<>());
            Thread ticker = Thread.ofVirtual().start(() -> {
                for (int i = 0; i < 8; i++) {
                    ticks.add(System.nanoTime());
                    try { Thread.sleep(50); } catch (InterruptedException e) { return; }
                }
            });
            Thread.sleep(10);
            Thread sorter = Thread.ofVirtual().start(() -> {
                try {
                    qsort.invokeExact(numbers, 2L, 4L, callback);   // Java -> qsort (native) -> compare (Java)
                } catch (Throwable e) {
                    throw new IllegalStateException(e);
                }
            });
            sorter.join();
            ticker.join();

            rec.stop();
            rec.dump(file);
            long maxGap = 0;
            for (int i = 1; i < ticks.size(); i++) maxGap = Math.max(maxGap, (ticks.get(i) - ticks.get(i - 1)) / 1_000_000);
            List<RecordedEvent> pins = RecordingFile.readAllEvents(file).stream()
                    .filter(e -> e.getEventType().getName().equals("jdk.VirtualThreadPinned"))
                    .toList();
            System.out.printf("sleep in a callback of qsort   longest gap between ticks: %3d ms   pinned events: %d%n", maxGap, pins.size());
            for (RecordedEvent pin : pins) System.out.println("    reason: " + pin.getString("pinnedReason"));
            System.out.println("sorted: " + numbers.get(ValueLayout.JAVA_INT, 0) + ", " + numbers.get(ValueLayout.JAVA_INT, 4));
        } finally {
            Files.deleteIfExists(file);
        }
    }
}
