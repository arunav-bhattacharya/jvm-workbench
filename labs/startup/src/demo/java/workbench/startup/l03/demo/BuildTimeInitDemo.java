package workbench.startup.l03.demo;

import java.io.ObjectInputStream;
import java.io.ObjectOutputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Instant;
import java.util.Random;

/**
 * Static state, made at each start or made one time in a build. A JVM runs the static code at each start. A native image
 * can run it in the build, and store the objects in the binary. This demo is a model of that with a normal JVM: one
 * process runs the static code and writes the objects into a file, and each later start only reads the file.
 */
public class BuildTimeInitDemo {
    static final class InstanceInfo {
        static final Instant STARTED_AT = Instant.now();
        static final Random JITTER = new Random();          // a random wait before a retry
    }

    public static void main(String[] args) throws Exception {
        if (args.length == 0) {
            System.out.println("the static code runs at each start:");
            launch("start");
            launch("start");
            System.out.println("the static code runs one time, in the build:");
            launch("build");
            launch("start-image");
            launch("start-image");
            return;
        }
        Path image = Path.of(args[1]);
        switch (args[0]) {
            case "start" -> print(InstanceInfo.STARTED_AT, InstanceInfo.JITTER);
            case "build" -> {
                try (var out = new ObjectOutputStream(Files.newOutputStream(image))) {
                    out.writeObject(InstanceInfo.STARTED_AT);
                    out.writeObject(InstanceInfo.JITTER);
                }
            }
            case "start-image" -> {
                try (var in = new ObjectInputStream(Files.newInputStream(image))) {
                    print((Instant) in.readObject(), (Random) in.readObject());
                }
            }
        }
    }

    static void print(Instant startedAt, Random jitter) {
        System.out.println("  started at " + startedAt + ", wait " + jitter.nextInt(250) + " ms");
    }

    static void launch(String mode) throws Exception {
        Path classes = Path.of(BuildTimeInitDemo.class.getProtectionDomain().getCodeSource().getLocation().toURI());
        Path image = Files.createDirectories(classes.getParent().getParent().getParent().resolve("boot03")).resolve("image.bin");
        new ProcessBuilder(Path.of(System.getProperty("java.home"), "bin", "java").toString(),
                "-cp", classes.toString(), BuildTimeInitDemo.class.getName(), mode, image.toString()).inheritIO().start().waitFor();
    }
}
