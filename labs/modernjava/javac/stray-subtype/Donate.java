// A class that was compiled against the open Request, and that runs next to the sealed one.
//
// Run from labs/modernjava/javac/stray-subtype:
//   javac -d ../../build/stray v1/Request.java Donate.java     # 1. Request is open: this compiles
//   java -cp ../../build/stray Donate                          # 2. works
//   javac -d ../../build/stray v2/Request.java                 # 3. compile only Request again, now sealed
//   java -cp ../../build/stray Donate                          # 4. the JVM refuses to load Donate
public final class Donate implements Request {
    public static void main(String[] args) {
        System.out.println("Donate loaded");
    }
}
