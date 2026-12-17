#!/usr/bin/env python3
"""The story video of co-10, "Shared state and testing coroutines": writes content/story/co-10.json
(rules: brief/STORY.md).

The plan:
- The place: your theatre, behind the curtain, on the day of the first night of your play.
- The people: Maya and Josh bring the things to the stage, the king of the play, and you, who lead the play.
- The stake: last night the king had no crown. Each count and each line of the list must be correct, and the
  rehearsal (the test) must be fast and must end.
- The steps of the idea: coroutines on Dispatchers.Default race like threads; a view with one thread is not a lock; a
  Mutex keeps the lock while its holder pauses; runTest skips each delay on a virtual clock; only a delay on the test
  dispatcher is virtual; the standard test dispatcher puts a new coroutine in a queue; backgroundScope is for a
  coroutine that never ends (the seven parts of the lesson, in order).
- The first fix that fails: @Volatile; limitedParallelism(1) as a lock (the pen is put down at the workshop); a
  Mutex around the slow lookup (correct and slow).
- The turn: an atomic for one number, a Mutex with the slow call before the lock, an injected dispatcher on the
  testScheduler, runCurrent or UnconfinedTestDispatcher, backgroundScope.
- The real thing: SharedCounter, NotAMutex, FlourList, VirtualTime, InjectedClock, TestDispatchers and
  BackgroundPoller, with their measured output, and the Java twins.
- The cost or the limit: a lock costs time for each step, a Mutex is not reentrant, Dispatchers.IO in a test is a
  real wait, a plain child with no end keeps runTest open until the real limit.
- The return: the first night, and the king has his crown. In your code, look for a read, then a wait, then a write.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAYA = {"shirt": "orange", "skin": "deep", "hair": "#1f1a17", "bun": True, "face": "right"}
JOSH = {"shirt": "blue", "skin": "light", "hair": "#a5632f", "face": "left"}
L = ["list", "maya", "josh", "pen", "shop"]

STORY = {
    "slug": "co-10", "lesson": "co-10", "section": 0,
    "title": "One pen behind the curtain: shared state and tests",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric theatre behind the curtain: a board with a count, a list, one pen, Maya and Josh, a workshop, a stage, clocks, a bell and a fog machine.",
    "legend": [["a write", "req"], ["the pen", "mine"], ["a look or a question", "ping"], ["a lost write", "kill"]],
    "view": {"wide": [-350, -190, 700, 404], "phone": [-170, -196, 340, 392]},
    "slots": {"left": {"wide": [-196, -170]}, "right": {"wide": [196, -170]}, "low": {"wide": [0, 190]}},
    "things": {
        "tally": {"kind": "Tally", "at": [0, 0], "name": "Cups", "opts": {"total": "41"}},
        "list": {"kind": "Ledger", "at": [0, 0], "name": "List", "opts": {"rows": 6}},
        "maya": {"kind": "Person", "at": [0, -13], "name": "Maya", "opts": dict(MAYA)},
        "josh": {"kind": "Person", "at": [13, 0], "name": "Josh", "opts": dict(JOSH)},
        "pen": {"kind": "Pen", "at": [-13, 0], "name": "One pen"},
        "shop": {"kind": "ServiceDesk", "at": [0, 13], "name": "Workshop", "opts": {"sign": "Ask", "shirt": "green", "skin": "mid", "hair": "#2a211b", "face": "left"}},
        "stage": {"kind": "TheatreStage", "at": [0, 0], "name": "Rehearsal"},
        "you": {"kind": "Person", "at": [0, -13], "name": "You", "opts": {"shirt": "yellow", "skin": "light", "hair": "#5a3a24", "face": "right"}},
        "clock": {"kind": "AlarmClock", "at": [13, 0], "name": "Stage clock"},
        "wall": {"kind": "AlarmClock", "at": [0, 13], "name": "Real clock", "tag": "over", "opts": {"mat": {"top": "#e6dcf6", "side": "#b79ce6"}}},
        "king": {"kind": "Person", "at": [13, 0], "name": "The king", "opts": {"shirt": "purple", "skin": "light", "hair": "#8a8f99", "face": "left"}},
        "all": {"kind": "Crowd", "at": [0, -13], "name": "All of you", "opts": {"people": 4, "face": "right"}},
        "bell": {"kind": "Bell", "at": [-13, 0], "name": "Bell", "tag": "over"},
        "fog": {"kind": "FogMachine", "at": [13, 0], "name": "Fog machine", "opts": {"on": True}},
    },
    "links": {
        "mt": ["maya", "tally"], "jt": ["josh", "tally"], "ml": ["maya", "list"], "jl": ["josh", "list"],
        "ys": ["you", "stage"], "cs": ["clock", "stage", {"variant": "dashed"}], "ws": ["wall", "stage", {"variant": "dashed"}],
        "bs": ["bell", "stage"], "ks": ["king", "stage"], "as": ["all", "stage"], "fs": ["fog", "stage"],
        "pl": ["pen", "list", {"variant": "dashed"}], "sl": ["shop", "list", {"variant": "dashed"}],
    },
    "steps": [
        # ---- part 0: a race
        {"part": 0, "title": "Maya and Josh both read 41: a lost cup",
         "chips": ["Two coroutines, one count", "`count++` is three steps", "Shared mutable state"],
         "show": ["tally", "maya", "josh"],
         "beats": [
             {"say": "Tonight is the first night of your play. Last night, the king had no crown, and you must know why.",
              "mark": ["tally"], "notes": [["left", "the king had no crown", "danger"]]},
             {"say": "Maya and Josh bring the things to the stage, and they count the cups on this board.",
              "mark": ["maya", "josh"]},
             {"say": "Both read forty-one, and both write forty-two. Two cups came, and the board counts one.",
              "mark": ["tally"], "set": {"tally": {"total": "42", "marks": 8}}, "move": [["mt", "req", 0], ["jt", "kill", 100]], "notes": [["right", "two cups, one count", "danger"]]},
             {"say": "In the code, Maya and Josh are two coroutines on `Dispatchers.Default`. That dispatcher has more than one thread, so they race as threads do.",
              "mark": ["maya", "josh"], "set": {"tally": {"total": "42", "marks": 8}}, "notes": [["low", "two coroutines, two threads", "sand"]]},
             {"say": "A variable that more than one coroutine changes is shared mutable state. `count++` is three steps: read, add and write.",
              "mark": ["tally"], "set": {"tally": {"total": "42", "marks": 8}}, "notes": [["low", "read, add, write", "plain"]]},
         ]},
        {"part": 0, "title": "A plain variable lost most of the peas",
         "chips": ["`SharedCounter`", "100 helpers, 10,000 peas each", "`@Volatile` does not help"],
         "show": ["tally", "maya", "josh"], "set": {"tally": {"total": "42", "marks": 8}},
         "code": {"title": "Output of SharedCounter", "lines": ["plain var        378,793 of 1,000,000", "@Volatile var    323,180 of 1,000,000", "AtomicLong     1,000,000 of 1,000,000", "Mutex.withLock 1,000,000 of 1,000,000", "limited(1)     1,000,000 of 1,000,000"]},
         "beats": [
             {"say": "In the real demo, each of one hundred helpers counts ten thousand peas into one pot. Make a guess: how many peas does the pot get?",
              "mark": ["tally"]},
             {"say": "The plain variable counted fewer than four hundred thousand of one million. More than six hundred thousand peas were lost.",
              "mark": ["tally"], "line": [0], "set": {"tally": {"total": "379k", "marks": 4}}, "notes": [["right", "378,793 of 1,000,000", "danger"]]},
             {"say": "`@Volatile` did not help. It makes each write visible to each thread, but the three steps stay three steps.",
              "mark": ["tally"], "line": [1], "set": {"tally": {"total": "323k", "marks": 4}}, "notes": [["right", "volatile: 323,180", "danger"]]},
             {"say": "The numbers change in each run. The three last lines counted each pea, in each run.",
              "mark": ["tally"], "line": [2, 3, 4], "set": {"tally": {"total": "1M", "marks": 10}}, "notes": [["low", "three tools: all correct", "mint"]]},
         ]},
        {"part": 0, "title": "For one number, use an atomic",
         "chips": ["`AtomicLong.incrementAndGet()`", "Atomic, Mutex or confinement", "A lock costs time"],
         "show": ["tally", "maya", "josh"], "set": {"tally": {"total": "43", "marks": 9}},
         "code": {"title": "SharedCounter.kt", "lines": ["val peas = AtomicLong()", "repeat(100) {", "  launch(Dispatchers.Default) {", "    repeat(10_000) {", "      peas.incrementAndGet() }", "  }", "}"]},
         "beats": [
             {"say": "For one number, the repair is a counter with one button. One press reads, adds and writes.",
              "mark": ["tally"], "move": [["mt", "req", 0], ["jt", "req", 800]]},
             {"say": "In the code, that is an atomic: a variable whose read, add and write are one step, such as `AtomicLong`.",
              "mark": ["tally"], "line": [0, 4], "notes": [["low", "an atomic: one step", "sand"]]},
             {"say": "The atomic took about forty milliseconds. A lock around each pea took about two hundred fifty, and a view with one thread about five hundred.",
              "mark": ["tally"], "notes": [["right", "atomic 36 to 51 ms", "mint"], ["right", "lock 215 to 260 ms", "plain"]]},
             {"say": "So choose by the form of the change. For one value use an atomic, and for some steps that belong together use a `Mutex`.",
              "mark": ["tally"], "notes": [["left", "one value: an atomic", "plain"], ["left", "some steps: a Mutex", "plain"]]},
             {"say": "Or one coroutine owns the state, and the others send it requests through a channel. That is confinement.",
              "mark": ["maya"], "notes": [["low", "confinement", "plain"]]},
             {"say": "But the crown is not a number. It is a line in a list.",
              "mark": ["tally"]},
         ]},
        # ---- part 1: limitedParallelism(1) is not a lock
        {"part": 1, "title": "Maya puts down the one pen",
         "chips": ["`limitedParallelism(1)`", "A suspension point", "The view runs the next helper"],
         "show": L,
         "code": {"title": "ShoppingList.add, start code", "lines": ["withContext(oneAtATime) {", "  val before = grams[item] ?: 0L", "  val more = units.toGrams(amount, unit)", "  // pauses: the view runs the next one", "  grams[item] = before + more", "}"]},
         "beats": [
             {"say": "So you make a rule: there is one pen, and only the person with the pen works on the list.",
              "mark": ["pen"], "notes": [["left", "one pen", "plain"]]},
             {"say": "In the code, the rule is a view with one thread: `Dispatchers.Default.limitedParallelism(1)`. It runs at most one of its coroutines at a time.",
              "voice": "In the code, the rule is a view with one thread: limited parallelism of one. It runs at most one of its coroutines at a time.",
              "mark": ["pen"], "line": [0], "notes": [["low", "the pen: limitedParallelism(1)", "sand"]]},
             {"say": "Maya takes the pen and reads the list. Then she must ask the workshop a question, so she puts the pen down.",
              "mark": ["maya"], "line": [1, 2], "set": {"pen": {"state": "out"}}, "move": [["ml", "mine", 0], ["ml", "ping", 800], ["sl", "ping", 1800]]},
             {"say": "Her question is a suspension point: a call where a coroutine can pause. A coroutine that pauses frees the thread of the view.",
              "mark": ["shop"], "line": [2, 3], "notes": [["right", "a pause frees the view", "danger"]]},
             {"say": "Josh sees a free pen. He takes it, and he reads the same old list.",
              "mark": ["josh"], "line": [3], "move": [["jl", "mine", 0], ["jl", "ping", 1000]]},
             {"say": "Then each of them writes a new page from the old one. The line of Maya with the crown is gone.",
              "mark": ["list"], "line": [4], "set": {"list": {"rows": 2}}, "move": [["ml", "kill", 0], ["jl", "req", 900]], "notes": [["right", "the crown is gone", "danger"]]},
         ]},
        {"part": 1, "title": "Nobody broke the rule, and the crown is lost",
         "chips": ["`NotAMutex`", "100 scoops, 100 g kept", "A critical section"],
         "show": L, "set": {"list": {"rows": 2}},
         "code": {"title": "Output of NotAMutex and FlourList", "lines": ["limitedParallelism(1):", "  helper 0: read the list", "  helper 1: read the list", "  helper 2: read the list", "  helper 0: write the list", "  helper 1: write the list", "  helper 2: write the list", "flour = 100 g of 10,000"]},
         "beats": [
             {"say": "The demo runs three helpers on a view with one thread. Each one reads, pauses for twenty milliseconds, and writes.",
              "mark": ["maya", "josh"], "line": [0]},
             {"say": "All three helpers read before the first one wrote. So two of the three additions are lost.",
              "mark": ["list"], "line": [1, 2, 3, 4, 5, 6], "notes": [["right", "all read, then all write", "danger"]]},
             {"say": "With one hundred scoops of one hundred grams, the list kept one scoop. Ninety-nine were lost, in each of three runs.",
              "mark": ["list"], "line": [7], "notes": [["low", "100 g of 10,000", "danger"]]},
             {"say": "The documentation of `limitedParallelism` says it plainly: it is not a mutex!",
              "mark": ["pen"], "notes": [["left", "it is not a mutex!", "sand"]]},
             {"say": "Code that needs the state for itself from its first line to its last line is a critical section. Each suspension point opens it to a different coroutine.",
              "mark": ["list"], "notes": [["low", "a critical section", "sand"]]},
         ]},
        # ---- part 2: Mutex
        {"part": 2, "title": "Maya keeps the pen, also at the workshop",
         "chips": ["`mutex.withLock { }`", "A wait with no thread", "Correct, and slow"],
         "show": L,
         "code": {"title": "Output of FlourList", "lines": ["view,  lookup in the middle", "  flour =    100 g of 10,000 in   34 ms", "Mutex, lookup in the middle", "  flour = 10,000 g of 10,000 in 2613 ms"]},
         "beats": [
             {"say": "The rule must say: keep the pen, also when you go to the workshop. In the code, that is a `Mutex`: the lock for coroutines.",
              "mark": ["pen"], "set": {"pen": {"state": "out"}}, "move": [["ml", "mine", 0]], "notes": [["left", "the pen is a Mutex", "sand"]]},
             {"say": "`withLock` takes the lock, runs the block, and frees the lock in a `finally`. The holder keeps the lock while it pauses.",
              "mark": ["maya"], "set": {"pen": {"state": "out"}}, "move": [["sl", "ping", 0]]},
             {"say": "A coroutine that waits for the lock pauses, so it holds no thread.",
              "mark": ["josh"], "set": {"pen": {"state": "out"}}, "move": [["jl", "ping", 0]], "notes": [["right", "a wait with no thread", "plain"]]},
             {"say": "Now the list is correct: ten thousand grams. But the others wait while one person stands in the workshop.",
              "mark": ["list"], "line": [2, 3], "set": {"pen": {"state": "out"}, "list": {"rows": 12}}, "notes": [["right", "correct: 10,000 g", "mint"]]},
             {"say": "With the lookup in the lock, the hundred lookups ran one after the other. It took about two thousand six hundred milliseconds.",
              "mark": ["shop"], "line": [3], "set": {"pen": {"state": "out"}, "list": {"rows": 12}}, "notes": [["low", "slow: 2,613 to 2,650 ms", "danger"]]},
         ]},
        {"part": 2, "title": "Ask first, then take the pen",
         "chips": ["The slow call before the lock", "26 to 33 ms", "Not reentrant"],
         "show": L, "set": {"list": {"rows": 12}},
         "code": {"title": "FlourList, the solution", "lines": ["suspend fun add(item, amount, unit) {", "  val more = units.toGrams(amount, unit)", "  mutex.withLock {", "    grams[item] = (grams[item] ?: 0L)", "      + more", "  }", "}", "Mutex, lookup first: 10,000 g in 26 ms"]},
         "beats": [
             {"say": "So ask first, with no pen. Then take the pen, read, write, and give it back.",
              "mark": ["shop"], "line": [1, 2, 3], "move": [["sl", "ping", 0], ["ml", "mine", 1000], ["ml", "req", 1800]]},
             {"say": "Now the hundred lookups run at the same time, and the lock is only around the read and the write. It took twenty-six to thirty-three milliseconds.",
              "mark": ["list"], "line": [7], "notes": [["right", "lookup first: 26 to 33", "mint"]]},
             {"say": "A `Mutex` is not reentrant. Do not ask for a pen that you hold: you wait for yourself, and that wait has no end.",
              "mark": ["maya"], "notes": [["left", "nested withLock: waits", "danger"]]},
             {"say": "The demo stopped that wait after five hundred milliseconds. So take the lock one time, at the top.",
              "mark": ["maya"], "notes": [["low", "take it one time", "plain"]]},
             {"say": "The lock is fair: coroutines get it in the order in which they asked. The Java twin uses a `ReentrantLock`, and a thread that waits for it blocks.",
              "voice": "The lock is fair: coroutines get it in the order in which they asked. The Java twin uses a reentrant lock, and a thread that waits for it blocks.",
              "mark": ["pen"]},
         ]},
        # ---- part 3: runTest
        {"part": 3, "title": "You turn the stage clock, and nobody waits",
         "chips": ["`runTest`", "A virtual clock", "`currentTime`"],
         "show": ["stage", "you", "clock"], "set": {"stage": {"open": True}},
         "code": {"title": "Kotlin test", "lines": ["@Test fun roastIsReady() = runTest {", "  val roast = async {", "    delay(3_000)  // skipped", "    delay(500)", "    \"roast rested\" }", "  roast.await()", "  assertThat(currentTime)", "    .isEqualTo(3_500)  }"]},
         "beats": [
             {"say": "The crown is in the list. Now you must test the play, and it is long.",
              "mark": ["stage"]},
             {"say": "In the play, the king sleeps for a night, and then he asks for his crown. You cannot wait for that.",
              "mark": ["stage"], "line": [2, 3], "notes": [["left", "a long sleep", "plain"]]},
             {"say": "So at the rehearsal, nobody waits. You turn the stage clock to the morning, and the king wakes up.",
              "mark": ["clock"], "set": {"clock": {"ringing": True}}, "move": [["cs", "req", 0]]},
             {"say": "In the code, that is `runTest`. It uses a virtual clock: a clock that jumps to the next `delay` in place of a wait.",
              "mark": ["clock"], "line": [0], "notes": [["right", "runTest: a virtual clock", "sand"]]},
             {"say": "`currentTime` is the virtual clock in milliseconds. The test compares it with an exact number, because it does not change with the load.",
              "mark": ["clock"], "line": [6, 7], "notes": [["low", "currentTime = 3,500", "mint"]]},
         ]},
        {"part": 3, "title": "The order stays, and only the waits go",
         "chips": ["`VirtualTime`", "3,500 virtual ms in 0 ms", "Move the clock by hand"],
         "show": ["stage", "you", "clock"], "set": {"stage": {"open": True}},
         "code": {"title": "Output of VirtualTime", "lines": ["virtual  1000 ms  soup simmered", "virtual  1200 ms  soup seasoned", "virtual  3000 ms  roast cooked", "virtual  3200 ms  bread baked", "virtual  3500 ms  roast rested", "round 1: 3500 virtual ms took 104 ms", "round 2: 3500 virtual ms took 0 ms"]},
         "beats": [
             {"say": "The demo cooks a dinner in two coroutines: soup, salt and bread in one, and a roast in the other.",
              "mark": ["stage"], "line": [0, 1, 2, 3, 4]},
             {"say": "The order is the order of a real dinner. Only the waits are gone.",
              "mark": ["stage"], "line": [4], "notes": [["left", "the same order", "mint"]]},
             {"say": "Three and a half virtual seconds took less than one millisecond in the second round.",
              "mark": ["clock"], "line": [5, 6], "notes": [["right", "round 2: 0 ms", "mint"]]},
             {"say": "You can also turn the clock by hand. `advanceTimeBy` runs the work that is due before a time, and `runCurrent` runs the work that is due now.",
              "mark": ["clock"], "set": {"clock": {"ringing": True}}, "move": [["cs", "req", 0]], "notes": [["low", "advanceTimeBy, runCurrent", "plain"]]},
             {"say": "`advanceUntilIdle` runs the work until the queue is empty. At its end, `runTest` waits for each child of the test.",
              "mark": ["stage"], "notes": [["low", "advanceUntilIdle", "plain"]]},
         ]},
        # ---- part 4: inject the dispatcher
        {"part": 4, "title": "The thunder follows the real clock",
         "chips": ["`Dispatchers.IO` in a test", "A real wait", "A limit that fails for nothing"],
         "show": ["stage", "you", "clock", "wall"], "set": {"stage": {"open": True}},
         "code": {"title": "Output of InjectedClock", "lines": ["Dispatchers.IO:", "  ticket for rye, virtual 0 ms,", "  real 1017 ms", "withTimeoutOrNull(5_000) and", "  Dispatchers.IO: null,", "  virtual 5000 ms, real 0 ms"]},
         "beats": [
             {"say": "Then one scene is slow again. A man in the workshop makes the thunder, and he looks at the real clock on his wall.",
              "mark": ["wall"], "move": [["ws", "req", 0]]},
             {"say": "In the code, he works on `Dispatchers.IO`. That leaves the test dispatcher, so his `delay` is a real wait.",
              "mark": ["wall"], "notes": [["right", "IO: a real wait", "danger"]]},
             {"say": "In the demo, a bakery order on `Dispatchers.IO` waited one real second, and the virtual clock stayed at zero.",
              "mark": ["wall"], "line": [0, 1, 2], "notes": [["low", "real 1,017 ms, virtual 0", "danger"]]},
             {"say": "It is worse with a limit. You turn your clock ahead, the limit is over, and his thunder did not start.",
              "mark": ["clock"], "set": {"clock": {"ringing": True}}, "move": [["cs", "kill", 0]]},
             {"say": "With a limit of five seconds, the order of one second gave null. The test fails, and nothing in the bakery is wrong.",
              "mark": ["clock"], "line": [3, 4, 5], "set": {"clock": {"ringing": True}}, "notes": [["low", "null after 5,000 virtual ms", "danger"]]},
         ]},
        {"part": 4, "title": "Give the workshop a clock when it starts",
         "chips": ["The dispatcher is a parameter", "`StandardTestDispatcher(testScheduler)`", "The real limit: 60 s"],
         "show": ["stage", "you", "clock", "wall"], "set": {"stage": {"open": True}, "wall": {"name": "His clock", "mat": {"top": "#d3ebc6", "side": "#93c07c"}}},
         "code": {"title": "InjectedClock.kt", "lines": ["class Bakery(private val io:", "    CoroutineDispatcher = Dispatchers.IO) {", "  suspend fun order(bread: String) =", "    withContext(io) { delay(1_000); ... }", "}", "val bakery = Bakery(io =", "  StandardTestDispatcher(testScheduler))"]},
         "beats": [
             {"say": "So do not build a clock into his room. Give him a clock when he starts: at the rehearsal the stage clock, and tonight the real one.",
              "mark": ["wall"], "notes": [["left", "inject the clock", "sand"]]},
             {"say": "In the code, the dispatcher is a parameter, with the real dispatcher as the default.",
              "mark": ["wall"], "line": [0, 1, 2, 3]},
             {"say": "`testScheduler` is the clock of the test. The test gives the bakery a `StandardTestDispatcher` on that clock.",
              "mark": ["clock"], "line": [5, 6], "notes": [["right", "one clock for all", "mint"]]},
             {"say": "Now the clock jumped to one thousand milliseconds, and the test took less than one millisecond.",
              "mark": ["clock"], "move": [["cs", "req", 0], ["ws", "req", 0]], "notes": [["low", "virtual 1,000, real 0 ms", "mint"]]},
             {"say": "`runTest` also has a limit of its own, on the real clock. The default is sixty seconds.",
              "mark": ["stage"], "notes": [["low", "runTest timeout: 60 s", "plain"]]},
         ]},
        # ---- part 5: test dispatchers
        {"part": 5, "title": "The bell rings before the king is ready",
         "chips": ["`launch` only queues", "Standard or unconfined", "`runCurrent()`"],
         "show": ["stage", "you", "bell", "king"], "set": {"stage": {"open": True}},
         "code": {"title": "Output of TestDispatchers", "lines": ["StandardTestDispatcher:", "  [after launch, child ran]", "UnconfinedTestDispatcher:", "  [child ran, after launch]", "a collector on the standard: []", "a collector on the unconfined: [soup]"]},
         "beats": [
             {"say": "Now everybody follows one clock. You tell the king to go to his place, and at once you ring the bell.",
              "mark": ["bell"], "set": {"bell": {"ringing": True}}, "move": [["bs", "msg", 0]]},
             {"say": "But the king is still in the line behind the stage, and he does not hear it.",
              "mark": ["king"], "move": [["bs", "kill", 0]], "notes": [["right", "the king missed it", "danger"]]},
             {"say": "With the default `StandardTestDispatcher`, `launch` only puts the coroutine in a queue. It starts when the test pauses or moves the clock.",
              "mark": ["king"], "line": [0, 1], "notes": [["low", "launch: in a queue", "sand"]]},
             {"say": "In the demo, a collector of a `SharedFlow` was still in the queue at the `emit`, so it got nothing.",
              "mark": ["king"], "line": [4], "notes": [["right", "standard: []", "danger"]]},
             {"say": "So you have two ways. Call `runCurrent` before the bell, or use an `UnconfinedTestDispatcher`, which starts the king at once.",
              "mark": ["stage"], "line": [2, 3, 5], "move": [["ks", "req", 0], ["bs", "msg", 1200]], "notes": [["right", "unconfined: [soup]", "mint"]]},
             {"say": "With more than one dispatcher in a test, give each one the same `testScheduler`. Two schedulers are two clocks.",
              "mark": ["stage"], "notes": [["low", "one testScheduler", "plain"]]},
         ]},
        # ---- part 6: backgroundScope
        {"part": 6, "title": "The fog machine never stops, so the test hangs",
         "chips": ["A coroutine with no end", "`backgroundScope`", "`UncompletedCoroutinesError`"],
         "show": ["stage", "all", "fog"], "set": {"stage": {"open": True}},
         "code": {"title": "Output of BackgroundPoller", "lines": ["backgroundScope: 5 polls after", "  advanceTimeBy(5_500)", "backgroundScope: runTest returned", "  after 72 real ms", "test body: UncompletedCoroutinesError", "  after 2045 real ms,", "  and 9,638,338 polls"]},
         "beats": [
             {"say": "The last word is said, and all of you stand and wait. The fog machine still runs, and it has no end.",
              "mark": ["fog"], "move": [["fs", "ping", 0]]},
             {"say": "In the code, the fog is a loop that polls each second, or a collector of a `StateFlow`. `runTest` waits for each child of the test.",
              "mark": ["fog"], "notes": [["left", "a loop with no end", "plain"]]},
             {"say": "As a plain child, the loop ran more than nine million times, until the real limit of two seconds.",
              "mark": ["fog"], "line": [4, 5, 6], "notes": [["right", "9,638,338 polls", "danger"]]},
             {"say": "The test failed with `UncompletedCoroutinesError`. With the default limit, it takes sixty seconds.",
              "mark": ["all"], "line": [4], "notes": [["right", "UncompletedCoroutinesError", "danger"]]},
             {"say": "So the fog goes on a different list: `backgroundScope`. When the test body ends, `runTest` cancels each coroutine of that scope.",
              "mark": ["fog"], "line": [0, 1, 2, 3], "set": {"fog": {"on": False}}, "notes": [["low", "backgroundScope: 72 ms", "mint"]]},
         ]},
        {"part": 6, "title": "The curtain opens, and the king has his crown",
         "chips": ["`advanceTimeBy` moves the background", "Read, wait, write", "Look for the gap"],
         "show": ["stage", "all", "fog"], "set": {"stage": {"open": True}, "fog": {"on": False}},
         "beats": [
             {"say": "`advanceTimeBy` also moves the work of `backgroundScope`: five polls in five and a half virtual seconds.",
              "mark": ["fog"], "notes": [["left", "5 polls in 5,500 ms", "plain"]]},
             {"say": "But `advanceUntilIdle` does not wait for that work, so the clock stayed at five and a half seconds.",
              "mark": ["stage"]},
             {"say": "Then it is evening, and the house is full. The curtain opens, and the king has his crown.",
              "remove": ["fog"], "add": ["king"], "mark": ["stage"], "set": {"stage": {"open": True, "crown": True}}, "move": [["ks", "req", 0]]},
             {"say": "In your code, look for a read, then a wait, and then a write. And in your tests, look for a dispatcher that the test cannot see.",
              "mark": ["stage"], "set": {"stage": {"open": True, "crown": True}}, "notes": [["low", "read, wait, write?", "sand"]]},
         ]},
    ],
}

out = ROOT / "content/story/co-10.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
