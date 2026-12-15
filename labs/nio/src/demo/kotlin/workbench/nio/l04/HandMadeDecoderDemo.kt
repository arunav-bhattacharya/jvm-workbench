package workbench.nio.l04

import io.netty.buffer.ByteBuf
import io.netty.buffer.Unpooled
import io.netty.channel.ChannelHandlerContext
import io.netty.channel.embedded.EmbeddedChannel
import io.netty.handler.codec.ByteToMessageDecoder
import io.netty.handler.codec.TooLongFrameException
import kotlin.text.Charsets.UTF_8

/**
 * A frame decoder written by hand for [int length][byte type][UTF-8 text], in two versions.
 * The correct version reads the length at the reader index. The wrong version reads it at index 0.
 */
private class HandMadeFrameDecoder(val lengthAtZero: Boolean) : ByteToMessageDecoder() {
    override fun decode(ctx: ChannelHandlerContext, input: ByteBuf, out: MutableList<Any>) {
        if (input.readableBytes() < 4) return                                // 1. the length is not complete
        val length = input.getInt(if (lengthAtZero) 0 else input.readerIndex())   // 2. look at the length, do not consume it
        if (length > 1020) throw TooLongFrameException("frame too long: $length")
        if (input.readableBytes() < 4 + length) return                       // 3. the body is not complete
        input.skipBytes(4)
        out += input.readRetainedSlice(length)                               // 4. one frame, with no copy
    }
}

private fun wire(): ByteBuf {
    val wire = Unpooled.buffer()
    for ((type, text) in listOf(1 to "note-1", 7 to "parcel-1")) {
        val bytes = text.toByteArray(UTF_8)
        wire.writeInt(1 + bytes.size).writeByte(type).writeBytes(bytes)
    }
    return wire                                                              // 11 bytes + 13 bytes
}

private fun run(name: String, lengthAtZero: Boolean, vararg cuts: Int) {
    val wire = wire()
    val ch = EmbeddedChannel(HandMadeFrameDecoder(lengthAtZero))
    var from = 0
    for (to in cuts) {
        ch.writeInbound(wire.retainedSlice(from, to - from))
        from = to
    }
    wire.release()
    val frames = buildList {
        while (true) {
            val frame = ch.readInbound<ByteBuf>() ?: break
            add("type=${frame.getByte(0)} \"${frame.toString(1, frame.readableBytes() - 1, UTF_8)}\"")
            frame.release()
        }
    }
    println("%-26s cuts at %-14s -> %s".format(name, cuts.contentToString(), frames))
    ch.finishAndReleaseAll()
}

fun main() {
    run("getInt(in.readerIndex())", false, 3, 9, 14, 24)
    run("getInt(0)", true, 11, 24)          // each letter in its own read: the bug does not show
    run("getInt(0)", true, 3, 9, 14, 24)    // letter 2 starts in the read that ends letter 1
}
