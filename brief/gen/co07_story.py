#!/usr/bin/env python3
"""The story video of co-07, "Flow basics: cold streams and operators": writes content/story/co-07.json
(rules: brief/STORY.md).

The plan:
- The place: the attic of your grandmother's house. You find her lost diary, and her birthday is on Sunday.
- The people: Sally reads the diary aloud (the flow), Luke types it (the collector), Betty checks each line (the steps
  between), and you.
- The stake: a clean typed book before Sunday, with no line read two times and no bad line in it.
- The steps of the idea: a flow runs when a collector reads it, and again for each collector; emit returns when the
  collector is done; each value goes through all the steps before the next value starts; flowOn moves the steps above
  it, and the collector stays; flowOn puts a buffer of 64 values between two coroutines; catch gets the exceptions of
  the steps above it; onCompletion gets the cause of each end (the seven parts of the lesson, in order).
- The first fix that fails: a second typist (the diary is read two times); withContext around emit (it throws); a
  try around emit in the builder (exception transparency is violated).
- The turn: flowOn below the slow step, catch below the steps that can fail, onCompletion above catch.
- The real thing: ColdFlow, EmitWaits, OperatorOrder, FlowOnDemo, FlowOnBuffer, CatchDemo and Endings, with their
  measured output, and the Reactor Flux twins.
- The cost or the limit: the producer and the collector take turns, so their times add; a buffer does not make a slow
  collector faster, and lines in the buffer are lost on an early stop; retry starts at the top again.
- The return: grandmother asks Sally to read the book again. In your code, look for a flow that more than one
  collector reads.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SALLY = {"shirt": "orange", "skin": "light", "hair": "#a5632f", "bun": True, "face": "right"}
A = ["diary", "sally", "luke"]
B = ["reader", "betty", "luke"]
C = ["reader", "shelf", "luke"]

STORY = {
    "slug": "co-07", "lesson": "co-07", "section": 0,
    "title": "One diary, read aloud: how a cold flow runs",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric attic: an old diary, Sally who reads it aloud, Betty at a check desk, a shelf of 64 places and Luke at a typewriter.",
    "legend": [["a line", "req"], ["a checked line", "back"], ["a wait", "ping"], ["a failure", "kill"]],
    "view": {"wide": [-350, -190, 700, 404], "phone": [-170, -196, 340, 392]},
    "slots": {"left": {"wide": [-196, -170]}, "right": {"wide": [196, -170]}, "low": {"wide": [0, 190]}},
    "things": {
        "diary": {"kind": "Ledger", "at": [-13, 0], "name": "Diary", "tag": "over", "opts": {"rows": 12}},
        "sally": {"kind": "Person", "at": [0, 0], "name": "Sally", "opts": dict(SALLY)},
        "luke": {"kind": "Typist", "at": [13, 0], "name": "Luke", "opts": {"shirt": "blue", "skin": "deep", "hair": "#1f1a17", "face": "left", "lines": 0}},
        "betty1": {"kind": "Typist", "at": [0, -13], "name": "Betty", "opts": {"shirt": "green", "skin": "mid", "hair": "#2a211b", "bun": False, "face": "right", "glasses": True, "lines": 0}},
        "reader": {"kind": "CountTable", "at": [-13, 0], "name": "Sally", "opts": dict(SALLY, stack=[4, 3], work=True)},
        "betty": {"kind": "ServiceDesk", "at": [0, 0], "name": "Betty", "opts": {"shirt": "green", "skin": "mid", "hair": "#2a211b", "glasses": True, "face": "left", "sign": "Check"}},
        "shelf": {"kind": "LetterTray", "at": [0, 0], "name": "Shelf of 64", "opts": {"letters": 0}},
        "lamp": {"kind": "FloorLamp", "at": [0, 13], "name": "Strong lamp", "tag": "over"},
        "you": {"kind": "Person", "at": [0, -13], "name": "You", "opts": {"shirt": "yellow", "skin": "light", "hair": "#5a3a24", "face": "right"}},
    },
    "links": {
        "ds": ["diary", "sally"], "sl": ["sally", "luke"], "sb": ["sally", "betty1"],
        "rb": ["reader", "betty"], "bl": ["betty", "luke"],
        "rs": ["reader", "shelf"], "hl": ["shelf", "luke"], "yc": ["you", "shelf", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: a cold flow
        {"part": 0, "title": "Sally reads the diary only when somebody listens",
         "chips": ["`flow { }` builds, and runs nothing", "A collector starts the work", "A reader for each listener"],
         "show": A, "set": {"sally": {"hold": "none"}},
         "beats": [
             {"say": "Under the roof of the house of your grandmother, you find her lost diary. Her birthday is on Sunday.",
              "mark": ["diary"], "notes": [["left", "the lost diary", "plain"]]},
             {"say": "She must get it as a clean typed book. So Sally reads it aloud, and Luke types it.",
              "mark": ["sally", "luke"], "notes": [["right", "a clean book by Sunday", "plain"]]},
             {"say": "But Sally says nothing until somebody listens. Then Luke sits down, and Sally starts on page one.",
              "mark": ["sally"], "set": {"luke": {"lines": 2}}, "move": [["ds", "req", 600], ["sl", "req", 1800]]},
             {"say": "In the code, Sally is a flow. A flow is a stream of values that come one at a time.",
              "mark": ["sally"], "notes": [["low", "Sally is a flow", "sand"]]},
             {"say": "Luke is the collector: the code that reads the flow. Does the flow do any work before a collector comes?",
              "mark": ["luke"], "set": {"luke": {"lines": 2}}, "notes": [["low", "Luke is the collector", "sand"]]},
         ]},
        {"part": 0, "title": "A flow is a description, and collect runs it",
         "chips": ["`emit` for each value", "A terminal operator starts it", "`flowOf` and `asFlow`"],
         "show": A,
         "code": {"title": "ColdFlow.kt", "lines": ["fun aisleItems(shop, aisle) = flow {", "  var cursor: String? = null", "  do {", "    val page = shop.page(aisle, cursor)", "    for (item in page.items) emit(item)", "    cursor = page.nextCursor", "  } while (cursor != null)", "}"]},
         "beats": [
             {"say": "The real demo reads an online shop. The shop lists a fruit aisle one page at a time.",
              "mark": ["diary"], "line": [3], "notes": [["left", "pages of a fruit aisle", "plain"]]},
             {"say": "Inside `flow { }`, the code calls `emit` for each value. `emit` gives one value to the collector.",
              "mark": ["sally"], "line": [0, 4], "move": [["sl", "req", 0]]},
             {"say": "A call of `aisleItems` returns only a description of the work. No request goes to the shop.",
              "mark": ["diary"], "line": [0], "notes": [["low", "built: nothing fetched", "plain"]]},
             {"say": "The work starts with a terminal operator, such as `collect` or `toList`. It is a suspend function that reads the flow to its end.",
              "mark": ["luke"], "set": {"luke": {"lines": 1}}, "move": [["ds", "req", 0], ["sl", "req", 1000]], "notes": [["right", "collect or toList", "sand"]]},
             {"say": "A flow that starts its work only for a collector is cold. `flowOf` and `asFlow` also make a cold flow from values that you have.",
              "mark": ["sally"], "notes": [["low", "a cold flow", "sand"]]},
         ]},
        {"part": 0, "title": "Each listener makes Sally read from the top",
         "chips": ["Two collectors, two runs", "`take(3)` stops early", "No warning tells you"],
         "show": A + ["betty1"], "set": {"luke": {"lines": 3}},
         "code": {"title": "Output of ColdFlow", "lines": ["first collect:", "  fetching page 0, 1, 2", "second collect:", "  fetching page 0, 1, 2", "take(3):", "  fetching page 0 of the fruit aisle", "  fetching page 1 of the fruit aisle", "  got [apples, bananas, cherries]"]},
         "beats": [
             {"say": "Betty wants a copy too, so she sits down at a second typewriter. Make a guess: what does Sally do?",
              "mark": ["betty1"]},
             {"say": "Sally goes back to the top, and reads it all again. Each collector gets its own run of the flow.",
              "mark": ["sally"], "set": {"betty1": {"lines": 3}}, "move": [["ds", "req", 0], ["sb", "req", 1200]], "notes": [["low", "two collectors, two runs", "danger"]]},
             {"say": "In the demo, each of the two collectors fetched all three pages from the shop.",
              "mark": ["diary"], "line": [0, 1, 2, 3], "notes": [["left", "3 pages, two times", "danger"]]},
             {"say": "Then `take(3)` asked for three items. It fetched only two pages, because the third item was on page one.",
              "voice": "Then take three asked for three items. It fetched only two pages, because the third item was on page one.",
              "mark": ["luke"], "line": [4, 5, 6, 7], "notes": [["right", "take(3): 2 pages", "mint"]]},
             {"say": "A cold flow shares nothing. Three collectors fetch each page three times, and nothing tells you.",
              "mark": ["sally"], "remove": ["betty1"], "notes": [["low", "no warning", "danger"]]},
             {"say": "A Reactor `Flux` in Java is cold in the same way. So you keep one typist.",
              "mark": ["luke"]},
         ]},
        # ---- part 1: emit waits
        {"part": 1, "title": "Sally says one line, then waits for Luke",
         "chips": ["`emit` is a suspend call", "No queue between them", "Backpressure for free"],
         "show": A,
         "code": {"title": "EmitWaits.kt", "lines": ["val fruit = flow {", "  for (item in listOf(\"apples\",", "      \"bananas\", \"cherries\")) {", "    emit(item)  // waits for the collector", "  }", "}", "fruit.collect { item -> delay(100) }"]},
         "beats": [
             {"say": "Sally reads one line. Then she is silent until Luke types the last word of it.",
              "mark": ["sally"], "set": {"luke": {"lines": 1}}, "move": [["sl", "req", 300], ["sl", "ping", 2000]]},
             {"say": "Nobody gave her that rule. A flow has no queue between the producer and the collector.",
              "mark": ["sally"], "notes": [["low", "no queue", "plain"]]},
             {"say": "`emit` is a suspend call. It returns only when the collector is done with the value.",
              "mark": ["sally"], "line": [3], "notes": [["low", "emit waits for the collector", "sand"]]},
             {"say": "So Luke never gets too many lines, and you write no code for it. This effect is backpressure.",
              "mark": ["luke"], "set": {"luke": {"lines": 2}}, "move": [["sl", "req", 300]], "notes": [["right", "backpressure", "sand"]]},
             {"say": "In the demo, the collector weighs each item of fruit for one hundred milliseconds.",
              "mark": ["luke"], "line": [6]},
         ]},
        {"part": 1, "title": "Each emit took as long as the collector",
         "chips": ["Each `emit`: 100 to 128 ms", "`take(2)` ends the body", "The times add up"],
         "show": A, "set": {"luke": {"lines": 2}},
         "code": {"title": "Output of EmitWaits", "lines": ["  11 ms  emit apples", " 137 ms    collected apples", " 138 ms  emit returned after 126 ms", " 138 ms  emit bananas", " 248 ms    collected bananas", "the producer made 3 of 3 items", "", "take(2): the producer made 2 of 3 items"]},
         "beats": [
             {"say": "Each `emit` took one hundred four to one hundred twenty-six milliseconds in one run.",
              "mark": ["sally"], "line": [0, 1, 2], "notes": [["low", "emit: 104 to 126 ms", "plain"]]},
             {"say": "The producer did no work in that time. It waited for the collector.",
              "mark": ["sally"], "move": [["sl", "ping", 0]], "notes": [["left", "the producer waits", "plain"]]},
             {"say": "And if Luke needs only two lines? Then Sally closes the diary, and she does not read the third line.",
              "mark": ["diary"], "set": {"diary": {"rows": 2}}, "notes": [["right", "take(2)", "plain"]]},
             {"say": "In the code, `take(2)` had its two items, so it ended the flow at the second `emit`. The producer made two of three items.",
              "voice": "In the code, take two had its two items, so it ended the flow at the second emit. The producer made two of three items.",
              "mark": ["luke"], "line": [7], "set": {"diary": {"rows": 2}}, "notes": [["right", "2 of 3 items", "mint"]]},
             {"say": "The limit is the time. The producer and the collector take turns, so their times add up.",
              "mark": ["sally", "luke"], "notes": [["low", "the times add up", "danger"]]},
         ]},
        # ---- part 2: operators
        {"part": 2, "title": "Betty checks each line between Sally and Luke",
         "chips": ["`filter` and `map`", "Intermediate or terminal", "An operator only builds"],
         "show": B,
         "code": {"title": "Kotlin", "lines": ["val bargains = aisleItems(shop, \"fruit\")", "  .filter { it.priceCents < 200 }", "  .map { \"${it.name}: ...\" }", "// no code ran up to here", "", "val firstTen =", "  bargains.take(10).toList()"]},
         "beats": [
             {"say": "Some lines of the diary are not good for the book. So Betty sits down between Sally and Luke.",
              "mark": ["betty"]},
             {"say": "Betty stops a bad line, and she writes a good line in clean words. In the code, these are two operators: `filter` and `map`.",
              "mark": ["betty"], "line": [1, 2], "notes": [["low", "filter and map", "sand"]]},
             {"say": "`filter` and `map` are intermediate operators. Each takes a flow and returns a new flow at once, and it runs no code of the flow.",
              "mark": ["betty"], "line": [3], "notes": [["left", "an intermediate step: builds", "plain"]]},
             {"say": "`toList` is the terminal operator. It starts the flow, reads it, and returns when the flow ends.",
              "mark": ["luke"], "line": [5, 6], "notes": [["right", "a terminal step: runs", "plain"]]},
         ]},
        {"part": 2, "title": "One line goes through all steps, then the next",
         "chips": ["`OperatorOrder`", "One coroutine for all steps", "Your own step"],
         "show": B,
         "code": {"title": "Output of OperatorOrder", "lines": ["emit    250", "  filter passed 250", "    map   -> 0.25 kg", "      collect 0.25 kg", "emit    -40", "emit    1200", "  filter passed 1200", "    map   -> 1.20 kg"]},
         "beats": [
             {"say": "Make a guess: does Betty check all the lines first, and then give them to Luke?",
              "mark": ["betty"]},
             {"say": "No, the first line goes through the two steps, and Luke types it. Only then does Sally read the second line.",
              "mark": ["luke"], "set": {"luke": {"lines": 1}}, "move": [["rb", "req", 0], ["bl", "back", 1500]]},
             {"say": "The demo sends three weights from a kitchen scale. The collector had the first weight before the source emitted the second.",
              "mark": ["luke"], "line": [0, 1, 2, 3], "set": {"luke": {"lines": 1}}},
             {"say": "The weight of minus forty stopped at the filter, as a bad line stops at Betty.",
              "mark": ["betty"], "line": [4], "set": {"luke": {"lines": 1}}, "move": [["rb", "kill", 0]], "notes": [["low", "-40 stops at the filter", "danger"]]},
             {"say": "Each step calls `emit` of the step below it. All the steps run in one coroutine, with no queue and no new thread.",
              "mark": ["betty"], "line": [5, 6, 7], "set": {"luke": {"lines": 2}}, "notes": [["low", "one coroutine, no queue", "sand"]]},
             {"say": "Your own step is an extension function on `Flow`. `transform` is the general form: it can emit zero, one or many values.",
              "mark": ["betty"], "set": {"luke": {"lines": 2}}, "notes": [["left", "transform: the general step", "plain"]]},
         ]},
        # ---- part 3: flowOn
        {"part": 3, "title": "Pale pages stop the whole room",
         "chips": ["A `readLine` that blocks", "`withContext` around `emit`", "`IllegalStateException`"],
         "show": B + ["lamp"], "set": {"luke": {"lines": 2}, "lamp": {"on": False}},
         "code": {"title": "FlowOnDemo, mode wrong", "lines": ["flow {", "  withContext(Dispatchers.IO) {", "    emit(parseLine(reader.readLine()!!))", "  }", "}", "IllegalStateException:", "  Flow invariant is violated"]},
         "beats": [
             {"say": "Sunday comes near, and Sally finds pages with pale ink. She looks at each page for a long time, and everybody stops with her.",
              "mark": ["reader"], "move": [["rb", "ping", 0]]},
             {"say": "In the demo, an old reader reads a delivery note, and its `readLine` blocks the thread. A call that blocks belongs on `Dispatchers.IO`.",
              "mark": ["reader"], "line": [2], "notes": [["left", "readLine blocks", "danger"]]},
             {"say": "The usual first try is `withContext` around `emit`. Sally reads in the room with the strong lamp, and calls each line through the wall.",
              "mark": ["lamp"], "line": [1, 2], "set": {"lamp": {"on": True}}},
             {"say": "It throws an `IllegalStateException`. An `emit` runs the steps below it, so the block of Luke ran in the other room.",
              "mark": ["luke"], "line": [5, 6], "set": {"lamp": {"on": True}}, "move": [["rb", "kill", 0]], "notes": [["right", "Flow invariant is violated", "danger"]]},
             {"say": "The builder checks the context of each `emit`, and that check stops this.",
              "mark": ["reader"], "line": [5, 6], "set": {"lamp": {"on": True}}},
         ]},
        {"part": 3, "title": "flowOn moves the work above it, not Luke",
         "chips": ["`.flowOn(Dispatchers.IO)`", "Context preservation", "Reactor is different"],
         "show": B + ["lamp"], "set": {"luke": {"lines": 2}, "lamp": {"on": True}},
         "code": {"title": "Output of FlowOnDemo", "lines": ["read   on DefaultDispatcher-worker-1", "parse  on DefaultDispatcher-worker-1", "format on main", "save   on main  flour: 2000", "read   on DefaultDispatcher-worker-1", "parse  on DefaultDispatcher-worker-1", "format on main", "save   on main  eggs: 12"]},
         "beats": [
             {"say": "So you draw a line on the floor: `flowOn`. The work above the line goes to the other room.",
              "mark": ["reader", "lamp"], "move": [["rb", "req", 0]], "notes": [["left", "flowOn(Dispatchers.IO)", "sand"]]},
             {"say": "The work below the line stays here. Luke never moves.",
              "mark": ["betty", "luke"], "set": {"luke": {"lines": 3}}, "move": [["bl", "back", 0]]},
             {"say": "In the demo, read and parse ran on a worker thread. Format and save stayed on `main`.",
              "mark": ["luke"], "line": [0, 1, 2, 3], "set": {"luke": {"lines": 3}}, "notes": [["right", "the collector stays on main", "mint"]]},
             {"say": "A flow runs in the context of the coroutine that collects it. This rule is context preservation.",
              "mark": ["luke"], "set": {"luke": {"lines": 3}}, "notes": [["low", "context preservation", "sand"]]},
             {"say": "No position of `flowOn` moves the collector. In Reactor, a subscriber runs on the thread that the operators above it choose.",
              "mark": ["luke"], "set": {"luke": {"lines": 3}}, "notes": [["low", "Reactor: the operators choose", "plain"]]},
         ]},
        # ---- part 4: the buffer of flowOn
        {"part": 4, "title": "A shelf of sixty-four lines sits between rooms",
         "chips": ["A second coroutine", "A channel of 64 values", "The producer runs ahead"],
         "show": C,
         "beats": [
             {"say": "Two rooms, two people at work: now it must be faster. At the door between the rooms, you put a shelf.",
              "mark": ["shelf"]},
             {"say": "`flowOn` does this too. It starts a second coroutine for the steps above it, and puts a buffer between the two coroutines.",
              "mark": ["shelf"], "notes": [["low", "two coroutines, one buffer", "sand"]]},
             {"say": "The buffer is a channel: a queue between two coroutines. Its default size is sixty-four values.",
              "mark": ["shelf"], "notes": [["low", "a channel of 64", "plain"]]},
             {"say": "Now an `emit` of Sally returns when the line is on the shelf. Sally runs ahead of Luke until the shelf is full.",
              "mark": ["reader"], "set": {"shelf": {"letters": 3}}, "move": [["rs", "req", 0], ["rs", "req", 500], ["rs", "req", 1000]]},
             {"say": "Make a guess: when Luke types his first line, at which line is Sally?",
              "mark": ["luke"], "set": {"shelf": {"letters": 3}}},
         ]},
        {"part": 4, "title": "A full shelf does not make Luke faster",
         "chips": ["`FlowOnBuffer`", "66 lines at the first save", "The same total time"],
         "show": C, "set": {"shelf": {"letters": 3}, "luke": {"lines": 1}},
         "code": {"title": "Output of FlowOnBuffer, flowOn", "lines": ["saved line   1: the reader read  66 lines", "saved line 100: the reader read 165 lines", "saved line 200: the reader read 200 lines", "200 lines saved after 2747 ms", "", "one coroutine:", "saved line   1: the reader read   1 lines", "200 lines saved after 2645 ms"]},
         "beats": [
             {"say": "Sally is at line sixty-six. One line is with Luke, sixty-four lines are on the shelf, and Sally has one more in her hand.",
              "mark": ["reader"], "line": [0], "move": [["hl", "req", 0]], "notes": [["left", "66 = 1+64+1", "mint"]]},
             {"say": "Then the shelf is full, and she waits again.",
              "mark": ["shelf"], "move": [["rs", "ping", 0]]},
             {"say": "In the demo, the collector saves each of two hundred lines in ten milliseconds. Without `flowOn`, the job took about two thousand six hundred fifty milliseconds.",
              "mark": ["luke"], "line": [5, 6, 7], "notes": [["right", "one coroutine: 2,645 ms", "plain"]]},
             {"say": "With `flowOn`, it took about two thousand seven hundred fifty milliseconds. The book takes the same time.",
              "mark": ["luke"], "line": [3], "notes": [["right", "flowOn: 2,747 ms", "danger"]]},
             {"say": "Luke is the slow side, and a buffer does not make the collector faster.",
              "mark": ["luke"], "notes": [["low", "the slow side decides", "sand"]]},
             {"say": "The buffer has a cost: Sally read sixty-five lines that Luke did not have. If Luke stops early, that work is lost.",
              "mark": ["shelf"], "notes": [["low", "65 lines can be lost", "danger"]]},
         ]},
        # ---- part 5: catch
        {"part": 5, "title": "A page tears, and you catch it",
         "chips": ["`catch` below the steps", "Emit a last value", "Exception transparency"],
         "show": C + ["you"], "set": {"shelf": {"name": "catch", "letters": 1}, "luke": {"lines": 2}},
         "code": {"title": "Output of CatchDemo", "lines": ["collect flour", "collect eggs", "catch: java.io.IOException:", "  delivery note torn", "collect ABORTED", "collect returned normally"]},
         "beats": [
             {"say": "Then Sally shouts from the other room: a page is torn after two lines.",
              "mark": ["reader"], "line": [0, 1], "move": [["rs", "kill", 0]], "notes": [["left", "torn after 2 lines", "danger"]]},
             {"say": "You stand by the shelf, and you catch the bad news before Luke gets it. In the code, you are the `catch` operator.",
              "mark": ["you"], "line": [2, 3], "move": [["yc", "ping", 0]], "notes": [["low", "you are catch", "sand"]]},
             {"say": "`catch` gets each exception from the steps above it. Its block can write a log, emit a last value, or throw again.",
              "mark": ["you"], "notes": [["low", "log, emit or throw", "plain"]]},
             {"say": "You give Luke one last line: the end is lost. In the demo, `catch` emitted aborted, and `collect` returned normally.",
              "mark": ["luke"], "line": [4, 5], "set": {"luke": {"lines": 3}}, "move": [["hl", "back", 0]], "notes": [["right", "collect returned normally", "mint"]]},
         ]},
        {"part": 5, "title": "You cannot catch what falls below you",
         "chips": ["The collector fails", "A `try` around `emit`", "Move the save into `onEach`"],
         "show": C + ["you"], "set": {"shelf": {"name": "catch", "letters": 1}, "luke": {"lines": 2}},
         "code": {"title": "CatchDemo, modes collector and try", "lines": ["collect eggs", "the caller got: IllegalStateException:", "  pantry shelf full", "", "try mode: the caller got:", "  Flow exception transparency", "  is violated"]},
         "beats": [
             {"say": "Then the paper of Luke tears. You do not catch that, because Luke works below you.",
              "mark": ["luke"], "set": {"luke": {"torn": True}}, "move": [["hl", "kill", 0, "back"]]},
             {"say": "In the demo, the save fails inside `collect`. `catch` printed no line, and the exception went to the code that called `collect`.",
              "mark": ["luke"], "line": [0, 1, 2], "set": {"luke": {"torn": True}}, "notes": [["right", "the caller gets it", "danger"]]},
             {"say": "This is exception transparency. An exception from the code below a step goes to the caller, and no step hides it.",
              "mark": ["you"], "set": {"luke": {"torn": True}}, "notes": [["low", "exception transparency", "sand"]]},
             {"say": "A `try` around `emit` in the builder also gets the exception of the collector. Then the next `emit` throws: the flow found the trick.",
              "mark": ["reader"], "line": [4, 5, 6], "set": {"luke": {"torn": True}}, "notes": [["left", "try around emit: it throws", "danger"]]},
             {"say": "If you must catch that too, Luke must work above you. Move the save into `onEach` above `catch`, and call `collect` with no block.",
              "mark": ["you"], "set": {"luke": {"lines": 3, "torn": False}}, "notes": [["low", "the save in onEach", "mint"]]},
         ]},
        # ---- part 6: onCompletion
        {"part": 6, "title": "The lamp goes off at each end",
         "chips": ["`onCompletion { cause -> }`", "Five ends, five causes", "The position decides"],
         "show": C + ["lamp"], "set": {"shelf": {"name": "Shelf", "letters": 2}, "luke": {"lines": 3}, "lamp": {"on": True}},
         "code": {"title": "Output of Endings", "lines": ["1. a normal end", "   onCompletion: cause = null", "2. the note is torn", "   cause = java.io.IOException", "4. the collector stops early, take(1)", "   cause = AbortFlowException", "5. onCompletion is below catch", "   onCompletion: cause = null"]},
         "beats": [
             {"say": "One small thing is left: who turns off the lamp? The work can end in many ways: the last page, a torn page, or an early stop.",
              "mark": ["lamp"]},
             {"say": "The lamp goes off after each of them. In the code, that is `onCompletion`: the finally of a flow.",
              "mark": ["lamp"], "set": {"lamp": {"on": False}}, "notes": [["left", "onCompletion: the finally", "sand"]]},
             {"say": "It gets the cause, and handles no exception. After a normal end, the cause is null.",
              "mark": ["lamp"], "line": [0, 1], "set": {"lamp": {"on": False}}, "notes": [["low", "normal end: null", "plain"]]},
             {"say": "After a torn page, the cause is the exception, and the caller gets the same exception.",
              "mark": ["reader"], "line": [2, 3], "set": {"lamp": {"on": False}}, "move": [["rs", "kill", 0]]},
             {"say": "After an early stop, as with `take`, the cause is a cancellation exception, and the caller gets no exception.",
              "mark": ["luke"], "line": [4, 5], "set": {"lamp": {"on": False}}, "notes": [["right", "take: a cancellation", "plain"]]},
             {"say": "Below a `catch` that handled the exception, the cause is null. So put `onCompletion` above `catch` when it must get the exception.",
              "mark": ["lamp"], "line": [6, 7], "set": {"lamp": {"on": False}}, "notes": [["low", "above catch: it sees it", "mint"]]},
         ]},
        {"part": 6, "title": "Retry starts at the top, and Sunday comes",
         "chips": ["`retry(1)`", "The collector gets flour two times", "Which flow runs two times?"],
         "show": C, "set": {"shelf": {"letters": 0}, "luke": {"lines": 3}},
         "code": {"title": "Output of Endings, block 6", "lines": ["6. retry(1): the first try fails", "   try 1 starts at the top", "   collect flour", "   try 2 starts at the top", "   collect flour", "   collect eggs"]},
         "beats": [
             {"say": "A cold flow has one more answer to an exception. `retry` collects the steps above it again.",
              "mark": ["reader"], "line": [0], "notes": [["left", "retry: start again", "plain"]]},
             {"say": "If you try again, Sally starts at the top, and Luke gets the first line two times.",
              "mark": ["luke"], "line": [1, 2, 3, 4], "move": [["rs", "req", 0], ["hl", "req", 1200]], "notes": [["right", "flour two times", "danger"]]},
             {"say": "So use `retry` only when the collector can take a value a second time.",
              "mark": ["luke"], "line": [5]},
             {"say": "On Sunday, your grandmother holds the clean book. She asks Sally to read it to her too.",
              "remove": ["reader", "shelf"], "add": ["diary", "sally"], "mark": ["diary"], "set": {"luke": {"lines": 4}}},
             {"say": "So Sally starts again on page one. In your code, look for a flow that more than one collector reads, and ask which work runs two times.",
              "mark": ["sally"], "set": {"luke": {"lines": 4}}, "move": [["ds", "req", 0]], "notes": [["low", "which flow runs two times?", "sand"]]},
         ]},
    ],
}

out = ROOT / "content/story/co-07.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
