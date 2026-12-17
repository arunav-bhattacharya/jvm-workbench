#!/usr/bin/env python3
"""The story video of cap2-01, "A Netty server that never blocks its loop": writes content/story/cap2-01.json
(rules: brief/STORY.md).

The plan:
- The place: your money exchange at an airport. Travellers write their wish on a paper strip that comes through a
  hatch; only the bank knows the price, and the bank needs time.
- The people: Mimi (a traveller whose plane leaves soon), Wally (the one clerk at the counter) and the man of the bank
  at the telephone.
- The stake: Mimi must get her money before her plane leaves; one clerk who waits at the telephone makes all
  travellers wait.
- The steps of the idea: a number on each slip (the request id, part 1); a knife in the hatch, and five helpers for
  each visitor (the frame decoder and the pipeline, part 2); Wally holds the telephone (join() on the loop, part 3);
  who wipes the board (the thread of the callback, part 4); the hatch closes at sixteen open slips (auto-read and
  backpressure, part 5); a tray for the slips that were already inside (FlowControlHandler, part 6); four ends of a
  visit, and one order to close (part 7).
- The first fix that fails: Wally holds the telephone until the price comes (join()); more counters (more loops); the
  man of the bank wipes the board himself (whenComplete); a closed hatch with no tray.
- The turn: ask, put the telephone down, and write the answer when the bank calls back (whenCompleteAsync with
  ctx.executor()); the hatch rule (setAutoRead); the tray (FlowControlHandler); the order of the close.
- The real thing: ProtocolDemo (ids, ERR line too long), the pipeline of five handlers, BlockedLoopDemo (1,112 ms and
  112 ms), CallbackThreadDemo (10,622 and 0), updateReading, BackpressureDemo (2,512,460, 659,638 and 67,584 bytes),
  QuoteServer.close().
- The cost or the limit: a cancel of a CompletableFuture does not stop the work; the hatch rule is for one connection
  only; no run found why the close needs step 2.
- The return: Mimi's plane is in the air, and she has her money. In your code, look for a loop that waits for an
  answer.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SAYS = [("LineBasedFrameDecoder", "line based frame decoder"), ("TooLongFrameException", "too long frame exception"),
        ("FlowControlHandler", "flow control handler"), ("QuoteHandler", "quote handler"),
        ("whenCompleteAsync", "when complete async"), ("whenComplete", "when complete"),
        ("ctx.executor()", "context dot executor"), ("ctx.writeAndFlush", "context dot write and flush"),
        ("writeAndFlush", "write and flush"), ("isWritable()", "is writable"), ("HashSet", "hash set"),
        ("inFlight", "in flight"), ("channelWritabilityChanged", "channel writability changed"),
        ("CompletableFuture", "completable future"), ("ChannelGroup", "channel group"),
        ("shutdownGracefully", "shutdown gracefully"), ("join()", "join"), ("QUIT", "quit"), ("BYE", "bye")]


def B(say, voice=None, **kw):
    v = voice or say
    for a, b in SAYS:
        v = v.replace(a, b)
    b = {"say": say}
    if v != say:
        b["voice"] = v
    b.update(kw)
    return b


BASE = ["mimi", "wal", "bank", "board"]
HATCH = ["mimi", "wal", "bank", "hatch"]

STORY = {
    "slug": "cap2-01", "lesson": "cap2-01", "section": 0,
    "title": "One clerk who never waits: a Netty server that keeps its loop free",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in " ".join(__doc__.split("The plan:")[1].split("\n  ")).strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric money exchange at an airport: a traveller, a clerk at a counter, a bank desk with a telephone, "
           "a board of open slips, a hatch in the wall, a tray and a door.",
    "legend": [["a slip", "req"], ["an answer", "back"], ["a problem", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]}, "low": {"wide": [0, 196]}},
    "things": {
        "mimi": {"kind": "Visitor", "at": [-13, 0], "name": "Mimi", "tag": "over",
                 "opts": {"shirt": "pink", "skin": "light", "hair": "#c98a2e", "face": "right"}},
        "wal": {"kind": "ServiceDesk", "at": [0, 0], "name": "Wally", "opts": {"sign": "money", "clerk": True}},
        "bank": {"kind": "CallDesk", "at": [13, 0], "name": "Bank", "opts": {"shirt": "blue", "skin": "mid", "hair": "#2a211b"}},
        "board": {"kind": "WallBoard", "at": [0, 13], "name": "Open slips", "tag": "over", "opts": {"rows": ["", "", ""]}},
        "hatch": {"kind": "WallHatch", "at": [0, -13], "name": "Hatch", "tag": "over", "opts": {"paper": True, "items": 3}},
        "tray": {"kind": "LetterTray", "at": [0, 13], "name": "Tray", "tag": "over", "opts": {"letters": 3}},
        "door": {"kind": "ShopDoor", "at": [0, -13], "name": "Door", "opts": {"closed": False}},
    },
    "links": {"mw": ["mimi", "wal"], "wb": ["wal", "bank"], "wo": ["wal", "board"], "hw": ["hatch", "wal"],
              "tw": ["tray", "wal", {"variant": "dashed"}], "dw": ["door", "wal", {"variant": "dashed"}]},
    "steps": [
        # ---- part 0: an id on each request
        {"part": 0, "title": "Mimi must change her money before her plane",
         "chips": ["A quote service on Netty", "Only the bank knows the price", "A plane that leaves"],
         "show": ["mimi", "wal", "bank"],
         "beats": [
             B("You have a money exchange at an airport. Mimi's plane leaves soon, and she must change her money first.",
               mark=["mimi"], move=[["mw", "req", 400]]),
             B("Wally, the clerk, does not know the price. Only the bank knows it, and the bank needs time.",
               mark=["wal", "bank"], move=[["wb", "req", 400]]),
             B("In the code, your exchange is a quote service. It gives the price of a parcel, and only a courier knows the price.",
               mark=["wal"], notes=[["left", "a quote service", "plain"]]),
             B("A courier needs about one hundred milliseconds for a price. Wally is one server on Netty, for many travellers.",
               mark=["bank"], notes=[["right", "a price: about 100 ms", "plain"]]),
         ]},
        {"part": 0, "title": "A number on each slip, and on each answer",
         "chips": ["`7 LISBON` in, `7 OK ...` out", "Replies in any order", "The wrong money"],
         "show": BASE,
         "code": {"title": "Output of ProtocolDemo", "lines": ["client: 7 LISBON", "client: 8 DUBLIN", "",
                                                              "DUBLIN answers first",
                                                              "  -> out [8 OK DUBLIN 9.80 fjord]",
                                                              "LISBON answers",
                                                              "  -> out [7 OK LISBON 12.42 northline]"]},
         "beats": [
             B("Wally writes a number on each slip. The bank answers slip eight first, and then slip seven.",
               mark=["board"], set={"board": {"rows": ["7", "8", ""]}}, move=[["wb", "back", 300, "back"], ["wb", "back", 1300, "back"]]),
             B("The number is on the answer too, so nobody gets the wrong money.",
               mark=["mimi"], move=[["mw", "back", 400, "back"]], notes=[["left", "the number: a request id", "sand"]]),
             B("In the code, a client sends one line of text: an id and a town. The server answers with one line, with the same id.",
               mark=["wal"], line=[0, 1]),
             B("The price of Dublin came back first, because a fast courier can overtake a slow one. The client still finds its answer.",
               mark=["board"], line=[3, 4, 5, 6], notes=[["right", "8 came before 7", "plain"]]),
             B("One rule decides the rest of the design: the event loop never waits.",
               mark=["wal"], notes=[["low", "the loop never waits", "mint"]]),
             B("An event loop is one thread that serves many connections in turn. Wally is the event loop.",
               mark=["wal"]),
         ]},
        # ---- part 1: the pipeline
        {"part": 1, "title": "A knife in the hatch cuts the paper strip",
         "chips": ["`LineBasedFrameDecoder`", "One full line, 64 bytes at most", "A line with no end"],
         "show": HATCH,
         "code": {"title": "Output of ProtocolDemo (cut down)", "lines": ["in a 100-byte line",
                                                                       "  -> out [ERR line too long]",
                                                                       "channel open: false"]},
         "beats": [
             B("How do the slips come in? The travellers write on one long paper strip, and it comes through a hatch, piece by piece.",
               mark=["hatch"], move=[["hw", "req", 400]]),
             B("In the code, TCP gives a stream of bytes with no marks. One read can hold half a line, or two lines.",
               mark=["hatch"], notes=[["left", "TCP: bytes with no marks", "plain"]]),
             B("So a knife is in the hatch. It waits for the end of a line, cuts, and gives Wally one full slip.",
               mark=["hatch"], move=[["hw", "req", 300]], notes=[["right", "the knife: a frame decoder", "sand"]]),
             B("A joker sends a strip with no end. After sixty-four letters, the hatch stops him, and he must go.",
               mark=["hatch"], set={"hatch": {"shut": True}}, move=[["hw", "kill", 400]], line=[0]),
             B("In the code, the frame decoder throws a too long frame exception. The server sends an error, and it closes the channel.",
               mark=["hatch"], line=[1, 2], notes=[["low", "limit 64 bytes", "mint"]]),
             B("With no limit, the decoder keeps all the bytes, and waits for an end of the line that never comes.",
               mark=["hatch"]),
         ]},
        {"part": 1, "title": "Five helpers stand behind each traveller",
         "chips": ["The pipeline of one connection", "New handlers for each connection", "Two connections, one state"],
         "show": HATCH,
         "set": {"hatch": {"shut": False}},
         "code": {"title": "QuoteServer.handlers(source)", "lines": ["new LineBasedFrameDecoder(64),  // 1",
                                                                    "new StringDecoder(UTF_8),       // 2",
                                                                    "new StringEncoder(UTF_8),       // 3",
                                                                    "new FlowControlHandler(),       // 4",
                                                                    "new QuoteHandler(source),       // 5"]},
         "beats": [
             B("Each connection has a pipeline: a row of handlers. Each handler does one job, and it gives the result to the next one.",
               mark=["wal"], line=[0, 1, 2, 3, 4]),
             B("The frame decoder is first. Then the bytes of a line become text, and the quote handler answers the request.",
               mark=["hatch", "wal"], line=[0, 1, 4]),
             B("A reply goes the other way. It starts at the quote handler, and the encoder changes the text to bytes.",
               mark=["mimi"], line=[2], move=[["mw", "back", 400, "back"]]),
             B("The server makes five new handlers for each connection. So two connections never share the state of one handler.",
               mark=["wal"], notes=[["left", "5 new handlers each time", "plain"]]),
             B("Handler four has a reason for its place. You see it near the end of this video.",
               mark=["wal"], line=[3]),
         ]},
        # ---- part 2: do not wait on the loop
        {"part": 2, "title": "Wally holds the telephone, and nine travellers wait",
         "chips": ["`source.quote(town).join()`", "10 clients, one loop", "1,112 ms against 112 ms"],
         "show": BASE,
         "code": {"title": "The draft, and BlockedLoopDemo", "lines": ["Quote q = source.quote(town).join();",
                                                                      "ctx.writeAndFlush(ok(id, q));", "",
                                                                      "join   10 replies after 1,112 ms;",
                                                                      "       waiting at the same time:  1",
                                                                      "async  10 replies after   112 ms;",
                                                                      "       waiting at the same time: 10"]},
         "beats": [
             B("On his first day, Wally calls the bank, and he keeps the telephone at his ear until the price comes.",
               mark=["wal"], set={"bank": {"talk": True}}, move=[["wb", "req", 300], ["wb", "back", 1500, "back"]]),
             B("In the code, quote returns a completable future at once. The draft calls `join()`, and the loop waits for the price.",
               mark=["wal"], line=[0], notes=[["left", "join(): the loop waits", "danger"]]),
             B("For one traveller, the draft is correct, so a test with one client passes.",
               mark=["mimi"], line=[1]),
             B("Now ten travellers stand there, with one loop. Make a guess: how long do ten answers take?",
               mark=["mimi"]),
             B("One thousand one hundred twelve milliseconds. The bank never had more than one question.",
               mark=["bank"], line=[3, 4], notes=[["right", "join: 1,112 ms", "danger"]]),
             B("So Wally asks, puts the telephone down, and takes the next slip. All ten questions are at the bank together.",
               mark=["wal"], set={"bank": {"talk": False}}, move=[["wb", "req", 200], ["wb", "req", 600], ["wb", "req", 1000]]),
             B("Then the ten answers took one hundred twelve milliseconds: about one wait for the bank.",
               mark=["bank"], line=[5, 6], notes=[["low", "async: 112 ms", "mint"]]),
         ]},
        {"part": 2, "title": "More counters only divide the wait",
         "chips": ["Two loops: 560 to 581 ms", "A test that counts", "A test with one client"],
         "show": BASE,
         "code": {"title": "The test of the lab", "lines": ["// hold 100 prices back,",
                                                           "// count the calls at the source",
                                                           "expected: 100 but was: 1"]},
         "beats": [
             B("Does a second counter fix the draft? With two loops, join took five hundred sixty to five hundred eighty-one milliseconds.",
               mark=["wal"], notes=[["left", "2 loops: 560-581 ms", "danger"]]),
             B("Each loop served five travellers, one after the other. More loops divide the wait, and they do not remove it.",
               mark=["wal"]),
             B("How does a test prove that the loop is free? It counts, and it does not use a clock.",
               mark=["board"], notes=[["right", "count, not a clock", "mint"]]),
             B("The test holds one hundred prices back, and it counts the calls that arrived at the source.",
               mark=["bank"], line=[0, 1]),
             B("With the draft, the test printed: expected one hundred, but was one. A slow computer does not change these two numbers.",
               mark=["bank"], line=[2], notes=[["low", "expected 100, was 1", "danger"]]),
             B("And who takes the telephone when the bank calls back?", mark=["bank"], set={"bank": {"ring": True}}),
         ]},
        # ---- part 3: the callback runs on the loop
        {"part": 3, "title": "Somebody must wipe each number off the board",
         "chips": ["`whenComplete` or `whenCompleteAsync`", "A plain `HashSet`, no lock", "10,622 dead slips"],
         "show": BASE,
         "set": {"board": {"rows": ["7", "8", "9"]}},
         "code": {"title": "Output of CallbackThreadDemo (cut down)", "lines": ["whenComplete",
                                                                             "  callback on the courier thread",
                                                                             "  set after 200,000 answers: 10,622",
                                                                             "whenCompleteAsync",
                                                                             "  callback on the event loop",
                                                                             "  set after 200,000 answers: 0"]},
         "beats": [
             B("On the board are the open slips. When a price comes, somebody must wipe its number off.",
               mark=["board"]),
             B("In the code, the board is the set in flight: a plain hash set with no lock. The loop adds each request to it.",
               mark=["board"], notes=[["left", "the board: inFlight", "sand"]]),
             B("If the man of the bank wipes the board himself, two people write at the same time. Some numbers stay on the board.",
               mark=["board"], move=[["wb", "kill", 300, "back"], ["wo", "kill", 1200]]),
             B("In the code, plain when complete runs the callback on the thread of the courier, which completes the future.",
               mark=["bank"], line=[0, 1]),
             B("After two hundred thousand answers, the set must be empty. It still had ten thousand six hundred twenty-two requests.",
               mark=["board"], line=[2], notes=[["right", "10,622 left in the set", "danger"]]),
             B("In three runs, thousands of requests stayed each time, and no run printed an error.",
               mark=["board"], notes=[["low", "3 runs: 5,646 to 18,712", "danger"]]),
         ]},
        {"part": 3, "title": "Only Wally writes on the board",
         "chips": ["`ctx.executor()`", "Size of the set: 0", "A bug that stays hidden"],
         "show": BASE,
         "set": {"board": {"rows": ["7", "8", "9"]}},
         "code": {"title": "QuoteHandler.java (cut down)", "lines": ["var quote = source.quote(town);",
                                                                   "inFlight.add(quote);",
                                                                   "quote.whenCompleteAsync((q, e) -> {",
                                                                   "  inFlight.remove(quote);",
                                                                   "  ctx.writeAndFlush(ok(id, q));",
                                                                   "  updateReading(ctx);",
                                                                   "}, ctx.executor());"]},
         "beats": [
             B("So the bank only leaves a message, and Wally wipes the number off himself.",
               mark=["wal"], set={"board": {"rows": ["", "", ""]}}, move=[["wb", "back", 300, "back"], ["wo", "req", 1200]]),
             B("In the code, you give `ctx.executor()` as the last argument of `whenCompleteAsync`. A callback is code that runs later.",
               mark=["wal"], line=[2, 6], notes=[["left", "the callback: on the loop", "mint"]]),
             B("Then the callback runs on the event loop of this channel, and only the loop changes the set. The set was empty at the end.",
               mark=["board"], line=[1, 3], notes=[["right", "set at the end: 0", "mint"]]),
             B("Why did the bug stay hidden? A write is safe from each thread, because Netty gives it to the loop, so the replies looked correct.",
               mark=["mimi"], line=[4]),
             B("But each dead slip takes one place on the board, with no end. The design rule: all state of a connection belongs to its loop.",
               mark=["board"], notes=[["low", "all state on its loop", "mint"]]),
         ]},
        # ---- part 4: auto-read
        {"part": 4, "title": "A group comes in with a thousand wishes",
         "chips": ["Requests, and no reads", "Two things grow", "No limit on the outbound buffer"],
         "show": HATCH,
         "set": {"hatch": {"items": 3}},
         "beats": [
             B("Then a group comes in. Their leader puts in slip after slip, and he does not take one answer.",
               mark=["hatch"], set={"hatch": {"items": 6}}, move=[["hw", "req", 200], ["hw", "req", 700], ["hw", "req", 1200]]),
             B("Wally's counter disappears under paper. In the code, a client sends thousands of requests and reads no reply.",
               mark=["wal"]),
             B("Two things grow in the server: the requests that wait for a price, and the replies that nobody reads.",
               mark=["wal"], notes=[["left", "in flight: it grows", "danger"], ["left", "outbound: it grows", "danger"]]),
             B("The replies wait in the outbound buffer of the channel. Write and flush never waits, so this buffer has no limit.",
               mark=["mimi"], notes=[["right", "no limit on outbound", "danger"]]),
         ]},
        {"part": 4, "title": "The hatch closes at sixteen open slips",
         "chips": ["`setAutoRead(read)`", "64 KiB and 32 KiB", "One connection only"],
         "show": HATCH,
         "set": {"hatch": {"items": 6}},
         "code": {"title": "QuoteHandler.updateReading", "lines": ["boolean read =",
                                                                  "    ctx.channel().isWritable()",
                                                                  "    && inFlight.size() < 16;",
                                                                  "ctx.channel().config()",
                                                                  "    .setAutoRead(read);"]},
         "beats": [
             B("So you make a rule. At sixteen open slips, or when the answers pile up, Wally closes the hatch.",
               mark=["hatch"], set={"hatch": {"shut": True}}, line=[0, 1, 2]),
             B("In the code, that hatch is auto-read. When it is off, the loop reads nothing from this channel.",
               mark=["hatch"], line=[3, 4], notes=[["left", "the hatch is auto-read", "sand"]]),
             B("The buffers of the operating system become full, and TCP makes the client wait. That is backpressure.",
               mark=["mimi"], notes=[["right", "backpressure: the sender waits", "plain"]]),
             B("`isWritable()` is false above the high water mark of the outbound buffer. In Netty four point two, the marks are sixty-four and thirty-two kibibytes.",
               mark=["wal"], line=[1]),
             B("The handler calls this rule after each new request, after each reply, and when writability changes. Without the last call, the channel stayed stopped.",
               mark=["wal"], notes=[["low", "3 calls of the rule", "plain"]]),
             B("Now the leader must hold his paper himself. But this rule is for one connection, not for ten thousand polite clients.",
               mark=["mimi"], move=[["mw", "back", 400, "back"]]),
         ]},
        # ---- part 5: FlowControlHandler
        {"part": 5, "title": "A tray holds the slips that were inside",
         "chips": ["`FlowControlHandler`", "One read: thousands of lines", "A closed hatch is not enough"],
         "show": ["mimi", "wal", "bank", "tray", "hatch"],
         "set": {"hatch": {"shut": True, "items": 0}},
         "beats": [
             B("But one long strip was inside the hatch already. The knife cuts it into thousands of slips, and they fall on Wally's counter.",
               mark=["wal"], move=[["hw", "kill", 200], ["hw", "kill", 800], ["hw", "kill", 1400]]),
             B("In the code, auto-read stops the next read of the socket. It does not stop the lines that the decoder already has.",
               mark=["hatch"], notes=[["left", "one read: 64 KB", "plain"]]),
             B("So you put a tray between the hatch and Wally. The slips wait there, and he gets one when he is ready.",
               mark=["tray"], move=[["tw", "req", 400]]),
             B("In the code, the tray is a flow control handler. It stands after the decoders and before your handler.",
               mark=["tray"], notes=[["right", "the tray: FlowControlHandler", "sand"]]),
             B("It is a queue that obeys auto-read. While auto-read is off, it keeps the lines.",
               mark=["tray"]),
         ]},
        {"part": 5, "title": "With the tray, the hatch rule holds",
         "chips": ["`BackpressureDemo`, 20,000 requests", "2.5 MB, 660 KB, 68 KB", "Without it: 40, not 16"],
         "show": ["mimi", "wal", "bank", "tray", "hatch"],
         "set": {"hatch": {"shut": True, "items": 0}},
         "code": {"title": "Output of BackpressureDemo (cut down)", "lines": ["NONE        peak outbound: 2,512,460",
                                                                           "AUTO_READ   peak outbound:   659,638",
                                                                           "AUTO_READ_AND_FLOW_CONTROL",
                                                                           "            peak outbound:    67,584"]},
         "beats": [
             B("In the demo, a client sends twenty thousand requests and reads nothing for half a second.",
               mark=["mimi"]),
             B("With no rule, two and a half megabytes of replies waited in the server for this one client.",
               mark=["wal"], line=[0], notes=[["left", "no rule: 2.5 MB", "danger"]]),
             B("With the hatch rule alone, it was six hundred sixty kilobytes, because one read brought thousands of lines.",
               mark=["hatch"], line=[1]),
             B("With the tray, the peak stayed just above the high water mark of sixty-four kibibytes.",
               mark=["tray"], line=[2, 3], notes=[["right", "with the tray: 67,584", "mint"]]),
             B("In the lab, a test holds the prices back. Without the tray, it printed: expected sixteen, but was forty.",
               mark=["tray"], notes=[["low", "expected 16, was 40", "danger"]]),
             B("With it, the limit of sixteen is true. Wally has his counter back, and Mimi gets her money.",
               mark=["mimi"], move=[["mw", "back", 400, "back"]]),
         ]},
        # ---- part 6: four ends and one order
        {"part": 6, "title": "A visit can end in four ways",
         "chips": ["`QUIT`, too long, hang up, stop", "Close in a listener", "A cancel does not stop work"],
         "show": ["mimi", "wal", "bank", "board"],
         "set": {"board": {"rows": ["7", "", ""]}},
         "beats": [
             B("It is evening now, and the exchange must close. A visit can end in four ways.",
               mark=["wal"]),
             B("The traveller says goodbye: the client sends `QUIT`. The handler writes `BYE`, and closes in a listener of that write.",
               mark=["mimi"], move=[["mw", "back", 300, "back"]], notes=[["left", "QUIT: BYE, then close", "plain"]]),
             B("A line is too long: the handler writes an error, and it closes in the same way. A close right after a flush can drop bytes.",
               mark=["wal"]),
             B("The traveller leaves early: the client hangs up. Then the handler cancels each open slip of that client.",
               mark=["board"], set={"board": {"rows": ["", "", ""]}}, notes=[["right", "hang up: cancel the slips", "plain"]]),
             B("But the cancel of a completable future only completes the future. In a small test, a call that was cancelled still ran to its end.",
               mark=["bank"], move=[["wb", "kill", 400]], notes=[["low", "cancelled, but it runs on", "danger"]]),
             B("The fourth way is the end of the day: the server stops.", mark=["wal"]),
         ]},
        {"part": 6, "title": "Lock the door first, and Wally goes last",
         "chips": ["`QuoteServer.close()`", "A `ChannelGroup` of open channels", "6 failures in 10 runs"],
         "show": ["mimi", "wal", "bank", "door", "board"],
         "code": {"title": "QuoteServer.close()", "lines": ["stopAccepting();        // 1",
                                                           "connections.close()     // 2",
                                                           "    .syncUninterruptibly();",
                                                           "group.shutdownGracefully(",
                                                           "    0, 2, TimeUnit.SECONDS) // 3",
                                                           "    .syncUninterruptibly();"]},
         "beats": [
             B("First you lock the door, so nobody new comes in. In the code, the server stops to accept connections.",
               mark=["door"], set={"door": {"closed": True}}, line=[0]),
             B("Then you send each traveller home with a goodbye. In the code, the server closes each open connection.",
               mark=["mimi"], line=[1, 2], move=[["mw", "back", 300, "back"]]),
             B("A channel group is a set of open channels. It removes a channel when the channel closes.",
               mark=["wal"], line=[1], notes=[["left", "a ChannelGroup: open channels", "plain"]]),
             B("Only after that, Wally goes home. In the code, shutdown gracefully stops the loop threads.",
               mark=["wal"], line=[3, 4, 5]),
             B("If he goes first, a traveller can wait for a clerk who is not there. Without step two, the test failed in six runs of ten.",
               mark=["mimi"], notes=[["right", "no step 2: 6 of 10 fail", "danger"]]),
             B("The client still had an open connection, and its read stopped only at the time limit. No run found the cause, so keep step two.",
               mark=["mimi"]),
         ]},
        # ---- the return
        {"part": 6, "title": "Mimi's plane is in the air",
         "chips": ["An id on each line", "A callback on the loop", "A loop that waits"],
         "show": ["mimi", "wal", "bank", "board"],
         "set": {"board": {"rows": ["", "", ""]}},
         "beats": [
             B("Mimi's plane is in the air, and she has her money.",
               mark=["mimi"], move=[["mw", "back", 300, "back"]]),
             B("Wally asked the bank, put the telephone down, and wrote each answer himself, with its number.",
               mark=["wal"], move=[["wb", "req", 200], ["wb", "back", 1000, "back"]]),
             B("The knife cut the strip, the hatch closed at sixteen open slips, and the tray held the rest.",
               mark=["wal"], notes=[["left", "decoder, auto-read, tray", "plain"]]),
             B("In your code, look for a loop that waits for an answer, and for a callback off its loop.",
               mark=["bank"], notes=[["low", "a join() on a loop?", "sand"], ["low", "a callback off the loop?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/cap2-01.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
