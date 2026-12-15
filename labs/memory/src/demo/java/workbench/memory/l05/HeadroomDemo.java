package workbench.memory.l05;

import workbench.memory.Jvm;
import workbench.memory.l04.ServiceLoad;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.regex.Pattern;

/** Eight threads make garbage for two seconds under ZGC, with less and less heap. Counts the allocation stalls. */
public class HeadroomDemo {
    static final int THREADS = 8;

    /** A request thread waits in an allocation stall when the heap is full before ZGC has freed enough. */
    static void load() throws InterruptedException {
        List<Thread> threads = new ArrayList<>();
        for (int i = 0; i < THREADS; i++) threads.add(Thread.ofPlatform().start(() -> ServiceLoad.run(2, 0.24 / THREADS)));
        for (Thread thread : threads) thread.join();
    }

    public static void main(String[] args) throws InterruptedException {
        if (args.length > 0) {
            load();
            return;
        }
        Pattern stall = Pattern.compile("Allocation Stall \\(.*\\) ([\\d.]+)ms$");
        for (String heap : List.of("4g", "2g", "1g", "512m", "256m")) {
            List<String> log = Jvm.lines(List.of("-XX:+UseZGC", "-Xmx" + heap, "-Xlog:gc"), HeadroomDemo.class.getName(), "load");
            double[] ms = log.stream().map(stall::matcher).filter(m -> m.find()).mapToDouble(m -> Double.parseDouble(m.group(1))).toArray();
            long collections = log.stream().filter(line -> line.contains("Collection (")).count();
            double longest = Arrays.stream(ms).max().orElse(0);
            System.out.printf("-Xmx%-5s %4d collections, %5d stalls, the longest %6.1f ms%n", heap, collections, ms.length, longest);
        }
    }
}
