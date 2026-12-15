package workbench.kotlin.l03.demo;

import java.util.Map;

/** Java twin of ShopConfigDemo.kt. The check is in the constructor, with one line for each key. */
public class ShopConfigDemoJava {
    static final class LateConfigJava {
        private final Map<String, Object> settings;
        LateConfigJava(Map<String, Object> settings) { this.settings = settings; }

        String printerHost() { return (String) settings.get("printerHost"); }
        long timeoutMs() { return (Long) settings.get("timeoutMs"); }          // null: NullPointerException
    }

    static final class EarlyConfigJava {
        final String printerHost;
        final long timeoutMs;

        EarlyConfigJava(Map<String, Object> settings) {
            printerHost = required(settings, "printerHost", String.class);
            timeoutMs = required(settings, "timeoutMs", Long.class);
        }

        private static <T> T required(Map<String, Object> settings, String key, Class<T> type) {
            if (!settings.containsKey(key)) throw new IllegalArgumentException("missing key '" + key + "'");
            Object value = settings.get(key);
            if (!type.isInstance(value))
                throw new IllegalArgumentException("key '" + key + "' has the value " + value + ", and not a " + type.getSimpleName());
            return type.cast(value);
        }
    }

    public static void main(String[] args) {
        Map<String, Object> partial = Map.of("printerHost", "laser-1.local");
        LateConfigJava late = new LateConfigJava(partial);
        System.out.println("LateConfigJava is built");
        try { late.timeoutMs(); } catch (NullPointerException e) { System.out.println("at the read:  NullPointerException"); }

        try { new EarlyConfigJava(partial); } catch (IllegalArgumentException e) { System.out.println("at the build: " + e.getMessage()); }
        try {
            new EarlyConfigJava(Map.of("printerHost", "laser-1.local", "timeoutMs", "2000"));
        } catch (IllegalArgumentException e) {
            System.out.println("at the build: " + e.getMessage());
        }
        System.out.println(new EarlyConfigJava(Map.of("printerHost", "laser-1.local", "timeoutMs", 2_000L)).timeoutMs);
    }
}
