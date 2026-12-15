package workbench.memory.l02;

import com.sun.management.ThreadMXBean;
import workbench.memory.Jvm;

import java.lang.management.ManagementFactory;
import java.util.Arrays;
import java.util.HashMap;
import java.util.Map;
import java.util.function.IntFunction;

/**
 * Three keys for one cache: the bytes of 10,000 lookups, in the first round and in round 20.
 * With JVM flags as arguments, for example -Pargs=-XX:-DoEscapeAnalysis, it runs again in a child JVM.
 */
public class LookupKeyDemo {
    record ThumbKey(String name, int width, int height) {}

    static final ThreadMXBean THREADS = (ThreadMXBean) ManagementFactory.getThreadMXBean();
    static final Map<String, byte[]> byText = new HashMap<>();
    static final Map<ThumbKey, byte[]> byKey = new HashMap<>();
    static final String[] NAMES = new String[100];

    static byte[] findFormat(String name, int width, int height) {
        return byText.get(String.format("%s@%dx%d", name, width, height));
    }

    static byte[] findConcat(String name, int width, int height) {
        return byText.get(name + "@" + width + "x" + height);
    }

    static byte[] findRecord(String name, int width, int height) {
        return byKey.get(new ThumbKey(name, width, height));
    }

    static void show(String what, IntFunction<byte[]> find) {
        long first = 0, last = 0;
        int found = 0;
        for (int round = 1; round <= 20; round++) {
            long before = THREADS.getCurrentThreadAllocatedBytes();
            for (int i = 0; i < 10_000; i++) if (find.apply(i % 100) != null) found++;
            last = THREADS.getCurrentThreadAllocatedBytes() - before;
            if (round == 1) first = last;
        }
        System.out.printf("%-14s round 1: %4d bytes, round 20: %4d bytes for each lookup (%,d found)%n", what, first / 10_000, last / 10_000, found);
    }

    public static void main(String[] args) {
        if (args.length > 0) {
            Jvm.run(Arrays.asList(args), LookupKeyDemo.class.getName());
            return;
        }
        for (int i = 0; i < 100; i++) {
            NAMES[i] = "photo-" + i + ".jpg";
            byText.put(NAMES[i] + "@160x120", new byte[8]);
            byKey.put(new ThumbKey(NAMES[i], 160, 120), new byte[8]);
        }
        show("String.format", i -> findFormat(NAMES[i], 160, 120));
        show("concatenation", i -> findConcat(NAMES[i], 160, 120));
        show("record key", i -> findRecord(NAMES[i], 160, 120));
    }
}
