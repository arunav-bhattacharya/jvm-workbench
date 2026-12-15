package workbench.memory.l04;

import workbench.memory.Jvm;

import java.util.List;

/**
 * An old array of 400 MB: 781,250 cards of 512 bytes. The program writes new objects into it, and G1 logs how many
 * cards the first young collection reads. Each case is a child JVM.
 */
public class CardScanDemo {
    static Object[] old;
    static volatile Object sink;

    static void load(int writes) {
        old = new Object[100_000_000];                             // larger than half a region, so it is old at once
        int step = writes == 0 ? 0 : old.length / writes;
        for (int i = 0; i < writes; i++) old[i * step] = new byte[16];   // a young object in an old array
        for (int i = 0; i < 1_000_000; i++) sink = new byte[1_024];      // about 1 GB of garbage: eden becomes full
    }

    public static void main(String[] args) {
        if (args.length > 0) {
            load(Integer.parseInt(args[0]));
            return;
        }
        List<String> flags = List.of("-XX:+UseG1GC", "-Xms3g", "-Xmx3g", "-Xmn600m", "-Xlog:gc,gc+phases=trace");
        for (int writes : new int[] {0, 10, 10_000}) {
            String cards = "", pause = "";
            for (String line : Jvm.lines(flags, CardScanDemo.class.getName(), "" + writes)) {
                if (!line.contains("GC(0)")) continue;             // the first young collection only
                if (line.contains("Scanned Cards:")) cards = line.replaceAll(".*Sum: (\\d+),.*", "$1");
                if (line.contains("Pause Young")) pause = line.replaceAll(".*\\) ", "");
            }
            System.out.printf("%,6d writes: %6s of 781,250 cards read, pause %s%n", writes, cards, pause);
        }
    }
}
