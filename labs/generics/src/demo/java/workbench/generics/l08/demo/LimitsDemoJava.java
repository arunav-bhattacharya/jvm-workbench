package workbench.generics.l08.demo;

import java.util.List;

/** The Java twin of LimitsDemo.kt. A Class object has the same limit: List.class is the class of each List. */
public class LimitsDemoJava {

    @SuppressWarnings("unchecked")
    static <T> List<T> filterIsInstance(List<?> items, Class<?> type) {
        return (List<T>) items.stream().filter(type::isInstance).toList();
    }

    public static void main(String[] args) {
        List<Object> boxes = List.of(List.of(180, 150), List.of("Gala"), "Fuji");
        List<List<String>> nameLists = filterIsInstance(boxes, List.class);
        System.out.println("lists of names? " + nameLists);
        try {
            String first = nameLists.get(0).get(0);
            System.out.println(first);
        } catch (ClassCastException e) {
            System.out.println("ClassCastException at the read: " + e.getMessage().split(" \\(")[0]);
        }

        // Java finds a null at run time.
        Object maybe = null;
        try {
            System.out.println(maybe.getClass());
        } catch (NullPointerException e) {
            System.out.println("NullPointerException from getClass() on null");
        }

        // Wrong line. Remove the slashes, predict the error, and run.
        // Class<?> c = List<String>.class;
    }
}
