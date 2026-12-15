package workbench.generics.l02.demo;

/** Java twin of WhereDemo.kt. Two bounds at once, written with &. */
public class WhereDemoJava {

    static <T extends CharSequence & Comparable<T>> String sortedLabel(T a, T b) {
        return a.compareTo(b) < 0
                ? a + " (" + a.length() + ") then " + b + " (" + b.length() + ")"
                : b + " (" + b.length() + ") then " + a + " (" + a.length() + ")";
    }

    /** One class and one interface: javac wants the class first. */
    static <T extends Number & Comparable<T>> T clampToZero(T x) { return x; }

    // Wrong moves. Uncomment ONE at a time, predict the error, then run.
    // static <T extends Comparable<T> & Number> T classSecond(T x) { return x; }
    // static <T extends Number & Exception> void numberOrError(T t) {}

    public static void main(String[] args) {
        System.out.println(sortedLabel("kiwi", "fig"));
        System.out.println(sortedLabel(new StringBuilder("plum"), new StringBuilder("lime")));   // compiles? predict first
        System.out.println(clampToZero(7));
        // System.out.println(sortedLabel(42, 7));
    }
}
