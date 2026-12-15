package workbench.memory.l07;

import workbench.memory.Jvm;

import java.lang.management.BufferPoolMXBean;
import java.lang.management.ManagementFactory;
import java.nio.ByteBuffer;
import java.util.List;

/** 64 direct buffers of 1 MB, and then no reference to them. When does the memory outside the heap become free? */
public class DirectWaitDemo {
    static long directMb() {
        return ManagementFactory.getPlatformMXBeans(BufferPoolMXBean.class).stream()
                .filter(pool -> pool.getName().equals("direct")).mapToLong(BufferPoolMXBean::getMemoryUsed).sum() >> 20;
    }

    public static void main(String[] args) throws Exception {
        if (args.length == 0) {
            Jvm.run(List.of("-Xmx1g"), DirectWaitDemo.class.getName(), "child");
            return;
        }
        for (int i = 0; i < 64; i++) ByteBuffer.allocateDirect(1024 * 1024);     // no variable holds a buffer
        System.out.println("no reference to the buffers:     " + directMb() + " MB outside the heap");
        Thread.sleep(3_000);
        System.out.println("3 seconds later, no collection:  " + directMb() + " MB");
        System.gc();
        Thread.sleep(200);                                                       // a thread of the JDK frees the memory
        System.out.println("after a garbage collection:      " + directMb() + " MB");
    }
}
