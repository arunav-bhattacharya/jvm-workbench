#!/usr/bin/env python3
"""The story video of io-03, "Netty: the event loop and the channel pipeline": writes content/story/io-03.json
(rules: brief/STORY.md).

The plan:
- The place: your doll hospital, the day before a birthday.
- The people: Mabel and Kirk, the two doctors; Tilly, a girl whose doll lost an arm. A bench of hurt dolls, a long table
  with four stations (open the box, read the letter, wrap, repair), and later four helpers and a book.
- The stake: Tilly's birthday is tomorrow. If the doll is not repaired today, she goes home with no doll.
- The steps of the idea: an event loop owns its channels for life; reads go from head to tail, and writes go back; a
  write from ctx starts at the current handler; test with EmbeddedChannel, and set a frame limit; a handler that waits
  stops each channel of its loop; give the wait to a pool, and change state on the loop; Netty 4.2 changed the group and
  the allocator (the seven parts of the lesson, in order).
- The first fix that fails: helpers who make the calls and also write in the book. The dolls move again, but counts
  disappear.
- The turn: the helper waits, then tells Mabel, and only Mabel writes (ctx.executor().execute).
- The real thing: the Netty 4.2 bootstrap, EventLoopDemo, PipelineDemo, WriteStartDemo, FrameLimitDemo,
  BlockingLoopDemo, the dispatch code, HopBackDemo and Netty42Demo, with the output of the test Mac, in code panels.
- The cost or the limit: a write from ctx skips the handlers on the tail side; a frame with no limit fills memory; the
  pool loses the order of replies; a loop is still a platform thread.
- The return: Tilly gets her doll. In your pipeline, look for a handler that waits, and for a write from ctx that skips a
  handler.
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


HOSP = ["dolls", "table", "mabel", "kirk", "tilly"]
LINE = ["dolls", "table", "mabel", "tilly"]

STORY = {
    "slug": "io-03", "lesson": "io-03", "section": 0,
    "title": "One doctor for each doll: the Netty event loop and its pipeline",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric doll hospital. A long table with four stations stands in the middle. Hurt dolls sit on a bench, Mabel the doctor stands at the back, and Tilly waits at the front.",
    "legend": [["a doll, in", "req"], ["a doll, out", "back"], ["a question", "ping"], ["a line in the book", "write"], ["it goes wrong", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]},
        "low": {"wide": [0, 200]},
    },
    "things": {
        "dolls": {"kind": "DollShelf", "at": [-13, 0], "name": "Dolls", "opts": {"n": 4}},
        "table": {"kind": "StationRow", "at": [0, 0], "name": "Stations"},
        "mabel": {"kind": "Visitor", "at": [0, 13], "name": "Mabel", "tag": "over",
                  "opts": {"shirt": "green", "skin": "light", "hair": "#8a8f99", "bun": True, "glasses": True, "face": "left"}},
        "tilly": {"kind": "Person", "at": [14, 0], "name": "Tilly",
                  "opts": {"shirt": "yellow", "skin": "light", "hair": "#a5632f", "bun": True, "face": "left"}},
        "kirk": {"kind": "Person", "at": [0, -13], "name": "Kirk",
                 "opts": {"shirt": "green", "skin": "deep", "hair": "#2a211b", "face": "right"}},
        "phone": {"kind": "Telephone", "at": [0, -13], "name": "Button shop", "opts": {"state": "up"}},
        "helpers": {"kind": "Crowd", "at": [0, -13], "name": "Helpers", "opts": {"people": 4, "face": "right"}},
        "book": {"kind": "Ledger", "at": [13, 0], "name": "Book"},
    },
    "links": {
        "dt": ["dolls", "table"], "tt": ["table", "tilly"], "mt": ["mabel", "table", {"variant": "dashed"}],
        "kt": ["kirk", "table", {"variant": "dashed"}], "pt": ["phone", "table", {"variant": "dashed"}],
        "ht": ["helpers", "table"], "tb": ["table", "book"],
    },
    "steps": [
        # ---- part 0: event loops
        {"part": 0, "title": "Tilly's doll must be whole by tomorrow",
         "chips": ["A doll hospital", "Two doctors", "A birthday tomorrow"],
         "show": HOSP,
         "beats": [
             B("Tilly's birthday is tomorrow. Her doll lost an arm, and your doll hospital must repair it today.",
               mark=["tilly"], move=[["tt", "req", 0, "back"]], notes=[["right", "the birthday: tomorrow", "danger"]]),
             B("You have two doctors, Mabel and Kirk, and a bench of hurt dolls.",
               mark=["mabel", "kirk"]),
             B("The first doll goes to Mabel, the second one to Kirk, and the third one to Mabel again.",
               mark=["mabel", "kirk"], move=[["mt", "ping", 0], ["kt", "ping", 700], ["mt", "ping", 1400]]),
             B("Each doll keeps its doctor to the end. So the two doctors never work on the same doll.",
               mark=["dolls"], notes=[["left", "one doctor for each doll", "plain"]]),
         ]},
        {"part": 0, "title": "A doctor is an event loop",
         "chips": ["`MultiThreadIoEventLoopGroup`", "`NioIoHandler.newFactory()`", "`ServerBootstrap`"],
         "show": HOSP,
         "code": {"title": "Server.kt", "lines": [
             "val boss = MultiThreadIoEventLoopGroup(",
             "  1, NioIoHandler.newFactory())  // accepts",
             "val workers = MultiThreadIoEventLoopGroup(",
             "  2, NioIoHandler.newFactory())  // serves",
             "ServerBootstrap()",
             "  .group(boss, workers)",
             "  .childHandler(initializer)",
             "  .bind(8080)"]},
         "beats": [
             B("In the code, the hospital is a server on Netty, a Java library for network servers and clients. It keeps the select loop, and it gives each piece a name.",
               mark=["table"]),
             B("A doctor is an event loop: one thread with a selector and a queue of tasks. Mabel and Kirk are an event loop group.",
               mark=["mabel", "kirk"], line=[2, 3], notes=[["left", "a doctor: an event loop", "sand"]]),
             B("A doll is a channel, the object for one connection. A station is a handler, a small object that reacts to the events of a channel.",
               mark=["dolls", "table"], notes=[["right", "a doll: a channel", "sand"]]),
             B("In Netty four point two, you make a group from a factory. The group boss accepts the connections, and the group workers serves them.",
               mark=["mabel"], line=[0, 1, 2, 3]),
             B("The server bootstrap connects the groups and an initializer. The initializer adds the handlers of each new connection.",
               mark=["table"], line=[4, 5, 6, 7]),
         ]},
        {"part": 0, "title": "Each client stays on its loop",
         "chips": ["`EventLoopDemo`", "Four clients, two loops", "Two loops for each core"],
         "show": HOSP,
         "code": {"title": "Measured on the test Mac", "lines": [
             "default loop count: 24 (12 cores)",
             "port 56174 on ...EventLoopGroup-4-1",
             "port 56175 on ...EventLoopGroup-4-2",
             "port 56176 on ...EventLoopGroup-4-1",
             "port 56177 on ...EventLoopGroup-4-2",
             "inEventLoop=true for each"]},
         "beats": [
             B("The demo connects four clients, one after the other, to two worker loops. Make a guess: where does the third client go?",
               mark=["dolls"], line=[1, 2]),
             B("Back to the first loop. The group gave the clients to its two loops in turn, and each client stayed on its loop.",
               mark=["mabel"], line=[1, 2, 3, 4], move=[["mt", "ping", 0], ["kt", "ping", 600], ["mt", "ping", 1200], ["kt", "ping", 1800]]),
             B("So the handlers of one channel never run at the same time, and they seldom need a lock.",
               mark=["table"], line=[5], notes=[["left", "one thread: no lock", "mint"]]),
             B("A group with no thread count gets two loops for each core: twenty-four on twelve cores.",
               mark=["kirk"], line=[0], notes=[["right", "12 cores: 24 loops", "plain"]]),
         ]},
        # ---- part 1: the pipeline
        {"part": 1, "title": "In from the head, out to the head",
         "chips": ["`ChannelPipeline`", "Inbound and outbound", "`ChannelHandlerContext`"],
         "show": LINE,
         "set": {"dolls": {"n": 3}, "table": {"at": 0, "doll": "hurt"}},
         "beats": [
             B("The four stations stand in a row: open the box, read the letter, wrap, and repair.",
               mark=["table"], notes=[["left", "four stations, one row", "plain"]]),
             B("In the code, each channel has a pipeline: a list of handlers from a head at the socket to a tail.",
               mark=["table"], notes=[["left", "the row is a pipeline", "sand"]]),
             B("Inbound events start at the head and go toward the tail. Examples are channel active, channel read, and exception caught.",
               mark=["table"], set={"table": {"at": 3}}, move=[["dt", "req", 0]], notes=[["right", "in: head to tail", "plain"]]),
             B("Outbound operations, such as write, flush and close, start where you call them and go toward the head.",
               mark=["table"], set={"table": {"at": 2, "doll": "good"}}, move=[["tt", "back", 0]], notes=[["right", "out: toward the head", "plain"]]),
             B("Each handler gets a context, in short C T X: its place in the list. With it, a handler passes an event on, or starts a write.",
               mark=["table"]),
         ]},
        {"part": 1, "title": "A doll in pieces waits at the first station",
         "chips": ["`LineBasedFrameDecoder`", "`StringDecoder`, `StringEncoder`", "A line in three pieces"],
         "show": LINE,
         "set": {"dolls": {"n": 3, "parts": True}, "table": {"at": 0, "doll": "hurt"}},
         "code": {"title": "Output of PipelineDemo, shortened", "lines": [
             "writeInbound(\"hel\")",
             "writeInbound(\"lo\\nwor\")",
             "  in,  after framing : ByteBuf \"hello\"",
             "  in,  business sees : String \"hello\"",
             "  out, the tap sees  : ByteBuf \"HELLO\\n\"",
             "writeInbound(\"ld\\n\")",
             "  in,  business sees : String \"world\""]},
         "beats": [
             B("Some dolls come in pieces: the head in one parcel, the dress in the next one.",
               mark=["dolls"], move=[["dt", "req", 0], ["dt", "req", 800]]),
             B("The price desk of the demo has four handlers. The frame decoder cuts the bytes into one buffer for each line, and the string decoder makes a string.",
               mark=["table"], notes=[["left", "framer, decoder", "plain"]]),
             B("The string encoder changes an answer back to bytes, and the business handler makes the answer.",
               mark=["table"], notes=[["left", "encoder, business", "plain"]]),
             B("The demo sends two lines in three pieces. The first piece, h e l, gave no output, because the frame decoder waited for the end of the line.",
               mark=["table"], line=[0], set={"table": {"at": 0}}),
             B("The business handler got only complete lines, as strings. Its answer went back past the encoder, so a tap near the head saw bytes.",
               mark=["table"], line=[1, 2, 3, 4], set={"dolls": {"parts": False}, "table": {"at": 2, "doll": "good"}}, move=[["tt", "back", 0]],
               notes=[["right", "the tap: ByteBuf HELLO", "plain"]]),
         ]},
        {"part": 1, "title": "Mabel walks each doll past all stations",
         "chips": ["One thread, all handlers", "One message at a time", "Not a sorting line"],
         "show": LINE,
         "set": {"dolls": {"n": 3}, "table": {"at": 1, "doll": "hurt"}},
         "beats": [
             B("One thing is strange. In a real hospital, each station has its own worker.",
               mark=["table"]),
             B("Here, Mabel walks with each doll past all the stations, and only then she takes the next doll.",
               mark=["mabel"], move=[["mt", "ping", 0]], set={"table": {"at": 3}}),
             B("In the code, one thread takes a message through all the handlers before it takes the next message.",
               mark=["mabel"], notes=[["left", "one thread, all handlers", "sand"]]),
         ]},
        # ---- part 2: ctx write
        {"part": 2, "title": "A write from ctx starts where you stand",
         "chips": ["`ctx.writeAndFlush`", "`ctx.channel().writeAndFlush`", "A skipped logger"],
         "show": LINE,
         "set": {"dolls": {"n": 3}, "table": {"at": 3, "doll": "good"}},
         "code": {"title": "Output of WriteStartDemo", "lines": [
             "ctx.writeAndFlush passed:",
             "  [tap near the head (ByteBuf)]",
             "ctx.channel().writeAndFlush passed:",
             "  [logger after the handler (String),",
             "   tap near the head (ByteBuf)]"]},
         "beats": [
             B("Mabel finishes a doll at the repair station, and she sends it to the door from where she stands.",
               mark=["mabel"], move=[["tt", "back", 0]]),
             B("In the code, a write from the context starts at the current handler, and goes toward the head.",
               mark=["table"], line=[0, 1], notes=[["left", "ctx: from this handler", "plain"]]),
             B("A write from the channel starts at the tail, and passes each outbound handler.",
               mark=["table"], line=[2, 3, 4], notes=[["right", "channel: from the tail", "plain"]]),
             B("The demo had a logger after the business handler. The write from the context never arrived at the logger.",
               mark=["table"], line=[0, 1]),
             B("So put a handler that must see each write nearer the head than the handlers that write.",
               mark=["table"], notes=[["low", "a watcher: near the head", "mint"]]),
         ]},
        {"part": 2, "title": "The paper stands behind Mabel, and the door refuses",
         "chips": ["`StringEncoder` after the business", "`UnsupportedOperationException`", "No exception in the handler"],
         "show": LINE,
         "set": {"dolls": {"n": 3}, "table": {"late": True, "at": 2, "doll": "good"}},
         "beats": [
             B("One morning, the wrap station stands after the repair station. Mabel sends a doll out from the repair station.",
               mark=["table"], move=[["tt", "kill", 0]]),
             B("The paper is behind her, so the doll arrives with no paper, and the door refuses it.",
               mark=["mabel"], notes=[["left", "a String at the head", "danger"]]),
             B("In the code, the demo added the string encoder after the business handler, on a real socket. The write from the context did not pass the encoder.",
               mark=["table"]),
             B("The head of a socket channel accepts only bytes. The write failed with an unsupported operation exception, and the client got nothing.",
               mark=["table"], notes=[["left", "UnsupportedOperationException", "danger"]]),
             B("The write from the channel passed the encoder, and the client read HELLO.",
               mark=["tilly"], notes=[["right", "channel write: client read HELLO", "mint"]]),
             B("The error showed only in the future that the write returns. The handler itself continued with no exception.",
               mark=["mabel"], notes=[["right", "listen on the future", "plain"]]),
             B("A write from the context does less work, because it skips the tail side. Use the channel when a handler nearer the tail must see the write.",
               mark=["table"], set={"table": {"late": False, "at": 3}}),
         ]},
        # ---- part 3: EmbeddedChannel and the frame limit
        {"part": 3, "title": "A practice doll tests the stations",
         "chips": ["`EmbeddedChannel`", "`writeInbound`, `readOutbound`", "`TooLongFrameException`"],
         "show": LINE,
         "set": {"dolls": {"n": 1}, "table": {"at": 0, "doll": "hurt"}},
         "code": {"title": "Measured on the test Mac", "lines": [
             "2 lines in 1 write    -> 2 replies",
             "100 bytes, limit 64   -> TooLongFrame...",
             "replies after it      -> 0",
             "1,000,000 bytes, no newline:",
             "  limit 64        -> decoder holds 0",
             "  limit 2,000,000 -> holds 1,000,000"]},
         "beats": [
             B("Can you test the row with no customer? Mabel puts a practice doll on the table, and she looks at what comes out.",
               mark=["table"], set={"table": {"at": 3, "doll": "good"}}),
             B("In the code, this is an embedded channel: a channel with no socket and no thread of its own.",
               mark=["table"], notes=[["left", "EmbeddedChannel: no socket", "sand"]]),
             B("Write inbound puts a message in at the head, and read outbound returns a message that leaves at the head. Finish tells if a message is left.",
               voice="Write inbound puts a message in at the head, and read outbound returns a message that leaves at the head. Finish tells if a message is left.",
               mark=["table"]),
             B("Two lines in one write gave two replies. The decoder makes one frame for each line, not one for each read.",
               mark=["table"], line=[0], notes=[["right", "2 lines: 2 replies", "mint"]]),
             B("A line of one hundred bytes failed, because the frame decoder with sixty-four accepts sixty-four bytes at the most.",
               mark=["dolls"], line=[1, 2], notes=[["right", "100 bytes, limit 64: error", "danger"]]),
         ]},
        {"part": 3, "title": "A box with no end needs a limit",
         "chips": ["1,000,000 bytes, no newline", "The decoder holds the bytes", "One client fills the memory"],
         "show": LINE,
         "set": {"dolls": {"n": 1, "box": True}, "table": {"at": 0, "doll": "hurt"}},
         "beats": [
             B("Then a strange doll comes. Its box has no end, and the first station waits for the last piece.",
               mark=["dolls"], move=[["dt", "kill", 0]]),
             B("In the demo, a client sent one million bytes with no newline. With a limit of two million, the decoder held all the bytes.",
               mark=["table"], notes=[["left", "limit 2,000,000: 1,000,000 held", "danger"]]),
             B("A frame decoder keeps the bytes of a frame that is not complete. So one client that never sends a newline fills the memory of the server.",
               mark=["dolls"]),
             B("With the limit of sixty-four, the decoder held zero bytes. It discards the bytes, and it reports the error when the line ends.",
               mark=["table"], set={"dolls": {"box": False}}, notes=[["right", "limit 64: 0 bytes held", "mint"]]),
             B("So give each frame decoder a limit. Then the telephone rings.",
               mark=["mabel"]),
         ]},
        # ---- part 4: a handler that waits
        {"part": 4, "title": "Mabel holds the telephone, and all her dolls wait",
         "chips": ["A sleep in a handler", "The loop stands still", "`FAST` waits 985 ms"],
         "show": ["dolls", "table", "mabel", "phone", "tilly"],
         "set": {"dolls": {"n": 4}, "table": {"at": 3, "doll": "hurt"}},
         "code": {"title": "Output of BlockingLoopDemo, shortened", "lines": [
             "[blocking in the handler]",
             "  event-loop lag probe: 984 ms",
             "  FAST reply after 985 ms",
             "[dispatch to the back office]",
             "  event-loop lag probe: 0 ms",
             "  FAST reply after 1 ms: on back-office"]},
         "beats": [
             B("Mabel needs a blue button for a bear. She calls the button shop, and the shop says: one moment, please.",
               mark=["phone"], move=[["pt", "ping", 0, "back"]]),
             B("She stands there with the telephone in her hand. Tilly's doll needs one small arm, and nobody touches it.",
               mark=["dolls", "tilly"], move=[["tt", "ping", 0, "back"]]),
             B("In the code, a handler runs on the thread of its loop, and that thread serves each channel there.",
               mark=["mabel"]),
             B("The demo has one loop and two clients. Client A sends slow, and the handler sleeps one second for it.",
               mark=["phone"], line=[0], notes=[["left", "SLOW: sleep 1 s", "plain"]]),
             B("Client B sends fast fifty milliseconds later, and fast needs no work. Make a guess: when does B get its reply?",
               mark=["tilly"]),
             B("After nine hundred eighty-five milliseconds. The loop thread was in the sleep for client A.",
               mark=["tilly"], line=[2], notes=[["right", "FAST: 985 ms", "danger"]]),
         ]},
        {"part": 4, "title": "A lag probe shows a loop that waits",
         "chips": ["The lag probe", "975 to 986 ms", "About 100 channels on a loop"],
         "show": ["dolls", "table", "mabel", "phone", "tilly"],
         "set": {"dolls": {"n": 4}, "table": {"at": 3, "doll": "hurt"}},
         "beats": [
             B("You can measure it. Give the loop an empty task, and measure the time until the task runs.",
               mark=["table"], notes=[["left", "an empty task", "plain"]]),
             B("On a free loop, the time is near zero. Here it was nine hundred eighty-four milliseconds.",
               mark=["table"], notes=[["right", "lag probe: 984 ms", "danger"]]),
             B("How many clients does one blocked handler stop? All the channels of its loop.",
               mark=["dolls"]),
             B("By calculation, twenty-four loops with two thousand four hundred connections have about one hundred channels each.",
               mark=["dolls"], notes=[["low", "about 100 on each loop", "plain"]]),
             B("It is evening, and Tilly goes home with no doll. So you call helpers.",
               mark=["tilly"]),
         ]},
        # ---- part 5: dispatch
        {"part": 5, "title": "Helpers hold the telephone, and Mabel's hands are free",
         "chips": ["`blockingPool.execute { }`", "`inEventLoop()`", "4.2 deprecated `addLast(group, ...)`"],
         "show": ["dolls", "table", "mabel", "helpers", "tilly"],
         "set": {"dolls": {"n": 4}, "table": {"at": 3, "doll": "hurt"}},
         "code": {"title": "QuoteHandler.kt", "lines": [
             "fun channelRead0(ctx, line: String) {",
             "  blockingPool.execute {   // 1. leave loop",
             "    val reply = work(line) // 2. wait here",
             "    ctx.writeAndFlush(\"$reply\\n\") // 3. safe",
             "  }",
             "}"]},
         "beats": [
             B("Four helpers make the calls now. Mabel's hands are free, and the dolls move again.",
               mark=["helpers"], move=[["ht", "ping", 0], ["dt", "req", 600]]),
             B("In the code, give the slow call to a pool of your own. The handler leaves the event loop, and it waits on a pool thread.",
               mark=["helpers"], line=[1, 2], notes=[["left", "the wait: on a pool", "mint"]]),
             B("With the back office pool, fast got its reply after one millisecond. In four runs, it took one to two milliseconds.",
               mark=["tilly"], notes=[["right", "FAST: 1 ms", "mint"]]),
             B("The write from the pool thread is safe. Each write checks its thread, and Netty puts a write from a different thread in the task queue.",
               mark=["mabel"], line=[3]),
             B("Netty four point one had a shortcut that ran one handler on other threads. Netty four point two deprecated it, and says that you dispatch the work by hand.",
               mark=["table"], notes=[["right", "addLast(group, ...): deprecated", "plain"]]),
         ]},
        {"part": 5, "title": "Only Mabel writes in the book",
         "chips": ["`ctx.executor().execute(...)`", "650 counts lost", "The order of replies"],
         "show": ["dolls", "table", "mabel", "helpers", "book"],
         "set": {"dolls": {"n": 4}, "table": {"at": 3, "doll": "good"}},
         "beats": [
             B("But each helper also counts the dolls in the book. Two write at the same moment, and one line disappears.",
               mark=["book"], move=[["tb", "write", 0], ["tb", "kill", 700]]),
             B("In the demo, a handler counts its requests in a field with no lock, and four pool threads change it.",
               mark=["helpers"]),
             B("After one hundred thousand requests, the field said ninety-nine thousand three hundred fifty. Six hundred fifty counts were lost.",
               mark=["book"], notes=[["left", "pool: 650 lost", "danger"]]),
             B("So a helper waits, and then he tells Mabel. Only she writes. In the code, the pool thread gives the change to the loop with the executor of the context.",
               voice="So a helper waits, and then he tells Mabel, and only she writes. In the code, the pool thread gives the change to the loop with the executor of the context.",
               mark=["mabel", "book"], move=[["ht", "ping", 0], ["tb", "write", 800]], notes=[["right", "hop back: 0 lost", "mint"]]),
             B("In four runs, the pool version lost six hundred fifty to one thousand eight hundred forty-eight counts. The hop back lost zero.",
               mark=["book"]),
             B("Both versions lost the order of the replies. If the order is important, give each request a number.",
               mark=["helpers"], notes=[["low", "replies out of order", "plain"]]),
         ]},
        # ---- part 6: Netty 4.2
        {"part": 6, "title": "New signs on the stations, the same rules",
         "chips": ["`MultiThreadIoEventLoopGroup`", "The adaptive allocator", "A channel class that does not agree"],
         "show": ["dolls", "table", "mabel", "helpers", "tilly"],
         "set": {"dolls": {"n": 2, "good": True}, "table": {"signs": True, "at": 3, "doll": "good"}},
         "code": {"title": "Output of Netty42Demo, shortened", "lines": [
             "Netty 4.2.20.Final",
             "default allocator: AdaptiveByteBufAllocator",
             "NioEventLoopGroup is deprecated: true",
             "addLast(EventExecutorGroup, ...)",
             "  is deprecated: true",
             "NIO + NIO class    -> bound, virtual=false",
             "kqueue + NIO class -> IllegalStateException"]},
         "beats": [
             B("In the night, somebody painted new signs on the stations. In the code, this is Netty four point two point twenty.",
               mark=["table"], line=[0]),
             B("The old group class is deprecated. Use the multi-thread group with a factory, such as the factory of the NIO handler.",
               mark=["mabel"], line=[2], notes=[["left", "NioEventLoopGroup: deprecated", "sand"]]),
             B("The channel class must agree with the factory. A kqueue factory with the NIO channel class failed at the bind.",
               voice="The channel class must agree with the factory. A K queue factory with the NIO channel class failed at the bind.",
               mark=["table"], line=[6], notes=[["right", "kqueue + NIO class: fails", "danger"]]),
             B("The default allocator is now the adaptive allocator. A system property selects the old pooled one.",
               mark=["table"], line=[1]),
             B("A loop is still a platform thread, so a blocking call still holds it.",
               mark=["mabel"], line=[5], notes=[["right", "virtual=false", "plain"]]),
         ]},
        {"part": 6, "title": "Tilly gets her doll back",
         "chips": ["TLS checks the host name", "Netty 4.1 and 4.2: a conflict", "The rules of threads stay"],
         "show": ["dolls", "table", "mabel", "helpers", "tilly"],
         "set": {"dolls": {"n": 2, "good": True}, "table": {"signs": True, "at": 3, "doll": "good"}},
         "beats": [
             B("The migration guide lists more changes. A TLS client now checks that the certificate agrees with the host name.",
               voice="The migration guide lists more changes. A T L S client now checks that the certificate agrees with the host name.",
               mark=["table"]),
             B("The codec module is split into smaller modules. Netty four point one and four point two cannot be on one classpath.",
               mark=["table"], notes=[["left", "4.1 and 4.2: a conflict", "danger"]]),
             B("The io uring transport for Linux moved to its own package. There is no run of it here.",
               voice="The I O uring transport for Linux moved to its own package. There is no run of it here.",
               mark=["table"]),
             B("The rules did not change. A channel has one loop, its handlers run on that loop, and a handler must not wait.",
               mark=["mabel"], notes=[["right", "one loop, no wait", "mint"]]),
             B("Next morning, the doll has two arms and a ribbon. Tilly holds it very carefully.",
               mark=["tilly"], move=[["tt", "back", 0]]),
             B("In your pipeline, which handler holds a telephone? And which write from the context skips a handler?",
               mark=["table"], notes=[["low", "a wait? a skipped handler?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/io-03.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
