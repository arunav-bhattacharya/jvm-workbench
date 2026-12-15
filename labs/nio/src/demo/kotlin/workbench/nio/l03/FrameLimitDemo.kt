package workbench.nio.l03

import io.netty.buffer.ByteBuf
import io.netty.buffer.Unpooled
import io.netty.channel.ChannelHandlerContext
import io.netty.channel.SimpleChannelInboundHandler
import io.netty.channel.embedded.EmbeddedChannel
import io.netty.handler.codec.LineBasedFrameDecoder
import io.netty.handler.codec.TooLongFrameException
import io.netty.handler.codec.string.StringDecoder
import io.netty.handler.codec.string.StringEncoder
import kotlin.text.Charsets.UTF_8

/** A line decoder that tells how many bytes it holds for a line that has no end yet. */
private class Framer(maxLength: Int) : LineBasedFrameDecoder(maxLength) {
    fun held(): Int = actualReadableBytes()
}

private fun desk(framer: Framer) = EmbeddedChannel(framer, StringDecoder(UTF_8), StringEncoder(UTF_8),
    object : SimpleChannelInboundHandler<String>() {
        override fun channelRead0(ctx: ChannelHandlerContext, line: String) {
            ctx.writeAndFlush(line.uppercase() + "\n")
        }
    })

private fun replies(ch: EmbeddedChannel): Int {
    var n = 0
    while (true) {
        val out = ch.readOutbound<ByteBuf>() ?: break
        out.release()
        n++
    }
    return n
}

/** Tests a line pipeline with no socket: two lines in one write, a line above the limit, and a client that sends no newline. */
fun main() {
    val ch = desk(Framer(64))
    ch.writeInbound(Unpooled.copiedBuffer("parcel 1kg\nparcel 2kg\n", UTF_8))
    println("2 lines in 1 write             -> ${replies(ch)} replies")
    try {
        ch.writeInbound(Unpooled.copiedBuffer("x".repeat(100) + "\n", UTF_8))
    } catch (e: TooLongFrameException) {
        println("a line of 100 bytes, limit 64  -> ${e.javaClass.simpleName}: ${e.message}")
    }
    println("replies after the long line    -> ${replies(ch)}, finish() = ${ch.finish()}")

    val chunk = "y".repeat(1_000).toByteArray(UTF_8)
    for (limit in listOf(64, 2_000_000)) {
        val framer = Framer(limit)
        val c = desk(framer)
        var errors = 0
        repeat(1_000) {                                      // 1,000,000 bytes, and no newline
            try { c.writeInbound(Unpooled.wrappedBuffer(chunk)) } catch (e: TooLongFrameException) { errors++ }
        }
        println("1,000,000 bytes, no newline, limit %,9d -> the decoder holds %,d bytes, %d exceptions"
            .format(limit, framer.held(), errors))
        try {
            c.writeInbound(Unpooled.copiedBuffer("\n", UTF_8))
            println("   then a newline -> ${replies(c)} reply")
        } catch (e: TooLongFrameException) {
            println("   then a newline -> ${e.javaClass.simpleName}: ${e.message}")
        }
        c.finishAndReleaseAll()
    }
}
