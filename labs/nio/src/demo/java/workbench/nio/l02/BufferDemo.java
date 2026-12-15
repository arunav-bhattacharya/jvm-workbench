package workbench.nio.l02;

import java.nio.ByteBuffer;

import static java.nio.charset.StandardCharsets.US_ASCII;

/** Walks a ByteBuffer through put, flip, get, compact and clear, and prints its position and limit after each step. */
public class BufferDemo {
    static void show(String step, ByteBuffer b) {
        System.out.printf("%-20s pos=%-2d lim=%-2d cap=%-2d remaining=%d%n",
                step, b.position(), b.limit(), b.capacity(), b.remaining());
    }

    public static void main(String[] args) {
        ByteBuffer b = ByteBuffer.allocate(16);
        show("allocate(16)", b);
        b.put("hello".getBytes(US_ASCII));
        show("put(\"hello\")", b);
        b.flip();                                   // write mode -> read mode: limit = position, position = 0
        show("flip()", b);
        byte[] two = new byte[2];
        b.get(two);
        show("get(2) -> \"" + new String(two, US_ASCII) + "\"", b);
        b.compact();                                // move the unread "llo" to the front, back to write mode
        show("compact()", b);
        b.put("XY".getBytes(US_ASCII));
        show("put(\"XY\")", b);
        b.flip();
        show("flip()", b);
        byte[] rest = new byte[b.remaining()];
        b.get(rest);
        System.out.println("readable content: \"" + new String(rest, US_ASCII) + "\"");

        ByteBuffer c = ByteBuffer.allocate(16);     // the same steps with clear() in the place of compact()
        c.put("hello".getBytes(US_ASCII)).flip();
        c.get(two);
        c.clear();                                  // position = 0, limit = capacity: the unread "llo" is forgotten
        show("clear(), not compact", c);
        c.put("XY".getBytes(US_ASCII)).flip();
        byte[] left = new byte[c.remaining()];
        c.get(left);
        System.out.println("readable content: \"" + new String(left, US_ASCII) + "\"");

        ByteBuffer forgot = ByteBuffer.allocate(8);
        forgot.put((byte) 1).put((byte) 2);         // no flip() before a write
        System.out.println("no flip(): remaining()=" + forgot.remaining()
                + ", so a write sends the 6 empty bytes after your 2 bytes");

        ByteBuffer heap = ByteBuffer.allocate(64), direct = ByteBuffer.allocateDirect(64);
        System.out.println("heap:   isDirect=" + heap.isDirect() + " hasArray=" + heap.hasArray() + " " + heap.getClass().getName());
        System.out.println("direct: isDirect=" + direct.isDirect() + " hasArray=" + direct.hasArray() + " " + direct.getClass().getName());
    }
}
