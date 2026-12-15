package workbench.generics.l07.demo;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** The Java twin of IsCheckDemo.kt. instanceof works with List<?> and Map<?, ?>, and not with List<Integer>. */
public class IsCheckDemoJava {

    static String shape(Object note) {
        if (note == null) return "empty";
        if (note instanceof Map<?, ?> map) return "a map with keys " + map.keySet();
        if (note instanceof List<?> list) return "a list of " + list.size();
        return "a single value: " + note;
    }

    static List<Integer> weightsIn(Object note) {
        List<Integer> out = new ArrayList<>();
        if (note instanceof List<?> list) {
            for (Object e : list) if (e instanceof Integer i) out.add(i);   // check each element
        }
        return out;
    }

    @SuppressWarnings("unchecked")
    public static void main(String[] args) {
        Map<String, Object> fields = new LinkedHashMap<>();    // keeps the order of the keys, as mapOf does in Kotlin
        fields.put("supplier", "Hillside Orchard");
        fields.put("weights", List.of(180, "bruised", 150));
        Object note = fields;
        System.out.println(shape(note));
        System.out.println(shape(List.of(1, 2, 3)));
        System.out.println(shape(42));

        Object weights = ((Map<?, ?>) note).get("weights");
        System.out.println("weights = " + weightsIn(weights));

        List<Integer> trusted = (List<Integer>) weights;       // the cast passes, also with "bruised" in the list
        try {
            int sum = 0;
            for (int w : trusted) sum += w;
            System.out.println("sum = " + sum);
        } catch (ClassCastException e) {
            System.out.println("sum: ClassCastException");
        }

        // Wrong line. Remove the slashes, predict the error, and run.
        // if (weights instanceof List<Integer>) System.out.println("a list of weights");
    }
}
