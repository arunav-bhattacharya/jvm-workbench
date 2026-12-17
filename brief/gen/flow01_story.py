#!/usr/bin/env python3
"""The story video of flow-01, "A flow from scratch": writes content/story/flow-01.json (rules: brief/STORY.md).

The plan:
- The place: your small shoe shop, on the morning of a job interview. The shop has no counter and no shelf near the chair.
- The people: Fiona (the shop assistant: the block of the flow, the producer), Harry (the customer on the stool: the
  collector), Toby (the polisher between them: the operator map). A checker at the chair comes in the large shop.
- The stake: Harry has little time. Each pair comes late, and you do not know why Fiona is never in the store.
- The steps of the idea: emit returns after the collector (part 1); a flow is two interfaces and a builder, and it is
  cold (part 2); the collector is on top of one call stack on one thread (part 3); cold, one at a time, and the speed
  of the collector, with the backpressure times (part 4); an operator is a collector inside a collector (part 5); a
  collector stops the producer with an exception, and take catches its own (part 6); the real Flow and FlowCollector,
  and the checker of flow { } (part 7).
- The first fix that fails: you expect that Fiona puts a box down and goes back; then you call Toby for help, and the
  shop is not faster.
- The turn: emit is a call into the collector. That one fact gives the three rules: cold, one at a time, slowed by
  the collector.
- The real thing: DinnerOrder, ToyFlow, StackDemo, Backpressure, OperatorChain, StopEarly, the Flow interfaces and the
  compiler error, in code panels, with the output of the test Mac.
- The cost or the limit: with no buffer, three values cost 1,200 ms where the collector alone needs 900 ms; emit is
  not thread-safe; your own Flow object has no checks.
- The return: Harry runs to his interview. In your code, look for the collector that each emit waits for, and for a
  cleanup in finally.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = json.loads((ROOT / "content/lessons/flow-01.json").read_text())["stage"]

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


# how the voice says a piece of code; other code is said from its name
SAY = {
    "flow { }": "flow builder", "toyFlow { }": "toy flow builder", "collect { }": "collect",
    "emit(soup)": "emit of soup", "emit(salad)": "emit of salad", "fun interface": "fun interface",
    "in T": "in T", "out T": "out T", "this@map": "this at map", "++eaten": "plus plus eaten",
    "Flow { }": "the Flow constructor", "request(n)": "request of n", "java.util.concurrent.Flow": "java util concurrent flow",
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
    "clock": {"kind": "Stopwatch", "at": [0, -15], "name": "Test clock"},
    "stack": {"kind": "PictureStack", "at": [0, 15], "name": "Call stack", "tag": "over", "opts": {"list": ["H", "F", "Y"]}},
})
LINKS = dict(ST["links"])
SLOTS = dict(ST["slots"])
SLOTS["mid"] = {"wide": [0, -186]}

BASE = ["store", "fiona", "harry", "list", "lamp"]
ROW = ["store", "fiona", "toby", "harry", "list", "lamp"]

STORY = {
    "slug": "flow-01", "lesson": "flow-01", "section": 0,
    "title": "One pair at a time: a flow is a call from the producer into the collector",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"], "alt": ST["alt"], "legend": ST["legend"], "view": ST["view"],
    "slots": SLOTS, "things": THINGS, "links": LINKS,
    "steps": [
        # ---- part 0: emit returns after the collector
        {"part": 0, "title": "Harry needs good shoes before his interview",
         "chips": ["A small shoe shop", "One pair at a time", "Pairs that come late"],
         "show": ["store", "harry", "list"],
         "beats": [
             B("Harry has a job interview this afternoon, and he has no good shoes. So he sits down in your small shoe shop.",
               mark=["harry"]),
             B("The pairs for him are in the store room, on a shelf. Your list says which pairs to bring.",
               mark=["store", "list"], notes=[["left", "a list of pairs", "plain"]]),
             B("Fiona is your shop assistant. She brings each pair from the store to his stool.",
               add=["fiona", "lamp"], mark=["fiona"], move=[["sf", "req", 300], ["fh", "req", 1600]]),
             B("Harry has little time, and each pair comes late. Why is Fiona never in the store?",
               mark=["harry"], notes=[["right", "each pair comes late", "danger"]]),
         ]},
        {"part": 0, "title": "Fiona stands at the stool until Harry is done",
         "chips": ["`emit(dish)`", "It returns after the collector", "A wrong guess about the order"],
         "show": BASE,
         "code": {"title": "Output of DinnerOrder", "lines": [
             "flow built", "cook    soup", "eat     soup", "emit(soup) returned",
             "cook    salad", "eat     salad", "emit(salad) returned", "..."]},
         "beats": [
             B("Make a guess: Fiona puts a box down at the stool, and goes back for the next pair. Is that correct?",
               mark=["fiona"], move=[["fh", "req", 300]]),
             B("It is not correct. Your shop has no place for a box, so she stands at the stool until Harry is done.",
               mark=["fiona", "harry"], set={"harry": {"shoes": "#8a4b2a", "box": True}},
               move=[["fh", "ping", 600, "back"]], notes=[["low", "she waits at the stool", "danger"]]),
             B("Now the words of the code. A flow is a stream of values that code gives out one at a time.",
               mark=["list"], notes=[["left", "a flow: a stream of values", "sand"]]),
             B("Fiona is the producer: the code in the `flow { }` block. Harry is the collector: the code in `collect { }`.",
               mark=["fiona", "harry"], notes=[["low", "producer and collector", "sand"]]),
             B("Inside the block, `emit(value)` gives one value to the collector. The way to the stool is `emit`.",
               voice="Inside the block, emit gives one value to the collector. The way to the stool is emit.",
               mark=["fiona"], move=[["fh", "req", 300]]),
             B("A test program with three dishes printed this. The line `flow built` came first, so the build ran no line of the block.",
               mark=["list"], line=[0]),
             B("Then `eat soup` came before `emit(soup) returned`. The code of the collector ran while the call of `emit` was open.",
               mark=["harry"], line=[1, 2, 3]),
         ]},
        # ---- part 1: two interfaces and a builder
        {"part": 1, "title": "A flow is two interfaces and one builder",
         "chips": ["`ToyCollector`, `ToyFlow`, `toyFlow { }`", "Twelve lines of Kotlin", "A builder that runs nothing"],
         "show": BASE,
         "code": {"title": "ToyFlow.kt", "lines": [
             "fun interface ToyCollector<in T> {", "  suspend fun emit(value: T)", "}",
             "interface ToyFlow<out T> {", "  suspend fun collect(c: ToyCollector<T>)", "}",
             "// toyFlow { } keeps the block, and", "// collect(c) runs it: c.block()"]},
         "beats": [
             B("You can write a flow yourself, in twelve lines. It needs two interfaces, each with one suspend function.",
               mark=["fiona", "harry"]),
             B("`ToyCollector` is Harry. Its one function, `emit`, takes one value.",
               mark=["harry"], line=[0, 1]),
             B("`ToyFlow` is your list. Its one function, `collect`, takes a collector and gives each value to it.",
               mark=["list"], line=[3, 4]),
             B("The builder `toyFlow { }` keeps your block in an object, and it runs no line of it.",
               mark=["list"], line=[6], notes=[["left", "the builder: no line runs", "plain"]]),
             B("A call of `collect` runs the block with that collector. So `emit(x)` in the block is a call into the code of Harry.",
               voice="A call of collect runs the block with that collector. So emit in the block is a call into the code of Harry.",
               mark=["fiona"], line=[7], move=[["fh", "req", 300]], notes=[["right", "emit: a call into collect", "sand"]]),
         ]},
        {"part": 1, "title": "Your list brings no shoes until somebody sits",
         "chips": ["Three calls of `collect`", "Each `collect` is a full run", "A list that nobody starts"],
         "show": BASE,
         "code": {"title": "Output of ToyFlow", "lines": [
             "built the flow, nothing ran yet", "[producer] start", "  [producer] before emit(1)",
             "  [collector] got 100", "  [producer] after emit(1)", "[producer] done", "// three collect calls: three runs"]},
         "beats": [
             B("You wrote your list this morning, and no shoe came out of the store.",
               mark=["list"], line=[0], notes=[["left", "built: nothing ran yet", "plain"]]),
             B("Then Harry sat down, and Fiona walked. To sit down is `collect`.",
               mark=["harry"], move=[["sf", "req", 300], ["fh", "req", 1600]]),
             B("The next customer sits down, and Fiona starts at the top of the list again.",
               mark=["fiona"], set={"harry": {"name": "Next customer", "shirt": "#f6a8c8", "skin": "light", "hair": "#8a5a2b", "bun": True}},
               move=[["sf", "req", 300], ["fh", "req", 1600]]),
             B("The test program collected one flow three times. The output had three start lines, so the block ran three times.",
               mark=["list"], line=[1, 5, 6], notes=[["right", "three collect calls, three runs", "mint"]]),
             B("We call that a cold flow. A cold flow is a function that waits for a call, and `collect` is the call.",
               mark=["list"], set={"harry": {"name": "Harry", "shirt": "#f0b25a", "skin": "deep", "hair": "#2a211b", "bun": False}},
               notes=[["low", "cold: it waits for collect", "sand"]]),
             B("A Java twin with the same two interfaces printed the same lines. But the Java `emit` holds its thread while the collector works.",
               mark=["fiona"]),
             B("The Kotlin `emit` is a suspend call. When the collector waits in `delay`, the coroutine pauses, and the thread is free.",
               mark=["harry"]),
         ]},
        # ---- part 2: the stack
        {"part": 2, "title": "Harry is on top of one call stack",
         "chips": ["`Thread.currentThread().stackTrace`", "The collector is on top", "No second thread does the work"],
         "show": ["store", "fiona", "harry", "lamp"],
         "set": {"harry": {"shoes": "#8a4b2a", "box": True}, "store": {"boxes": 8}},
         "code": {"title": "Output of StackDemo", "lines": [
             "collector got soup, thread=main", "  at StackDemoKt$main$1$2.emit",
             "  at StackDemoKt$main$1$1.invokeSuspend", "  at ToyFlowKt$toyFlow$1.collect",
             "  at StackDemoKt$main$1.invokeSuspend"]},
         "beats": [
             B("Harry looks at his watch. Where is his second pair?", mark=["harry"]),
             B("You find her at the stool. Harry ties a shoe, Fiona waits for Harry, and you wait for Fiona.",
               mark=["fiona"], move=[["fh", "ping", 300, "back"]]),
             B("In the code, this is one call stack. A call stack is the list of the calls that a thread is in, with the newest call first.",
               add=["stack"], mark=["stack"], notes=[["left", "call stack: newest first", "sand"]]),
             B("You called Fiona, and she called Harry. So Harry is on top, Fiona is under him, and you are at the bottom.",
               mark=["stack"], notes=[["right", "top: the collector", "sand"]]),
             B("The test program printed the stack inside the collector. Read it from the bottom: `main` called `collect`, and `collect` ran the block.",
               mark=["stack"], line=[3, 4]),
             B("The block called `emit`, and `emit` is the lambda of the collector, on top.",
               mark=["harry"], line=[1, 2]),
             B("The thread is `main`, and no second thread is in the output. Nobody goes ahead, because nobody else is there.",
               mark=["fiona"], line=[0], notes=[["low", "one thread: main", "plain"]]),
         ]},
        # ---- part 3: three rules
        {"part": 3, "title": "One call gives three rules: cold, one, slow",
         "chips": ["`emit` calls the collector", "Three rules from one fact", "Two coroutines that call `emit`"],
         "show": ["store", "fiona", "harry", "list", "lamp"],
         "beats": [
             B("So one fact explains your shop: `emit` is a call into the collector. Three rules come from it.",
               mark=["fiona"], move=[["fh", "req", 300]]),
             B("Rule one: a flow is cold. With no `collect`, nothing runs, and two calls of `collect` are two runs.",
               mark=["list"], notes=[["left", "1: cold", "sand"]]),
             B("Rule two: a flow is sequential, one value at a time. `emit` cannot return before the collector returns.",
               mark=["fiona"], notes=[["mid", "2: one at a time", "sand"]]),
             B("So Fiona cannot get the second pair while Harry tries the first pair.",
               mark=["fiona", "harry"], move=[["fh", "ping", 300, "back"]]),
             B("Rule three: a slow collector makes the producer slow.",
               mark=["harry"], notes=[["right", "3: collector sets speed", "sand"]]),
             B("The documentation of `emit` gives a limit: it is not thread-safe. Do not call it from two coroutines at the same time.",
               mark=["fiona"], notes=[["low", "emit: not thread-safe", "danger"]]),
         ]},
        {"part": 3, "title": "Each pair costs Fiona's time plus Harry's time",
         "chips": ["`runTest`, a test clock", "The slow side sets the speed", "Time, and not memory"],
         "show": ["store", "fiona", "harry", "list", "clock"],
         "set": {"clock": {"value": 0.1}},
         "code": {"title": "Output of Backpressure", "lines": [
             "  t= 100 emit 1", "  t= 400 eaten  1", "  t= 500 emit 2", "  t= 800 eaten  2",
             "  t= 900 emit 3", "  t=1200 eaten  3", "  total 1200 ms"]},
         "beats": [
             B("You take a test clock. Fiona needs one hundred milliseconds for a pair, and Harry needs three hundred.",
               mark=["clock"], notes=[["left", "bring a pair: 100 ms", "plain"], ["right", "try it: 300 ms", "plain"]]),
             B("In the code, `runTest` gives a virtual clock: `delay` moves the test clock and does not wait. So the times are exact.",
               mark=["clock"]),
             B("The first pair comes at one hundred milliseconds. Now make a guess: when does the second pair come?",
               mark=["fiona"], line=[0], move=[["sf", "req", 200], ["fh", "req", 1400]]),
             B("It comes at five hundred milliseconds. From one hundred to four hundred, Fiona stood inside the first `emit`.",
               mark=["fiona"], line=[1, 2], set={"clock": {"value": 0.42}, "harry": {"shoes": "#8a4b2a", "box": True}},
               move=[["fh", "ping", 300, "back"]]),
             B("Three pairs take twelve hundred milliseconds. Harry alone needs only nine hundred.",
               mark=["clock"], line=[5, 6], set={"clock": {"value": 1}}, notes=[["low", "3 pairs: 1,200 ms", "danger"]]),
             B("The name of this is backpressure. The producer waits inside `emit`, so no value waits in memory.",
               mark=["harry"], notes=[["low", "3 pairs: 1,200 ms", "danger"], ["low", "backpressure: the producer waits", "sand"]]),
             B("The Java twin uses `Thread.sleep` in real time. There, the second `emit` came at five hundred seventeen to five hundred thirty-two milliseconds.",
               mark=["clock"], notes=[["right", "Java: 1,230 to 1,246 ms", "plain"]]),
             B("A place for boxes between the two lets Fiona work while Harry tries. That place is a buffer, and the shop has none.",
               mark=["store"]),
         ]},
        # ---- part 4: an operator
        {"part": 4, "title": "Toby polishes each pair, and he waits too",
         "chips": ["`map { }`, `filter { }`", "A collector inside a collector", "More hands, and no more speed"],
         "show": ROW, "links": {"fh": "hide"},
         "code": {"title": "ToyFlow.kt", "lines": [
             "fun <T, R> ToyFlow<T>.map(", "  transform: suspend (T) -> R", "): ToyFlow<R> = toyFlow {",
             "  this@map.collect { value ->", "    emit(transform(value))", "  }", "}"]},
         "beats": [
             B("Harry wants shoes that shine. So you call Toby, and he stands between Fiona and Harry.",
               mark=["toby"]),
             B("Toby takes each pair from Fiona, polishes it, and carries it to Harry.",
               mark=["toby"], set={"harry": {"shoes": "#222"}}, move=[["ft", "req", 300], ["th", "req", 1600]]),
             B("You think that Fiona is free now. But Toby waits at the stool, and Fiona waits for Toby.",
               mark=["fiona", "toby"], move=[["th", "ping", 300, "back"], ["ft", "ping", 1500, "back"]],
               notes=[["low", "no queue between them", "danger"]]),
             B("In the code, Toby is `map`. An operator is a function that takes a flow and returns a new flow.",
               mark=["toby"], line=[0, 2]),
             B("The new flow collects the flow above it with a collector of its own. That collector calls the next `emit` with the changed value.",
               mark=["toby"], line=[3, 4], notes=[["right", "a collector in a collector", "sand"]]),
             B("So Toby is the collector for Fiona, and the producer for Harry.",
               mark=["toby"], line=[4]),
             B("The two sides have names. The upstream is all code above an operator, and the downstream is all code below it.",
               mark=["fiona", "harry"], notes=[["left", "upstream: toward Fiona", "plain"], ["right", "downstream: toward Harry", "plain"]]),
         ]},
        {"part": 4, "title": "A value goes down as calls, back as returns",
         "chips": ["`OperatorChain`", "Each operator adds frames", "A value that does not pass"],
         "show": ["store", "fiona", "toby", "harry", "lamp"], "links": {"fh": "hide"}, "set": {"harry": {"shoes": "#222"}},
         "code": {"title": "Output of OperatorChain", "lines": [
             "cook    emit(1)", "  map     1 -> 100", "  filter  100", "    diner   got 100",
             "cook    emit(1) returned", "  map     2 -> 200", "  filter  200", "cook    emit(2) returned"]},
         "beats": [
             B("Toby also checks the size. A pair in a wrong size goes back, and Harry never sees it: that is `filter`.",
               mark=["toby"], move=[["ft", "req", 200], ["ft", "back", 1500, "back"]]),
             B("The test program runs a producer, a `map`, a `filter` and a collector. Value one went to the collector before `emit` of one returned.",
               voice="The test program runs a producer, a map, a filter and a collector. Value one went to the collector before emit of one returned.",
               mark=["harry"], line=[0, 1, 2, 3, 4], move=[["ft", "req", 200], ["th", "req", 1500]]),
             B("Value two did not pass the `filter`. The collector got nothing, and `emit` of two returned.",
               voice="Value two did not pass the filter. The collector got nothing, and emit of two returned.",
               mark=["toby"], line=[5, 6, 7], notes=[["left", "value 2: filtered out", "plain"]]),
             B("No queue is between two operators. A value goes down as a chain of calls, and it comes back as a chain of returns.",
               mark=["fiona", "toby", "harry"], move=[["ft", "req", 0], ["th", "req", 1100], ["th", "ping", 2300, "back"], ["ft", "ping", 3400, "back"]]),
             B("Each operator adds calls to the same stack: with the toy flow, seven frames, and five more for each `map`.",
               mark=["toby"], notes=[["right", "toy: 7 frames, +5 each", "plain"]]),
             B("With the flow of the library, the stack had twelve frames, and two more for each `map`.",
               mark=["toby"], notes=[["right", "toy: 7 frames, +5 each", "plain"], ["right", "library: 12 frames, +2", "plain"]]),
         ]},
        # ---- part 5: stop with an exception
        {"part": 5, "title": "Harry says stop, and the word goes back",
         "chips": ["`throw DinerIsFull()`", "An exception ends the producer", "No `return` from the loop of the producer"],
         "show": ROW, "links": {"fh": "hide"}, "set": {"harry": {"shoes": "#222"}, "store": {"boxes": 7}},
         "code": {"title": "Output of StopEarly", "lines": [
             "cook    soup", "eat     soup", "emit(soup) returned", "cook    salad", "eat     salad",
             "cook    finally: the stove is off", "collect threw DinerIsFull: no more dishes"]},
         "beats": [
             B("Your list has four pairs. The second pair fits, and Harry wants no more shoes.",
               mark=["harry"], notes=[["left", "2 pairs of 4", "plain"]]),
             B("How can he stop Fiona? He cannot leave her loop with `return` or `break`, because that loop is in a different function.",
               mark=["harry"]),
             B("So he says stop. The word goes back the same way: from Harry to Toby, and from Toby to Fiona.",
               mark=["fiona"], move=[["th", "kill", 200, "back"], ["ft", "kill", 1300, "back"], ["sf", "kill", 2400, "back"]]),
             B("Fiona turns off the lamp of the store, and she brings nothing more. Two pairs never leave the shelf.",
               mark=["lamp"], set={"lamp": {"on": False}, "store": {"dark": True}}),
             B("In the code, the word is an exception. The collector throws it after the second value, and it goes back through `emit` of the salad.",
               voice="In the code, the word is an exception. The collector throws it after the second value, and it goes back through emit of the salad.",
               mark=["harry"], line=[3, 4], notes=[["right", "the stop is an exception", "sand"]]),
             B("The line `emit(salad) returned` is not in the output. The exception ended the loop of the producer.",
               voice="The line emit of salad returned is not in the output. The exception ended the loop of the producer.",
               mark=["fiona"], line=[4, 5]),
             B("The lamp is the `finally` block of the producer, and it ran. Then `collect` threw the exception to its caller.",
               mark=["lamp"], line=[5, 6]),
         ]},
        {"part": 5, "title": "take(2) throws its stop, and catches it again",
         "chips": ["`take(2)`", "An exception with an owner", "A `catch` that hides the stop"],
         "callout": ["next", "Rule", "Put the cleanup in `finally`, and let the exception go on."],
         "show": ROW, "links": {"fh": "hide"},
         "set": {"harry": {"shoes": "#222"}, "store": {"boxes": 7, "dark": True}, "lamp": {"on": False}},
         "code": {"title": "Output of StopEarly", "lines": [
             "cook    salad", "eat     salad", "cook    emit threw AbortFlowException",
             "cook    finally: the stove is off", "collect returned"]},
         "beats": [
             B("The library has a tool for this stop: `take(2)`. It takes two values, and then it stops the producer.",
               voice="The library has a tool for this stop: take of two. It takes two values, and then it stops the producer.",
               mark=["toby"]),
             B("`take` uses the same path. After the second value, it throws an `AbortFlowException` back through `emit`.",
               mark=["fiona"], line=[2], move=[["ft", "kill", 200, "back"], ["sf", "kill", 1300, "back"]],
               notes=[["left", "emit threw AbortFlowException", "sand"]]),
             B("The `finally` block of the producer ran, as before.", mark=["lamp"], line=[3]),
             B("But `take` also catches that exception around its own `collect`. So the caller of `collect` gets a normal return.",
               mark=["harry"], line=[4], notes=[["right", "collect returned normally", "mint"]]),
             B("So the rule for a producer is simple. Put the cleanup in `finally`, and let the exception go on.",
               mark=["fiona"], notes=[["low", "cleanup in finally", "mint"]]),
             B("A Java `Stream` with `limit(2)` also took two dishes of four, and it cooked no third dish.",
               voice="A Java stream with limit of two also took two dishes of four, and it cooked no third dish.",
               mark=["store"]),
         ]},
        # ---- part 6: the real Flow
        {"part": 6, "title": "The real Flow has the same two functions",
         "chips": ["`interface Flow`", "The same `collect` and `emit`", "A `Flow` that you build yourself"],
         "show": ["store", "fiona", "harry", "list", "lamp"],
         "set": {"fiona": {"name": "Assistant", "shirt": "orange", "bun": False, "hair": "#2a211b"},
                 "harry": {"name": "Customer", "shirt": "#f6a8c8", "skin": "light", "hair": "#8a5a2b"}},
         "code": {"title": "kotlinx.coroutines 1.11.0", "lines": [
             "public interface Flow<out T> {", "  suspend fun collect(", "    collector: FlowCollector<T>)", "}",
             "public fun interface FlowCollector<in T> {", "  suspend fun emit(value: T)", "}"]},
         "beats": [
             B("Harry runs to his interview in good shoes. Then you visit the largest shoe shop of the town.",
               mark=["harry"]),
             B("A customer sits down, and one pair comes at a time. The library has the same two functions: `collect` and `emit`.",
               mark=["fiona"], line=[1, 5], move=[["sf", "req", 200], ["fh", "req", 1400]]),
             B("`Flow` has `collect`, and `FlowCollector` has `emit`. The form is the form of your toy.",
               mark=["list"], line=[0, 4]),
             B("Only `FlowCollector` is a `fun interface`: an interface with one abstract method, which a lambda can become.",
               mark=["harry"], line=[4], notes=[["right", "your lambda is a FlowCollector", "sand"]]),
             B("`Flow` is a usual interface. Its documentation says that it is not stable for inheritance, because a later version can add methods.",
               mark=["list"], line=[0]),
         ]},
        {"part": 6, "title": "flow { } puts a checker at the stool",
         "chips": ["`flow { }` and `SafeCollector`", "Twelve frames, where the toy has seven", "Your own `Flow` has no checks"],
         "show": ["store", "fiona", "guard", "harry", "list", "lamp"], "links": {"fh": "hide"},
         "set": {"fiona": {"name": "Assistant", "shirt": "orange", "bun": False, "hair": "#2a211b"},
                 "harry": {"name": "Customer", "shirt": "#f6a8c8", "skin": "light", "hair": "#8a5a2b"}},
         "code": {"title": "Measured on the test Mac", "lines": [
             "val f: Flow<Int> = Flow { it.emit(1) }", "// error: interface 'interface Flow<out T>",
             "//   : Any' does not have constructors.", "", "flow { emit(1) }  // adds SafeCollector",
             "// frames below the diner:", "//   flow { }  12,  toy flow  7"]},
         "beats": [
             B("With the Kotlin compiler, a `Flow` from a lambda fails. The error says that the interface has no constructors.",
               mark=["list"], line=[0, 1, 2], notes=[["left", "Flow { }: compile error", "danger"]]),
             B("So build a flow with `flow { }`. One thing in the large shop is new: a checker looks at each pair before it goes to the stool.",
               mark=["guard"], line=[4], move=[["fg", "req", 200], ["gh", "req", 1400]]),
             B("In the code, the checker is the `SafeCollector`. The `flow { }` builder puts it before your collector.",
               mark=["guard"], line=[4], notes=[["right", "the checker: SafeCollector", "sand"]]),
             B("The checker adds frames to the stack. Below the collector, the library flow had twelve frames, and the toy flow had seven.",
               mark=["guard"], line=[5, 6]),
             B("A `Flow` that you write as an object has no checks. A test put the toy flow in such an object, and `map` and `toList` of the library still ran.",
               mark=["fiona"], notes=[["left", "[SOUP, SALAD, ROAST]", "plain"]]),
             B("Java has `java.util.concurrent.Flow`, and it works in the opposite direction. The subscriber calls `request(n)`, and the publisher sends at most n items.",
               mark=["harry"], notes=[["right", "Java: request(n)", "plain"]]),
             B("A Kotlin flow needs no `request`. The producer cannot go on while `emit` is open.",
               mark=["fiona"], move=[["gh", "ping", 300, "back"]]),
         ]},
        {"part": 6, "title": "Each emit waits for the person in the chair",
         "chips": ["`emit` calls `collect`", "One stack, one value at a time", "A slow collector, a slow flow"],
         "show": ["store", "fiona", "toby", "harry", "list", "lamp"], "links": {"fh": "hide"},
         "set": {"harry": {"shoes": "#222", "box": True}},
         "beats": [
             B("Back in your small shop: Fiona brings a pair, Toby polishes it, and Harry tries it.",
               mark=["fiona", "toby", "harry"], move=[["ft", "req", 200], ["th", "req", 1400]]),
             B("Nothing moves before Harry sits down, one pair comes at a time, and Harry sets the speed of the whole shop.",
               mark=["harry"], move=[["th", "ping", 300, "back"], ["ft", "ping", 1400, "back"]],
               notes=[["left", "cold, one at a time", "sand"], ["right", "the collector sets the speed", "sand"]]),
             B("In your code, look for the collector that each `emit` waits for. Its speed is the speed of your flow.",
               mark=["harry"], notes=[["low", "who is in the chair?", "sand"]]),
             B("And look for the cleanup of each producer. It belongs in `finally`, and the stop goes on.",
               mark=["lamp"], notes=[["low", "who is in the chair?", "sand"], ["low", "cleanup in finally", "mint"]]),
         ]},
    ],
}

out = ROOT / "content/story/flow-01.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
