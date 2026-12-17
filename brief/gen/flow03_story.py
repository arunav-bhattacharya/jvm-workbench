#!/usr/bin/env python3
"""The story video of flow-03, "Context and threads": writes content/story/flow-03.json (rules: brief/STORY.md).

The plan:
- The place: your pharmacy on a winter day, with a long line of patients. A wall with a hatch stands between the back
  room and the counter.
- The people: Colin (he reads the notes of the doctors, slowly: the upstream), Brenda (she gives out the bottles and
  writes each one in the medicine book: the collector), Derek (a second reader, for channelFlow).
- The stake: the line is long, and only Brenda may write in the medicine book. A line in the book from the wrong person
  is a wrong record (the book is not thread-safe).
- The steps of the idea: with flowOn the reader goes ahead (part 1); flowOn builds a second coroutine and a channel
  with 64 places, 65 values ahead (part 2); flowOn moves the code above it, two calls make three rooms (part 3); the
  same dispatcher builds no channel, two calls in sequence fuse, a map between them gives 130 (part 4); channelFlow
  lets more than one coroutine send into one channel (part 5); produceIn starts a hot producer in your scope, which
  must be read to its end or cancelled (part 6).
- The first fix that fails: withContext(io) around the emit (the collector moves too); flowOn at the end of the chain
  (the book goes to the back room); emit from launch (two calls at the same time).
- The turn: the call between the two sides must go. A second coroutine and a channel take its place, and each emit to
  the collector stays in the coroutine of the collector.
- The real thing: FlowOnOrder, myFlowOn and HandMadeFlowOn, FlowOnThreads, FlowOnCases, ChannelFlowDemo and ProduceIn,
  in code panels with the output of the test Mac.
- The cost or the limit: a full shelf stops the reader (backpressure stays); flowOn does not move the collector;
  produceIn keeps the scope open until somebody cancels it.
- The return: the line is gone, and the book is correct. In your code, look at what is above each flowOn.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = json.loads((ROOT / "content/lessons/flow-03.json").read_text())["stage"]

ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
        "seventeen eighteen nineteen").split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def words(n):
    n = int(n)
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else "-" + ONES[n % 10])
    if n < 1000:
        return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + words(n % 100))
    return words(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + words(n % 1000))


SAY = {
    "flow { }": "the flow builder", "channelFlow { }": "channel flow", "flowOn(io)": "flow on I O", "flowOn(cpu)": "flow on CPU",
    "withContext(io)": "with context I O", "io": "I O", "io-thread": "the I O thread", "Channel.BUFFERED": "channel buffered",
    "flowOn(io).flowOn(cpu)": "flow on I O, then flow on CPU", "flowOn(io).map { }.flowOn(cpu)": "flow on I O, map, then flow on CPU",
    "flowOn(Job())": "flow on with a job", "flowOn(CoroutineName(\"renamed\"))": "flow on with a coroutine name",
    "kotlinx.coroutines.debug": "kotlinx coroutines debug", "buffer(1)": "buffer of one", "send": "send",
    "publishOn": "publish on", "subscribeOn": "subscribe on", "emitAllImpl": "emit all impl",
}


def speak(c):
    if c in SAY:
        return SAY[c]
    c = re.sub(r"\d+", lambda m: " " + words(m.group(0)) + " ", c)
    c = c.replace("()", "").replace("(", " ").replace(")", " ").replace(".", " ").replace("{", " ").replace("}", " ")
    c = re.sub(r"([a-z])([A-Z])", r"\1 \2", c)
    return re.sub(r"\s+", " ", c).lower().strip()


def B(say, voice=None, **kw):
    b = {"say": say}
    v = voice or re.sub(r"`([^`]*)`", lambda m: speak(m.group(1)), say)
    if v != re.sub(r"`([^`]*)`", r"\1", say):
        b["voice"] = v
    b.update(kw)
    return b


THINGS = dict(ST["things"])
THINGS.update({
    # step 5 only: the chain in one row, from left to right: Colin, wall 1, the scales, wall 2, Brenda
    "colin5": {"kind": "NoteReader", "at": [-10, -10], "name": "Colin", "opts": dict(ST["things"]["colin"]["opts"], face="right")},
    "wallA": {"kind": "WallHatch", "at": [-5, -5], "name": "Wall 1", "opts": {"sign": "64", "items": 2}},
    "scales5": {"kind": "Scales", "at": [0, 0], "name": "Scales"},
    "wallB": {"kind": "WallHatch", "at": [5, 5], "name": "Wall 2", "opts": {"sign": "64", "items": 2}},
    "brenda5": {"kind": "ServiceDesk", "at": [10, 10], "name": "Brenda", "opts": ST["things"]["brenda"]["opts"]},
    "phone": {"kind": "Telephone", "at": [9, -9], "name": "Telephone"},
})
LINKS = dict(ST["links"])
LINKS.update({"c5": ["colin5", "wallA"], "a5": ["wallA", "scales5"], "s5": ["scales5", "wallB"], "b5": ["wallB", "brenda5"]})
SLOTS = dict(ST["slots"])
SLOTS["low"] = {"wide": [0, 176]}
SLOTS["mid"] = {"wide": [0, -186]}

BASE = ["colin", "wall", "brenda", "line", "book"]

STORY = {
    "slug": "flow-03", "lesson": "flow-03", "section": 0,
    "title": "A wall with a hatch: what flowOn builds, which code it moves, and channelFlow",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"], "alt": ST["alt"], "legend": ST["legend"], "view": ST["view"],
    "slots": SLOTS, "things": THINGS, "links": LINKS,
    "steps": [
        # ---- part 0: the reader goes ahead
        {"part": 0, "title": "The line is long, and Colin reads slowly",
         "chips": ["A pharmacy in winter", "Read, then give out", "Only one person may write"],
         "show": ["colin", "brenda", "line", "book"],
         "beats": [
             B("It is winter, and the line in your pharmacy is long. Colin reads the notes of the doctors, and he reads slowly.",
               mark=["line", "colin"]),
             B("Brenda gives out the bottles, and she writes each one in the medicine book. Only she may write there.",
               mark=["book"], notes=[["right", "only Brenda writes", "danger"]]),
             B("Colin stands next to her. He reads a note, gives her the bottle, and waits until she writes the line.",
               mark=["colin"], move=[["cb", "req", 200], ["cb", "ping", 1400, "back"]]),
             B("In the code, Colin is the upstream of a flow, and Brenda is the collector. Each `emit` is a walk to Brenda.",
               mark=["colin", "brenda"]),
             B("So the lines come in pairs: read, stored, read, stored, all on the thread `main`. How can Colin read ahead?",
               mark=["colin"], notes=[["left", "read, stored, read, stored", "plain"]]),
         ]},
        {"part": 0, "title": "With flowOn, Colin reads three notes ahead",
         "chips": ["`flowOn(io)`", "Three reads, then the first store", "A collector on a wrong thread"],
         "show": BASE,
         "code": {"title": "Output of FlowOnOrder", "lines": [
             "read    flour  on io-thread", "read    eggs   on io-thread", "read    milk   on io-thread",
             "stored  flour  on main", "stored  eggs   on main", "stored  milk   on main"]},
         "beats": [
             B("Today Colin works in the back room, behind a wall. A dispatcher is the part of the library that selects the thread of a coroutine.",
               mark=["wall"]),
             B("The test program calls `flowOn(io)`, where `io` is a dispatcher with one thread. Make a guess: what is the order of the lines?",
               mark=["colin"]),
             B("Colin read three notes before Brenda wrote the first line. The reads were on the I O thread, and the writes were on `main`.",
               voice="Colin read three notes before Brenda wrote the first line. The reads were on the I O thread, and the writes were on main.",
               mark=["colin"], line=[0, 1, 2, 3], set={"wall": {"items": 3}}, move=[["cw", "req", 200], ["cw", "req", 1200], ["cw", "req", 2200]],
               notes=[["left", "read, read, read, stored", "mint"]]),
             B("So each `emit` returned before the collector was done. Something between the two sides now holds the values.",
               mark=["wall"], line=[3, 4, 5]),
             B("Why not `withContext(io)` around the read and the `emit`? The collector runs inside `emit`, so the collector moves to that thread too.",
               mark=["brenda"], notes=[["right", "withContext: invariant violated", "danger"]]),
             B("Then a different thread writes in the medicine book. To move the reader and not the collector, the call between the two must go.",
               mark=["book"]),
         ]},
        # ---- part 1: what flowOn builds
        {"part": 1, "title": "Bottles go through the wall, and people do not",
         "chips": ["`produce(dispatcher, capacity = 64)`", "A second coroutine, a channel", "An `emit` that is now a `send`"],
         "show": BASE, "set": {"wall": {"items": 3}},
         "code": {"title": "HandMadeFlowOn.kt", "lines": [
             "fun <T> Flow<T>.myFlowOn(", "  dispatcher: CoroutineDispatcher,", "  cap: Int = 64) = flow {",
             "  coroutineScope {", "    val hatch = produce(dispatcher, cap)", "      { this@myFlowOn.collect { send(it) } }",
             "    for (value in hatch) emit(value)", "  } }"]},
         "beats": [
             B("Nobody walks now. The wall has a hatch with a shelf of sixty-four places.",
               mark=["wall"], notes=[["left", "a shelf with 64 places", "plain"]]),
             B("Colin puts each bottle on the shelf, and he goes back to his notes. Brenda takes each bottle from her side.",
               mark=["colin", "brenda"], move=[["cw", "req", 200], ["wb", "req", 1500]]),
             B("In the code, the shelf is a channel: a queue between coroutines. `send` waits when it is full, and `receive` waits when it is empty.",
               mark=["wall"], line=[4], notes=[["right", "the shelf is a channel", "sand"]]),
             B("`produce` starts Colin as a second coroutine on the dispatcher. His `emit` is now a `send` into the channel.",
               voice="Produce starts Colin as a second coroutine on the dispatcher. His emit is now a send into the channel.",
               mark=["colin"], line=[4, 5]),
             B("On her side, a loop takes each value and calls `emit`. That `emit` runs in the coroutine of the collector, so the check passes.",
               mark=["brenda"], line=[6]),
             B("`flowOn` of the library does the same. Its channel has the capacity `Channel.BUFFERED`, which is sixty-four.",
               mark=["wall"], line=[2]),
         ]},
        {"part": 1, "title": "A full shelf stops Colin too",
         "chips": ["`HandMadeFlowOn`", "64 in the channel, 1 outside", "A reader who waits for a place"],
         "show": BASE + ["phone"], "set": {"wall": {"items": 3}},
         "code": {"title": "Output of HandMadeFlowOn", "lines": [
             "emit calls returned while the collector", "held value 1:", "  plain              0",
             "  myFlowOn(io, 64)  65", "  flowOn(io)        65", "", "the finally block ran on io-thread"]},
         "beats": [
             B("Then the telephone of Brenda rings, and she stands still with one bottle in her hand.",
               mark=["phone"], set={"phone": {"state": "ring"}}),
             B("Make a guess: how many bottles does Colin give out while she holds the first one?",
               mark=["colin"], line=[0, 1]),
             B("With no wall, the count was zero. With the wall, the count was sixty-five, in the hand-made version and in the library.",
               mark=["wall"], line=[2, 3, 4], set={"wall": {"items": 6}}, move=[["cw", "req", 200], ["cw", "req", 1200]],
               notes=[["left", "64 + 1 in hand = 65", "plain"]]),
             B("Sixty-four bottles are on the shelf, and one is in her hand. Then Colin waits for a free place.",
               mark=["colin"], move=[["cw", "ping", 300, "back"]]),
             B("So `flowOn` does not remove backpressure. The producer no longer waits for the collector: it waits for a place on the shelf.",
               mark=["wall"], notes=[["right", "backpressure stays", "sand"]]),
             B("When the collector stops, the scope cancels the coroutine behind the wall. With `take(1)`, the `finally` block of Colin ran on the I O thread.",
               voice="When the collector stops, the scope cancels the coroutine behind the wall. With take of one, the finally block of Colin ran on the I O thread.",
               mark=["colin"], line=[6], set={"phone": {"state": "down"}}),
         ]},
        # ---- part 2: two flowOn calls
        {"part": 2, "title": "Two walls make three rooms",
         "chips": ["`flowOn(io)` and `flowOn(cpu)`", "Each wall moves the code above it", "A collector that does not move"],
         "show": ["colin5", "wallA", "scales5", "wallB", "brenda5"],
         "code": {"title": "Output of FlowOnThreads", "lines": [
             "emit     1  thread=io-thread @coroutine#3", "map1     1  thread=io-thread @coroutine#3",
             "emit     2  thread=io-thread @coroutine#3", "map1     2  thread=io-thread @coroutine#3",
             "map2     1  thread=cpu-thread @coroutine#2", "collect  1  thread=main @coroutine#1",
             "map2     2  thread=cpu-thread @coroutine#2", "collect  2  thread=main @coroutine#1"]},
         "beats": [
             B("The scales are new. A helper weighs each bottle between the back room and the counter.",
               mark=["scales5"], move=[["c5", "req", 0], ["a5", "req", 1000], ["s5", "req", 2000], ["b5", "req", 3000]]),
             B("You order two walls: one after Colin, and one after the scales. Now the shop has three rooms.",
               mark=["wallA", "wallB"], notes=[["left", "two walls, three rooms", "plain"]]),
             B("In the code, `flowOn` moves the code above it, up to the `flowOn` before it. It moves nothing below it.",
               mark=["wallA"], notes=[["right", "flowOn moves the code above", "sand"]]),
             B("A debug mode adds the number of the coroutine to the name of the thread. The output had three coroutines, so the chain had two channels.",
               mark=["wallB"], line=[0, 4, 5]),
             B("The emit and the first map ran on the I O thread. The second map ran on the CPU thread, and the collector stayed on `main`.",
               voice="The emit and the first map ran on the I O thread. The second map ran on the CPU thread, and the collector stayed on main.",
               mark=["colin5", "scales5", "brenda5"], line=[0, 1, 4, 5]),
             B("So read a chain from the bottom up, because `flowOn` looks only up. Reactor is different: its `publishOn` moves the steps below it.",
               mark=["wallA"]),
         ]},
        {"part": 2, "title": "The wall at the end moves the book",
         "chips": ["`flowOn(io)` at the end", "It moves each step above it", "The store runs on `io`"],
         "callout": ["next", "Rule", "Put `flowOn` directly below the last line that must move."],
         "show": ["colin", "wall", "brenda", "line", "scales"],
         "links": {"cw": "hide", "wb": "hide"}, "set": {"wall": {"items": 2}},
         "code": {"title": "Output of FlowOnThreads", "lines": [
             "read     flour  thread=io-thread", "parse    flour  thread=io-thread", "store    flour  thread=io-thread",
             "", "// flowOn(io) directly below parse:", "store    flour  thread=main"]},
         "beats": [
             B("You want to help Colin more, so you move the wall to the end of the line. It looks safe.",
               mark=["wall"]),
             B("Now all the work is behind it: the notes, the scales, and also the medicine book.",
               add=["back"], remove=["book"], mark=["back", "scales"], line=[0, 1, 2]),
             B("Colin writes in the book. That is the one thing that must not occur here.",
               mark=["colin"], line=[2], notes=[["left", "store on io-thread", "danger"]]),
             B("In the code, the chain read, parse, store, then `flowOn(io)` printed each store line on the I O thread.",
               mark=["wall"], line=[2]),
             B("So the wall goes directly below the scales, and the book comes back to Brenda. Then each store line printed `main`.",
               mark=["book"], remove=["back"], add=["book"], line=[4, 5], notes=[["right", "below parse: store on main", "mint"]]),
             B("The rule is one line. Put `flowOn` directly below the last line that must move.",
               mark=["wall"]),
             B("`flowOn` never moves the collector. If the collector blocks a thread, put the `collect` call in `withContext`.",
               mark=["brenda"]),
         ]},
        # ---- part 3: no channel, or two
        {"part": 3, "title": "One room needs no wall",
         "chips": ["`FlowOnCases`", "The same dispatcher, no channel", "A wrong guess about the buffer"],
         "show": ["colin", "brenda", "line", "book"],
         "code": {"title": "Output of FlowOnCases", "lines": [
             "collector on main, flowOn(io)        65", "collector on io, flowOn(io)           0",
             "on Default, flowOn(IO)               65", "flowOn(io).flowOn(cpu)               65",
             "flowOn(io).map.flowOn(cpu)          130"]},
         "beats": [
             B("On Monday, Brenda and Colin work in one room. You order a wall, and the builder makes none.",
               mark=["brenda", "colin"], move=[["cb", "req", 200]]),
             B("In the code, `flowOn` builds a channel only when the dispatcher changes. The test program counted the values that went ahead.",
               mark=["colin"], line=[0]),
             B("With the collector on the I O dispatcher, `flowOn(io)` gave a count of zero. The dispatcher is the same object, so no channel.",
               voice="With the collector on the I O dispatcher, flow on I O gave a count of zero. The dispatcher is the same object, so no channel.",
               mark=["colin"], line=[1], notes=[["left", "same dispatcher: 0 ahead", "plain"]]),
             B("Two different dispatchers gave sixty-five, as before.",
               mark=["brenda"], line=[2]),
             B("A `flowOn` with only a new coroutine name also builds no channel. The lines came in pairs on `main`, as in a plain flow.",
               mark=["colin"], notes=[["right", "a name only: no channel", "plain"]]),
         ]},
        {"part": 3, "title": "Two orders, one after the other, give one wall",
         "chips": ["`flowOn(io).flowOn(cpu)`", "Fusion, or two channels", "A `Job` in the context"],
         "show": ["colin", "wall", "brenda", "line", "book"], "set": {"wall": {"items": 2}},
         "code": {"title": "Output of FlowOnCases", "lines": [
             "flowOn(io).flowOn(cpu)               65", "  emit 1 on io-thread", "flowOn(io).map.flowOn(cpu)          130",
             "  64 + 64 + 1 + 1", "", "flowOf(1).flowOn(Job())", "  IllegalArgumentException: Flow context", "  cannot contain job in it."]},
         "beats": [
             B("On Tuesday, you order two walls, one directly after the other. You get one wall, and the first order selects the room.",
               mark=["wall"], line=[0, 1], notes=[["left", "two calls in sequence: 65", "plain"]]),
             B("In the code, two `flowOn` calls in sequence fuse into one. The call nearest to the source sets the dispatcher.",
               mark=["wall"], line=[1]),
             B("With the scales between the two orders, you get two walls. Then one hundred thirty bottles go ahead.",
               mark=["wall"], add=["scales"], line=[2], notes=[["right", "a map between: 130", "sand"]]),
             B("Each channel holds sixty-four values, and each of the two coroutines below holds one.",
               mark=["scales"], line=[3]),
             B("One element is not permitted. `flowOn` with a `Job` threw at once, before any `collect`.",
               mark=["wall"], line=[5, 6, 7], notes=[["low", "no Job in flowOn", "danger"]]),
             B("And on Wednesday, one reader is too few.",
               mark=["line"], set={"line": {"people": 6}}),
         ]},
        # ---- part 4: channelFlow
        {"part": 4, "title": "Two readers call at once, and the shop stops",
         "chips": ["`launch { emit(...) }` in `flow`", "Two calls of the collector", "The first value fails"],
         "show": ["colin", "wall", "brenda", "line", "derek", "book"],
         "set": {"line": {"people": 6}},
         "code": {"title": "Output of ChannelFlowDemo", "lines": [
             "flow { coroutineScope {", "  launch { emit(\"grill-1\") }", "  launch { emit(\"oven-1\") } } }", "",
             "Emission from another coroutine is", "  detected. ... FlowCollector is not", "  thread-safe ... please use",
             "  'channelFlow' builder instead of 'flow'"]},
         "beats": [
             B("So Derek comes to help. He and Colin each read notes, and each calls a bottle to Brenda through the hatch.",
               mark=["derek"], move=[["cw", "kill", 200], ["dw", "kill", 200], ["wb", "kill", 1400]]),
             B("Brenda has one hand for the book. Two calls at the same moment are one call too many.",
               mark=["brenda"]),
             B("In the code, this is a `flow { }` with one `launch` for each reader. It failed on the first value.",
               mark=["colin", "derek"], line=[0, 1, 2], notes=[["left", "emit from launch: fails", "danger"]]),
             B("Two coroutines can call `emit` at the same time, and then the code of the collector runs two times at once.",
               mark=["brenda"], line=[4, 5]),
             B("So the `SafeCollector` refuses each `emit` from a coroutine that `launch` started. The message names the builder for this work.",
               mark=["wall"], line=[6, 7]),
         ]},
        {"part": 4, "title": "Two readers share one shelf, and Brenda works alone",
         "chips": ["`channelFlow { send(it) }`", "Many senders, one collector", "A flow that waits for its children"],
         "show": ["colin", "wall", "brenda", "line", "derek", "book"],
         "set": {"line": {"people": 6}},
         "code": {"title": "ChannelFlowDemo.kt", "lines": [
             "channelFlow {", "  launch { grill.collect { send(it) } }", "  launch { oven.collect { send(it) } }", "}", "",
             "t= 10 builder block returns", "t= 46 collect grill-0  thread=main", "t=105 completed after both children"]},
         "beats": [
             B("Now each reader puts his bottles on the shelf, and nobody calls. Brenda takes one bottle at a time.",
               mark=["wall"], set={"wall": {"items": 5}}, move=[["cw", "req", 200], ["dw", "req", 900], ["wb", "req", 2000]]),
             B("In the code, this is `channelFlow`. It is a flow with a channel of sixty-four places, as `flowOn` builds one.",
               mark=["wall"], line=[0]),
             B("Its block is a scope, so it can call `launch`. It is also a channel, so each child can call `send`.",
               mark=["colin", "derek"], line=[1, 2], notes=[["right", "each reader: launch and send", "sand"]]),
             B("Each collect line was on `main`. The block returned after nine to ten milliseconds.",
               mark=["brenda"], line=[5, 6]),
             B("The flow completed after one hundred five to one hundred fourteen milliseconds. The channel closes when the block and all its children are done.",
               mark=["wall"], line=[7], notes=[["left", "complete: 105 to 114 ms", "plain"]]),
             B("The Reactor twin has no channel between the two sides. Its subscriber ran on the threads of the producers.",
               mark=["brenda"]),
         ]},
        # ---- part 5: produceIn
        {"part": 5, "title": "Colin starts before Brenda comes",
         "chips": ["`produceIn(scope)`", "A hot producer, no receiver", "A scope that does not end"],
         "show": ["colin", "wall", "brenda", "line", "book"],
         "set": {"wall": {"sign": "1", "items": 0}, "brenda": {"clerk": False, "name": "Counter"}, "line": {"people": 2}},
         "code": {"title": "Output of ProduceIn", "lines": [
             "t=  7 produceIn returned a ReceiveChannel", "t= 23 upstream started", "t= 27 emitted 1",
             "t=125 receive: 1", "t=126 cancelled the channel", "t=127 the scope ended"]},
         "beats": [
             B("One morning, nobody tells Colin to start. He starts on his own, and the counter is empty.",
               mark=["colin"], set={"wall": {"items": 1}}, move=[["cw", "req", 200]]),
             B("In the code, this is `produceIn`. It starts a coroutine in your scope that collects the flow, and it returns the channel at once.",
               mark=["wall"], line=[0, 1]),
             B("A flow is cold: it runs when a collector calls `collect`. This channel is hot: its producer runs with no receiver.",
               mark=["colin"], notes=[["left", "a hot channel", "sand"]]),
             B("The upstream emitted value one about one hundred milliseconds before the first `receive`. Then it waited, because `buffer(1)` gives one place.",
               mark=["colin"], line=[2, 3], move=[["cw", "ping", 300, "back"]]),
             B("Brenda takes one bottle, and you cancel the channel. The scope ended at once.",
               mark=["brenda"], set={"brenda": {"clerk": True, "name": "Brenda"}}, move=[["wb", "req", 200]], line=[4, 5]),
         ]},
        {"part": 5, "title": "With no cancel, the door stays open",
         "chips": ["`produceIn` with no `cancel()`", "The scope waits for each child", "A door that you cannot lock"],
         "show": ["colin", "wall", "brenda", "line", "book"],
         "set": {"wall": {"sign": "1", "items": 1}, "line": {"people": 2}},
         "code": {"title": "Output of ProduceIn", "lines": [
             "// one receive, and no cancel:", "withTimeoutOrNull(300) { ... }", "",
             "t=305 the scope did not end:", "      the timeout cancelled it"]},
         "beats": [
             B("The next day, Brenda takes one bottle and goes home. You want to lock the door, but Colin waits for a free place.",
               mark=["colin"], move=[["wb", "req", 200], ["cw", "ping", 1500, "back"]], line=[0]),
             B("In the code, the producer is a child of your scope, and a scope waits for each child.",
               mark=["wall"]),
             B("The test ran in a timeout of three hundred milliseconds. The scope did not end, and the timeout cancelled it.",
               mark=["wall"], line=[1, 3, 4], notes=[["left", "no cancel: no end", "danger"]]),
             B("So the rule for `produceIn` has two parts: read the channel to its end, or cancel it.",
               mark=["colin"], set={"wall": {"shut": True}}, notes=[["right", "read all, or cancel", "mint"]]),
             B("Use it when code needs the values as a channel, for example in a `select` expression. For all other work, collect the flow.",
               mark=["wall"]),
         ]},
        {"part": 5, "title": "The book stays with Brenda, and the line moves",
         "chips": ["A wall below the last slow step", "Read ahead, store on `main`", "A wall in the wrong place"],
         "show": ["colin", "wall", "brenda", "book"], "set": {"wall": {"items": 4}},
         "beats": [
             B("The line is gone. Colin reads ahead behind the wall, and Brenda writes each line in the medicine book.",
               mark=["colin", "brenda"], move=[["cw", "req", 200], ["wb", "req", 1400]]),
             B("The wall stands directly below the slow work, and the book stays on her side.",
               mark=["wall", "book"], notes=[["left", "flowOn below the slow work", "mint"]]),
             B("In your code, look at what is above each `flowOn`. All of it moves to the other thread.",
               mark=["wall"], notes=[["right", "what is above flowOn?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/flow-03.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
