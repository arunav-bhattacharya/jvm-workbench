package workbench.bytecode.l07;

import net.bytebuddy.ByteBuddy;
import net.bytebuddy.agent.ByteBuddyAgent;
import net.bytebuddy.implementation.FixedValue;

import java.lang.instrument.ClassDefinition;
import java.util.concurrent.CountDownLatch;

import static net.bytebuddy.matcher.ElementMatchers.named;

/** Changes the body of a method while a thread is in the middle of it. */
public class ActiveCallDemo {
    public static class SeatMap {
        final CountDownLatch inside = new CountDownLatch(1), go = new CountDownLatch(1);

        public String reserve() throws InterruptedException {
            inside.countDown();
            go.await();                             // the thread waits here while the class changes
            return "old body";
        }
    }

    public static void main(String[] args) throws Exception {
        var inst = ByteBuddyAgent.install();
        SeatMap map = new SeatMap();
        Thread ana = new Thread(() -> {
            try {
                System.out.println("ana, first call:  " + map.reserve());
                System.out.println("ana, second call: " + map.reserve());
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        }, "ana");
        ana.start();
        map.inside.await();                         // ana is in the middle of reserve()

        byte[] bytes = new ByteBuddy().redefine(SeatMap.class)
                .method(named("reserve")).intercept(FixedValue.value("new body")).make().getBytes();
        inst.redefineClasses(new ClassDefinition(SeatMap.class, bytes));
        System.out.println("main: the class has its new body");
        map.go.countDown();
        ana.join();
    }
}
