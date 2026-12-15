package workbench.nio.l03;

import io.netty.buffer.ByteBuf;
import io.netty.buffer.Unpooled;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.SimpleChannelInboundHandler;
import io.netty.channel.embedded.EmbeddedChannel;
import io.netty.handler.codec.LineBasedFrameDecoder;
import io.netty.handler.codec.TooLongFrameException;
import io.netty.handler.codec.string.StringDecoder;
import io.netty.handler.codec.string.StringEncoder;

import static java.nio.charset.StandardCharsets.UTF_8;

/** Tests a line pipeline with no socket: two lines in one write, a line above the limit, and a client that sends no newline. */
public class FrameLimitDemo {
    /** A line decoder that tells how many bytes it holds for a line that has no end yet. */
    static final class Framer extends LineBasedFrameDecoder {
        Framer(int maxLength) { super(maxLength); }
        int held() { return actualReadableBytes(); }
    }

    static EmbeddedChannel desk(Framer framer) {
        return new EmbeddedChannel(framer, new StringDecoder(UTF_8), new StringEncoder(UTF_8),
                new SimpleChannelInboundHandler<String>() {
                    @Override protected void channelRead0(ChannelHandlerContext ctx, String line) {
                        ctx.writeAndFlush(line.toUpperCase() + "\n");
                    }
                });
    }

    static int replies(EmbeddedChannel ch) {
        int n = 0;
        ByteBuf out;
        while ((out = ch.readOutbound()) != null) { out.release(); n++; }
        return n;
    }

    public static void main(String[] args) {
        EmbeddedChannel ch = desk(new Framer(64));
        ch.writeInbound(Unpooled.copiedBuffer("parcel 1kg\nparcel 2kg\n", UTF_8));
        System.out.println("2 lines in 1 write             -> " + replies(ch) + " replies");
        try {
            ch.writeInbound(Unpooled.copiedBuffer("x".repeat(100) + "\n", UTF_8));
        } catch (TooLongFrameException e) {
            System.out.println("a line of 100 bytes, limit 64  -> " + e.getClass().getSimpleName() + ": " + e.getMessage());
        }
        System.out.println("replies after the long line    -> " + replies(ch) + ", finish() = " + ch.finish());

        byte[] chunk = "y".repeat(1_000).getBytes(UTF_8);
        for (int limit : new int[] {64, 2_000_000}) {
            Framer framer = new Framer(limit);
            EmbeddedChannel c = desk(framer);
            int errors = 0;
            for (int i = 0; i < 1_000; i++) {                    // 1,000,000 bytes, and no newline
                try { c.writeInbound(Unpooled.wrappedBuffer(chunk)); } catch (TooLongFrameException e) { errors++; }
            }
            System.out.printf("1,000,000 bytes, no newline, limit %,9d -> the decoder holds %,d bytes, %d exceptions%n",
                    limit, framer.held(), errors);
            try {
                c.writeInbound(Unpooled.copiedBuffer("\n", UTF_8));
                System.out.printf("   then a newline -> %d reply%n", replies(c));
            } catch (TooLongFrameException e) {
                System.out.println("   then a newline -> " + e.getClass().getSimpleName() + ": " + e.getMessage());
            }
            c.finishAndReleaseAll();
        }
    }
}
