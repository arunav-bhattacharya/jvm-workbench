package workbench.bytecode.l07;

import net.bytebuddy.ByteBuddy;
import net.bytebuddy.agent.ByteBuddyAgent;
import net.bytebuddy.agent.builder.AgentBuilder;
import net.bytebuddy.asm.Advice;
import net.bytebuddy.implementation.MethodDelegation;
import net.bytebuddy.implementation.bind.annotation.AllArguments;
import net.bytebuddy.implementation.bind.annotation.Origin;
import net.bytebuddy.implementation.bind.annotation.RuntimeType;
import net.bytebuddy.implementation.bind.annotation.SuperCall;

import java.lang.reflect.Method;
import java.lang.reflect.Proxy;
import java.util.List;
import java.util.concurrent.Callable;

import static net.bytebuddy.matcher.ElementMatchers.is;
import static net.bytebuddy.matcher.ElementMatchers.isDeclaredBy;
import static net.bytebuddy.matcher.ElementMatchers.named;
import static net.bytebuddy.matcher.ElementMatchers.namedOneOf;

/** One call of playAll with three cues makes four calls. How many of them does each tool see? */
public class FourWaysDemo {
    public interface Board { void play(String cue); void playAll(List<String> cues); }

    public static class SoundBoard implements Board {
        @Override public void play(String cue) {}
        @Override public void playAll(List<String> cues) { for (String cue : cues) this.play(cue); }
    }

    public static class Seen {
        public static int calls;
    }

    public static class CountingAdvice {
        @Advice.OnMethodEnter static void enter() { Seen.calls++; }
    }

    public static class OnTheObject {
        @RuntimeType public Object intercept(@SuperCall Callable<?> original) throws Exception {
            Seen.calls++;
            return original.call();
        }
    }

    public record Forwarding(Object target) {
        @RuntimeType public Object intercept(@Origin Method m, @AllArguments Object[] args) throws Exception {
            Seen.calls++;
            return m.invoke(target, args);
        }
    }

    public static void main(String[] args) throws Exception {
        List<String> cues = List.of("SQ-1", "SQ-2", "SQ-3");
        SoundBoard board = new SoundBoard();

        Board proxy = (Board) Proxy.newProxyInstance(Board.class.getClassLoader(), new Class<?>[]{Board.class}, (p, m, a) -> {
            Seen.calls++;
            return m.invoke(board, a);
        });
        show("JDK proxy", proxy, cues);
        show("subclass that forwards", subclass(new Forwarding(board)), cues);
        show("subclass is the object", subclass(new OnTheObject()), cues);

        long start = System.nanoTime();
        new AgentBuilder.Default()
                .disableClassFormatChanges()
                .with(AgentBuilder.RedefinitionStrategy.RETRANSFORMATION)
                .type(is(SoundBoard.class))
                .transform((b, type, loader, module, domain) ->
                        b.visit(Advice.to(CountingAdvice.class).on(namedOneOf("play", "playAll"))))
                .installOn(ByteBuddyAgent.install());
        long ms = (System.nanoTime() - start) / 1_000_000;
        show("agent with advice", board, cues);           // the first object, with no proxy
        System.out.println("the agent needed " + ms + " ms");
    }

    static void show(String tool, Board board, List<String> cues) {
        Seen.calls = 0;
        board.playAll(cues);
        System.out.printf("%-24s sees %d of 4 calls%n", tool, Seen.calls);
    }

    static Board subclass(Object interceptor) throws Exception {
        return new ByteBuddy().subclass(SoundBoard.class)
                .method(isDeclaredBy(SoundBoard.class))
                .intercept(MethodDelegation.withDefaultConfiguration().filter(named("intercept")).to(interceptor))
                .make().load(SoundBoard.class.getClassLoader()).getLoaded()
                .getDeclaredConstructor().newInstance();
    }
}
