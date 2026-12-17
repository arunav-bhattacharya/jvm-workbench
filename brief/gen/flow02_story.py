#!/usr/bin/env python3
"""The story video of flow-02, "Inside flow { }": writes content/story/flow-02.json (rules: brief/STORY.md).

The plan:
- The place: the fashion show of your town. A rack of dresses, a red curtain, and a golden chair in front of it.
- The people: Rita (she sends out the dresses: the block of the flow), Gordon (the guard at the curtain: the
  SafeCollector), Sheila (a buyer for a large store, on the chair: the collector).
- The stake: Sheila buys for a large store. A dress that never comes out is money lost, and nobody sees an error.
- The steps of the idea: a catch around emit loses the next value (part 1); flow { } puts a checker with three
  checks before your collector (part 2); the context check compares each element, not only the thread (part 3);
  the operators of the library use unsafeFlow, and cancellable() puts the cancel check back (part 4); take stops the
  producer with an exception that has an owner (part 5); a catch around emit also catches the stop of take, and the
  producer makes 1,000 emit calls for one value (part 6).
- The first fix that fails: Rita puts each no in her bin (a catch around emit), so the show goes on; the best dress
  never comes out, and the evening reports no error.
- The turn: the collector runs inside emit, so the bin also catches the no of Sheila and the note of take. Let the
  exception go on: finally, and no catch around emit.
- The real thing: TransparencyTrap, the source of flow { } and SafeCollector, ThreeChecks, Invariants, unsafeFlow and
  CancelTable, take from Limit.kt and TakeFirst, PoliteLoop, in code panels with the output of the test Mac.
- The cost or the limit: the side door has no checks, so a collector that does not suspend gets values after a cancel;
  a catch around emit costs 1,000 emit calls for one value.
- The return: the next show, the best dress comes out. In your code, look for an emit inside a try block with a catch.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = json.loads((ROOT / "content/lessons/flow-02.json").read_text())["stage"]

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
    "flow { }": "the flow builder", "transform { }": "transform", "first { it > 2 }": "first with a value over two",
    "withContext(Dispatchers.IO)": "with context of dispatchers I O", "withContext(CoroutineName)": "with context of a coroutine name",
    "withContext(EmptyCoroutineContext)": "with context of the empty context", "ensureActive()": "ensure active",
    "asFlow().map { }": "as flow dot map", "Flow exception transparency is violated": "flow exception transparency is violated",
    "Flow invariant is violated": "flow invariant is violated", "catch (e: Exception)": "catch of exception",
    "object : Flow": "object that is a Flow", "sink.isCancelled()": "sink is cancelled",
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
LINKS = dict(ST["links"])
SLOTS = dict(ST["slots"])
SLOTS["mid"] = {"wide": [0, -186]}

ROW = ["rack", "rita", "gordon", "sheila"]
SIDE = {"gordon": {"guard": False, "open": True, "name": "Side door"}}

STORY = {
    "slug": "flow-02", "lesson": "flow-02", "section": 0,
    "title": "A guard at the curtain: the three checks of flow { }, and the stop of take",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"], "alt": ST["alt"], "legend": ST["legend"], "view": ST["view"],
    "slots": SLOTS, "things": THINGS, "links": LINKS,
    "steps": [
        # ---- part 0: a catch around emit
        {"part": 0, "title": "Sheila buys dresses for a large store",
         "chips": ["A fashion show", "One dress at a time", "A dress that never comes out"],
         "show": ["rack", "rita", "sheila"],
         "beats": [
             B("It is the fashion show of your town. Sheila buys dresses for a large store, and she sits in front of the curtain.",
               mark=["sheila"]),
             B("Rita sends out the dresses from her rack, one dress at a time. Sheila sees each dress, and she says yes or no.",
               mark=["rita"], add=["gordon"], move=[["dr", "req", 200], ["rg", "req", 1200], ["gs", "req", 2400]]),
             B("Three dresses are on the rack tonight. The last one is the best one.",
               mark=["rack"], set={"rack": {"dresses": 3}}, notes=[["left", "three dresses", "plain"]]),
             B("If a dress does not come out, the store of Sheila loses it. What can stop a dress?",
               mark=["sheila"], notes=[["right", "a lost dress, no error", "danger"]]),
         ]},
        {"part": 0, "title": "Rita hides a no, and the best dress stays",
         "chips": ["`try { emit(dish) } catch`", "The next value is refused too", "A lost value, and no error"],
         "show": ROW + ["bin", "book"],
         "set": {"rack": {"dresses": 3}},
         "code": {"title": "TransparencyTrap.kt", "lines": [
             "flow { for (dish in dinner) {", "  try { emit(dish) }", "  catch (e: Exception) { println(\"SORRY\") }",
             "} }.collect { eat(eaten, it) }", "", "SORRY salad came back ...",
             "SORRY roast came back ... transparency", "collect returned normally. eaten=[soup]"]},
         "beats": [
             B("Sheila loves the first dress. She sends the second dress back.",
               mark=["sheila"], set={"rack": {"dresses": 2}, "sheila": {"card": "no"}},
               move=[["rg", "req", 200], ["gs", "req", 1300], ["gs", "kill", 2600, "back"], ["rg", "kill", 3700, "back"]]),
             B("Rita wants the show to go on. So she puts each no in her bin, and she sends the next dress.",
               mark=["bin"], set={"bin": {"ticket": "X"}}),
             B("In the code, the bin is a `catch` around `emit`. A test program with three dishes does the same.",
               mark=["bin"], line=[1, 2]),
             B("Make a guess: what does the collector get?",
               mark=["sheila"], set={"sheila": {"card": ""}}),
             B("It gets only the first value. The best dress never comes out, and `collect` returns normally.",
               mark=["sheila"], set={"rack": {"dresses": 1}}, line=[7], notes=[["left", "eaten=[soup]", "danger"]]),
             B("The second line of the output is for the last dish. Something refused it, and the same `catch` took that refusal.",
               mark=["book"], line=[6]),
             B("A toy flow with no checks served the last dish. So `flow { }` puts code between your block and the collector.",
               mark=["gordon"], notes=[["right", "toy flow: [soup, roast]", "plain"]]),
         ]},
        # ---- part 1: three checks
        {"part": 1, "title": "Gordon asks three questions about each dress",
         "chips": ["`SafeCollector.emit`", "Three checks, then your code", "A check that nobody sees"],
         "show": ROW + ["board"],
         "set": {"rack": {"dresses": 1}},
         "code": {"title": "Builders.kt and Flow.kt", "lines": [
             "fun <T> flow(block: ...) = SafeFlow(block)", "", "// in AbstractFlow:",
             "final override suspend fun collect(", "    collector: FlowCollector<T>) {", "  val safeCollector = SafeCollector(",
             "      collector, coroutineContext)", "  collectSafely(safeCollector) }"]},
         "beats": [
             B("Gordon held the last dress. He is the guard at the curtain, and each dress goes past him.",
               mark=["gordon"], move=[["rg", "req", 200], ["rg", "write", 1500, "back"]]),
             B("In the code, Gordon is the `SafeCollector`. The `flow { }` builder puts him in front of your collector.",
               mark=["gordon"], line=[0], notes=[["low", "Gordon is SafeCollector", "sand"]]),
             B("`collect` makes a `SafeCollector` from your collector and from the context of the coroutine that collects.",
               mark=["gordon"], line=[5, 6]),
             B("The context is the set of elements that a coroutine carries: its dispatcher, its name and its `Job`.",
               mark=["board"], notes=[["left", "context: dispatcher, name, Job", "plain"]]),
             B("Then `collect` runs your block with the `SafeCollector` as the receiver. `collect` is final, so no subclass can remove that step.",
               mark=["rita"], line=[3, 7]),
         ]},
        {"part": 1, "title": "Each question has its own exception",
         "chips": ["`ThreeChecks`", "Active, no earlier throw, same context", "Three different exceptions"],
         "show": ROW + ["board"],
         "set": {"rack": {"dresses": 1}},
         "code": {"title": "Output of ThreeChecks", "lines": [
             "=== check 1: the collector is cancelled", "  emit(salad) threw JobCancellationException",
             "=== check 2: an earlier emit threw", "  Flow exception transparency is violated",
             "=== check 3: the context is not the same", "  eat soup on thread main",
             "  inside withContext on thread main", "  Flow invariant is violated"]},
         "beats": [
             B("Question one: is the show still on? In the code, `ensureActive()` throws a cancel exception when the collector is cancelled.",
               mark=["board"], line=[0, 1], notes=[["left", "1: still active?", "sand"]]),
             B("Question two: did Sheila send an earlier dress back? Then `emit` throws: flow exception transparency is violated.",
               mark=["board"], line=[2, 3], notes=[["mid", "2: an earlier throw?", "sand"]]),
             B("Question three: is this the team that started the show? If not, `emit` throws: flow invariant is violated.",
               mark=["board"], line=[4, 7], notes=[["right", "3: the same context?", "sand"]]),
             B("After the three checks, Gordon calls your collector. If your collector throws, he keeps the exception for question two.",
               mark=["gordon"], move=[["gs", "req", 200], ["gs", "kill", 1500, "back"]]),
             B("He never looks at the dress itself. No check reads the value.",
               mark=["gordon"], notes=[["low", "no check reads the value", "plain"]]),
             B("So the last dress failed at question two, because Rita hid a no. And question three?",
               mark=["rita"], move=[["rg", "kill", 300, "back"]]),
         ]},
        # ---- part 2: the context check
        {"part": 2, "title": "A new name tag is a different team",
         "chips": ["`withContext(...)` in `flow`", "Each element must be the same", "A refusal on the same thread"],
         "show": ROW + ["board"],
         "set": {"rack": {"dresses": 3}},
         "code": {"title": "Output of Invariants", "lines": [
             "withContext(Dispatchers.IO)        fails", "withContext(CoroutineName(\"other\")) fails",
             "withContext(EmptyCoroutineContext) OK", "coroutineScope                     OK",
             "launch                             fails", "", "collected in [CoroutineName(collector),",
             "  ... BlockingEventLoop@29fde1c5]"]},
         "beats": [
             B("In the next show, Rita puts on a new name tag. She is the same woman, and she stands in the same place.",
               mark=["rita"], set={"rita": {"name": "Rita, new tag"}}),
             B("Gordon stops her. The show started with a different tag, so for him this is a different team.",
               mark=["gordon"], move=[["rg", "req", 200], ["rg", "kill", 1400, "back"]],
               notes=[["left", "a new name: refused", "danger"]]),
             B("In the code, check three is not a check of the thread. It compares each element of the context, except the `Job`.",
               mark=["board"], notes=[["right", "each element, except Job", "sand"]]),
             B("A test program collected five flows. A different dispatcher failed, and a different coroutine name failed too.",
               mark=["board"], line=[0, 1]),
             B("In the message, the dispatcher was the same object on both sides. Only the name was different, and that was sufficient.",
               mark=["gordon"], line=[1, 6, 7]),
             B("An empty context passed, and `coroutineScope` passed. Its new `Job` is a scope in the coroutine of the collector.",
               mark=["board"], line=[2, 3]),
             B("`launch` failed with a different message: emission from another coroutine is detected.",
               mark=["gordon"], line=[4], set={"rita": {"name": "Rita"}}),
         ]},
        {"part": 2, "title": "Gordon keeps Sheila in the hall she chose",
         "chips": ["Context preservation", "The collector runs in its own context", "A lambda on a strange thread"],
         "show": ROW + ["book"],
         "set": {"rack": {"dresses": 3}},
         "beats": [
             B("Why is Gordon this strict? Sheila chose her hall, and nobody must carry her chair to a different hall.",
               mark=["sheila"]),
             B("A test program built a flow as a plain object, with no guard. It called `emit` inside `withContext(Dispatchers.IO)`.",
               mark=["rita"]),
             B("The caller of `collect` was on `main`. But its lambda ran on a thread of a pool, and the caller did not ask for that.",
               mark=["sheila"], notes=[["left", "DefaultDispatcher-worker-1", "danger"]]),
             B("With `flow { }`, the code of a collector always runs in the context of the collector. The name of this rule is context preservation.",
               mark=["gordon"], notes=[["right", "context preservation", "sand"]]),
             B("Reactor, a Java library, has no such rule. In the Java twin, the subscriber printed a thread of the producer.",
               mark=["book"]),
             B("Rita does not like all these questions. And then she finds the side door.",
               mark=["rita"]),
         ]},
        # ---- part 3: unsafeFlow and cancellable
        {"part": 3, "title": "The side door of the house has no guard",
         "chips": ["`unsafeFlow`", "A flow with no checker", "Trust that only the library can give"],
         "show": ROW + ["board"], "set": dict(SIDE, rack={"dresses": 4}),
         "code": {"title": "SafeCollector.common.kt", "lines": [
             "inline fun <T> unsafeFlow(", "  block: suspend FlowCollector<T>.() -> Unit", "): Flow<T> = object : Flow<T> {",
             "  override suspend fun collect(", "      collector: FlowCollector<T>) {", "    collector.block()", "  }", "}"]},
         "beats": [
             B("Nobody asks a question at the side door. The helpers of the house use it, because they never talk to Sheila directly.",
               mark=["gordon"], move=[["rg", "req", 200], ["gs", "req", 1300]]),
             B("In the code, the side door is `unsafeFlow`. It is a flow with no checker: the block gets the collector directly.",
               mark=["gordon"], line=[0, 2, 5], notes=[["left", "unsafeFlow: no checks", "sand"]]),
             B("`map`, `filter`, `take`, `flowOf` and `asFlow()` use it. A test program printed the class of each flow.",
               mark=["gordon"], notes=[["right", "map, take, flowOf, asFlow", "plain"]]),
             B("The library can trust `map`. Your lambda gets a value and not the collector, so it cannot call `emit`.",
               mark=["rita"]),
             B("`transform { }` gives your code the collector. So it uses the safe flow, with Gordon.",
               mark=["gordon"], set={"gordon": {"guard": True, "open": False, "name": "Gordon"}}),
         ]},
        {"part": 3, "title": "After the stop, two more dresses come out",
         "chips": ["`asFlow().cancellable()`", "No check one at the side door", "Values after a cancel"],
         "show": ROW + ["board"], "set": dict(SIDE, rack={"dresses": 4}),
         "code": {"title": "Measured on the test Mac", "lines": [
             "// a collector that cancels at 3,", "// and does not suspend after that:", "flow { }            [1, 2, 3]",
             "asFlow()            [1, 2, 3, 4, 5]", "flowOf(...)         [1, 2, 3, 4, 5]", "asFlow().cancellable() [1, 2, 3]",
             "", "ids.asFlow().cancellable()"]},
         "beats": [
             B("The show stops after dress three. But two more dresses come out, because nobody asks if the show is still on.",
               mark=["sheila"], set={"rack": {"dresses": 1}, "sheila": {"gone": True}}, move=[["gs", "kill", 200], ["gs", "kill", 1400]],
               notes=[["left", "cancel at 3: five values", "danger"]]),
             B("In the code, a flow with no checker has no check one. The collector cancelled its own coroutine at the value three.",
               mark=["gordon"], line=[0, 1]),
             B("`asFlow()` and `flowOf` gave all five values. The flow from `flow { }` stopped at three.",
               mark=["board"], line=[2, 3, 4]),
             B("So you put one question back at the side door. That is `cancellable()`: it calls `ensureActive()` before each `emit`.",
               mark=["gordon"], line=[5, 7], notes=[["right", "cancellable(): three values", "mint"]]),
             B("You need it only for a collector that does not suspend. With a `yield()` after each value, all six flows stopped at three.",
               mark=["sheila"], set={"sheila": {"gone": False}}),
             B("A Java loop that reads the interrupt flag also stopped at three. The loop with no check gave all five.",
               mark=["rita"]),
         ]},
        # ---- part 4: take and its owner
        {"part": 4, "title": "Sheila's note goes back to the rack",
         "chips": ["`take(2)`", "An exception goes back through `emit`", "Somebody hides the note"],
         "show": ROW + ["lamp", "book"],
         "set": {"rack": {"dresses": 2}},
         "code": {"title": "Output of TakeFirst", "lines": [
             "  [take] emit 1", "  got 1", "  [take] emit 2", "  got 2", "  [take] emit threw AbortFlowException",
             "  [take] finally", "  [take] onCompletion cause=AbortFlow..."]},
         "beats": [
             B("Now Sheila wants two dresses, and she has two. So she writes a note: no more.",
               mark=["sheila"], set={"sheila": {"card": "end"}}, line=[0, 1, 2, 3]),
             B("The note goes back the same way. Gordon lets it through, and Rita turns off the lamp at the rack.",
               mark=["lamp"], set={"lamp": {"on": False}}, move=[["gs", "back", 200, "back"], ["rg", "back", 1400, "back"]]),
             B("In the code, `take(2)` has no call that stops the producer. Its collector throws an `AbortFlowException` after the second value.",
               voice="In the code, take of two has no call that stops the producer. Its collector throws an abort flow exception after the second value.",
               mark=["rita"], line=[4], notes=[["left", "emit threw AbortFlowException", "sand"]]),
             B("The exception went back through the second `emit` of the producer. So the `finally` block ran, and the line for value three never came.",
               mark=["lamp"], line=[5]),
             B("An `onCompletion` above `take` got the exception as the cause. `AbortFlowException` is a kind of cancel exception.",
               mark=["book"], line=[6]),
         ]},
        {"part": 4, "title": "The owner of the note keeps it",
         "chips": ["`checkOwnership`", "Only the owner catches it", "`first()`, `single()`"],
         "show": ROW + ["lamp", "book"],
         "set": {"rack": {"dresses": 2}, "lamp": {"on": False}, "sheila": {"card": "end"}},
         "code": {"title": "Limit.kt", "lines": [
             "val ownershipMarker = Any()", "try {", "  collect { value ->", "    if (++consumed < count) emit(value)",
             "    else emitAbort(value, ownershipMarker)", "  }", "} catch (e: AbortFlowException) {",
             "  e.checkOwnership(ownershipMarker) }"]},
         "beats": [
             B("Her name is on the note. So Sheila takes it back at the end, and the evening has no error.",
               mark=["sheila"], notes=[["right", "collect returned normally", "mint"]]),
             B("In the code, `take` catches its exception around its own `collect`. The marker object is the owner of the exception.",
               mark=["sheila"], line=[0, 6, 7]),
             B("`checkOwnership` throws the exception again if its owner is a different object.",
               mark=["book"], line=[7]),
             B("A test put a `take(3)` inside a `take(1)`. It printed one value, and the inner `take` did not keep the note of the outer one.",
               voice="A test put a take of three inside a take of one. It printed one value, and the inner take did not keep the note of the outer one.",
               mark=["book"], notes=[["left", "take(3) in take(1): got 1", "plain"]]),
             B("`first()` and `single()` stop the producer on the same path. For more than one value, `single()` threw an illegal argument exception.",
               mark=["rita"]),
             B("Reactor has a path back to the source: `take(2)` calls `cancel()`, and no exception goes through the source.",
               voice="Reactor has a path back to the source: take of two calls cancel, and no exception goes through the source.",
               mark=["rack"]),
             B("The note of Sheila works only when nobody hides it.", mark=["rita"]),
         ]},
        # ---- part 5: a catch around emit and take
        {"part": 5, "title": "One note in the bin, a thousand dresses",
         "chips": ["`catch` with `take(1)`", "The loop does not stop", "One thousand calls for one value"],
         "show": ROW + ["bin", "book"],
         "set": {"rack": {"dresses": 4}},
         "code": {"title": "Output of PoliteLoop", "lines": [
             "=== catch around emit, then take(1)", "got=[1], emit calls=1000, warnings=1000",
             "warning 1: AbortFlowException", "warning 2: IllegalStateException:", "  ... transparency is violated",
             "=== try and finally, then take(1)", "got=[1], emit calls=1, finally ran 1 time"]},
         "beats": [
             B("And Rita still has her bin. Sheila wants one dress, her note goes into the bin, and Sheila goes home.",
               mark=["bin"], set={"bin": {"ticket": "X"}, "sheila": {"gone": True}}, move=[["rg", "back", 200, "back"]]),
             B("Rita has one thousand dresses. Make a guess: how many dresses does she carry to the curtain?",
               mark=["rita"]),
             B("She carries all one thousand, and Gordon sends nine hundred ninety-nine of them back.",
               mark=["rita", "gordon"], line=[1], move=[["rg", "req", 200], ["rg", "kill", 1300, "back"], ["rg", "req", 2400], ["rg", "kill", 3500, "back"]],
               notes=[["left", "1,000 emit calls", "danger"]]),
             B("In the code, warning one is the stop of `take`. The `catch` took it, and the loop went on.",
               mark=["bin"], line=[2]),
             B("Then the `SafeCollector` refused each value that followed, and the `catch` took each refusal too.",
               mark=["gordon"], line=[3, 4]),
             B("So you take the bin away, and you put `try` and `finally` around the loop. One dress is one walk.",
               mark=["rita"], remove=["bin"], add=["lamp"], set={"lamp": {"on": False}}, line=[5, 6],
               notes=[["right", "finally: one emit call", "mint"]]),
         ]},
        {"part": 5, "title": "Catch at the place of the failure",
         "chips": ["`finally`, and no `catch` around `emit`", "The exception goes on", "A job that hides a loss"],
         "callout": ["warn", "Rule", "Do not put a `catch` around `emit`. Put it at the place of the failure."],
         "show": ROW + ["lamp", "book"],
         "set": {"rack": {"dresses": 4}},
         "beats": [
             B("Do not put a `catch` around `emit`. Put the `catch` at the place of the failure.",
               mark=["rita"], notes=[["low", "no catch around emit", "danger"]]),
             B("A `finally` block is correct, because it lets the exception go on.",
               mark=["lamp"]),
             B("If the work of the producer can fail, catch around that work, before `emit`.",
               mark=["rack"], notes=[["left", "producer: catch before emit", "mint"]]),
             B("If the collector can fail and the flow must go on, catch inside the collector.",
               mark=["sheila"], notes=[["right", "collector: catch inside it", "mint"]]),
             B("For a failure of the steps above it, the library has the operator `catch`. The message of check two names it.",
               mark=["gordon"]),
             B("The Java twin with Reactor had no warnings. But its loop also made nine hundred ninety-nine calls after the cancel, and the sink dropped them.",
               mark=["book"]),
         ]},
        {"part": 5, "title": "The best dress comes out at the next show",
         "chips": ["`SafeCollector` before your collector", "Three checks for each `emit`", "A `catch` that hides a no"],
         "show": ROW + ["lamp", "board"],
         "set": {"rack": {"dresses": 1}, "sheila": {"card": "yes"}},
         "beats": [
             B("In the next show, Sheila keeps each no on her own chair. Rita has no bin, and the best dress comes out.",
               mark=["sheila"], move=[["dr", "req", 200], ["rg", "req", 1200], ["gs", "req", 2400]]),
             B("Gordon asks his three questions about each dress: is the show on, was there an earlier no, and is it the same team?",
               mark=["gordon", "board"]),
             B("In your code, look for each `emit` inside a `try` block with a `catch`.",
               mark=["rita"], notes=[["low", "emit inside a catch?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/flow-02.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
