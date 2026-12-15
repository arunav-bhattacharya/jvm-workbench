package workbench.jmm.l05;

import java.util.function.Supplier;

/**
 * A till connects to its receipt printer at the first use. The printer is off at call 1 and on at call 2.
 * One till uses a double check on a volatile field. The other till keeps the printer in a holder class.
 */
public class FailedBuildDemo {
    static boolean printerOn = false;   // only the main thread uses this field

    static final class Printer {
        Printer() {
            if (!printerOn) throw new IllegalStateException("the printer is off");
        }
    }

    static final class DoubleCheckTill {
        private volatile Printer printer;

        Printer printer() {
            Printer p = printer;
            if (p != null) return p;
            synchronized (this) {
                p = printer;
                if (p == null) {
                    p = new Printer();   // if this line throws, the field stays null
                    printer = p;
                }
                return p;
            }
        }
    }

    static final class HolderTill {
        private static final class Holder {
            static final Printer PRINTER = new Printer();   // if this line throws, the class Holder is broken for good
        }

        static Printer printer() { return Holder.PRINTER; }
    }

    public static void main(String[] args) {
        DoubleCheckTill till = new DoubleCheckTill();
        System.out.println("double check, call 1: " + attempt(till::printer));
        System.out.println("holder class, call 1: " + attempt(HolderTill::printer));
        printerOn = true;
        System.out.println("-- the printer is on now --");
        System.out.println("double check, call 2: " + attempt(till::printer));
        System.out.println("holder class, call 2: " + attempt(HolderTill::printer));
    }

    static String attempt(Supplier<Printer> call) {
        try {
            call.get();
            return "got a printer";
        } catch (Throwable t) {
            return t.toString();
        }
    }
}
