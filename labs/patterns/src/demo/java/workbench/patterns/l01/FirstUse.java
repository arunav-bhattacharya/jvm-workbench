package workbench.patterns.l01;

/** When does each form build its one object? The demo calls a different static method first. */
public class FirstUse {
    static int built;

    // A static field: built when the class is initialized
    static final class Eager {
        private static final Eager INSTANCE = new Eager();
        private Eager() { built++; }
        static Eager getInstance() { return INSTANCE; }
        static String currency() { return "EUR"; }
    }

    // The holder idiom: built when Holder is initialized, and only getInstance() uses Holder
    static final class PriceList {
        private PriceList() { built++; }
        private static final class Holder { static final PriceList INSTANCE = new PriceList(); }
        static PriceList getInstance() { return Holder.INSTANCE; }
        static String currency() { return "EUR"; }
    }

    // An enum with one constant: built when the enum is initialized
    enum OrderNumbers {
        INSTANCE;
        private long last;
        OrderNumbers() { built++; }
        synchronized long next() { return ++last; }
        static String prefix() { return "o-"; }
    }

    public static void main(String[] args) {
        say("static field, currency()     ", Eager::currency);
        say("static field, getInstance()  ", Eager::getInstance);
        say("holder, currency()           ", PriceList::currency);
        say("holder, getInstance()        ", PriceList::getInstance);
        say("holder, getInstance() again  ", PriceList::getInstance);
        say("enum, prefix()               ", OrderNumbers::prefix);
        System.out.println("order numbers: " + OrderNumbers.INSTANCE.next() + ", " + OrderNumbers.INSTANCE.next());
    }

    static void say(String call, Runnable use) {
        int before = built;
        use.run();
        System.out.println(call + (built > before ? "builds the object" : "builds nothing"));
    }
}
