package workbench.startup.l01.demo;

import java.net.http.HttpClient;
import java.util.ArrayList;
import java.util.List;

/**
 * The parcel service with one more object: an HTTP client for the calls to the depot. No start needs it.
 * In the first version it is a static field of the service. In the second version it waits in a holder class.
 */
public class HolderStartDemo {
    static class EagerService {
        static final HttpClient DEPOT = HttpClient.newHttpClient();   // runs at each start

        public static void main(String[] args) throws Exception {
            FirstRequestTimer.serve(Integer.parseInt(args[1]));
            FirstRequestTimer.sayStarted();
        }
        static HttpClient depot() { return DEPOT; }
    }

    static class HolderService {
        private static class Holder {
            static final HttpClient DEPOT = HttpClient.newHttpClient();   // runs at the first call of depot()
        }

        public static void main(String[] args) throws Exception {
            FirstRequestTimer.serve(Integer.parseInt(args[1]));
            FirstRequestTimer.sayStarted();
        }
        static HttpClient depot() { return Holder.DEPOT; }
    }

    public static void main(String[] args) throws Exception {
        FirstRequestTimer.warmUpClient();
        FirstRequestTimer.start(EagerService.class, List.of());       // not counted: the files come into memory
        List<FirstRequestTimer.Start> eager = new ArrayList<>(), holder = new ArrayList<>();
        for (int i = 0; i < StartRangeDemo.STARTS; i++) {
            eager.add(FirstRequestTimer.start(EagerService.class, List.of()));
            holder.add(FirstRequestTimer.start(HolderService.class, List.of()));
        }
        System.out.printf("JDK %s, %d starts each, in ms: lowest, middle, highest%n", Runtime.version(), StartRangeDemo.STARTS);
        StartRangeDemo.print("the client is a static field of the service", eager);
        StartRangeDemo.print("the client is in a holder class", holder);
        List<String> logLoads = List.of("-Xlog:class+load");
        System.out.printf("classes loaded: %,d with the static field, %,d with the holder%n",
                FirstRequestTimer.start(EagerService.class, logLoads).classes(), FirstRequestTimer.start(HolderService.class, logLoads).classes());
    }
}
