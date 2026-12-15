package workbench.jmm.l03;

import java.util.concurrent.atomic.AtomicIntegerArray;

/** A volatile field holds an array with one element for each gate. Is a write to an element visible to a thread that waits? */
public class VolatileArrayDemo {
    static volatile boolean[] open = new boolean[4];                          // a volatile reference, plain elements
    static final AtomicIntegerArray openAtomic = new AtomicIntegerArray(4);   // each element acts as a volatile field

    public static void main(String[] args) throws InterruptedException {
        boolean atomic = args.length > 0 && args[0].equals("atomic");
        Thread gate = new Thread(atomic ? VolatileArrayDemo::waitOnAtomicElement : VolatileArrayDemo::waitOnPlainElement);
        gate.setDaemon(true);   // so the JVM can exit even if the gate thread never stops
        gate.start();

        Thread.sleep(1_000);    // give the JIT time to compile the loop
        open[0] = true;         // a write to an element: not a volatile write
        openAtomic.set(0, 1);   // a volatile write to an element
        System.out.println("main opened gate 0");

        gate.join(3_000);
        System.out.println("gate thread still waiting 3 s later? " + gate.isAlive());
    }

    static void waitOnPlainElement() {
        boolean[] gates = open;      // one volatile read of the reference
        long spins = 0;
        while (!gates[0]) spins++;   // plain reads of the element
        System.out.printf("gate thread (plain element) saw gate 0 open after %,d spins%n", spins);
    }

    static void waitOnAtomicElement() {
        long spins = 0;
        while (openAtomic.get(0) == 0) spins++;   // a volatile read of the element in each pass
        System.out.printf("gate thread (AtomicIntegerArray) saw gate 0 open after %,d spins%n", spins);
    }
}
