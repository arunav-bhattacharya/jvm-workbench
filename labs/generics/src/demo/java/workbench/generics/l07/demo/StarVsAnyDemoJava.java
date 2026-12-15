package workbench.generics.l07.demo;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/** The Java twin of StarVsAnyDemo.kt. List<Object> takes each value. List<?> is a list of one unknown type. */
public class StarVsAnyDemoJava {

    static void addPriceTag(List<Object> list) { list.add("price tag"); }

    static int countItems(List<?> list) { return list.size(); }

    public static void main(String[] args) {
        List<Object> drawer = new ArrayList<>(Arrays.asList("pencil", 3, null));   // the drawer takes each value
        List<String> varieties = new ArrayList<>(List.of("Gala"));

        addPriceTag(drawer);
        System.out.println("drawer = " + drawer);
        System.out.println("countItems(varieties) = " + countItems(varieties) + ", countItems(drawer) = " + countItems(drawer));

        // Wrong line. Remove the slashes, predict the error, and run.
        // addPriceTag(varieties);
    }
}
