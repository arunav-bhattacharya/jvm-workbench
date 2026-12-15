package workbench.memory.l04;

import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.lang.management.ManagementFactory;
import java.nio.file.Files;
import java.nio.file.Path;

/** Copies a photo of 3 MiB in two ways, and counts the bytes that each way allocates. */
public class StoreUploadDemo {
    static void whole(Path from, Path to) throws IOException {
        try (InputStream in = Files.newInputStream(from)) {
            byte[] photo = in.readAllBytes();                      // one array for the full photo
            Files.write(to, photo);
        }
    }

    static void streamed(Path from, Path to) throws IOException {
        try (InputStream in = Files.newInputStream(from); OutputStream out = Files.newOutputStream(to)) {
            in.transferTo(out);                                    // a small buffer, again and again
        }
    }

    interface Copy { void run(Path from, Path to) throws IOException; }

    static long bytes(Copy copy, Path from, Path to) throws IOException {
        var threads = (com.sun.management.ThreadMXBean) ManagementFactory.getThreadMXBean();
        copy.run(from, to);                                        // the first run also pays for the setup
        long before = threads.getCurrentThreadAllocatedBytes();
        copy.run(from, to);
        return threads.getCurrentThreadAllocatedBytes() - before;
    }

    public static void main(String[] args) throws IOException {
        Path from = Files.createTempFile("photo-", ".jpg"), to = Files.createTempFile("copy-", ".jpg");
        try {
            Files.write(from, new byte[3 * 1024 * 1024]);
            System.out.printf("whole:    %,9d bytes%n", bytes(StoreUploadDemo::whole, from, to));
            System.out.printf("streamed: %,9d bytes%n", bytes(StoreUploadDemo::streamed, from, to));
        } finally {
            Files.delete(from);
            Files.delete(to);
        }
    }
}
