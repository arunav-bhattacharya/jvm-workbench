package workbench.generics.l07.demo;

import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.stream.Collectors;

/** The Java twin of RenderDemo.kt. */
public class RenderDemoJava {

    /** The first draft: a map of Object to Object. */
    static String renderAny(Map<Object, Object> map) { return map.toString(); }

    /** One ? for each type parameter. It only reads the keys and the values. */
    static String renderFlat(Map<?, ?> map) {
        return map.entrySet().stream()
            .sorted(Comparator.comparing(e -> String.valueOf(e.getKey())))   // a key is an Object
            .map(e -> e.getKey() + "=" + e.getValue())
            .collect(Collectors.joining(", ", "{", "}"));
    }

    /** The same, and a value that is a map gets the same form. */
    static String render(Map<?, ?> map) {
        return map.entrySet().stream()
            .sorted(Comparator.comparing(e -> String.valueOf(e.getKey())))
            .map(e -> e.getKey() + "=" + (e.getValue() instanceof Map<?, ?> m ? render(m) : e.getValue()))
            .collect(Collectors.joining(", ", "{", "}"));
    }

    public static void main(String[] args) {
        Map<String, Integer> small = Map.of("crates", 4);

        // Wrong line. Remove the slashes, predict the error, and run.
        // System.out.println(renderAny(small));

        Map<String, Object> apple = new LinkedHashMap<>();       // keeps the order of the keys
        apple.put("name", "Gala");
        apple.put("grams", 180);
        Map<String, Object> note = new LinkedHashMap<>();
        note.put("crates", 4);
        note.put("apple", apple);
        System.out.println("flat: " + renderFlat(small) + " " + renderFlat(note));
        System.out.println("full: " + render(note));
    }
}
