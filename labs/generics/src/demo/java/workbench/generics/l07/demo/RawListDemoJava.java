package workbench.generics.l07.demo;

import java.util.ArrayList;
import java.util.List;

/** A raw type: List with no type argument. The compiler does not check what goes in. */
public class RawListDemoJava {

    @SuppressWarnings({"rawtypes", "unchecked"})
    static void addRaw(List list) { list.add(42); }

    @SuppressWarnings("rawtypes")
    static List rawBox() { return new ArrayList<>(List.of("Gala")); }

    // static void addSome(List<?> list) { list.add(42); }   // wrong line

    public static void main(String[] args) {
        List<String> varieties = new ArrayList<>(List.of("Gala"));
        addRaw(varieties);                                  // it compiles: an Integer goes into a List<String>
        System.out.println("varieties = " + varieties);
        try {
            String last = varieties.get(1);                 // the error appears here, not in addRaw
            System.out.println(last);
        } catch (ClassCastException e) {
            System.out.println("ClassCastException: " + e.getMessage());
        }
    }
}
