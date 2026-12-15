package workbench.startup.l04.demo;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.ObjectInputStream;
import java.io.ObjectOutputStream;
import java.io.Serializable;
import java.util.Random;
import java.util.UUID;

/**
 * Many copies from one image. A model with a normal JVM: the demo writes the state of a service into bytes one time, and
 * makes three copies from the same bytes, as three restores do. Then each copy makes the id of its next event.
 */
public class CopyIdsDemo {
    static class Service implements Serializable {
        String instanceId = UUID.randomUUID().toString().substring(0, 8);
        int tickets = 41;
        Random jitter = new Random();

        String nextEventId() { return instanceId + "-" + ++tickets; }

        /** The hook: make each value again that must be different in each copy. */
        void afterRestore() {
            instanceId = UUID.randomUUID().toString().substring(0, 8);
            jitter = new Random();
        }
    }

    public static void main(String[] args) throws Exception {
        byte[] image = checkpoint(new Service());
        for (boolean hook : new boolean[] {false, true}) {
            System.out.println(hook ? "with afterRestore:" : "with no hook:");
            for (int copy = 1; copy <= 3; copy++) {
                Service s = restore(image);
                if (hook) s.afterRestore();
                System.out.println("  copy " + copy + ": event " + s.nextEventId() + ", wait " + s.jitter.nextInt(250) + " ms");
            }
        }
    }

    static byte[] checkpoint(Service s) throws Exception {
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        try (ObjectOutputStream out = new ObjectOutputStream(bytes)) { out.writeObject(s); }
        return bytes.toByteArray();
    }

    static Service restore(byte[] image) throws Exception {
        try (ObjectInputStream in = new ObjectInputStream(new ByteArrayInputStream(image))) { return (Service) in.readObject(); }
    }
}
