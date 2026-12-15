package workbench.concurrency.l02;

import java.io.BufferedReader;
import java.nio.file.Path;
import java.util.concurrent.locks.ReentrantLock;

/**
 * Takes a thread dump of this program with jcmd, and prints the first lines of three threads.
 * Argument: seconds to stay alive after the dump, so that you can run jcmd by hand (0 by default).
 */
public class ThreadDump {
    static final Object logbook = new Object();
    static final ReentrantLock lock = new ReentrantLock();

    public static void main(String[] args) throws Exception {
        int stay = args.length > 0 ? Integer.parseInt(args[0]) : 0;
        long pid = ProcessHandle.current().pid();
        lock.lock();                                             // main holds the ReentrantLock...
        synchronized (logbook) {                                 // ...and the lock of the logbook
            start("relay-asleep", () -> pause(60_000));
            start("relay-at-synchronized", () -> { synchronized (logbook) { } });
            start("relay-at-reentrantlock", () -> { lock.lock(); lock.unlock(); });
            Thread.sleep(300);                                   // each thread gets to its place

            String jcmd = Path.of(System.getProperty("java.home"), "bin", "jcmd").toString();
            Process dump = new ProcessBuilder(jcmd, String.valueOf(pid), "Thread.print").redirectErrorStream(true).start();
            try (BufferedReader lines = dump.inputReader()) {
                int left = 0;
                for (String line; (line = lines.readLine()) != null; ) {
                    if (line.startsWith("\"relay-")) {           // the first line of an entry
                        left = 4;
                        line = line.substring(0, line.indexOf('"', 1) + 1) + " ...";
                    }
                    if (left-- > 0) System.out.println(line);
                }
            }
            if (stay > 0) {
                System.out.println("pid " + pid + ": for the next " + stay + " seconds, run: jcmd " + pid + " Thread.print");
                Thread.sleep(stay * 1000L);
            }
        }
        lock.unlock();
    }

    static void start(String name, Runnable work) {
        Thread t = new Thread(work, name);
        t.setDaemon(true);                                       // the JVM does not wait for these threads
        t.start();
    }

    static void pause(long ms) {
        try { Thread.sleep(ms); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
    }
}
