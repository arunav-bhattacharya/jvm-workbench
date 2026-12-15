package workbench.generics.l09.demo;

import java.lang.reflect.Type;
import java.util.List;
import workbench.generics.l09.demo.TypeTokenDemoJava.TypeRef;

/** The Java twin of TypeDetailsDemo.kt: a java.lang.reflect.Type keeps the wildcard of each argument. */
public class TypeDetailsDemoJava {
    public static void main(String[] args) {
        Type exact = new TypeRef<List<Number>>() {}.type;
        Type wild = new TypeRef<List<? extends Number>>() {}.type;
        System.out.println(exact);
        System.out.println(wild);
        System.out.println(new TypeRef<List<?>>() {}.type);
        System.out.println("one key? " + exact.equals(wild));
    }
}
