package workbench.nio.l04

import io.netty.buffer.ByteBuf
import io.netty.buffer.ByteBufUtil
import io.netty.buffer.Unpooled
import io.netty.channel.embedded.EmbeddedChannel
import io.netty.handler.codec.LengthFieldBasedFrameDecoder
import io.netty.handler.codec.LengthFieldPrepender
import io.netty.handler.codec.TooLongFrameException
import kotlin.text.Charsets.UTF_8

/** Two messages on the wire, each with a 2-byte length that includes the 2 bytes of the length. */
private fun wire(): ByteBuf {
    val enc = EmbeddedChannel(LengthFieldPrepender(2, true))
    val wire = Unpooled.buffer()
    for (text in listOf("OPEN 117", "SHUT 117")) {
        enc.writeOutbound(Unpooled.copiedBuffer(text, UTF_8))
        while (true) {
            val part = enc.readOutbound<ByteBuf>() ?: break
            wire.writeBytes(part)
            part.release()
        }
    }
    enc.finishAndReleaseAll()
    return wire
}

private fun decode(lengthAdjustment: Int) {
    val wire = wire()
    val ch = EmbeddedChannel(LengthFieldBasedFrameDecoder(4096, 0, 2, lengthAdjustment, 2))
    var error = ""
    try {
        ch.writeInbound(wire.retainedSlice(0, 1))                            // half of the length field
        ch.writeInbound(wire.retainedSlice(1, wire.readableBytes() - 1))     // the rest
    } catch (e: TooLongFrameException) {
        error = ", then ${e.javaClass.simpleName}: ${e.message}"
    }
    wire.release()
    val frames = buildList {
        while (true) {
            val frame = ch.readInbound<ByteBuf>() ?: break
            add("\"${frame.toString(UTF_8).replace("\u0000", "\\0").replace("\n", "\\n")}\" (${frame.readableBytes()} bytes)")
            frame.release()
        }
    }
    println("lengthAdjustment %2d -> frames %s%s".format(lengthAdjustment, frames, error))
    ch.finishAndReleaseAll()
}

/** A link with a length field of 2 bytes that counts its own 2 bytes too. Which lengthAdjustment is correct? */
fun main() {
    val wire = wire()
    println("wire: ${wire.readableBytes()} bytes, hex ${ByteBufUtil.hexDump(wire)}")
    wire.release()
    decode(-2)   // the length counts its own 2 bytes, so take 2 away
    decode(0)    // wrong for this link: each frame takes 2 bytes too many
}
