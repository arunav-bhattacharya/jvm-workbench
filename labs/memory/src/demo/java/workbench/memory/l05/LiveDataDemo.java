package workbench.memory.l05;

import workbench.memory.Jvm;

import java.util.Arrays;
import java.util.List;
import java.util.regex.Pattern;

/** The longest pause when 5 MB stay alive, and when 200 MB stay alive: G1 and ZGC. Each case is a child JVM. */
public class LiveDataDemo {
    static volatile Object sink;

    /** Keeps {@code liveMb} of arrays of 1 KB, and then makes 4 GB of garbage. */
    static void load(int liveMb) {
        byte[][] live = new byte[liveMb * 1_000][];
        for (int i = 0; i < live.length; i++) live[i] = new byte[1_024];
        for (int i = 0; i < 4_000_000; i++) sink = new byte[1_024];
        sink = live;
    }

    public static void main(String[] args) {
        if (args.length > 0) {
            load(Integer.parseInt(args[0]));
            return;
        }
        Pattern pause = Pattern.compile("Pause .*?([\\d.]+)ms$");
        for (String gc : List.of("-XX:+UseG1GC", "-XX:+UseZGC")) {
            for (int liveMb : new int[] {5, 50, 200}) {
                List<String> log = Jvm.lines(List.of(gc, "-Xms3g", "-Xmx3g", "-Xlog:gc,gc+phases"), LiveDataDemo.class.getName(), "" + liveMb);
                double[] ms = log.stream().map(pause::matcher).filter(m -> m.find()).mapToDouble(m -> Double.parseDouble(m.group(1))).toArray();
                double longest = Arrays.stream(ms).max().orElse(0);
                System.out.printf("%-14s %3d MB alive: %3d pauses, the longest %7.3f ms%n", gc, liveMb, ms.length, longest);
            }
        }
    }
}
