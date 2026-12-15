package workbench.nio.l04;

import io.netty.buffer.ByteBuf;
import io.netty.buffer.Unpooled;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.embedded.EmbeddedChannel;
import io.netty.handler.codec.ByteToMessageDecoder;
import io.netty.handler.codec.TooLongFrameException;

import java.util.ArrayList;
import java.util.List;

import static java.nio.charset.StandardCharsets.UTF_8;

/**
 * A frame decoder written by hand for [int length][byte type][UTF-8 text], in two versions.
 * The correct version reads the length at the reader index. The wrong version reads it at index 0.
 */
public class HandMadeDecoderDemo {
    static final class FrameDecoder extends ByteToMessageDecoder {
        final boolean lengthAtZero;

        FrameDecoder(boolean lengthAtZero) { this.lengthAtZero = lengthAtZero; }

        @Override protected void decode(ChannelHandlerContext ctx, ByteBuf in, List<Object> out) {
            if (in.readableBytes() < 4) return;                              // 1. the length is not complete
            int length = in.getInt(lengthAtZero ? 0 : in.readerIndex());     // 2. look at the length, do not consume it
            if (length > 1020) throw new TooLongFrameException("frame too long: " + length);
            if (in.readableBytes() < 4 + length) return;                     // 3. the body is not complete
            in.skipBytes(4);
            out.add(in.readRetainedSlice(length));                           // 4. one frame, with no copy
        }
    }

    static ByteBuf wire() {
        ByteBuf wire = Unpooled.buffer();
        for (String[] letter : new String[][] {{"1", "note-1"}, {"7", "parcel-1"}}) {
            byte[] text = letter[1].getBytes(UTF_8);
            wire.writeInt(1 + text.length).writeByte(Integer.parseInt(letter[0])).writeBytes(text);
        }
        return wire;                                                         // 11 bytes + 13 bytes
    }

    static void run(String name, boolean lengthAtZero, int... cuts) {
        ByteBuf wire = wire();
        EmbeddedChannel ch = new EmbeddedChannel(new FrameDecoder(lengthAtZero));
        int from = 0;
        for (int to : cuts) {
            ch.writeInbound(wire.retainedSlice(from, to - from));
            from = to;
        }
        wire.release();
        List<String> frames = new ArrayList<>();
        ByteBuf frame;
        while ((frame = ch.readInbound()) != null) {
            frames.add("type=" + frame.getByte(0) + " \"" + frame.toString(1, frame.readableBytes() - 1, UTF_8) + "\"");
            frame.release();
        }
        System.out.printf("%-26s cuts at %-14s -> %s%n", name, java.util.Arrays.toString(cuts), frames);
        ch.finishAndReleaseAll();
    }

    public static void main(String[] args) {
        run("getInt(in.readerIndex())", false, 3, 9, 14, 24);
        run("getInt(0)", true, 11, 24);          // each letter in its own read: the bug does not show
        run("getInt(0)", true, 3, 9, 14, 24);    // letter 2 starts in the read that ends letter 1
    }
}
