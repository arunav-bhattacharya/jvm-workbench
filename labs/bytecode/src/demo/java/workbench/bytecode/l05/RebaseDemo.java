package workbench.bytecode.l05;

import java.util.Arrays;
import net.bytebuddy.ByteBuddy;
import net.bytebuddy.dynamic.DynamicType;
import net.bytebuddy.implementation.FixedValue;

import static net.bytebuddy.matcher.ElementMatchers.named;

/** Three ways to change `now`: a subclass, a rebase and a redefinition. */
public class RebaseDemo {
    public static class StageClock {
        public String now() { return "19:30"; }
    }

    static void show(String way, DynamicType.Builder<?> builder) {
        Class<?> c = builder.name("workbench.bytecode.l05." + way)         // a new name, so both classes can be loaded
                .method(named("now")).intercept(FixedValue.value("noon"))
                .make().load(StageClock.class.getClassLoader()).getLoaded();
        System.out.println(way + ": extends " + c.getSuperclass().getSimpleName() + ", methods "
                + Arrays.stream(c.getDeclaredMethods()).map(m -> m.getName()).sorted().toList());
    }

    public static void main(String[] args) {
        show("Subclass", new ByteBuddy().subclass(StageClock.class));      // the old body is in the parent class
        show("Rebase", new ByteBuddy().rebase(StageClock.class));          // the old body gets a new private name
        show("Redefine", new ByteBuddy().redefine(StageClock.class));      // the old body is gone
    }
}
