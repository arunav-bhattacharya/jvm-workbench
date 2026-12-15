package workbench.patterns.l01;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.ObjectInputStream;
import java.io.ObjectOutputStream;
import java.io.Serializable;
import java.util.concurrent.Callable;

/** Try to make a second instance of a singleton, with reflection and with serialization. */
public class SecondInstance {
    static final class TownHall implements Serializable {
        static final TownHall INSTANCE = new TownHall();
        private TownHall() { }
    }

    enum EnumHall { INSTANCE }

    public static void main(String[] args) {
        say("private constructor, reflection   ", TownHall.INSTANCE, () -> {
            var constructor = TownHall.class.getDeclaredConstructor();
            constructor.setAccessible(true);
            return constructor.newInstance();
        });
        say("private constructor, serialization", TownHall.INSTANCE, () -> copy(TownHall.INSTANCE));
        say("enum, reflection                  ", EnumHall.INSTANCE, () -> {
            var constructor = EnumHall.class.getDeclaredConstructor(String.class, int.class);
            constructor.setAccessible(true);
            return constructor.newInstance("SECOND", 1);
        });
        say("enum, serialization               ", EnumHall.INSTANCE, () -> copy(EnumHall.INSTANCE));
    }

    /** Write the object to bytes, and read it back. */
    static Object copy(Object o) throws Exception {
        var bytes = new ByteArrayOutputStream();
        new ObjectOutputStream(bytes).writeObject(o);
        return new ObjectInputStream(new ByteArrayInputStream(bytes.toByteArray())).readObject();
    }

    static void say(String how, Object only, Callable<Object> attack) {
        try {
            System.out.println(how + "  " + (attack.call() == only ? "the same object" : "a second object"));
        } catch (Exception e) {
            System.out.println(how + "  " + e.getClass().getSimpleName() + ": " + e.getMessage());
        }
    }
}
