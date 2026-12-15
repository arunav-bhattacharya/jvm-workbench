package workbench.bytecode.l05;

import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Callable;
import net.bytebuddy.ByteBuddy;
import net.bytebuddy.implementation.MethodDelegation;
import net.bytebuddy.implementation.bind.annotation.Origin;
import net.bytebuddy.implementation.bind.annotation.RuntimeType;
import net.bytebuddy.implementation.bind.annotation.SuperCall;

import static net.bytebuddy.matcher.ElementMatchers.isDeclaredBy;
import static net.bytebuddy.matcher.ElementMatchers.named;

/** Which methods of a class can a generated subclass take over? */
public class OverrideRulesDemo {
    static final List<String> SEEN = new ArrayList<>();

    public static class LightDesk {
        public void publicCue() {}
        protected void protectedCue() {}
        void packageCue() {}
        private void privateCue() {}
        public final void finalCue() {}
        public static void staticCue() {}

        public void all() { publicCue(); protectedCue(); packageCue(); privateCue(); finalCue(); staticCue(); }
    }

    public static class Watcher {
        @RuntimeType
        public Object intercept(@Origin Method m, @SuperCall Callable<?> original) throws Exception {
            SEEN.add(m.getName());
            return original.call();
        }
    }

    public static void main(String[] args) throws Exception {
        Class<? extends LightDesk> sub = new ByteBuddy().subclass(LightDesk.class)
                .method(isDeclaredBy(LightDesk.class))                     // ask for each method of the class
                .intercept(MethodDelegation.withDefaultConfiguration().filter(named("intercept")).to(new Watcher()))
                .make().load(LightDesk.class.getClassLoader()).getLoaded();
        sub.getDeclaredConstructor().newInstance().all();
        System.out.println("the interceptor saw " + SEEN);

        for (Class<?> type : List.of(String.class, OverrideRulesDemo.Cue.class)) {
            try {
                new ByteBuddy().subclass(type).make();
            } catch (IllegalArgumentException e) {
                System.out.println(type.getSimpleName() + ": " + e.getMessage());
            }
        }
    }

    record Cue(String name) {}                                             // a record is final
}
