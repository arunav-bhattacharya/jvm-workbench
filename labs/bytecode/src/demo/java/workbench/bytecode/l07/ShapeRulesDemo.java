package workbench.bytecode.l07;

import net.bytebuddy.ByteBuddy;
import net.bytebuddy.agent.ByteBuddyAgent;
import net.bytebuddy.agent.builder.AgentBuilder;
import net.bytebuddy.implementation.FixedValue;

import java.lang.instrument.ClassDefinition;
import java.lang.instrument.Instrumentation;
import java.lang.reflect.Modifier;
import java.util.Arrays;

import static net.bytebuddy.matcher.ElementMatchers.named;

/** Gives a loaded class a new method body, a new field and a new method. Then adds a field to a class that is not loaded yet. */
public class ShapeRulesDemo {
    public static class StageClock {
        static int created;
        static { System.out.println("  the static initializer runs"); }
        public StageClock() { created++; }
        public String now() { return "tick"; }
    }

    public static class NewClock {}

    public static void main(String[] args) throws Exception {
        Instrumentation inst = ByteBuddyAgent.install();
        StageClock clock = new StageClock();
        System.out.println("at the start:  " + clock.now() + ", created " + StageClock.created);

        tryIt(inst, "new body", new ByteBuddy().redefine(StageClock.class)
                .method(named("now")).intercept(FixedValue.value("tock")).make().getBytes());
        System.out.println("               " + clock.now() + ", created " + StageClock.created);

        tryIt(inst, "new field", new ByteBuddy().redefine(StageClock.class)
                .defineField("calls", long.class, Modifier.PRIVATE).make().getBytes());
        tryIt(inst, "new method", new ByteBuddy().redefine(StageClock.class)
                .defineMethod("later", String.class, Modifier.PUBLIC).intercept(FixedValue.value("later")).make().getBytes());
        System.out.println("at the end:    " + clock.now() + ", created " + StageClock.created);

        new AgentBuilder.Default()                                   // NewClock is not loaded yet
                .type(named(ShapeRulesDemo.class.getName() + "$NewClock"))
                .transform((b, type, loader, module, domain) -> b.defineField("calls", long.class, Modifier.PUBLIC))
                .installOn(inst);
        System.out.println("NewClock:      " + Arrays.toString(NewClock.class.getDeclaredFields()));
    }

    static void tryIt(Instrumentation inst, String what, byte[] bytes) throws Exception {
        try {
            inst.redefineClasses(new ClassDefinition(StageClock.class, bytes));
            System.out.println(what + ": accepted");
        } catch (UnsupportedOperationException e) {
            System.out.println(what + ": " + e.getMessage());
        }
    }
}
