package workbench.generics.l08.demo;

/** The Java twin of ClassTokenDemo.kt. It calls the Kotlin functions of that file. */
public class ClassTokenDemoJava {
    public static void main(String[] args) {
        Apple apple = ClassTokenDemoKt.defaultOf(Apple.class);
        Lemon lemon = ClassTokenDemoKt.defaultOf(Lemon.class);
        String blank = ClassTokenDemoKt.defaultOf(String.class);
        System.out.println("apple = " + apple + ", lemon = " + lemon + ", blank = '" + blank + "'");
        System.out.println("int.class = " + int.class + ", Integer.class = " + Integer.class);

        // Remove the slashes of one line at a time, predict the error, and run.
        // Apple viaReified = ClassTokenDemoKt.<Apple>defaultOf();      // wrong line 1
        // String label = ClassTokenDemoKt.<Apple>labelOf();            // wrong line 2
    }
}
