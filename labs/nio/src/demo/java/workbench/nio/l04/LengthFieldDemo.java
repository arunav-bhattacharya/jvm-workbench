package workbench.nio.l04;

import io.netty.buffer.ByteBuf;
import io.netty.buffer.ByteBufUtil;
import io.netty.buffer.Unpooled;
import io.netty.channel.embedded.EmbeddedChannel;
import io.netty.handler.codec.LengthFieldBasedFrameDecoder;
import io.netty.handler.codec.LengthFieldPrepender;
import io.netty.handler.codec.TooLongFrameException;

import java.util.ArrayList;
import java.util.List;

import static java.nio.charset.StandardCharsets.UTF_8;

/**
 * A link with a length field of 2 bytes that counts its own 2 bytes too. Which lengthAdjustment is correct?
 */
public class LengthFieldDemo {
    /** Two messages on the wire, each with a 2-byte length that includes the 2 bytes of the length. */
    static ByteBuf wire() {
        EmbeddedChannel enc = new EmbeddedChannel(new LengthFieldPrepender(2, true));
        ByteBuf wire = Unpooled.buffer();
        for (String text : new String[] {"OPEN 117", "SHUT 117"}) {
            enc.writeOutbound(Unpooled.copiedBuffer(text, UTF_8));
            ByteBuf part;
            while ((part = enc.readOutbound()) != null) { wire.writeBytes(part); part.release(); }
        }
        enc.finishAndReleaseAll();
        return wire;
    }

    static void decode(int lengthAdjustment) {
        ByteBuf wire = wire();
        EmbeddedChannel ch = new EmbeddedChannel(new LengthFieldBasedFrameDecoder(4096, 0, 2, lengthAdjustment, 2));
        String error = "";
        try {
            ch.writeInbound(wire.retainedSlice(0, 1));                           // half of the length field
            ch.writeInbound(wire.retainedSlice(1, wire.readableBytes() - 1));    // the rest
        } catch (TooLongFrameException e) {
            error = ", then " + e.getClass().getSimpleName() + ": " + e.getMessage();
        }
        wire.release();
        List<String> frames = new ArrayList<>();
        ByteBuf frame;
        while ((frame = ch.readInbound()) != null) {
            frames.add("\"" + frame.toString(UTF_8).replace("\0", "\\0").replace("\n", "\\n") + "\" (" + frame.readableBytes() + " bytes)");
            frame.release();
        }
        System.out.printf("lengthAdjustment %2d -> frames %s%s%n", lengthAdjustment, frames, error);
        ch.finishAndReleaseAll();
    }

    public static void main(String[] args) {
        ByteBuf wire = wire();
        System.out.println("wire: " + wire.readableBytes() + " bytes, hex " + ByteBufUtil.hexDump(wire));
        wire.release();
        decode(-2);   // the length counts its own 2 bytes, so take 2 away
        decode(0);    // wrong for this link: each frame takes 2 bytes too many
    }
}
