package workbench.kotlin.l02.demo;

/** Java twin of ReprintDemo.kt: the old Java program uses the door, and the door checks the two ids. */
public class ReprintDemoJava {
    record CustomerIdJava(String value) {}
    record PrintJobIdJava(String value) {}

    static String reprint(CustomerIdJava customer, PrintJobIdJava job) {
        return "print " + job.value() + " again for " + customer.value();
    }

    public static void main(String[] args) {
        System.out.println(reprint(new CustomerIdJava("c-17"), new PrintJobIdJava("job-42")));
        System.out.println(ReprintDemoKt.reprintForJava("c-17", "job-42"));
        try {
            ReprintDemoKt.reprintForJava("job-42", "c-17");     // swapped
        } catch (IllegalArgumentException e) {
            System.out.println("rejected: " + e.getMessage());
        }
    }
}
