package workbench.bytecode.l01;

import java.util.Map;

/** A call sheet that is built one line too early. No line throws, and one answer is wrong. */
public class CallSheetDemo {
    static final class CallSheet {
        static final Map<String, Integer> MINUTES_BY_ROLE = Map.of("LEAD", 90, "CHORUS", 45);
        static final CallSheet INSTANCE = new CallSheet();       // runs here
        static final int DEFAULT_MINUTES = Integer.parseInt(System.getProperty("calls.default.minutes", "60"));

        final int fallbackMinutes = DEFAULT_MINUTES;             // still 0 here

        int minutesBefore(String role) { return MINUTES_BY_ROLE.getOrDefault(role, fallbackMinutes); }
    }

    public static void main(String[] args) {
        System.out.println("CHORUS: " + CallSheet.INSTANCE.minutesBefore("CHORUS"));
        System.out.println("VIOLIN: " + CallSheet.INSTANCE.minutesBefore("VIOLIN"));
        System.out.println("DEFAULT_MINUTES now: " + CallSheet.DEFAULT_MINUTES);
    }
}
