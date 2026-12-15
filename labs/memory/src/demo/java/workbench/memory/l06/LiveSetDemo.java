package workbench.memory.l06;

import workbench.memory.Jvm;

import java.util.ArrayDeque;
import java.util.List;
import java.util.Queue;
import java.util.regex.MatchResult;
import java.util.regex.Pattern;

/** The heap that is in use after each young collection: for a cache with a limit, and for one with no limit. */
public class LiveSetDemo {
    static final int UPLOADS = 380_000;
    static volatile Object sink;

    static void serve(int maxEntries) {
        Queue<byte[]> cache = new ArrayDeque<>();
        for (int i = 0; i < UPLOADS; i++) {
            sink = new byte[20 * 1024];                              // the upload: garbage after this step
            cache.add(new byte[512]);                                // the thumbnail: it stays in the cache
            if (cache.size() > maxEntries) cache.remove();
        }
        if (cache.isEmpty()) throw new AssertionError();
    }

    public static void main(String[] args) {
        if (args.length > 0) {
            serve(Integer.parseInt(args[0]));
            return;
        }
        Pattern after = Pattern.compile("Pause Young .*->(\\d+)M\\(");
        for (int maxEntries : new int[] {40_000, Integer.MAX_VALUE}) {
            String log = String.join("\n", Jvm.lines(List.of("-XX:+UseG1GC", "-Xmx256m", "-Xlog:gc"), LiveSetDemo.class.getName(), "" + maxEntries));
            List<Integer> mb = after.matcher(log).results().map((MatchResult m) -> Integer.valueOf(m.group(1))).toList();
            System.out.println(maxEntries == 40_000 ? "a cache with 40,000 entries at most:" : "a cache with no limit:");
            System.out.println("  " + mb);
        }
    }
}
