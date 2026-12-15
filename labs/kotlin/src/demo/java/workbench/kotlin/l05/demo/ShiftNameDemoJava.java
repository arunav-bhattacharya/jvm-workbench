package workbench.kotlin.l05.demo;

/** Java twin of ShiftNameDemo.kt. In Java, the honest way is one more parameter on each method of the chain. */
public class ShiftNameDemoJava {
    static final ThreadLocal<String> CURRENT_SHIFT = new ThreadLocal<>();

    static void oldNote(String line) { System.out.println("[" + CURRENT_SHIFT.get() + "] " + line); }

    static void shiftNote(Shift shift, String line) { System.out.println("[" + shift.getName() + "] " + line); }

    static void printJob(Shift shift, String jobId) { shiftNote(shift, "printing " + jobId); }

    public static void main(String[] args) throws InterruptedException {
        CURRENT_SHIFT.set("early");
        oldNote("printing job-7");
        Thread old = new Thread(() -> oldNote("printing job-8"));
        old.start();
        old.join();

        Shift shift = new Shift("early");
        printJob(shift, "job-7");
        Thread next = new Thread(() -> printJob(shift, "job-8"));
        next.start();
        next.join();
    }
}
