#!/usr/bin/env python3
"""The story video of kt-01, "Inline functions: noinline, crossinline and non-local returns": writes
content/story/kt-01.json (rules: brief/STORY.md).

The plan:
- The place: your concert hall, on the evening of the big concert of your choir.
- The people: Gloria (she sings the solo: the caller), Edgar (he plays the organ: the helper behind @PublishedApi)
  and a boy in the tower (he sings the echo later: a different thread).
- The stake: at each refrain, Gloria walks to the master book at the back, and the hall hears her shoes.
- The steps of the idea: inline copies the function and the lambda into the caller (no object, no invoke, no
  unboxing; javap shows it); measure first, because the JIT compiler makes the same copy for one lambda; return in an
  inlined lambda leaves the full function, return@forEach leaves the lambda; noinline keeps one lambda as an object;
  crossinline when a different thread calls the lambda; a caller keeps its old copy; @PublishedApi internal keeps the
  copy small (the seven parts of the lesson, in order).
- The first fix that fails: copy each long refrain into each folder: a stop in her own line ends the song, a line for
  the notice board cannot be ink, and a correction in the book does not reach her folder.
- The turn: a short copy with her own line in it, one slip for the board, a promise of no stop for the boy, and the
  rest played by Edgar from his book.
- The real thing: timed and timedNotInline, the javap lines, the LambdaCostDemo table, firstJammed and countDone,
  subscribe and runInBackground with the compiler messages, a sequence diagram of execute, the FrozenCopyDemo output,
  traced and nextTraceId.
- The cost or the limit: each caller gets all the code; a caller keeps its old copy until its next build; no inline
  for a long body, a function with no lambda, a recursive function or a local function.
- The return: the refrain comes, Gloria stands still, and nobody hears a shoe. In your code, look for a long inline
  function and for a return in a forEach.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flat import seq  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


OLD = {"gloria": {"rows": ["old", "old"], "slip": True}}
COPY = {"gloria": {"rows": ["copy", "copy", "own", "copy"], "slip": False}}

EXECUTE = seq(["main", "executor", "night-shift"], [
    {"from": "main", "to": "executor", "label": "execute { task() }"},
    {"from": "executor", "to": "main", "label": "returns at once", "kind": "reply"},
    {"from": "main", "to": "main", "label": "goes on, ends"},
    {"from": "executor", "to": "night-shift", "label": "run()", "kind": "async"},
    {"from": "night-shift", "to": "night-shift", "label": "task()"},
], label="A sequence diagram: main gives the task to the executor, execute returns at once, main goes on, and later the thread night-shift runs the task.")

STORY = {
    "slug": "kt-01", "lesson": "kt-01", "section": 0,
    "title": "A copy of the refrain in each folder: what inline does",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric concert hall. Gloria stands behind a music stand in the middle. One large book lies on a table "
           "at the back, the audience is in front, and an organ, a notice board or a boy in a tower is at the side.",
    "legend": [["a walk to the book", "req"], ["a line of the song", "mine"], ["a sound", "ping"], ["a stop, or a wrong note", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]},
        "low": {"wide": [0, 196]},
    },
    "things": {
        "book": {"kind": "MasterBook", "at": [-13, 0], "name": "Master book"},
        "gloria": {"kind": "SongStand", "at": [0, 0], "name": "Gloria",
                   "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}},
        "hall": {"kind": "Crowd", "at": [0, -13], "name": "The hall", "opts": {"people": 5}},
        "edgar": {"kind": "PipeOrgan", "at": [0, 13], "name": "Edgar", "tag": "over"},
        "board": {"kind": "WallBoard", "at": [0, 13], "name": "Notice board", "tag": "over", "opts": {"rows": ["", ""]}},
        "boy": {"kind": "Visitor", "at": [0, 13], "name": "Boy in the tower", "tag": "over",
                "opts": {"shirt": "orange", "skin": "light", "hair": "#a5632f", "face": "left", "cap": "#4f8fd0"}},
        "clock": {"kind": "Stopwatch", "at": [13, 0], "name": "Your clock"},
        "choir": {"kind": "Crowd", "at": [13, 0], "name": "The choir", "opts": {"people": 4, "from": 3}},
    },
    "links": {
        "gb": ["gloria", "book"], "gh": ["gloria", "hall"], "ge": ["gloria", "edgar"],
        "gn": ["gloria", "board"], "gt": ["gloria", "boy"],
    },
    "steps": [
        # ---- part 0: the compiler copies the function and its lambda
        {"part": 0, "title": "Gloria walks to the book at each refrain",
         "chips": ["A concert tonight", "One book for all refrains", "A walk at each refrain"],
         "show": ["book", "gloria", "hall", "edgar"], "set": OLD,
         "beats": [
             B("Tonight is the big concert of your choir, and Gloria sings the solo.",
               mark=["gloria"], set={"gloria": {"sing": True}}),
             B("Each refrain is in one master book, at the back of the hall. So at each refrain, she walks there.",
               mark=["book"], set={"gloria": {"sing": False}}, move=[["gb", "req", 700]]),
             B("One line of each refrain is her own line. She brings it on a slip of paper.",
               mark=["gloria"], move=[["gb", "mine", 600]], notes=[["left", "a slip: her own line", "plain"]]),
             B("The hall hears her shoes, each time.",
               mark=["hall"], move=[["gh", "ping", 200]], notes=[["right", "a walk at each refrain", "danger"]]),
             B("Can she stay at her place, and still sing the refrain?", mark=["gloria"]),
         ]},
        {"part": 0, "title": "A call needs an object, an invoke and a box",
         "chips": ["`timedNotInline(label) { ... }`", "A lambda object for `pages`", "A `Long` that comes back"],
         "show": ["book", "gloria", "hall", "edgar"], "set": OLD,
         "code": {"title": "InlineDemo.kt", "lines": [
             "fun <T> timedNotInline(label: String,",
             "    block: () -> T): T {",
             "  val start = System.nanoTime()",
             "  try { return block() }",
             "  finally { println(\"$label took ...\") }",
             "fun inkNotInline(pages: Long): Long =",
             "  timedNotInline(\"not inline\") {",
             "    pages * 3 / 100 }"]},
         "beats": [
             B("Now the code. A print shop has a helper that runs one step of a job, and prints the time of the step.",
               mark=["book"], line=[0, 2, 4]),
             B("The step here: how much ink do the pages need? The shop counts three millilitres for one hundred pages.",
               mark=["gloria"], line=[5, 6, 7]),
             B("The text in braces is a lambda: a small function that you write in place, and pass as a value.",
               mark=["gloria"], line=[6, 7], notes=[["left", "a slip is a lambda", "sand"]]),
             B("In the story, the master book is the helper, and the slip is the lambda.",
               mark=["book", "gloria"], notes=[["left", "a slip is a lambda", "sand"], ["left", "the book is the helper", "sand"]]),
             B("One call needs an object for the lambda, because the lambda keeps a copy of `pages`.",
               "One call needs an object for the lambda, because the lambda keeps a copy of pages.",
               mark=["gloria"], line=[7]),
             B("It needs a call of `invoke` through an interface. That is the walk to the book.",
               "It needs a call of invoke through an interface. That is the walk to the book.",
               mark=["book"], line=[3], move=[["gb", "req", 300]]),
             B("And it needs an unboxing. The helper works for each type, so the number comes back as a `Long` object.",
               "And it needs an unboxing. The helper works for each type, so the number comes back as a Long object.",
               mark=["book"], line=[0, 1]),
         ]},
        {"part": 0, "title": "inline copies the refrain into her folder",
         "chips": ["`inline fun timed`", "`javap -c`: no `invokedynamic`", "Two copies of `println`"],
         "show": ["book", "gloria", "hall", "edgar"], "set": COPY, "links": {"gb": "hide"},
         "code": {"title": "javap -c InlineDemoKt", "lines": [
             "inkNotInline:",
             "  invokedynamic  invoke",
             "  invokestatic   timedNotInline",
             "  checkcast      Number",
             "inkInline:",
             "  invokestatic   System.nanoTime",
             "  lmul",
             "  ldiv"]},
         "beats": [
             B("You copy the refrain into her folder, with her own line in the middle. No walk, and no slip.",
               mark=["gloria"], notes=[["right", "inline: no object, no call", "mint"]]),
             B("In the code, you write `inline` before the function. The compiler copies its body, and the body of the lambda, into each caller.",
               "In the code, you write inline before the function. The compiler copies its body, and the body of the lambda, into each caller.",
               mark=["gloria"]),
             B("`javap` is a tool of the JDK. It shows the bytecode of a class file: the instructions for the JVM.",
               "Java P is a tool of the JDK. It shows the bytecode of a class file: the instructions for the JVM.",
               mark=["gloria"], line=[0]),
             B("In the caller with no `inline`, `invokedynamic` makes the object for the lambda. Then comes the call, and a cast to `Number`.",
               "In the caller with no inline, invoke dynamic makes the object for the lambda. Then comes the call, and a cast to Number.",
               mark=["book"], line=[1, 2, 3]),
             B("In the inline caller, the multiply and the divide of the lambda stand between the two calls of `nanoTime`.",
               "In the inline caller, the multiply and the divide of the lambda stand between the two calls of nano time.",
               mark=["gloria"], line=[4, 5, 6, 7]),
             B("You also see the price. `println` is two times in the copy, because the `finally` block has one copy for each exit.",
               "You also see the price. Print line is two times in the copy, because the finally block has one copy for each exit.",
               mark=["gloria"], notes=[["right", "inline: no object, no call", "mint"], ["left", "more code in each caller", "danger"]]),
             B("Many functions of the standard library are inline, such as `forEach`, `map`, `filter`, `let`, `apply` and `use`.",
               "Many functions of the standard library are inline, such as for each, map, filter, let, apply and use.",
               mark=["gloria"]),
             B("Java gets no copy, because `javac` cannot inline Kotlin code. For Java, the helper is an ordinary static method.",
               "Java gets no copy, because the Java compiler cannot inline Kotlin code. For Java, the helper is an ordinary static method.",
               mark=["book"]),
         ]},
        # ---- part 1: faster than what? measure it
        {"part": 1, "title": "With one slip, she learns the refrain by heart",
         "chips": ["`sumPlain` and `sumInline`", "The JIT compiler copies too", "A copy that gives no speed"],
         "show": ["book", "gloria", "hall", "edgar", "clock"], "set": OLD,
         "beats": [
             B("Is the copy always faster? You take the time with your clock.",
               mark=["clock"], set={"clock": {"value": .3}}),
             B("With one slip, all evening, Gloria soon knows the refrain by heart. She stays at her place, and you copied nothing.",
               mark=["gloria"], links={"gb": "hide"}, set={"gloria": {"slip": False, "sing": True}}),
             B("In the code, the JIT compiler makes this copy. It changes busy code into machine code while the program runs.",
               "In the code, the J I T compiler makes this copy. It changes busy code into machine code while the program runs.",
               mark=["gloria"], notes=[["left", "the JIT copies one lambda", "sand"]]),
             B("Then she gets four different slips. She mixes them up, and she walks to the book again.",
               mark=["book"], links={"gb": "solid"}, set={"gloria": {"slip": True, "sing": False}},
               move=[["gb", "req", 300], ["gb", "req", 1600]], notes=[["right", "four slips: walks again", "danger"]]),
         ]},
        {"part": 1, "title": "Four lambdas through one loop keep the objects",
         "chips": ["48 bytes: two `Long` objects", "0.7 ns with one lambda", "4.8 to 5.3 ns with four"],
         "show": ["book", "gloria", "hall", "edgar", "clock"], "set": OLD,
         "code": {"title": "Output of LambdaCostDemo, for each job", "lines": [
             "not inline, first 2,000:  48 B  132-150 ns",
             "inline, one lambda:        0 B     0.7 ns",
             "not inline, one lambda:    0 B     0.7 ns",
             "inline, four lambdas:      0 B     0.5 ns",
             "not inline, four lambdas: 48 B  4.8-5.3 ns"]},
         "beats": [
             B("The demo runs one small loop in two versions. The lambda runs one time for each job.",
               mark=["clock"]),
             B("At the start, with no `inline`, each job made forty-eight bytes of new objects. That is two `Long` objects: one in, one out.",
               "At the start, with no inline, each job made forty-eight bytes of new objects. That is two Long objects: one in, one out.",
               mark=["book"], line=[0]),
             B("Later, with one lambda, both versions needed zero point seven nanoseconds, and made zero bytes.",
               mark=["gloria"], line=[1, 2], notes=[["left", "one lambda: the same", "mint"]]),
             B("The JIT compiler saw only one lambda at this call, so it made a copy too, and the objects went away.",
               "The J I T compiler saw only one lambda at this call, so it made a copy too, and the objects went away.",
               mark=["gloria"], line=[2]),
             B("Make a guess: what occurs with four lambdas through the same loop?", mark=["clock"]),
             B("With no `inline`, the objects stayed: forty-eight bytes, and about five nanoseconds. The inline loop stayed at zero bytes.",
               "With no inline, the objects stayed: forty-eight bytes, and about five nanoseconds. The inline loop stayed at zero bytes.",
               mark=["book"], line=[3, 4], notes=[["right", "four lambdas: 48 bytes", "danger"]]),
             B("So use `inline` for a helper that many callers use with many lambdas, such as `map` or `timed`.",
               "So use inline for a helper that many callers use with many lambdas, such as map or timed.",
               mark=["gloria"]),
             B("Java has a different answer: a `LongUnaryOperator` takes a `long` and gives a `long`. With four lambdas, it made zero bytes.",
               "Java has a different answer: a long unary operator takes a long and gives a long. With four lambdas, it made zero bytes.",
               mark=["book"]),
         ]},
        # ---- part 2: a return leaves the full function
        {"part": 2, "title": "The word stop in her folder ends the song",
         "chips": ["`return` in a `forEach`", "The lambda is her own code", "A song that ends too early"],
         "show": ["book", "gloria", "hall", "edgar"], "set": COPY, "links": {"gb": "hide"},
         "beats": [
             B("Back to the copy in her folder. Gloria wants to leave out one line, so she writes there: stop.",
               mark=["gloria"], set={"gloria": {"rows": ["copy", "copy", "stop", "copy"]}}),
             B("In the rehearsal, she reads stop, and the song is at its end. Edgar looks up from his organ, and nobody sings the rest.",
               mark=["edgar"], move=[["gh", "kill", 300]], notes=[["left", "return: the full song ends", "danger"]]),
             B("On a slip, such a word ends only the slip. But this is her own folder, so her stop ends the full song.",
               mark=["gloria"]),
         ]},
        {"part": 2, "title": "return leaves the function, return@forEach the lambda",
         "chips": ["`return it` and `return@forEach`", "A non-local return", "Java: a return ends the lambda"],
         "flat": {"code": {"title": "NonLocalReturnDemo.kt", "lines": [
             "fun firstJammed(log: List<String>): String? {",
             "    log.forEach { if (it.startsWith(\"JAMMED\")) return it }",
             "    return null",
             "}",
             "fun countDone(log: List<String>): Int {",
             "    var done = 0",
             "    log.forEach {",
             "        if (!it.startsWith(\"DONE\")) return@forEach",
             "        done++",
             "    }",
             "    return done",
             "}",
             "firstJammed = JAMMED job_2 in tray 2",
             "countDone = 2"]}},
         "beats": [
             B("The printers of the shop write one line for each job: done, or jammed in a tray.", line=[0]),
             B("In `firstJammed`, the `return it` leaves the full function, with the first jammed line.",
               "In first jammed, the return it leaves the full function, with the first jammed line.", line=[1, 12]),
             B("This is a non-local return. It is possible because `forEach` is inline, so the lambda is code of `firstJammed`.",
               "This is a non-local return. It is possible because for each is inline, so the lambda is code of first jammed.",
               line=[1]),
             B("In an ordinary lambda, the compiler stops you: return is prohibited here.", line=[1]),
             B("`return@forEach` ends one call of the lambda only. It is the same as `continue` in a loop, and `countDone` gave two.",
               "Return at for each ends one call of the lambda only. It is the same as continue in a loop, and count done gave two.",
               line=[7, 13]),
             B("Java has no such return. A Java lambda is a method of its own, so `return` only ends that lambda.",
               "Java has no such return. A Java lambda is a method of its own, so return only ends that lambda.",
               line=[1]),
             B("This makes a bug for people who learned Java first. In a Kotlin `forEach`, a bare `return` leaves the full function, with no warning.",
               "This makes a bug for people who learned Java first. In a Kotlin for each, a bare return leaves the full function, with no warning.",
               line=[1]),
             B("From Kotlin two point two, `break` and `continue` also work in such a lambda.",
               "From Kotlin two point two, break and continue also work in such a lambda.", line=[6]),
         ]},
        # ---- part 3: noinline
        {"part": 3, "title": "A line for the notice board stays a slip",
         "chips": ["`noinline listener`", "This lambda stays an object", "The build stops without it"],
         "show": ["book", "gloria", "hall", "board"], "set": COPY, "links": {"gb": "hide"},
         "code": {"title": "ModifiersDemo.kt", "lines": [
             "inline fun subscribe(",
             "    log: (String) -> Unit,",
             "    noinline listener: (String) -> Unit) {",
             "  log(\"subscribing listener #...\")",
             "  listeners += listener",
             "}",
             "e: Illegal usage of inline parameter",
             "   'listener: (String) -> Unit'."]},
         "beats": [
             B("Somebody asks for her line, for the encore. You want to hang it on the notice board, and use it later.",
               mark=["board"], move=[["gn", "mine", 600]]),
             B("But her line is ink in her folder now. You cannot hang ink on a nail.",
               mark=["gloria"], notes=[["left", "ink is not a slip", "danger"]]),
             B("So this one line stays a slip, and all the other lines go into the folder.",
               mark=["board"], set={"gloria": {"slip": True}, "board": {"rows": ["", "encore"]}},
               move=[["gn", "mine", 400]], notes=[["right", "noinline: one object", "mint"]]),
             B("In the code, the app of the shop has listeners. `subscribe` calls `log` at once, and it puts `listener` into a list.",
               "In the code, the app of the shop has listeners. Subscribe calls log at once, and it puts the listener into a list.",
               mark=["board"], line=[3, 4]),
             B("Delete `noinline`, and the build stops at the line with the list: illegal usage of inline parameter.",
               "Delete noinline, and the build stops at the line with the list: illegal usage of inline parameter.",
               mark=["board"], line=[6, 7]),
             B("With `noinline`, the one parameter is an ordinary object again, and `log` is still code in the caller.",
               "With noinline, the one parameter is an ordinary object again, and log is still code in the caller.",
               mark=["gloria"], line=[1, 2]),
             B("You need it to keep the lambda in a field or a list, to pass it to a plain function, or to return it.",
               mark=["board"]),
             B("Are all lambda parameters `noinline`? Then delete `inline`, because the copy removes nothing.",
               "Are all lambda parameters noinline? Then delete inline, because the copy removes nothing.",
               mark=["gloria"]),
         ]},
        # ---- part 4: crossinline
        {"part": 4, "title": "The boy sings later, so his line has no stop",
         "chips": ["`crossinline task`", "A different thread calls it", "A return with no function"],
         "show": ["book", "gloria", "hall", "boy"], "set": COPY, "links": {"gb": "hide"},
         "code": {"title": "ModifiersDemo.kt", "lines": [
             "inline fun runInBackground(",
             "    executor: Executor,",
             "    crossinline task: () -> Unit) {",
             "  executor.execute { task() }",
             "}",
             "e: Cannot inline 'task: () -> Unit' here:",
             "   it might contain non-local returns.",
             "runInBackground(pool) { return } // e:"]},
         "beats": [
             B("One more line is for a boy in the tower. He sings the echo, some moments after the song.",
               mark=["boy"], move=[["gt", "mine", 600]]),
             B("What if his line says: stop the song? The song is over, and that stop has no song to end.",
               mark=["gloria"], move=[["gt", "kill", 600, "back"]], notes=[["left", "a stop with no song", "danger"]]),
             B("So you permit his line only with a promise: it has no stop in it.",
               mark=["boy"], notes=[["right", "crossinline: no return", "mint"]]),
             B("In the code, the shop prints flyers at night. `runInBackground` gives the task to an executor, an object that runs tasks on its own threads.",
               "In the code, the shop prints flyers at night. Run in background gives the task to an executor, an object that runs tasks on its own threads.",
               mark=["boy"], line=[0, 1, 3]),
             B("The task is called in a second lambda, the one for `execute`. Without `crossinline`, the compiler stops.",
               "The task is called in a second lambda, the one for execute. Without crossinline, the compiler stops.",
               mark=["boy"], line=[3, 5, 6]),
             B("With `crossinline`, a `return` in the task gives: return is prohibited here.",
               "With crossinline, a return in the task gives: return is prohibited here.",
               mark=["boy"], line=[2, 7]),
         ]},
        {"part": 4, "title": "execute returns before the task starts",
         "chips": ["`execute` comes back at once", "The thread `night-shift`", "Still inlined, with no object"],
         "flat": {"svg": EXECUTE},
         "beats": [
             B("Here is the order of the calls. `main` gives the task to the executor.",
               "Here is the order of the calls. Main gives the task to the executor.", n=1, hi=["p:main", "m0"]),
             B("`execute` comes back at once.", "Execute comes back at once.", n=2, hi=["m1"]),
             B("The caller goes on, and it can be at its end already.", n=3, hi=["m2"]),
             B("Later, the thread with the name night shift runs the task.", n=5, hi=["p:night-shift", "m3", "m4"]),
             B("So a `return` from the task has no function to leave. `crossinline` is the promise of the caller: no `return` in this lambda.",
               "So a return from the task has no function to leave. Crossinline is the promise of the caller: no return in this lambda.",
               n=5, hi=["m4"]),
             B("Is the lambda still inlined? Yes, the compiler made a class for this one caller, and its `run` method has the code of `main`.",
               "Is the lambda still inlined? Yes, the compiler made a class for this one caller, and its run method has the code of main.",
               n=5, hi=["p:night-shift"]),
             B("The rule: if you keep the lambda, write `noinline`. If a different place calls it, write `crossinline`.",
               "The rule: if you keep the lambda, write noinline. If a different place calls it, write crossinline.",
               n=5, hi=["m0", "m3"]),
         ]},
        # ---- part 5: a caller keeps its old copy
        {"part": 5, "title": "You correct the book, and Gloria sings the old note",
         "chips": ["A new jar with version 2", "The caller runs its old copy", "A fix that never arrives"],
         "show": ["book", "gloria", "hall", "choir"], "links": {"gb": "hide"},
         "set": {"gloria": {"rows": ["copy", "stop", "own", "copy"]}, "book": {"bad": True}},
         "code": {"title": "Output of FrozenCopyDemo", "lines": [
             "old jar:  inline: v1 flyer",
             "          not inline: v1 flyer",
             "new jar:  inline: v1 flyer",
             "          not inline: v2 flyer"]},
         "beats": [
             B("One hour before the concert, you find a wrong note in the master book.", mark=["book"]),
             B("You correct it in the book. The choir reads from the book, so the choir sings it right.",
               mark=["book", "choir"], set={"book": {"bad": False, "fix": True, "label": "v2"}},
               notes=[["right", "not inline: v2", "mint"]]),
             B("Gloria opens her folder, and sings the old note.",
               mark=["gloria"], set={"gloria": {"sing": True}}, move=[["gh", "kill", 300]],
               notes=[["left", "inline: still v1", "danger"]]),
             B("In the code, the app of the shop was built against version one of a small library. Then the library gets a new jar, version two.",
               mark=["book"], line=[0, 1], set={"gloria": {"sing": False}}),
             B("The ordinary call found the new code. The inline call ran its own copy from the day of the build.",
               mark=["gloria"], line=[2, 3]),
             B("So a correction in an inline function of a library does not reach an app, until somebody builds that app again.",
               mark=["gloria"]),
             B("The Java twin printed version two, two times, because `javac` copied nothing.",
               "The Java twin printed version two, two times, because the Java compiler copied nothing.", mark=["choir"]),
         ]},
        {"part": 5, "title": "When inline is the wrong word",
         "chips": ["Size: 200 copies of 40 lines", "Four compiler messages", "Good reasons: a lambda, reified"],
         "show": ["book", "gloria", "hall", "choir"], "links": {"gb": "hide"},
         "set": {"gloria": {"rows": ["copy", "copy", "own", "copy"]}, "book": {"fix": True, "label": "v2"}},
         "code": {"title": "The compiler, about inline", "lines": [
             "Expected performance impact from",
             "  inlining is insignificant.",
             "Inline function ... cannot be recursive.",
             "Local functions are not yet supported",
             "  in inline functions."]},
         "beats": [
             B("So you correct her folder too, with a pen. With long pages and many folders, that is a long evening.",
               mark=["gloria"]),
             B("The second price is size. A body with forty lines and two hundred callers gives two hundred copies.",
               mark=["gloria"], notes=[["left", "200 callers x 40 lines", "danger"]]),
             B("When is `inline` wrong? First, when the function has no lambda: the compiler says that the gain is insignificant.",
               "When is inline wrong? First, when the function has no lambda: the compiler says that the gain is insignificant.",
               mark=["book"], line=[0, 1]),
             B("When the function is long, when it calls itself, or when it has a local function in it.",
               mark=["book"], line=[2, 3, 4]),
             B("Good reasons are a small body with a lambda, a `return` that must leave the caller, and `reified`.",
               "Good reasons are a small body with a lambda, a return that must leave the caller, and reified.",
               mark=["gloria"], notes=[["right", "small body + a lambda", "mint"]]),
             B("A reified type parameter needs the copy, because only the caller knows the type.", mark=["gloria"]),
             B("Can the copy be shorter?", mark=["book"]),
         ]},
        # ---- part 6: a small copy, and a door to the real work
        {"part": 6, "title": "Three lines in the folder, and Edgar plays the rest",
         "chips": ["`@PublishedApi internal`", "A small copy calls a helper", "`[trace-1] start ...`"],
         "show": ["book", "gloria", "hall", "edgar"], "links": {"gb": "hide"},
         "set": {"gloria": {"rows": ["copy", "copy", "own", "copy"]}, "book": {"fix": True, "label": "v2"}},
         "code": {"title": "PublishedApiDemo.kt", "lines": [
             "inline fun <T> traced(operation: String,",
             "    block: () -> T): T {",
             "  val id = nextTraceId()",
             "  ...",
             "}",
             "@PublishedApi",
             "internal fun nextTraceId(): String =",
             "  \"trace-\" + counter.incrementAndGet()"]},
         "beats": [
             B("It can. You leave three lines in the folder: the start, her own line and the end.",
               mark=["gloria"], set={"gloria": {"rows": ["copy", "own", "nod"]}}),
             B("For the rest, she nods to Edgar. The notes are in his book, so a correction there changes no folder.",
               mark=["edgar"], move=[["ge", "req", 600]], set={"edgar": {"play": True}}, notes=[["right", "the helper: no copy", "mint"]]),
             B("In the code, an inline body goes into callers, also into the code of other modules. A module is a part that you compile alone, such as a library.",
               mark=["gloria"], line=[0, 1]),
             B("So the body can use only what those callers can use. The shop wants a trace id for each step, and `traced` needs `nextTraceId`.",
               "So the body can use only what those callers can use. The shop wants a trace id for each step, and traced needs next trace id.",
               mark=["gloria"], line=[2]),
             B("With a private helper, the compiler stops: public API inline function cannot access non-public API function.",
               mark=["edgar"], line=[6], notes=[["left", "private: does not compile", "danger"]]),
             B("`@PublishedApi internal` is the middle way. Other Kotlin modules cannot call the helper, but in the bytecode it is public, so each copy can call it.",
               "Published A P I internal is the middle way. Other Kotlin modules cannot call the helper, but in the bytecode it is public, so each copy can call it.",
               mark=["edgar"], line=[5, 6]),
             B("Kotlin printed trace one, start, weigh parcel, job seven. The Java twin called the helper itself, and got trace two.",
               mark=["edgar"], line=[7]),
             B("Because the helper is not inline, its body has no copy. You can change it, and the old callers get the change.",
               mark=["edgar"]),
         ]},
        {"part": 6, "title": "The refrain comes, and nobody hears a shoe",
         "chips": ["A short copy in each caller", "One slip, one promise", "Edgar plays the rest"],
         "show": ["book", "gloria", "hall", "edgar"], "links": {"gb": "hide"},
         "set": {"gloria": {"rows": ["copy", "own", "nod"]}, "book": {"fix": True, "label": "v2"}},
         "beats": [
             B("The concert starts. The refrain comes, Gloria stands still, and Edgar plays.",
               mark=["gloria"], set={"gloria": {"sing": True}, "edgar": {"play": True}}, move=[["ge", "req", 300]]),
             B("Nobody in the hall hears a shoe.", mark=["hall"], move=[["gh", "ping", 300]]),
             B("In your code, look for a long inline function, and move its work into a helper with published API internal.",
               mark=["gloria"], notes=[["left", "a long inline function?", "sand"]]),
             B("And look for a bare `return` in a `forEach`. It leaves the full function.",
               "And look for a bare return in a for each. It leaves the full function.",
               mark=["gloria"], notes=[["left", "a long inline function?", "sand"], ["left", "return in forEach?", "sand"]]),
         ]},
    ],
}

for st in STORY["steps"]:
    c = st.get("code")
    if c:
        assert len(c["lines"]) <= 8 and all(len(l) <= 44 for l in c["lines"]), (st["title"], [l for l in c["lines"] if len(l) > 44])
    f = (st.get("flat") or {}).get("code")
    if f:
        assert len(f["lines"]) <= 14 and all(len(l) <= 60 for l in f["lines"]), (st["title"], [l for l in f["lines"] if len(l) > 60])

out = ROOT / "content/story/kt-01.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
