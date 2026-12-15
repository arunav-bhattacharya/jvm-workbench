package workbench.bytecode.l05;

/** A subclass written by hand measures each call. The class CueRunner has no interface. */
public class HandSubclassDemo {
    static class CueRunner {
        public String run(String cue) { return "ran " + cue + " (" + this.check(cue) + ")"; }   // calls check on `this`
        public String check(String cue) { return "checked " + cue; }
        public final String stage() { return "main stage"; }
    }

    static class TimedCueRunner extends CueRunner {
        @Override
        public String run(String cue) {
            long start = System.nanoTime();
            try {
                return super.run(cue);                       // the original body, on this object
            } finally {
                log("run", start);
            }
        }

        @Override
        public String check(String cue) {
            long start = System.nanoTime();
            try {
                return super.check(cue);
            } finally {
                log("check", start);
            }
        }
        // stage() is final: no override is possible

        private static void log(String method, long start) {
            System.out.println("  " + method + ": " + (System.nanoTime() - start) / 1000 + " microseconds");
        }
    }

    public static void main(String[] args) {
        CueRunner runner = new TimedCueRunner();              // the caller sees a CueRunner
        for (int i = 1; i <= 2; i++) System.out.println(runner.run("LX-14"));
        System.out.println(runner.stage());
    }
}
