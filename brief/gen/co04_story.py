#!/usr/bin/env python3
"""The story video of co-04, "Dispatchers and the coroutine context": writes content/story/co-04.json
(rules: brief/STORY.md).

The plan:
- The place: your house, on a large evening. Friends help in the kitchen: some chop at cutting boards, some wait on a
  bench near the front door for deliveries.
- The people: Emma (the cook), the helpers (the threads), and Ana (a guest whose name goes with her dish).
- The stake: one small task waits a long time with no error, one slow shop takes all places on the bench, and a
  dish loses the name of its guest.
- The steps of the idea: the four dispatchers; withContext moves one step; the thread of each dispatcher; blocking
  calls on Default; the wait of a tiny task; why IO can have 64 threads; one slow shop takes the 64; a view with
  limitedParallelism; a view over IO adds places; the measured budgets; a view over Default stays at the number of
  cores; the context and +; how a child gets its context; a ThreadLocal stays with its thread; asContextElement;
  logs and names (the six parts of the lesson, in order).
- The first fix that fails: a blocking call in a coroutine with no dispatcher; withContext(Dispatchers.IO) for all
  the calls of one slow shop.
- The turn: withContext(Dispatchers.IO) around each blocking call; a limitedParallelism view for each slow resource;
  asContextElement for a ThreadLocal.
- The real thing: WhereDoesItRun, BlockingOnDefault, BakeryBudget, BlockingBudgets and ContextElements, with their
  code and output.
- The cost or the limit: the bakery calls take longer on their own bench; a view never gets more threads than its
  parent; no keyword marks a blocking call.
- The return: the guests eat; the helpers who chop have a board, and the helpers who wait have a bench. In your code,
  look for a blocking call on Default.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOARDS = {"place": "boards", "limit": "12"}
BENCH = {"place": "bench", "limit": "64"}


def row(base, people, **kw):
    o = dict(base, people=people)
    o.update(kw)
    return o


KITCHEN = ["door", "boards", "bench", "cook"]
IDLE = {"boards": row(BOARDS, ["idle", "idle", "idle"]), "bench": row(BENCH, ["idle", "idle", "idle"])}

STORY = {
    "slug": "co-04", "lesson": "co-04", "section": 0,
    "title": "Cutting boards and a bench: which thread runs your coroutine",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric kitchen. A counter with three cutting boards and three helpers stands at the left. A bench with three helpers stands at the right. The front door is at the back, and Emma, the cook, is in front.",
    "legend": [["a piece of work", "req"], ["its result", "back"], ["a delivery", "msg"]],
    "view": {"wide": [-350, -196, 700, 386], "phone": [-170, -214, 340, 440]},
    "slots": {
        "top": {"wide": [0, -176], "phone": [0, -196]},
        "left": {"wide": [-206, -96], "phone": [0, -165]},
        "right": {"wide": [206, -96], "phone": [0, 208]},
        "bl": {"wide": [-190, 104], "phone": [0, 146]},
        "br": {"wide": [190, 104], "phone": [0, 177]},
    },
    "things": {
        "door": {"kind": "FrontDoor", "at": [-7, 7], "phone": [-5, 5], "name": "Front door", "tag": "over"},
        "boards": {"kind": "HelperRow", "at": [-7, -7], "phone": [-4, -4], "name": "Default", "opts": {"place": "boards", "limit": "12", "people": ["chop", "chop", "chop"]}},
        "view": {"kind": "HelperRow", "at": [-7, -7], "phone": [-4, -4], "name": "Bakery view", "opts": {"place": "bench", "limit": "20", "people": ["", "", ""]}},
        "bench": {"kind": "HelperRow", "at": [7, 7], "phone": [4, 4], "name": "IO", "opts": {"place": "bench", "limit": "64", "people": ["", "", ""]}},
        "parent": {"kind": "NotedDish", "at": [-7, 7], "phone": [-5, 5], "name": "Parent", "tag": "over", "opts": {"note": "soup"}},
        "dish": {"kind": "NotedDish", "at": [7, -7], "phone": [4, -4], "name": "Dish"},
        "note": {"kind": "NotedDish", "at": [7, 7], "phone": [4, 4], "name": "Dish"},
        "cook": {"kind": "Chef", "at": [7, -7], "phone": [4, -4], "name": "Emma", "opts": {"skin": "light", "hair": "#5a3a24", "face": "left"}},
    },
    "links": {
        "cpu": ["cook", "boards", {"heads": "both"}], "io": ["cook", "bench", {"heads": "both"}], "dv": ["cook", "view", {"heads": "both"}],
        "watch": ["door", "boards", {"variant": "dashed"}], "vcome": ["door", "view", {"variant": "dashed"}],
        "come": ["door", "bench", {"variant": "dashed"}], "pio": ["parent", "bench"],
        "pcpu": ["parent", "boards", {"variant": "dashed", "heads": "none"}], "dio": ["dish", "bench", {"heads": "both"}],
        "cn": ["cook", "note"],
    },
    "steps": [
        # ---- part 0: a dispatcher picks the thread
        {"part": 0, "title": "Emma cooks, and each helper has a place",
         "chips": ["Four dispatchers", "Boards for work, a bench for waits", "The wrong place for a helper"],
         "show": KITCHEN, "set": IDLE,
         "beats": [
             {"say": "It is a large evening at your house. Emma cooks, and many friends help her.",
              "mark": ["cook"], "notes": [["br", "Emma cooks", "plain"]]},
             {"say": "In the code, each helper is a thread, and the place of a helper is a dispatcher. A dispatcher chooses the thread that runs a coroutine.",
              "mark": ["boards", "bench"], "notes": [["top", "the place is a dispatcher", "sand"]]},
             {"say": "A helper who chops gets a cutting board, one for each core. That is `Dispatchers.Default`, with two threads at minimum.",
              "voice": "A helper who chops gets a cutting board, one for each core. That is dispatchers dot default, with two threads at minimum.",
              "mark": ["boards"], "set": {"boards": row(BOARDS, ["chop", "chop", "chop"])}, "notes": [["left", "Default: for calculations", "plain"]]},
             {"say": "A helper who waits for a delivery sits on the bench near the door. That is `Dispatchers.IO`, for calls that block a thread.",
              "voice": "A helper who waits for a delivery sits on the bench near the door. That is dispatchers dot I O, for calls that block a thread.",
              "mark": ["bench"], "set": {"bench": row(BENCH, ["wait", "wait", "wait"])}, "notes": [["right", "IO: for blocking calls, 64", "plain"]]},
             {"say": "`Dispatchers.Main` is the thread that draws the screen of an app. `Dispatchers.Unconfined` has no thread, and the documentation tells you not to use it.",
              "voice": "Dispatchers dot main is the thread that draws the screen of an app. Dispatchers dot unconfined has no thread, and the documentation tells you not to use it.",
              "mark": ["cook"], "notes": [["bl", "Main: the screen", "plain"], ["bl", "Unconfined: no thread", "plain"]]},
             {"say": "And `runBlocking` runs its coroutine on the thread that called it.",
              "voice": "And run blocking runs its coroutine on the thread that called it.",
              "mark": ["cook"]},
         ]},
        {"part": 0, "title": "withContext sends one step away and back",
         "chips": ["`withContext(Dispatchers.IO)`", "The caller pauses, then goes on", "The code reads from top to bottom"],
         "show": KITCHEN, "set": IDLE,
         "code": {"title": "Kotlin", "lines": ["suspend fun printCard(dish: String)", "    : ByteArray {", "  val steps = withContext(Dispatchers.IO) {", "    book.loadSteps(dish) }   // blocks", "  return withContext(Dispatchers.Default) {", "    printer.render(steps) }  // calculates", "}"]},
         "beats": [
             {"say": "Emma prints a recipe card. First, she reads the recipe from a database, with a driver that blocks.",
              "mark": ["cook"], "line": [0, 1, 2, 3]},
             {"say": "`withContext(Dispatchers.IO)` sends that read to the bench. A helper there waits for the delivery.",
              "voice": "With context, dispatchers dot I O, sends that read to the bench. A helper there waits for the delivery.",
              "mark": ["bench"], "set": {"door": {"open": True, "parcel": True}, "bench": row(BENCH, ["wait", "idle", "idle"])},
              "move": [["io", "req", 0], ["come", "msg", 1200]], "line": [2, 3], "notes": [["right", "the read: on IO", "plain"]]},
             {"say": "Then the second step is a long calculation, so it goes to a cutting board on Default.",
              "mark": ["boards"], "set": {"boards": row(BOARDS, ["chop", "idle", "idle"])}, "move": [["io", "back", 0, "back"], ["cpu", "req", 1200]], "line": [4, 5],
              "notes": [["left", "the calculation: on Default", "plain"]]},
             {"say": "`withContext` pauses the caller and runs the block on the other dispatcher. Then the caller goes on with the result.",
              "voice": "With context pauses the caller and runs the block on the other dispatcher. Then the caller goes on with the result.",
              "mark": ["cook"], "move": [["cpu", "back", 0, "back"]], "notes": [["br", "away, then back", "mint"]]},
             {"say": "The code still reads from top to bottom. And `withContext` is also a scope: it waits for the children that start in its block.",
              "voice": "The code still reads from top to bottom. And with context is also a scope: it waits for the children that start in its block.",
              "mark": ["cook"], "line": [0, 1, 2, 3, 4, 5, 6]},
         ]},
        {"part": 0, "title": "Default and IO printed the same thread",
         "chips": ["`WhereDoesItRun`", "Default and IO share threads", "`Main` throws in a lab"],
         "show": KITCHEN, "set": IDLE,
         "code": {"title": "Output of WhereDoesItRun", "lines": ["runBlocking   main @dinner#1", "Default       DefaultDispatcher-worker-1", "IO            DefaultDispatcher-worker-1", "Unconfined, before   main", "Unconfined, after    DefaultExecutor", "Main          IllegalStateException"]},
         "beats": [
             {"say": "`WhereDoesItRun` prints the thread for each dispatcher. The debug mode adds the name of the coroutine to the name of the thread.",
              "voice": "Where does it run, the demo, prints the thread for each dispatcher. The debug mode adds the name of the coroutine to the name of the thread.",
              "mark": ["cook"], "line": [0]},
             {"say": "Default and IO printed the same thread, default dispatcher worker one. In ten runs, IO printed the thread of Default six times.",
              "mark": ["boards", "bench"], "line": [1, 2], "notes": [["top", "Default and IO: one thread", "plain"]]},
             {"say": "The two dispatchers share one pool of threads. The reason comes later in this video.",
              "mark": ["boards", "bench"]},
             {"say": "Unconfined started on main. After its delay, it went on with the thread that ended the delay: the timer thread, in eight of ten runs.",
              "mark": ["cook"], "line": [3, 4], "notes": [["bl", "Unconfined: it changes thread", "danger"]]},
             {"say": "A lab program has no screen, so `Dispatchers.Main` threw an exception.",
              "voice": "A lab program has no screen, so dispatchers dot main threw an exception.",
              "mark": ["cook"], "line": [5], "notes": [["br", "Main: no screen here", "plain"]]},
         ]},
        # ---- part 1: a blocking call on Default
        {"part": 1, "title": "Helpers who wait take all the boards",
         "chips": ["`Thread.sleep(200)` on Default", "32 calls, 12 boards", "A tiny task at the end of the queue"],
         "show": KITCHEN, "set": {"bench": row(BENCH, ["", "", ""]), "boards": row(BOARDS, ["", "", ""])},
         "code": {"title": "BlockingOnDefault", "lines": ["repeat(32) { launch(Dispatchers.Default) {", "  Thread.sleep(200) } }      // wrong", "val heartbeat = async(Dispatchers.Default)", "  { System.nanoTime() }     // 1 µs", "", "repeat(32) { launch(Dispatchers.IO) {", "  Thread.sleep(200) } }      // correct"]},
         "beats": [
             {"say": "Default has one thread for each core: twelve on the test Mac.",
              "mark": ["boards"], "notes": [["left", "12 boards", "plain"]]},
             {"say": "Now thirty-two helpers wait for a delivery of two hundred milliseconds, and they take all twelve cutting boards.",
              "mark": ["boards"], "set": {"boards": row(BOARDS, ["wait", "wait", "wait"])}, "line": [0, 1], "notes": [["left", "32 calls of 200 ms", "plain"]]},
             {"say": "Each helper holds a knife and looks at the door. The kitchen is full, and nobody chops.",
              "mark": ["boards"], "move": [["watch", "msg", 300]], "notes": [["bl", "all 12 threads are blocked", "danger"]]},
             {"say": "In the code, a blocking call holds its thread, and the thread does no work.",
              "mark": ["boards"], "line": [1]},
             {"say": "Then Emma has one small task of one microsecond, the heartbeat. Make a guess: how long does it wait for a board?",
              "mark": ["cook"], "line": [2, 3], "move": [["cpu", "req", 300]]},
         ]},
        {"part": 1, "title": "The tiny task waited 389 ms for a board",
         "chips": ["Three rounds of 12", "383 to 389 ms", "On IO: 0 to 1 ms"],
         "show": KITCHEN, "set": {"bench": row(BENCH, ["", "", ""]), "boards": row(BOARDS, ["wait", "wait", "wait"])},
         "beats": [
             {"say": "The thirty-two calls ran twelve at a time, in three rounds, and took six hundred thirty-four milliseconds.",
              "mark": ["boards"], "notes": [["left", "Default: 634 ms", "plain"]]},
             {"say": "The small task was number thirty-three in the queue. It waited three hundred eighty-three to three hundred eighty-nine milliseconds.",
              "mark": ["cook"], "notes": [["br", "waited 383 to 389 ms", "danger"]]},
             {"say": "No error tells you why. The task needs no delivery, and it waits for one.",
              "mark": ["cook"], "notes": [["bl", "no error, only a wait", "danger"]]},
             {"say": "So you send the waiting helpers to the bench. The same calls go to `Dispatchers.IO`.",
              "voice": "So you send the helpers who wait to the bench. The same calls go to dispatchers dot I O.",
              "mark": ["bench"], "set": {"boards": row(BOARDS, ["", "", ""]), "bench": row(BENCH, ["wait", "wait", "wait"])}, "move": [["come", "msg", 300]]},
             {"say": "All thirty-two calls ran at the same time, in two hundred twenty-four milliseconds. The small task waited zero to one millisecond.",
              "mark": ["cook"], "move": [["cpu", "req", 0], ["cpu", "back", 900, "back"]], "notes": [["right", "IO: 224 ms", "mint"], ["br", "waited 0 to 1 ms", "mint"]]},
         ]},
        {"part": 1, "title": "A helper who only waits uses no board",
         "chips": ["64 threads on 12 cores", "One pool, two limits", "Three rules"],
         "show": KITCHEN, "set": {"boards": row(BOARDS, ["chop", "chop", "chop"]), "bench": row(BENCH, ["wait", "wait", "wait"])},
         "beats": [
             {"say": "Why are sixty-four threads on twelve cores no problem? A thread in a blocking call waits for a disk or for a different computer, so it uses no core.",
              "mark": ["bench"], "notes": [["right", "a wait uses no core", "plain"]]},
             {"say": "The limit of IO is sixty-four, or the number of cores if that number is larger.",
              "mark": ["bench"], "notes": [["top", "IO: 64 at once", "plain"]]},
             {"say": "IO and Default share one pool, and each has its own limit. A switch from Default to IO usually keeps the same thread, and the library only counts it again.",
              "mark": ["boards", "bench"], "notes": [["left", "one pool, two limits", "sand"]]},
             {"say": "Rule one: put `withContext(Dispatchers.IO)` around each blocking call, inside the class that makes the call.",
              "voice": "Rule one: put with context, dispatchers dot I O, around each blocking call, inside the class that makes the call.",
              "mark": ["bench"], "notes": [["bl", "1. blocking call: IO", "mint"]]},
             {"say": "Rule two: put a long calculation on Default. Rule three: do not put IO around a call that pauses, such as `delay`.",
              "voice": "Rule two: put a long calculation on Default. Rule three: do not put I O around a call that pauses, such as delay.",
              "mark": ["boards"], "notes": [["bl", "2. calculation: Default", "mint"], ["bl", "3. a pause: no switch", "mint"]]},
             {"say": "No keyword marks a blocking call, so the place is your decision.",
              "mark": ["cook"], "notes": [["top", "no keyword marks a blocking call", "plain"]]},
             {"say": "Java has the same problem. Its tiny task waited three hundred eighty-five to three hundred eighty-eight milliseconds.",
              "mark": ["cook"], "notes": [["br", "Java: 385 to 388 ms", "danger"]]},
         ]},
        # ---- part 2: limitedParallelism
        {"part": 2, "title": "One slow bakery fills the whole bench",
         "chips": ["100 bakery calls of 400 ms", "The 64 are for all blocking calls", "The recipe book waits 325 ms"],
         "show": KITCHEN, "set": {"boards": row(BOARDS, ["idle", "idle", "idle"]), "bench": row(BENCH, ["", "", ""])},
         "code": {"title": "Output of BakeryBudget", "lines": ["the recipe book waited 325 ms", "  for a thread of Dispatchers.IO", "bakery calls on Dispatchers.IO:", "  peak 64 at once, all 100 done after 845 ms"]},
         "beats": [
             {"say": "The limit of IO, sixty-four, is one limit for all the blocking calls of the program.",
              "mark": ["bench"], "notes": [["right", "64 for all blocking calls", "plain"]]},
             {"say": "The bakery has an old client that blocks, and the bakery has twenty phone lines. Today the bakery is slow.",
              "mark": ["door"], "set": {"door": {"open": True}}, "notes": [["top", "the bakery: 20 lines", "plain"]]},
             {"say": "One hundred bakery calls of four hundred milliseconds take all sixty-four places on the bench.",
              "mark": ["bench"], "set": {"bench": row(BENCH, ["wait", "wait", "wait"])}, "move": [["come", "msg", 300]], "line": [2, 3], "notes": [["right", "peak 64", "danger"]]},
             {"say": "Emma needs one place, to read the recipe book. She waited three hundred twenty-five to three hundred forty-six milliseconds, and she did nothing wrong.",
              "mark": ["cook"], "line": [0, 1], "notes": [["br", "waited 325 to 346 ms", "danger"]]},
         ]},
        {"part": 2, "title": "The bakery gets a bench of its own",
         "chips": ["`IO.limitedParallelism(20, \"bakery\")`", "A view owns no threads", "The bakery waits for itself"],
         "show": ["door", "view", "bench", "cook"], "set": {"view": {"place": "bench", "limit": "20", "people": ["", "", ""]}, "bench": row(BENCH, ["wait", "wait", "wait"])},
         "code": {"title": "BakeryBudget", "lines": ["val bakery = Dispatchers.IO", "  .limitedParallelism(20, \"bakery\")", "", "the recipe book waited 2 ms", "bakery calls on bakery: peak 20 at once,", "  all 100 done after 2056 ms"]},
         "beats": [
             {"say": "So you give the bakery a bench of its own, with twenty places. In the code, that is `limitedParallelism`.",
              "voice": "So you give the bakery a bench of its own, with twenty places. In the code, that is limited parallelism.",
              "mark": ["view"], "set": {"view": {"place": "bench", "limit": "20", "people": ["wait", "wait", "wait"]}, "bench": row(BENCH, ["", "", ""])},
              "move": [["vcome", "msg", 300]], "line": [0, 1], "notes": [["left", "a view of 20", "mint"]]},
             {"say": "It makes a view of a dispatcher, with a limit of its own. A view owns no threads, and you do not close it.",
              "mark": ["view"], "notes": [["top", "a view: no threads of its own", "sand"]]},
             {"say": "At most twenty bakery calls run at the same time. The others wait in the queue of the view, and they hold no thread.",
              "mark": ["view"], "line": [4]},
             {"say": "Now Emma waited zero to two milliseconds for the recipe book.",
              "mark": ["cook"], "move": [["io", "req", 0], ["io", "back", 900, "back"]], "line": [3], "notes": [["br", "waited 0 to 2 ms", "mint"]]},
             {"say": "The cost is on the side of the bakery. One hundred calls in five rounds of twenty took about two seconds.",
              "mark": ["view"], "line": [4, 5], "notes": [["bl", "bakery: 2,041 to 2,056 ms", "plain"]]},
             {"say": "That is correct for a shop with twenty phone lines. Give the view the limit of the resource: the phone lines, or the connections of a database pool.",
              "mark": ["view"], "notes": [["left", "20: the lines of the bakery", "mint"]]},
         ]},
        # ---- part 3: a view over IO adds places
        {"part": 3, "title": "A new bench adds places to the 64",
         "chips": ["A view over IO adds its limit", "64 + 100 + 60", "It protects both sides"],
         "show": ["door", "view", "bench", "cook"], "set": {"view": {"place": "bench", "limit": "20", "people": ["wait", "wait", "wait"]}, "bench": row(BENCH, ["wait", "wait", "wait"])},
         "beats": [
             {"say": "The bakery did not take places from the old bench. A view over IO adds its own limit to the sixty-four.",
              "mark": ["view"], "notes": [["left", "20 more, not 20 of the 64", "plain"]]},
             {"say": "The documentation gives an example: a view of one hundred for one database, and a view of sixty for a second database.",
              "mark": ["view", "bench"], "notes": [["top", "views of 100 and 60", "plain"]]},
             {"say": "Then the program can run sixty-four plus one hundred plus sixty blocking calls at peak.",
              "mark": ["bench"], "notes": [["right", "64 + 100 + 60 at peak", "plain"]]},
             {"say": "So a view protects in two directions. The bakery cannot take more than its twenty threads, and other work cannot take threads from the bakery.",
              "mark": ["view", "bench"], "notes": [["bl", "it protects both sides", "mint"]]},
         ]},
        {"part": 3, "title": "Four hundred calls on three kinds of bench",
         "chips": ["`BlockingBudgets`: 400 calls of 200 ms", "IO stops at 64", "A view of 400 runs them all"],
         "show": ["door", "view", "bench", "cook"], "set": {"view": {"place": "bench", "limit": "400", "people": ["", "", ""], "name": "View of 400"}, "bench": row(BENCH, ["", "", ""])},
         "code": {"title": "Output of BlockingBudgets", "lines": ["Dispatchers.IO", "                     1452 ms, peak  64", "IO.limitedParallelism(400)", "                      251 ms, peak 400", "virtual-thread executor", "                      217 ms, peak 400"]},
         "beats": [
             {"say": "`BlockingBudgets` runs four hundred blocking calls of two hundred milliseconds in three ways. Make a guess for each way.",
              "voice": "Blocking budgets runs four hundred blocking calls of two hundred milliseconds in three ways. Make a guess for each way.",
              "mark": ["cook"]},
             {"say": "IO stopped at sixty-four calls, so four hundred calls needed seven rounds: about one and a half seconds.",
              "mark": ["bench"], "set": {"bench": row(BENCH, ["wait", "wait", "wait"])}, "move": [["io", "req", 300]], "line": [0, 1], "notes": [["right", "IO: 1,447 to 1,453 ms", "plain"]]},
             {"say": "A view of four hundred over IO ran all four hundred at the same time, in two hundred forty-six to two hundred fifty-one milliseconds.",
              "mark": ["view"], "set": {"view": {"place": "bench", "limit": "400", "people": ["wait", "wait", "wait"]}, "bench": row(BENCH, ["", "", ""])},
              "move": [["dv", "req", 300]], "line": [2, 3], "notes": [["left", "view of 400: 246 to 251 ms", "mint"]]},
             {"say": "The third way uses an executor of the JDK with virtual threads. `asCoroutineDispatcher()` makes a dispatcher from it.",
              "voice": "The third way uses an executor of the JDK with virtual threads. As coroutine dispatcher makes a dispatcher from it.",
              "mark": ["cook"], "line": [4, 5], "notes": [["bl", "executor: 217 to 224 ms", "mint"]]},
             {"say": "It ran four hundred calls at the same time. Such a dispatcher is yours to close, and its close stops the executor.",
              "mark": ["cook"], "notes": [["br", "close() it yourself", "plain"]]},
         ]},
        {"part": 3, "title": "You can add a bench, but not a board",
         "chips": ["`Default.limitedParallelism(400)`", "The peak stays 12", "About seven seconds"],
         "show": KITCHEN, "set": {"boards": row(BOARDS, ["", "", ""]), "bench": row(BENCH, ["", "", ""])},
         "beats": [
             {"say": "Then you want four hundred places at the cutting boards, with a view of four hundred over Default.",
              "mark": ["boards"], "set": {"boards": row(BOARDS, ["wait", "wait", "wait"])}, "move": [["cpu", "req", 300]]},
             {"say": "The peak was twelve in each of three runs, and the four hundred calls took about seven seconds.",
              "mark": ["boards"], "notes": [["left", "peak 12", "danger"], ["bl", "400 calls: 6,976 ms", "danger"]]},
             {"say": "A view never gets more threads than its parent has. You can buy a bench, but not a core.",
              "mark": ["boards"], "notes": [["top", "a view: never more than its parent", "sand"]]},
             {"say": "And a view with a limit of one runs one task at a time. That is not the same as a lock.",
              "mark": ["boards"], "notes": [["br", "limitedParallelism(1): no lock", "plain"]]},
         ]},
        # ---- part 4: the context
        {"part": 4, "title": "A note on each dish: the context",
         "chips": ["`Dispatchers.IO + CoroutineName`", "The right side of `+` wins", "A context cannot change"],
         "show": ["parent", "boards", "bench", "dish"], "set": {"boards": row(BOARDS, ["chop", "chop", "chop"]), "bench": row(BENCH, ["wait", "wait", "wait"])},
         "code": {"title": "Kotlin", "lines": ["val ctx = Dispatchers.IO +", "  CoroutineName(\"soup\")", "val renamed = ctx + CoroutineName(\"salad\")", "renamed[CoroutineName]", "  // CoroutineName(salad): right side won", "renamed[ContinuationInterceptor]", "  // Dispatchers.IO: no change"]},
         "beats": [
             {"say": "Many dishes go from hand to hand, so Emma puts a note on each dish.",
              "mark": ["parent"], "notes": [["top", "a note on each dish", "plain"]]},
             {"say": "In the code, the note is the context: a set of elements, with one element at most for each key.",
              "mark": ["parent"], "notes": [["left", "the note is the context", "sand"]]},
             {"say": "The elements are the job, the dispatcher, the name, and a handler for exceptions.",
              "mark": ["parent"], "line": [0, 1]},
             {"say": "A plus joins two contexts. When the two have the same key, the right side wins: soup plus salad is salad.",
              "mark": ["dish"], "set": {"dish": {"note": "salad"}}, "line": [2, 3, 4], "notes": [["bl", "soup + salad = salad", "plain"]]},
             {"say": "The dispatcher had no new value, so it stayed IO.",
              "mark": ["dish"], "line": [5, 6], "notes": [["br", "dispatcher: still IO", "plain"]]},
             {"say": "A context cannot change. The plus makes a new context, and the old note still says soup.",
              "mark": ["parent"], "notes": [["left", "the old note: still soup", "plain"]]},
         ]},
        {"part": 4, "title": "A child copies the note and gets a new Job",
         "chips": ["Three steps for a new context", "Read with `[Key]`", "An element of your own"],
         "show": ["parent", "boards", "bench", "dish"], "set": {"boards": row(BOARDS, ["chop", "chop", "chop"]), "bench": row(BENCH, ["wait", "wait", "wait"])},
         "code": {"title": "Output of ContextElements", "lines": ["child: name       = CoroutineName(salad)", "child: dispatcher = Dispatchers.IO", "child: has its own Job = true", "child: Job is a child of the Job", "  of the block = true"]},
         "beats": [
             {"say": "How does a new coroutine get its context? First, it starts from the context of its scope.",
              "mark": ["parent"], "move": [["pio", "req", 300]], "notes": [["top", "1. the context of the scope", "plain"]]},
             {"say": "Second, the argument of the builder replaces the elements with the same key. Third, it gets a new `Job`, a child of the job of the scope.",
              "voice": "Second, the argument of the builder replaces the elements with the same key. Third, it gets a new job, a child of the job of the scope.",
              "mark": ["dish"], "set": {"dish": {"note": "salad", "name": "Child"}}, "move": [["dio", "req", 300]],
              "notes": [["bl", "2. the argument wins", "plain"], ["bl", "3. a new Job", "plain"]]},
             {"say": "`ContextElements` launches a salad inside a soup block on IO. The child had the name salad and the dispatcher IO.",
              "voice": "Context elements launches a salad inside a soup block on I O. The child had the name salad and the dispatcher I O.",
              "mark": ["dish"], "line": [0, 1], "set": {"dish": {"note": "salad", "name": "Child"}}, "notes": [["right", "child: Dispatchers.IO", "mint"]]},
             {"say": "It had its own job, and that job was a child of the job of the block.",
              "mark": ["dish"], "line": [2, 3, 4], "set": {"dish": {"note": "salad", "name": "Child"}}, "notes": [["br", "child: its own Job", "plain"]]},
             {"say": "In a suspend function, read an element with its key. For the dispatcher, the key is the continuation interceptor.",
              "mark": ["parent"], "notes": [["left", "ctx[CoroutineName]", "plain"]]},
             {"say": "You can also write an element of your own. The task of this lesson has one: it tells each dish which guest it is for.",
              "mark": ["dish"], "set": {"dish": {"note": "salad", "name": "Child"}}, "notes": [["top", "an element of your own", "sand"]]},
         ]},
        # ---- part 5: a ThreadLocal
        {"part": 5, "title": "The name in Emma's pocket stays with Emma",
         "chips": ["A plain `ThreadLocal`", "On Default: `null`", "No exception"],
         "show": ["door", "boards", "note", "cook"], "set": {"boards": row(BOARDS, ["idle", "idle", "idle"])},
         "code": {"title": "ContextElements.kt", "lines": ["guest.set(\"ana\")", "withContext(Dispatchers.Default) {", "  guest.get() }       // null", "withContext(Dispatchers.Default +", "    guest.asContextElement()) {", "  guest.get() }       // ana"]},
         "beats": [
             {"say": "Tonight, the soup is for Ana, a guest. Emma keeps the name Ana in her pocket.",
              "mark": ["cook"], "line": [0], "notes": [["br", "main sees: ana", "plain"]]},
             {"say": "In the code, the pocket is a `ThreadLocal`: a variable with one value for each thread. Emma is the thread main.",
              "voice": "In the code, the pocket is a thread local: a variable with one value for each thread. Emma is the thread main.",
              "mark": ["cook"], "notes": [["top", "the pocket is a ThreadLocal", "sand"]]},
             {"say": "Then the soup goes to a cutting board on Default. The helper there looks in a different pocket.",
              "mark": ["boards"], "set": {"boards": row(BOARDS, ["chop", "idle", "idle"])}, "move": [["cpu", "req", 300]], "line": [1, 2]},
             {"say": "The block read null, and no exception showed the problem.",
              "mark": ["boards"], "line": [2], "notes": [["left", "plain ThreadLocal: null", "danger"]]},
         ]},
        {"part": 5, "title": "The name goes on the note with asContextElement",
         "chips": ["`guest.asContextElement()`", "Each thread gets the value", "Logs keep the request id"],
         "show": ["door", "boards", "note", "cook"], "set": {"boards": row(BOARDS, ["chop", "idle", "idle"])},
         "beats": [
             {"say": "So Emma writes the name on the note. In the code, `asContextElement()` makes a context element from a `ThreadLocal`.",
              "voice": "So Emma writes the name on the note. In the code, as context element makes a context element from a thread local.",
              "mark": ["note"], "set": {"note": {"note": "ana"}}, "move": [["cn", "req", 300]], "notes": [["right", "asContextElement: ana", "mint"]]},
             {"say": "The library sets the value on each thread that runs the coroutine. When the coroutine leaves the thread, it puts the old value back.",
              "mark": ["boards"], "move": [["cpu", "req", 300]], "notes": [["left", "on Default: ana", "mint"]]},
             {"say": "In real programs, this shows in logs. Many logging libraries keep the id of the request in a `ThreadLocal`.",
              "voice": "In real programs, this shows in logs. Many logging libraries keep the id of the request in a thread local.",
              "mark": ["note"], "notes": [["top", "the request id in logs", "plain"]]},
             {"say": "For the library SLF four J, the element is `MDCContext`. Then each log line of the request keeps its id after a switch of the thread.",
              "voice": "For the library S L F four J, the element is M D C context. Then each log line of the request keeps its id after a switch of the thread.",
              "mark": ["note"], "notes": [["br", "MDCContext", "plain"]]},
             {"say": "Your guests eat now. The helpers who chop have a board, and the helpers who wait have a bench.",
              "remove": ["note"], "add": ["bench"], "set": {"bench": row(BENCH, ["wait", "wait", "wait"])}, "mark": ["boards", "bench"],
              "notes": [["left", "work: Default", "mint"], ["right", "wait: IO", "mint"]]},
             {"say": "In your code, look for a blocking call on Default, and for a value in a `ThreadLocal` that must go with a coroutine.",
              "voice": "In your code, look for a blocking call on Default, and for a value in a thread local that must go with a coroutine.",
              "mark": ["boards"], "notes": [["bl", "a blocking call on Default?", "sand"], ["br", "a ThreadLocal in a coroutine?", "sand"]]},
         ]},
    ],
}

out = ROOT / "content/story/co-04.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
