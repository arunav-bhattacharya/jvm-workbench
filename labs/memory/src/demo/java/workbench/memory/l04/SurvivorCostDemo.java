package workbench.memory.l04;

import workbench.memory.Jvm;

import java.util.Arrays;
import java.util.List;

/** Young collections with the same full eden, and with more and more survivors. Each case is a child JVM. */
public class SurvivorCostDemo {
    static volatile Object sink;

    /** Keeps {@code liveMb} of small arrays, and makes garbage until eden is full. */
    static void fillEden(int liveMb) {
        byte[][] live = new byte[liveMb * 1_000][];                // 1,000 arrays of about 1 KB in each MB
        for (int i = 0; i < live.length; i++) live[i] = new byte[1_024];
        for (int i = 0; i < 1_000_000; i++) sink = new byte[1_024];   // about 1 GB of garbage
        if (live.length > 0 && live[0] == null) throw new AssertionError();
        sink = live;
    }

    public static void main(String[] args) {
        if (args.length > 0) {
            fillEden(Integer.parseInt(args[0]));
            return;
        }
        // eden is 500 MB or more in each case: -Xmn600m sets the size of the young generation
        List<String> flags = List.of("-XX:+UseG1GC", "-Xms3g", "-Xmx3g", "-Xmn600m", "-Xlog:gc");
        for (int liveMb : new int[] {0, 5, 50, 100, 200}) {
            double[] ms = new double[5];
            String heap = "";
            for (int run = 0; run < ms.length; run++) {
                String first = Jvm.lines(flags, SurvivorCostDemo.class.getName(), "" + liveMb).stream()
                        .filter(line -> line.contains("GC(0) Pause Young")).findFirst().orElseThrow();
                String[] words = first.split(" ");                // the last two: 601M->1M(3072M) 3.084ms
                heap = words[words.length - 2];
                ms[run] = Double.parseDouble(words[words.length - 1].replace("ms", ""));
            }
            Arrays.sort(ms);
            System.out.printf("%3d MB kept: %-18s pause %5.1f ms (the middle one of 5 runs)%n", liveMb, heap, ms[2]);
        }
    }
}
