package workbench.performance.l02;

import java.util.Arrays;

/** Compares two equal texts of 64 KB, with a loop of your own and with Arrays.equals. It prints the middle of 21 times. */
public class HandLoopDemo {
    static boolean sameByHand(byte[] a, byte[] b) {
        if (a.length != b.length) return false;
        for (int i = 0; i < a.length; i++) if (a[i] != b[i]) return false;
        return true;
    }

    static boolean sameWithJdk(byte[] a, byte[] b) { return Arrays.equals(a, b); }

    static void time(String name, boolean jdk, byte[] a, byte[] b) {
        long[] nanos = new long[21];
        int same = 0;
        for (int round = -30; round < nanos.length; round++) {       // the first 30 rounds are the warm-up
            long t0 = System.nanoTime();
            for (int i = 0; i < 1_000; i++) if (jdk ? sameWithJdk(a, b) : sameByHand(a, b)) same++;
            if (round >= 0) nanos[round] = (System.nanoTime() - t0) / 1_000;
        }
        Arrays.sort(nanos);
        System.out.printf("%-14s %,7d ns for one compare   (%d equal)%n", name, nanos[10], same);
    }

    public static void main(String[] args) {
        byte[] a = new byte[64 * 1024];
        for (int i = 0; i < a.length; i++) a[i] = (byte) ('a' + i % 26);
        byte[] b = a.clone();
        time("your loop", false, a, b);
        time("Arrays.equals", true, a, b);
    }
}
