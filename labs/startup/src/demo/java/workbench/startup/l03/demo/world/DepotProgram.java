package workbench.startup.l03.demo.world;

/** A small program for ClosedWorldDemo. It calls one class in its code, and one class by a name from outside. */
public class DepotProgram {
    public static void main(String[] args) throws Exception {
        System.out.println(new TrackRequest().answer("PX-1042"));            // the code names the class
        Object event = Class.forName(args[0]).getConstructor().newInstance();   // the argument names the class
        System.out.println(event);
    }
}
