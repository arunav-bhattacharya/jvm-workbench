package workbench.startup.l01.demo;

import java.util.ArrayList;
import java.util.List;
import java.util.function.ToDoubleFunction;

/** One start proves nothing. This demo starts the service 15 times with each set of flags, in turns, and gives the range. */
public class StartRangeDemo {
    static final int STARTS = 15;

    public static void main(String[] args) throws Exception {
        FirstRequestTimer.warmUpClient();
        List<String> archive = List.of(), noArchive = List.of("-Xshare:off");
        FirstRequestTimer.start(FirstRequestTimer.class, archive);                             // not counted: the files come into memory
        FirstRequestTimer.start(FirstRequestTimer.class, noArchive);
        List<FirstRequestTimer.Start> with = new ArrayList<>(), without = new ArrayList<>();
        for (int i = 0; i < STARTS; i++) {                            // in turns, so other work hits both the same
            with.add(FirstRequestTimer.start(FirstRequestTimer.class, archive));
            without.add(FirstRequestTimer.start(FirstRequestTimer.class, noArchive));
        }
        System.out.printf("JDK %s, %d starts each, in ms: lowest, middle, highest%n", Runtime.version(), STARTS);
        print("with the archive of the JDK", with);
        print("with -Xshare:off", without);
    }

    static void print(String title, List<FirstRequestTimer.Start> starts) {
        System.out.println(title);
        row("Create VM", starts, FirstRequestTimer.Start::createVm);
        row("started in", starts, FirstRequestTimer.Start::startedIn);
        row("first 200", starts, FirstRequestTimer.Start::first200);
        row("first request", starts, FirstRequestTimer.Start::firstRequest);
        row("second request", starts, FirstRequestTimer.Start::secondRequest);
    }

    static void row(String name, List<FirstRequestTimer.Start> starts, ToDoubleFunction<FirstRequestTimer.Start> clock) {
        double[] ms = starts.stream().mapToDouble(clock).sorted().toArray();
        System.out.printf("  %-15s %6.1f  %6.1f  %6.1f%n", name, ms[0], ms[ms.length / 2], ms[ms.length - 1]);
    }
}
