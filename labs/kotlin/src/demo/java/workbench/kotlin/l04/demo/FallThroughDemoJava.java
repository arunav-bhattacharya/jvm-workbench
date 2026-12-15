package workbench.kotlin.l04.demo;

import kotlin.Unit;

/**
 * Java twin of FallThroughDemo.kt. Java calls the same Kotlin builders. Each lambda names its builder, so a wrong
 * line needs the wrong name: `p.setCopies(5)` does not compile, and `f.setCopies(5)` shows that you mean the form.
 */
public class FallThroughDemoJava {
    public static void main(String[] args) {
        System.out.println(FallThroughDemoKt.openForm("ord-18", f -> {
            f.setCopies(250);
            f.deliverTo(p -> { p.setName("Back door"); p.setPhone("555-0143"); return Unit.INSTANCE; });
            f.customer(p -> {
                p.setName("Corner Bakery");
                // p.setCopies(5);             // does not compile: OpenPersonBuilder has no setCopies
                return Unit.INSTANCE;
            });
            return Unit.INSTANCE;
        }));
    }
}
