package workbench.kotlin.l01.demo;

import java.util.function.Supplier;

/**
 * Java twin of FrozenCopyDemo.kt. javac copies no function body, so the two calls go to the library
 * when the app runs, and the two calls find version 2.
 */
public class FrozenCopyDemoJava {

    public static class ShopAppJava implements Supplier<String> {
        @Override
        public String get() {
            return "inline: " + PrintToolsKt.stampInline(() -> "flyer")
                    + "   not inline: " + PrintToolsKt.stampPlain(() -> "flyer");
        }
    }

    public static void main(String[] args) {
        System.out.println("old jar:  " + new ShopAppJava().get());
        System.out.println("new jar:  " + FrozenCopyDemoKt.runWithNewJar(ShopAppJava.class.getName()));
    }
}
