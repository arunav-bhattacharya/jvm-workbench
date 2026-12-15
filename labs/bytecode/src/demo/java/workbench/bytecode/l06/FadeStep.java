package workbench.bytecode.l06;

/** A small class with one long number, to read its bytes by hand: xxd for the bytes, javap -v for the names. */
public class FadeStep {
    static long millis() {
        return 1_000L;
    }

    public static void main(String[] args) {
        System.out.println(millis() + " ms");
    }
}
