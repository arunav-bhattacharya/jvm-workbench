package workbench.patterns.l04;

import java.util.OptionalDouble;
import java.util.OptionalLong;

/** The worked example: a price from a distance. First with the map service in the pricer, and then behind a port. */
public class DistanceDemo {

    // the map service of a different company: text as the answer, and a checked exception
    static class RouteClient {
        static class RouteException extends Exception {
            RouteException(String message) { super(message); }
        }
        String distance(String from, String to) throws RouteException {
            if (to.contains("Island")) throw new RouteException("no road, code 404");
            return "dist=4.2km;eta=11min";
        }
    }

    // before: the pricer knows the text format and the exception of the map service
    static final class OldPricer {
        private final RouteClient routes = new RouteClient();

        long priceCents(String address) throws RouteClient.RouteException {
            String raw = routes.distance("SHOP", address);
            double km = Double.parseDouble(raw.substring(raw.indexOf('=') + 1, raw.indexOf("km")));
            return 200 + Math.round(km * 50);
        }
    }

    // the port: places in, kilometers or nothing out
    interface Distances { OptionalDouble km(String from, String to); }

    record Pricer(Distances distances) {
        OptionalLong priceCents(String address) {
            OptionalDouble km = distances.km("SHOP", address);
            return km.isPresent() ? OptionalLong.of(200 + Math.round(km.getAsDouble() * 50)) : OptionalLong.empty();
        }
    }

    // the adapter: each thing that we know about the map service is here
    record MapDistances(RouteClient routes) implements Distances {
        public OptionalDouble km(String from, String to) {
            try {
                String raw = routes.distance(from, to);
                return OptionalDouble.of(Double.parseDouble(raw.substring(raw.indexOf('=') + 1, raw.indexOf("km"))));
            } catch (RouteClient.RouteException e) {
                return OptionalDouble.empty();
            }
        }
    }

    public static void main(String[] args) {
        try {
            new OldPricer().priceCents("Gull Island");
        } catch (RouteClient.RouteException e) {
            System.out.println("before: the caller sees " + e.getClass().getSimpleName() + ": " + e.getMessage());
        }
        Pricer pricer = new Pricer(new MapDistances(new RouteClient()));
        System.out.println("12 Mill Lane: " + pricer.priceCents("12 Mill Lane"));
        System.out.println("Gull Island:  " + pricer.priceCents("Gull Island"));
        System.out.println("a test, 4 km: " + new Pricer((from, to) -> OptionalDouble.of(4.0)).priceCents("12 Mill Lane"));
    }
}
