package workbench.modernjava.l01.demo;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.InvalidObjectException;
import java.io.ObjectInputStream;
import java.io.ObjectOutputStream;
import java.io.Serializable;

/** Deserialization makes an object from bytes. A record runs its checks there, and an ordinary class does not. */
public class TamperedStream {

    // a request to copy the pages first to last of a book
    record PageRange(int first, int last) implements Serializable {
        PageRange {
            if (first > last) throw new IllegalArgumentException("first > last: " + first + " > " + last);
        }
    }

    // the same request as an ordinary class, with the same check
    static final class OldPageRange implements Serializable {
        private final int first;
        private final int last;

        OldPageRange(int first, int last) {
            if (first > last) throw new IllegalArgumentException("first > last: " + first + " > " + last);
            this.first = first;
            this.last = last;
        }
        @Override public String toString() { return "OldPageRange[first=" + first + ", last=" + last + "]"; }
    }

    public static void main(String[] args) throws Exception {
        for (Object range : new Object[] { new OldPageRange(1, 5), new PageRange(1, 5) }) {
            byte[] bytes = serialize(range);
            swapLastTwoInts(bytes);                              // now the bytes say: first = 5, last = 1
            try (var in = new ObjectInputStream(new ByteArrayInputStream(bytes))) {
                System.out.println("changed bytes gave: " + in.readObject());
            } catch (InvalidObjectException e) {
                System.out.println("changed bytes rejected: " + e.getMessage());
            }
        }
    }

    static byte[] serialize(Object o) throws Exception {
        var buf = new ByteArrayOutputStream();
        try (var out = new ObjectOutputStream(buf)) { out.writeObject(o); }
        return buf.toByteArray();
    }

    // the stream ends with the two int fields; a swap turns (1, 5) into (5, 1)
    static void swapLastTwoInts(byte[] b) {
        int n = b.length;
        for (int i = 0; i < 4; i++) {
            byte t = b[n - 8 + i];
            b[n - 8 + i] = b[n - 4 + i];
            b[n - 4 + i] = t;
        }
    }
}
