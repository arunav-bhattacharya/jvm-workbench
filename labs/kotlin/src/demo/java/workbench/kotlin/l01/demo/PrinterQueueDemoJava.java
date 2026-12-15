package workbench.kotlin.l01.demo;

/** Java twin of PrinterQueueDemo.kt. A return in the Callable only ends the Callable. */
public class PrinterQueueDemoJava {
    public static void main(String[] args) {
        PrinterQueue queue = new PrinterQueue();
        String done = queue.withPrinter(() -> "flyer.pdf printed");
        System.out.println(done);
        // Java calls the compiled body of printing() and gives it a Function0
        System.out.println(PrinterQueueDemoKt.printing(queue, () -> "poster.pdf printed"));
    }
}
