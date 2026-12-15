package workbench.patterns.l07;

import java.io.IOException;

/** Execute around: one function has the steps, and the caller gives it the middle step as a lambda. */
public class AroundDemo {
    /** A courier library of a different company. Its methods throw a checked exception. */
    static final class CourierLibrary {
        private int calls;
        String book(String address) throws IOException {
            calls++;
            if (address.isEmpty()) return "";
            if (calls == 1) throw new IOException("line busy");
            return "PP-" + (1_248 + calls);
        }
    }

    @FunctionalInterface
    interface IoCall<T> { T call() throws IOException; }          // Supplier.get() cannot throw IOException

    static <T> T logged(String name, IoCall<T> body) throws IOException {
        System.out.println("  start " + name);
        try {
            return body.call();                                   // the step of the caller
        } finally {
            System.out.println("  end   " + name);
        }
    }

    static <T> T retrying(int attempts, IoCall<T> body) throws IOException {
        for (int i = 1; ; i++) {
            try {
                return body.call();
            } catch (IOException e) {
                System.out.println("  attempt " + i + ": " + e.getMessage());
                if (i == attempts) throw e;
            }
        }
    }

    static String bookOrNull(CourierLibrary lib, String address) throws IOException {
        String ref = logged("book", () -> retrying(3, () -> lib.book(address)));
        return ref.isEmpty() ? null : ref;                        // a lambda cannot return from bookOrNull
    }

    public static void main(String[] args) throws IOException {
        CourierLibrary lib = new CourierLibrary();
        System.out.println("12 Mill Lane: " + bookOrNull(lib, "12 Mill Lane"));
        System.out.println("no address:   " + bookOrNull(lib, ""));
    }
}
