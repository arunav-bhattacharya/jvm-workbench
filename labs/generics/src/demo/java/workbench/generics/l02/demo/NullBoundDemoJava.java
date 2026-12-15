package workbench.generics.l02.demo;

import java.util.HashMap;
import java.util.Map;
import java.util.Objects;

/** Java twin of NullBoundDemo.kt. Java has no T : Any, so the nearest tool is a check at run time. */
public class NullBoundDemoJava {

    static class Cache<K, V> {
        private final Map<K, V> entries = new HashMap<>();
        void put(K key, V value) { entries.put(key, value); }       // a HashMap accepts a null value
        V get(K key) { return entries.get(key); }                   // null: no entry, or a stored null?
    }

    /** The same cache with a check at run time. */
    static class SafeCache<K, V> {
        private final Map<K, V> entries = new HashMap<>();
        void put(K key, V value) { entries.put(key, Objects.requireNonNull(value, "no null values")); }
        V get(K key) { return entries.get(key); }                   // null has one meaning here: no entry
    }

    public static void main(String[] args) {
        Cache<String, String> problems = new Cache<>();
        problems.put("apples", null);          // "we checked the apples: no problem"
        System.out.println("apples -> " + problems.get("apples"));   // a stored null
        System.out.println("figs -> " + problems.get("figs"));       // no entry

        SafeCache<String, String> safe = new SafeCache<>();
        safe.put("apples", "none");
        System.out.println("apples -> " + safe.get("apples"));
        System.out.println("figs -> " + safe.get("figs"));

        // Wrong move. Remove the two slashes, predict the result, then run.
        // safe.put("pears", null);
    }
}
