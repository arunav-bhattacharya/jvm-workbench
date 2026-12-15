package workbench.modernjava.l01.demo;

/** The generated equals, hashCode and toString read the fields. They do not call the accessors. */
public class FieldsNotAccessors {

    // the wrong place for the mask: toString does not call this accessor
    record MaskedAccessor(String phone) {
        @Override
        public String phone() { return "XXXX" + phone.substring(phone.length() - 4); }
    }

    // the right place: the accessor gives the real number, and only the text for a log has the mask
    record MaskedText(String phone) {
        @Override
        public String toString() { return "MaskedText[phone=XXXX" + phone.substring(phone.length() - 4) + "]"; }
    }

    record Rating(double stars) {}
    record Pages(int[] numbers) {}

    public static void main(String[] args) {
        var a = new MaskedAccessor("01614960123");
        System.out.println("mask in phone():    phone() gives " + a.phone() + ", a log gets " + a);
        System.out.println("  a copy from the accessor equals the first one: " + new MaskedAccessor(a.phone()).equals(a));

        var b = new MaskedText("01614960123");
        System.out.println("mask in toString(): phone() gives " + b.phone() + ", a log gets " + b);
        System.out.println("  a copy from the accessor equals the first one: " + new MaskedText(b.phone()).equals(b));

        System.out.println("NaN:         equals " + new Rating(Double.NaN).equals(new Rating(Double.NaN)) + ", == " + (Double.NaN == Double.NaN));
        System.out.println("0.0 / -0.0:  equals " + new Rating(0.0).equals(new Rating(-0.0)) + ", == " + (0.0 == -0.0));
        System.out.println("int[] {7}:   equals " + new Pages(new int[] {7}).equals(new Pages(new int[] {7})));
    }
}
