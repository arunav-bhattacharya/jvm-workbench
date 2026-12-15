package workbench.bytecode.l01;

import java.io.InputStream;

/** Two broken programs that load with no error. Each one fails later, at a different step. */
public class LazyStepsDemo {
    public static class Seats {
        public static int two() { return 2; }
    }

    public static class FogMachine {
        void start() { System.out.println("fog"); }
    }

    public static class Scene {
        public void play(boolean withFog) {
            System.out.println("the scene starts");
            if (withFog) new FogMachine().start();   // the one place that uses FogMachine
        }
    }

    /** Defines the classes of this demo itself. It does not have FogMachine. */
    static class Crew extends ClassLoader {
        Crew() { super("crew", ClassLoader.getPlatformClassLoader()); }

        @Override
        protected Class<?> findClass(String name) throws ClassNotFoundException {
            if (name.equals(FogMachine.class.getName())) throw new ClassNotFoundException(name);
            byte[] b = bytes(name);
            return defineClass(name, b, 0, b.length);
        }
        Class<?> define(String name, byte[] b) { return defineClass(name, b, 0, b.length); }
    }

    static byte[] bytes(String name) {
        try (InputStream in = LazyStepsDemo.class.getClassLoader().getResourceAsStream(name.replace('.', '/') + ".class")) {
            return in.readAllBytes();
        } catch (Exception e) {
            throw new IllegalStateException(name, e);
        }
    }

    public static void main(String[] args) throws Exception {
        // 1. A wrong instruction: two() ends with "return a reference" (0xb0), and not with "return an int" (0xac).
        byte[] b = bytes(Seats.class.getName());
        for (int i = 0; i + 1 < b.length; i++) if (b[i] == 0x05 && b[i + 1] == (byte) 0xac) b[i + 1] = (byte) 0xb0;
        Class<?> seats = new Crew().define(Seats.class.getName(), b);
        System.out.println("defineClass accepted the broken Seats");
        try {
            seats.getDeclaredMethods();
        } catch (VerifyError e) {
            System.out.println("first use: VerifyError: " + e.getMessage().lines().findFirst().orElse(""));
        }

        // 2. A missing class: Scene names FogMachine, and the crew does not have it.
        Object scene = new Crew().loadClass(Scene.class.getName()).getDeclaredConstructor().newInstance();
        var play = scene.getClass().getMethod("play", boolean.class);
        play.invoke(scene, false);
        System.out.println("play(false) worked with no FogMachine");
        try {
            play.invoke(scene, true);
        } catch (java.lang.reflect.InvocationTargetException e) {
            System.out.println("play(true): " + e.getCause());
            System.out.println("   cause: " + e.getCause().getCause());
        }

        // 3. Your code asks for a name.
        try {
            Class.forName("theatre.Crown");
        } catch (ClassNotFoundException e) {
            System.out.println("Class.forName: " + e);
        }
    }
}
