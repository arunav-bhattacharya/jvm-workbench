#!/usr/bin/env python3
"""The story video of io-04, "Netty in practice: codecs, flow control and leaks": writes content/story/io-04.json
(rules: brief/STORY.md).

The plan:
- The place: a move to a new flat on the fifth floor, with a truck, a crate, a stack of borrowed crates, a hall and a
  small lift.
- The people: Irma, who moves in; Hector, the mover who takes the boxes from the truck. A careful helper and a tired
  helper make the mistakes.
- The stake: tonight, Irma wants to sleep in her own bed. A lost box, a lost crate or a locked door stops that.
- The steps of the idea: a frame decoder waits for a complete frame; a decoder reads the length at the reader index; a
  ByteBuf has two indexes and a reference count; the last handler that uses a buffer releases it; PARANOID leak detection
  finds a buffer with no release; stop the reads while the channel is not writable; close in a listener of the last
  write (the seven parts of the lesson, in order).
- The first fix that fails: a helper reads the card in the same corner each time (getInt(0)), and two boxes stay in the
  street with no complaint.
- The turn: read the length at the reader index; the last user gives the crate back; a line on the hall floor stops the
  truck; lock the door only when the bed is upstairs.
- The real thing: LengthFieldBasedFrameDecoder and CodecDemo, the hand-made decoder and HandMadeDecoderDemo,
  RefCountDemo, OwnershipDemo, LeakDemo and the leak test, the autoRead handler and BackpressureDemo, and CloseDemo,
  with the numbers of the test Mac, in code panels.
- The cost or the limit: a leak throws nothing; the leak check by garbage collection is not exact; Netty does not stop
  your writes; small messages hide the close bug.
- The return: Irma sleeps in her own bed. In your code, look at what comes directly before each close, and at which
  handler releases each buffer.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


MOVE = ["truck", "crate", "flat", "hector", "irma"]
CRATES = ["truck", "crate", "flat", "hector", "stack"]
HALL = ["truck", "crate", "flat", "hector", "hall"]

STORY = {
    "slug": "io-04", "lesson": "io-04", "section": 0,
    "title": "A move in many trips: frames, borrowed buffers, a full hall and a locked door",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric scene of a move. An open crate stands in the middle, between a truck with boxes and a house with five floors and a small lift. Hector and Irma stand in front.",
    "legend": [["a box", "req"], ["an empty crate", "back"], ["a question", "ping"], ["a box gets lost", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]},
        "low": {"wide": [0, 200]},
    },
    "things": {
        "truck": {"kind": "LoadTruck", "at": [-13, 0], "name": "Truck", "opts": {"load": "box", "fill": 4}},
        "crate": {"kind": "BigBox", "at": [0, 0], "name": "Crate", "opts": {"tag": "7"}},
        "flat": {"kind": "TowerFlat", "at": [0, 13], "name": "New flat", "tag": "over"},
        "hector": {"kind": "Person", "at": [14, 0], "name": "Hector",
                   "opts": {"shirt": "blue", "skin": "mid", "hair": "#2a211b", "face": "left"}},
        "irma": {"kind": "Person", "at": [0, -13], "name": "Irma",
                 "opts": {"shirt": "pink", "skin": "light", "hair": "#d9a441", "bun": True, "face": "right"}},
        "stack": {"kind": "CrateStack", "at": [0, -13], "name": "Crates", "opts": {"n": 8}},
        "hall": {"kind": "BoxHall", "at": [1, -13], "name": "Hall", "opts": {"boxes": 3}},
        "irma7": {"kind": "Person", "at": [14, 0], "name": "Irma",
                  "opts": {"shirt": "pink", "skin": "light", "hair": "#d9a441", "bun": True, "face": "left"}},
    },
    "links": {
        "tc": ["truck", "crate"], "cf": ["crate", "flat"], "hc": ["hector", "crate", {"variant": "dashed"}],
        "cs": ["crate", "stack"], "ch": ["crate", "hall"],
    },
    "steps": [
        # ---- part 0: a frame decoder
        {"part": 0, "title": "Irma wants to sleep in her own bed tonight",
         "chips": ["A move in many trips", "A card on the first box", "A trip ends in the middle"],
         "show": MOVE,
         "set": {"crate": {"tag": "?"}},
         "beats": [
             B("Irma moves to a flat on the fifth floor. Tonight, she wants to sleep in her own bed.",
               mark=["irma"], notes=[["right", "her own bed tonight", "danger"]]),
             B("The boxes come in many trips, and one trip can end in the middle of a room. Hector cannot see where the kitchen stops.",
               mark=["truck"], move=[["tc", "req", 0], ["tc", "req", 800], ["tc", "req", 1600]]),
             B("So the first box of each room has a card with a number: seven boxes belong together.",
               mark=["crate"], set={"crate": {"tag": "7"}}, notes=[["left", "the card: 7 boxes", "plain"]]),
             B("Hector waits until all seven boxes are there. Only then the kitchen goes up.",
               mark=["hector"], move=[["cf", "req", 0]]),
         ]},
        {"part": 0, "title": "The card is a length field",
         "chips": ["`LengthFieldBasedFrameDecoder`", "Protocol, frame, framing", "A length with no limit"],
         "show": MOVE,
         "beats": [
             B("In the code, TCP gives a stream of bytes. A read can hold half a message or two messages.",
               voice="In the code, T C P gives a stream of bytes. A read can hold half a message or two messages.",
               mark=["truck"]),
             B("A protocol is the set of rules for the bytes of two programs. A frame is one complete message, and framing finds where each frame ends.",
               mark=["crate"], notes=[["left", "a frame: one message", "sand"]]),
             B("In the demo, each letter is a length of four bytes, a type of one byte, and a text body.",
               mark=["crate"], notes=[["right", "[length][type][body]", "plain"]]),
             B("Netty has a frame decoder for a length field. Hector is that decoder, and the card is the length field.",
               mark=["hector"], notes=[["left", "Hector: a frame decoder", "sand"]]),
             B("Its five numbers: frames of one thousand twenty-four bytes at most, a length of four bytes at byte zero, and no adjustment. Then it removes the length.",
               mark=["crate"], notes=[["right", "(1024, 0, 4, 0, 4)", "plain"]]),
         ]},
        {"part": 0, "title": "A letter in four pieces gives one answer",
         "chips": ["`CodecDemo`", "Cuts at 3, 9 and 14", "`TooLongFrameException`"],
         "show": MOVE,
         "code": {"title": "Output of CodecDemo, shortened", "lines": [
             "wire: 24 bytes",
             "bytes [ 0, 3) -> replies []",
             "bytes [ 3, 9) -> replies []",
             "bytes [ 9,14) -> replies [type=2 NOTE-1]",
             "bytes [14,24) -> replies [type=8 PARCEL-1]",
             "length 5000 -> TooLongFrameException:",
             "  Adjusted frame length exceeds 1024:",
             "  5004 - discarded"]},
         "beats": [
             B("The demo encodes two letters of eleven and thirteen bytes. It gives the twenty-four bytes to the server in four pieces.",
               mark=["truck"], line=[0], move=[["tc", "req", 0], ["tc", "req", 700]]),
             B("Make a guess: which pieces give an answer?",
               mark=["hector"]),
             B("The first two gave nothing. The decoder waited through a part of a length field and a part of a body.",
               mark=["crate"], line=[1, 2]),
             B("It answered at the moment that a letter was complete: in the third piece and in the fourth piece.",
               mark=["hector"], line=[3, 4], move=[["cf", "req", 0]], notes=[["left", "2 complete letters", "mint"]]),
             B("A length of five thousand was refused before its body arrived, because the maximum is one thousand twenty-four.",
               mark=["crate"], line=[5, 6, 7], notes=[["right", "length 5000: refused", "danger"]]),
             B("A length field of four bytes can claim about two billion bytes. A decoder with no limit keeps each byte while it waits for the rest.",
               mark=["crate"], notes=[["right", "max 2,147,483,647", "danger"]]),
         ]},
        # ---- part 1: the reader index
        {"part": 1, "title": "Your own decoder reads at the reader index",
         "chips": ["`ByteToMessageDecoder`", "`getInt(readerIndex())`", "`readRetainedSlice`"],
         "show": MOVE,
         "set": {"crate": {"tag": "9"}},
         "code": {"title": "HandMadeFrameDecoder.kt", "lines": [
             "if (input.readableBytes() < 4) return",
             "val length =",
             "  input.getInt(input.readerIndex())",
             "if (length > 1020) throw ...  // too long",
             "if (input.readableBytes() < 4 + length)",
             "  return",
             "input.skipBytes(4)",
             "out += input.readRetainedSlice(length)"]},
         "beats": [
             B("A frame decoder of your own extends byte to message decoder. It calls your decode method each time more bytes arrive.",
               mark=["hector"], line=[0]),
             B("The Javadoc gives four rules. First, return and consume nothing while a frame is not complete.",
               mark=["crate"], line=[0, 4, 5], notes=[["left", "1. not complete: return", "plain"]]),
             B("Second, read the length at the reader index. The buffer can hold used bytes before it.",
               mark=["crate"], line=[1, 2], notes=[["left", "2. the reader index", "plain"]]),
             B("Third, pass a frame as a slice, a view of the same memory. A new buffer from read bytes is a leak if nobody releases it.",
               mark=["crate"], line=[7], notes=[["right", "3. a slice, no copy", "plain"]]),
             B("Fourth, do not mark a decoder as sharable, because it keeps the bytes of one connection.",
               mark=["hector"], notes=[["right", "4. not @Sharable", "plain"]]),
         ]},
        {"part": 1, "title": "The helper reads the old card",
         "chips": ["`getInt(0)`", "A cut at byte 14", "parcel-1 arrives as parcel"],
         "show": MOVE,
         "set": {"crate": {"tag": "7"}},
         "beats": [
             B("The kitchen has seven boxes, and it goes up. The bedroom has nine.",
               mark=["crate"], move=[["cf", "req", 0]]),
             B("But a helper always looks at the same corner, and the old card is still there. He reads seven.",
               mark=["crate"], notes=[["left", "index 0: the old 7", "danger"]]),
             B("So he takes seven boxes of the bedroom. Two stay in the street, and nobody complains.",
               mark=["truck"], move=[["tc", "kill", 0]], notes=[["right", "parcel-1 came as parcel", "danger"]]),
             B("In the code, that helper reads the length at index zero. With each letter in a read of its own, it gave correct letters.",
               mark=["hector"]),
             B("With a cut at byte fourteen, index zero still held the old length, seven. The decoder cut seven bytes in place of nine, and threw no exception.",
               mark=["crate"], set={"crate": {"tag": "9"}}, notes=[["right", "the reader index: 9", "mint"]]),
             B("So test a decoder with cuts in each possible place, not only with complete messages.",
               mark=["truck"], notes=[["low", "cut in each place", "mint"]]),
         ]},
        # ---- part 2: ByteBuf and the reference count
        {"part": 2, "title": "The crates are borrowed, and a tag counts users",
         "chips": ["`ByteBuf`", "`readerIndex`, `writerIndex`", "A reference count"],
         "show": CRATES,
         "set": {"crate": {"tag": "1"}, "stack": {"n": 8}},
         "beats": [
             B("The boxes are safe. But the crates are not yours: you borrow them, and the stack gets smaller.",
               mark=["stack"], set={"stack": {"n": 4}}),
             B("In the code, the crate is a byte buf, the buffer of Netty. It has a reader index and a writer index, so it needs no flip.",
               mark=["crate"], notes=[["left", "the crate: a ByteBuf", "sand"]]),
             B("Each crate has a tag with a number: how many people still need it. In the code, that number is the reference count.",
               mark=["crate"], notes=[["right", "the tag: refCnt", "sand"]]),
             B("Netty uses the memory of its buffers again, and the garbage collector does not tell fast enough when a buffer is free. A count does.",
               mark=["stack"], move=[["cs", "back", 0]]),
         ]},
        {"part": 2, "title": "Retain adds a user, and release takes one away",
         "chips": ["`retain()` and `release()`", "At 0, the memory goes back", "Too few releases are silent"],
         "show": CRATES,
         "set": {"crate": {"tag": "1"}, "stack": {"n": 4}},
         "code": {"title": "Output of RefCountDemo, shortened", "lines": [
             "buffer(16): AdaptiveByteBuf refCnt=1",
             "after readInt: readerIndex=4 (no flip)",
             "retain(): refCnt=2",
             "release() -> false, refCnt=1",
             "release() -> true, refCnt=0",
             "readLong() after release ->",
             "  IllegalReferenceCountException"]},
         "beats": [
             B("A new buffer starts with a count of one. After a read of an int, only the reader index moved.",
               mark=["crate"], line=[0, 1]),
             B("A second person needs the crate: retain, and the count is two.",
               mark=["crate"], line=[2], set={"crate": {"tag": "2"}}),
             B("Each one who is finished calls release. The first release returned false, and the count was one.",
               mark=["crate"], line=[3], set={"crate": {"tag": "1"}}),
             B("The second release returned true at zero, and the crate went back to the stack.",
               mark=["stack"], line=[4], set={"crate": {"tag": "0", "goods": False}, "stack": {"n": 5}}, move=[["cs", "back", 0]],
               notes=[["left", "refCnt 2, 1, 0", "mint"]]),
             B("A read after that threw an illegal reference count exception. One release too many is loud.",
               mark=["crate"], line=[5, 6], notes=[["right", "too many: loud", "danger"]]),
             B("One release too few is silent. The count stays above zero, and the memory does not go back.",
               mark=["stack"], notes=[["right", "too few: silent", "danger"]]),
         ]},
        # ---- part 3: ownership
        {"part": 3, "title": "The last user gives the crate back",
         "chips": ["`fireChannelRead(msg)`", "`SimpleChannelInboundHandler`", "A handler that drops"],
         "show": CRATES,
         "set": {"crate": {"tag": "1"}, "stack": {"n": 5}},
         "code": {"title": "Output of OwnershipDemo, shortened", "lines": [
             "adapter that drops it      -> refCnt=1",
             "adapter that passes it on  -> refCnt=1",
             "SimpleChannelInboundHandler -> refCnt=0",
             "  ... that passes it on   -> refCnt=0,",
             "  next: IllegalReferenceCountException",
             "ByteToMessageDecoder       -> refCnt=0",
             "ctx.writeAndFlush(buf)     -> 1, then 0"]},
         "beats": [
             B("The rule of the wiki is short: the last party that uses a buffer releases it.",
               mark=["crate"], notes=[["left", "the last user releases", "sand"]]),
             B("If you give the crate to the next person, you are finished with it. In the code, a handler that passes a message on does not release.",
               mark=["hector"], line=[1], move=[["hc", "req", 0]]),
             B("If you take the last cup out, you carry the crate back. A handler that uses a message and stops it releases it.",
               mark=["crate"], line=[2], set={"crate": {"tag": "0", "goods": False}}, move=[["cs", "back", 0]]),
             B("The simple inbound handler does that after its read method returns. A decoder that makes a different object releases its input.",
               mark=["crate"], line=[2, 5]),
             B("And a message that you write is released by Netty after the bytes are sent.",
               mark=["flat"], line=[6], move=[["cf", "req", 0]]),
         ]},
        {"part": 3, "title": "Nobody gives it back, or two people do",
         "chips": ["A plain adapter drops", "Released twice", "`ReferenceCountUtil.retain`"],
         "show": CRATES,
         "set": {"crate": {"tag": "1"}, "stack": {"n": 5}},
         "beats": [
             B("The first mistake: a plain adapter releases nothing. A message that it drops keeps the count one. That is the leak.",
               voice="The first mistake: a plain adapter releases nothing, so a message that it drops keeps the count one. That is the leak.",
               mark=["stack"], set={"stack": {"n": 3}}, notes=[["left", "drop: refCnt stays 1", "danger"]]),
             B("The second mistake: a careful helper gives the crate to Hector, and he also takes it away. Hector's hands are empty.",
               mark=["hector"], move=[["hc", "kill", 0]]),
             B("In the code, a simple inbound handler passed its message on, and the base class released it after that. The next handler got a count of zero.",
               mark=["crate"], notes=[["right", "released buffer: exception", "danger"]]),
             B("To do the two things, call retain before you pass the message on, or use the plain adapter.",
               mark=["crate"], notes=[["right", "retain, then pass on", "mint"]]),
             B("And this morning, the stack is too small.",
               mark=["stack"], set={"stack": {"n": 1}}),
         ]},
        # ---- part 4: leak detection
        {"part": 4, "title": "Each crate gets a list of its users",
         "chips": ["`ResourceLeakDetector`", "`SIMPLE`, `ADVANCED`, `PARANOID`", "A leak throws nothing"],
         "show": CRATES,
         "set": {"stack": {"n": 1}, "crate": {"tag": "1"}},
         "beats": [
             B("Where are the crates? All people say: not with me.",
               mark=["stack"], move=[["hc", "ping", 0]]),
             B("So Hector glues a paper under each crate, and each user writes a name on it.",
               mark=["crate"], notes=[["left", "a name for each user", "plain"]]),
             B("In the code, this is the resource leak detector. A buffer that leaks throws nothing, so Netty finds it later.",
               mark=["crate"], notes=[["left", "ResourceLeakDetector", "sand"]]),
             B("When the garbage collector removes a tracked buffer with a count above zero, the detector writes a report.",
               mark=["truck"]),
             B("The default level, simple, tracks a sample, with a sampling interval of one hundred twenty-eight. Advanced takes the same sample and records each use.",
               mark=["crate"], notes=[["right", "SIMPLE: 1 in 128", "plain"]]),
             B("Paranoid tracks each buffer with records, and it is for tests only. Set it in each pipeline test.",
               mark=["crate"], notes=[["right", "PARANOID: each buffer", "mint"]]),
         ]},
        {"part": 4, "title": "The last name on the paper finds the leak",
         "chips": ["`LeakDemo`: 10 leaks, 1 report", "`setLeakListener`", "An exact check: `refCnt() == 0`"],
         "show": CRATES,
         "set": {"stack": {"n": 1}, "crate": {"tag": "1"}},
         "code": {"title": "The leak check of a test", "lines": [
             "var i = 0",
             "while (i++ < 40 && leaks.isEmpty()) {",
             "  System.gc()     // collect the leaked",
             "  Thread.sleep(20)",
             "  ByteBufAllocator.DEFAULT.buffer(8)",
             "    .release()    // next allocation reports",
             "}",
             "assertThat(leaks).isEmpty()"]},
         "beats": [
             B("In the evening, the waste truck finds a crate in the street. The last name on the paper is the person you look for.",
               mark=["truck"], move=[["tc", "ping", 0, "back"]]),
             B("The demo has a handler that drops ten buffers. The report says where each buffer was created, and a hint names the last handler that got it.",
               mark=["crate"], notes=[["left", "Created at, and a hint", "plain"]]),
             B("Ten buffers leaked, and one report came, because the detector reports each different record text one time.",
               mark=["crate"], notes=[["right", "10 leaked: 1 report", "danger"]]),
             B("A test needs two more things. A leak listener gives the test each report.",
               mark=["hector"], line=[7]),
             B("The detector also needs a garbage collection and one more allocation. It looks for collected buffers when it tracks a new one.",
               mark=["crate"], line=[1, 2, 3, 4, 5]),
             B("The JVM decides when the collector runs, so this check is not exact. Also keep the buffer that you sent in, and assert that its count is zero.",
               mark=["crate"], notes=[["low", "assert refCnt() == 0", "mint"]]),
             B("The crates come back. Now the lift is too slow.",
               mark=["flat"], set={"stack": {"n": 9}, "flat": {"lift": 2, "box": True}}),
         ]},
        # ---- part 5: writability
        {"part": 5, "title": "The hall never says no",
         "chips": ["`ctx.write(msg)` never blocks", "Two water marks", "`isWritable()` is false"],
         "show": HALL,
         "set": {"flat": {"lift": 1, "box": True}, "crate": {"tag": "", "label": 0}, "hall": {"boxes": 3}},
         "beats": [
             B("The lift takes one box at a time. The truck brings ten, and the others wait in the hall.",
               mark=["flat"], set={"hall": {"boxes": 8}, "flat": {"lift": 3}}, move=[["tc", "req", 0], ["ch", "req", 700]]),
             B("The hall never says no. Soon, the neighbours climb over your boxes.",
               mark=["hall"], set={"hall": {"boxes": 16, "full": True}}),
             B("In the code, the hall is the outbound buffer: a queue in the memory of your program, with no limit.",
               mark=["hall"], notes=[["left", "the hall: outbound buffer", "sand"]]),
             B("Each channel has two water marks. Above the high mark, is writable returns false, and Netty calls the method for a changed writability.",
               mark=["flat"], notes=[["right", "high 65,536: not writable", "plain"]]),
             B("Below the low mark, it returns true again. Netty does not stop your writes, so your code must act.",
               mark=["hector"], notes=[["right", "low 32,768: writable", "plain"]]),
         ]},
        {"part": 5, "title": "A line on the floor stops the truck",
         "chips": ["`setAutoRead(false)`", "Check after each read", "Read again when writable"],
         "show": HALL,
         "set": {"flat": {"lift": 3, "box": True}, "crate": {"tag": "", "label": 0}, "hall": {"boxes": 16, "full": True}},
         "code": {"title": "EchoHandler.kt (ch = ctx.channel())", "lines": [
             "fun channelRead(ctx, msg) {",
             "  ctx.write(msg)  // into the queue",
             "  if (!ch.isWritable)",
             "    ch.config().isAutoRead = false  // stop",
             "}",
             "fun channelWritabilityChanged(ctx) {",
             "  if (ch.isWritable)",
             "    ch.config().isAutoRead = true   // again"]},
         "beats": [
             B("Hector makes a line on the floor of the hall. When the boxes pass it, the truck stops.",
               mark=["truck", "hector"], set={"truck": {"shut": True}, "hall": {"boxes": 4, "full": False}}, links={"tc": "off"},
               notes=[["left", "a line on the floor", "plain"]]),
             B("In the code, check after each write, and stop the reads. Auto read with false tells the event loop to read no more from this channel.",
               mark=["truck"], line=[2, 3], links={"tc": "off"}),
             B("When the writability changes back, read again. Below the line, the truck comes again.",
               mark=["truck"], line=[5, 6, 7], set={"truck": {"shut": False}, "hall": {"boxes": 2}}, links={"tc": "solid"},
               move=[["tc", "req", 0]]),
         ]},
        {"part": 5, "title": "With no check, the server holds the whole echo",
         "chips": ["`BackpressureDemo`, 8 MiB", "A check after each batch", "Backpressure end to end"],
         "show": HALL,
         "set": {"flat": {"lift": 3, "box": True}, "crate": {"tag": "", "label": 0}, "hall": {"boxes": 4}},
         "code": {"title": "Measured on the test Mac", "lines": [
             "water marks: low 32,768, high 65,536",
             "check=none  -> largest outbound: 7,815,632",
             "check=batch -> largest outbound: 1,050,112",
             "check=read  -> largest outbound:   111,324"]},
         "beats": [
             B("The demo echoes eight mebibytes to a client that writes fast and reads slowly. Make a guess: how much waits with no check?",
               mark=["flat"]),
             B("Seven point eight megabytes of the eight point four waited in the memory of the server.",
               mark=["hall"], line=[1], set={"hall": {"boxes": 16, "full": True}}, notes=[["left", "no check: 7,815,632", "danger"]]),
             B("With the check after each read, the queue stayed near one hundred ten thousand bytes.",
               mark=["hall"], line=[3], set={"hall": {"boxes": 3, "full": False}}, notes=[["right", "each read: 111,324", "mint"]]),
             B("A check after each batch of reads was weaker. Netty runs it only at the end of a batch, and the queue grew to one megabyte first.",
               mark=["hall"], line=[2], notes=[["right", "each batch: 1,050,112", "plain"]]),
             B("With the reads off, the bytes wait in the kernel, and then the client gets no room to write. This is backpressure from end to end.",
               mark=["truck"], links={"tc": "off"}, notes=[["low", "backpressure, end to end", "sand"]]),
             B("Then one box is left: the bed.",
               mark=["hall"], set={"hall": {"boxes": 1}, "truck": {"fill": 0}}),
         ]},
        # ---- part 6: close in a listener
        {"part": 6, "title": "Do not lock the door while the bed waits",
         "chips": ["`ChannelFutureListener.CLOSE`", "A flush only starts a write", "Close after the flush"],
         "show": ["truck", "crate", "flat", "irma7", "hall"],
         "set": {"truck": {"fill": 0}, "crate": {"tag": "", "label": 0, "goods": False}, "hall": {"boxes": 1}, "flat": {"lift": 1, "box": False}},
         "code": {"title": "CloseDemo", "lines": [
             "ctx.writeAndFlush(last)",
             "ctx.close()      // wrong: bytes still wait",
             "",
             "ctx.writeAndFlush(last)",
             "  .addListener(ChannelFutureListener.CLOSE)",
             "// direct close: 327,212 of 4,194,304",
             "// listener:   4,194,304 of 4,194,304"]},
         "beats": [
             B("A tired helper calls: last box! And he locks the house at once.",
               mark=["flat"], line=[0, 1], move=[["cf", "kill", 0]]),
             B("He gave the order, and he did not look. The bed is still in the hall, and Irma stands in an empty room.",
               mark=["hall", "irma7"], notes=[["left", "the bed is still here", "danger"]]),
             B("In the code, a flush starts the write, and it does not wait for the client. So bytes can still wait when the next line runs.",
               mark=["hall"], line=[1]),
             B("The demo sent four mebibytes to a slow reader. With close directly after the flush, the client got three hundred twenty-seven thousand two hundred twelve bytes: eight percent.",
               mark=["irma7"], line=[5], notes=[["left", "close at once: 8% arrived", "danger"]]),
             B("Netty failed the write, and the server threw no exception.",
               mark=["hall"]),
             B("The write returns a future, and the future completes when all bytes are sent. Close in a listener of that future, and the client got all the bytes.",
               mark=["flat"], line=[3, 4, 6], set={"hall": {"boxes": 0}, "flat": {"lift": 5, "box": True}},
               notes=[["right", "listener: 4,194,304 of 4,194,304", "mint"]]),
             B("A small reply fits in the send buffer of the kernel, so it hides this bug. It is the rule of the half-close again: close only when no bytes wait.",
               mark=["flat"]),
         ]},
        {"part": 6, "title": "Irma sleeps in her own bed",
         "chips": ["Close after the last byte", "Release in the last handler", "A frame limit"],
         "show": ["truck", "crate", "flat", "irma7", "hall"],
         "set": {"truck": {"fill": 0}, "crate": {"tag": "", "label": 0, "goods": False}, "hall": {"boxes": 0}, "flat": {"lift": 5, "box": True}},
         "beats": [
             B("Somebody upstairs calls: it is here. Only then Hector locks the door.",
               mark=["flat"], set={"flat": {"home": True}}),
             B("The light goes out, and Irma sleeps in her own bed.",
               mark=["irma7"], set={"flat": {"home": False}}),
             B("In your code, what comes directly before each close? And which handler releases each buffer?",
               mark=["crate"], notes=[["low", "before close? who releases?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/io-04.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
