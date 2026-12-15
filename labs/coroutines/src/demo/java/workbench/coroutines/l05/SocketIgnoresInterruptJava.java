// Java equivalent of SocketIgnoresInterrupt.kt: Future.cancel(true) interrupts the thread,
// but a read from a java.net.Socket does not listen. Only the timeout of the socket ends the read.
package workbench.coroutines.l05;

import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.net.SocketTimeoutException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;

public class SocketIgnoresInterruptJava {
    static long t0;
    static long ms() { return (System.nanoTime() - t0) / 1_000_000; }

    public static void main(String[] args) throws Exception {
        // a bakery that takes the call and never answers
        try (ServerSocket bakery = new ServerSocket(0, 1, InetAddress.getLoopbackAddress());
             ExecutorService io = Executors.newCachedThreadPool()) {
            t0 = System.nanoTime();
            Future<Integer> call = io.submit(() -> {
                try (Socket line = new Socket(bakery.getInetAddress(), bakery.getLocalPort())) {
                    line.setSoTimeout(1_500); // the timeout of the client itself
                    return line.getInputStream().read();
                } catch (SocketTimeoutException e) {
                    System.out.println("  the read ended with SocketTimeoutException at " + ms() + " ms");
                    return -1; // no answer
                }
            });
            try {
                call.get(300, TimeUnit.MILLISECONDS);
            } catch (TimeoutException e) {
                call.cancel(true); // interrupts the thread
                System.out.println("get(300 ms) + cancel(true): the caller went on after " + ms() + " ms");
            }
        } // close() waits for the read
        System.out.println("the pool closed at " + ms() + " ms");
    }
}
