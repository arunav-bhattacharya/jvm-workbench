package workbench.bytecode.l03;

import java.util.List;
import java.util.function.Consumer;

/** A lambda that reads a field: what does it capture? */
public class CueRunnerDemo {
    record Cue(String name, int seconds) {}

    static class Lights {
        void fire(String name, int seconds) { System.out.println(name + " at " + seconds + " s"); }
    }

    static class CueRunner {
        private final Lights lights = new Lights();

        void run(List<Cue> cues, int offset) {
            cues.forEach(c -> lights.fire(c.name(), c.seconds() + offset));
        }

        void runStored(List<Cue> cues, int offset) {
            Consumer<Cue> fire = c -> lights.fire(c.name(), c.seconds() + offset);
            cues.forEach(fire);
        }

        void runDesk(List<Cue> cues, int offset) {
            Lights desk = lights;                       // the lambda now captures the desk, and not this
            Consumer<Cue> fire = c -> desk.fire(c.name(), c.seconds() + offset);
            cues.forEach(fire);
        }
    }

    public static void main(String[] args) {
        List<Cue> cues = List.of(new Cue("thunder", 90), new Cue("dawn", 120));
        new CueRunner().run(cues, 5);
        new CueRunner().runStored(cues, 10);
        new CueRunner().runDesk(cues, 15);
    }
}
