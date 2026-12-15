package workbench.memory.l06;

import workbench.memory.Jvm;
import workbench.memory.l04.ServiceLoad;

import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** One second of service load with -Xlog:gc. Prints the first line, one G1 cycle, and two sums of the times. */
public class GcLineDemo {
    static final Pattern TIME = Pattern.compile(" ([\\d.]+)ms$");
    static final Pattern PAUSE = Pattern.compile("GC\\(\\d+\\) Pause .* ([\\d.]+)ms$");

    static void sum(String name, Pattern pattern, List<String> log) {
        double[] ms = log.stream().map(pattern::matcher).filter(Matcher::find).mapToDouble(m -> Double.parseDouble(m.group(1))).toArray();
        double total = 0;
        for (double time : ms) total += time;
        System.out.printf("%-26s %3d lines, %7.1f ms%n", name, ms.length, total);
    }

    public static void main(String[] args) {
        if (args.length > 0) {
            ServiceLoad.run(1, 0.45);
            return;
        }
        List<String> log = Jvm.lines(List.of("-XX:+UseG1GC", "-Xmx256m", "-Xlog:gc"), GcLineDemo.class.getName(), "load");
        log.stream().filter(line -> line.contains("GC(0)")).forEach(System.out::println);
        System.out.println();
        int mark = 0;                                                    // one full cycle: around the first concurrent mark
        while (mark < log.size() - 1 && !log.get(mark).contains("Concurrent Mark Cycle")) mark++;
        int start = mark, end = mark;
        while (start > 0 && !log.get(start).contains("(Concurrent Start)")) start--;
        while (end < log.size() - 1 && !log.get(end).contains("(Mixed)")) end++;
        log.subList(start, end + 1).forEach(line -> System.out.println(line.substring(line.indexOf("GC("))));
        System.out.println();
        sum("each line with ms:", TIME, log);
        sum("only lines with Pause:", PAUSE, log);
    }
}
