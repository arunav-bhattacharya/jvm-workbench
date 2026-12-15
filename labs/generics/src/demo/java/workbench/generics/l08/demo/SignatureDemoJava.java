package workbench.generics.l08.demo;

import java.util.List;

/** The Java twin of SignatureDemo.kt. */
public class SignatureDemoJava {

    static class JavaShelf { List<String> names = List.of("Gala"); }

    public static void main(String[] args) throws NoSuchFieldException {
        System.out.println("the declaration: " + JavaShelf.class.getDeclaredField("names").getGenericType());
        System.out.println("the object: " + new JavaShelf().names.getClass().getSimpleName());
        System.out.println("an array: " + new String[] {"Gala"}.getClass().getComponentType());
    }

    // Wrong line. Remove the slashes, predict the error, and run.
    // static <T> T[] rowOf(T x) { return new T[] {x}; }
}
