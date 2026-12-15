package workbench.functional.l04.demo;

import java.util.ArrayList;
import java.util.List;

/** Java twin of JarFold.kt. */
public class JarFoldJava {

    enum Status { GOLDEN, RAW, BURNT }
    record Cookie(String id, int grams, Status status, int bite) {}

    static final List<Cookie> DAY = List.of(
            new Cookie("c1", 45, Status.GOLDEN, 0), new Cookie("c2", 90, Status.RAW, 0),
            new Cookie("c3", 50, Status.GOLDEN, 10), new Cookie("c4", 80, Status.BURNT, 0),
            new Cookie("c5", 30, Status.GOLDEN, 0));

    /** The loop: a start value, and one step for each cookie. */
    static int jarLoop(int start, List<Cookie> cookies) {
        int jar = start;
        for (Cookie c : cookies) {
            if (c.status() == Status.GOLDEN) jar += c.grams() - c.bite();
        }
        return jar;
    }

    /** The step alone: the result so far and one cookie go in, and the next result comes out. */
    static int addCookie(int jar, Cookie c) {
        return switch (c.status()) {
            case GOLDEN -> jar + c.grams() - c.bite();
            case RAW, BURNT -> jar;
        };
    }

    /** The same loop with `reduce`: the start, and the step. A stream with many threads uses the third argument. */
    static int jarGrams(int start, List<Cookie> cookies) {
        return cookies.stream().reduce(start, (jar, c) -> addCookie(jar, c), Integer::sum);
    }

    public static void main(String[] args) {
        System.out.println("loop:        " + jarLoop(200, DAY));
        System.out.println("reduce:      " + jarGrams(200, DAY));
        List<Integer> steps = new ArrayList<>(List.of(200));
        for (Cookie c : DAY) steps.add(addCookie(steps.getLast(), c));
        System.out.println("each step:   " + steps);
        System.out.println("no cookies:  " + jarGrams(200, List.of()));
        System.out.println("no start:    " + DAY.stream().map(Cookie::grams).reduce(Integer::sum));
    }
}
