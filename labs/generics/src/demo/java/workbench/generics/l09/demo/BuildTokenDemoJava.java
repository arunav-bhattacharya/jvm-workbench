package workbench.generics.l09.demo;

import java.lang.reflect.ParameterizedType;

/** The Java twin of BuildTokenDemo.kt. */
public class BuildTokenDemoJava {

    static class Box<T> {}
    static class AppleBox extends Box<Apple> {}

    public static void main(String[] args) {
        // 1. Ask an object. The type argument is not there.
        Box<Apple> plain = new Box<>();
        System.out.println("1. " + plain.getClass());

        // 2. Ask a declaration. AppleBox says "Box<Apple>" in its class file.
        System.out.println("2. " + AppleBox.class.getGenericSuperclass());

        // 3. A subclass with no name does the same job, at the place where you need it.
        Box<Apple> unnamed = new Box<>() {};
        System.out.println("3. " + unnamed.getClass().getGenericSuperclass());

        // 4. Take the argument out.
        ParameterizedType superclass = (ParameterizedType) unnamed.getClass().getGenericSuperclass();
        System.out.println("4. " + superclass.getActualTypeArguments()[0]);
    }
}
