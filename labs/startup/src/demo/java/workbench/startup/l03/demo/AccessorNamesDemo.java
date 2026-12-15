package workbench.startup.l03.demo;

import java.lang.reflect.Method;
import java.util.Arrays;

/** Prints the metadata entry for an event class: its constructor and each method that reads a field. */
public class AccessorNamesDemo {
    public record ParcelScanned(String parcelId, String depot, long weightGrams) { }

    public static void main(String[] args) {
        Class<?> type = ParcelScanned.class;
        System.out.println("type   " + type.getName());
        System.out.println("method <init> " + Arrays.stream(type.getConstructors()[0].getParameterTypes()).map(Class::getName).toList());
        Arrays.stream(type.getDeclaredMethods()).filter(m -> m.getParameterCount() == 0 && !m.getName().matches("toString|hashCode"))
                .map(Method::getName).sorted().forEach(name -> System.out.println("method " + name + " []"));
    }
}
