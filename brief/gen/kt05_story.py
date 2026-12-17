#!/usr/bin/env python3
"""The story video of kt-05, "Contracts and context parameters": writes content/story/kt-05.json (rules: brief/STORY.md).

The plan:
- The place: your balloon field at sunrise. The guests want to fly before the wind comes.
- The people: Lester (he checks the gas bottles: the function with the check), Wanda (the pilot: the compiler, she
  sees only the outside of a bottle) and the guests.
- The stake: Lester looked at the bottle, and Wanda does not know it; one tired morning, a stamp on a bottle that
  nobody looked at sends the balloon down in a field of cabbages.
- The steps of the idea: the compiler does not look into your check (smart cast, returns() implies); callsInPlace
  lets a val get its value in a block; nobody checks the contract (a checkcast fails in the caller); context
  parameters: the compiler passes them; the search goes by type (the nearest, or an error); where a context parameter
  is right (a ThreadLocal on a new thread) (the six parts of the lesson, in order).
- The first fix that fails: Wanda opens each bottle again; then a stamp with no look.
- The turn: the stamp has the same words as the check; the logbook of the shift goes along with each call.
- The real thing: requirePaperPlain and requirePaper with the compiler message, step() with EXACTLY_ONCE and the table
  of the kinds, lyingIsPrinted with its ClassCastException and the checkcast, check and takeIn with context(...), the
  javap signature, ScopeDemo and its output, ShiftNameDemo and its output, the table of the Kotlin versions.
- The cost or the limit: contracts are experimental and nobody checks them; two context values of one type at one
  level stop the build; a String as a context fits any text; no context parameter on a constructor or a class; a new
  context parameter breaks each compiled caller.
- The return: the sun comes up again, the stamp is true, and the balloon flies. In your code, look for a function that
  checks a value and tells nobody, and for a value that each function only passes on.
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


FIELD = ["lester", "gas", "guests", "balloon", "wanda"]

STORY = {
    "slug": "kt-05", "lesson": "kt-05", "section": 0,
    "title": "A stamp on the bottle: contracts, and a logbook that goes along",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric field with a hot-air balloon. A gas bottle with a gauge stands in the middle. Lester checks the "
           "bottle, Wanda the pilot waits for it, and guests stand in front. Later, a logbook lies on a small table.",
    "legend": [["a bottle on its way", "req"], ["a look", "ping"], ["a line for the logbook", "mine"], ["a bottle with no check", "kill"]],
    "view": {"wide": [-350, -246, 700, 464], "phone": [-170, -240, 340, 462]},
    "slots": {
        "left": {"wide": [-196, -226]}, "right": {"wide": [196, -226]},
        "low": {"wide": [0, 196]},
    },
    "things": {
        "lester": {"kind": "Person", "at": [-13, 0], "name": "Lester",
                   "opts": {"shirt": "orange", "skin": "light", "hair": "#8d8d93", "glasses": True, "face": "right"}},
        "gas": {"kind": "GasBottle", "at": [0, 0], "name": "Gas bottle"},
        "guests": {"kind": "Crowd", "at": [0, -13], "name": "Guests", "opts": {"people": 4, "from": 2}},
        "balloon": {"kind": "Balloon", "at": [0, 13], "name": "Balloon"},
        "wanda": {"kind": "Person", "at": [13, 0], "name": "Wanda",
                  "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}},
        "log": {"kind": "LogBook", "at": [0, 0], "name": "Logbook", "opts": {"label": "early"}},
        "front": {"kind": "LogBook", "at": [0, 0], "name": "Front book", "opts": {"label": "front"}},
        "back": {"kind": "LogBook", "at": [0, 13], "name": "Back book", "tag": "over",
                 "opts": {"label": "back", "color": "#e0762f", "lines": 0}},
        "field": {"kind": "Balloon", "at": [0, 13], "name": "Second field", "opts": {"color": "#4f8fd0"}},
    },
    "links": {
        "lg": ["lester", "gas"], "gw": ["gas", "wanda"], "ll": ["lester", "log"], "lw": ["wanda", "log"],
        "lf": ["lester", "front"], "fb": ["log", "field"],
    },
    "steps": [
        # ---- part 0: the compiler does not look into your check
        {"part": 0, "title": "Lester looked at the bottle, and Wanda does not know",
         "chips": ["A bottle that can be empty", "A check inside a function", "The check again, and again"],
         "show": FIELD, "set": {"gas": {"dark": True}},
         "beats": [
             B("It is sunrise on your balloon field. The guests want to fly before the wind comes.",
               mark=["guests", "balloon"]),
             B("Wanda, the pilot, must not fly with an empty bottle. Is gas in this one?",
               mark=["wanda", "gas"]),
             B("Lester looks at the gauge, and he closes the cap. Then he gives the bottle to Wanda.",
               mark=["lester"], move=[["lg", "ping", 300], ["gw", "req", 1500]]),
             B("Wanda cannot see what Lester saw. So she opens the bottle again, and the sun climbs.",
               mark=["wanda"], move=[["gw", "ping", 300, "back"]], notes=[["right", "the check again", "danger"]]),
         ]},
        {"part": 0, "title": "The compiler forgets your check at the next line",
         "chips": ["`requirePaperPlain(paper)`", "A smart cast only for a visible check", "`String?` after the call"],
         "show": FIELD, "set": {"gas": {"dark": True}},
         "code": {"title": "ContractsDemo.kt, and the build", "lines": [
             "fun requirePaperPlain(paper: String?) {",
             "  if (paper == null)",
             "    throw IllegalArgumentException(...)",
             "}",
             "requirePaperPlain(paper)",
             "println(paper.uppercase())",
             "e: Only safe (?.) or non-null asserted",
             "   (!!.) calls are allowed ..."]},
         "beats": [
             B("In the code, some printers of a print shop report their paper size, and some do not. So the lookup gives a `String?`: a text, or null.",
               "In the code, some printers of a print shop report their paper size, and some do not. So the lookup gives a nullable String: a text, or null.",
               mark=["gas"], notes=[["left", "the bottle: a String?", "sand"]]),
             B("You write a function that throws for null, and you call it before you use the paper.",
               mark=["lester"], line=[0, 1, 2, 4]),
             B("The next line does not compile: only safe or non-null asserted calls are allowed.",
               mark=["wanda"], line=[5, 6, 7], notes=[["left", "the bottle: a String?", "sand"], ["left", "the next line: an error", "danger"]]),
             B("With the same `if` in the caller, it works. After the check, `paper` has the type `String` for the compiler.",
               "With the same if in the caller, it works. After the check, paper has the type String for the compiler.",
               mark=["wanda"], line=[1]),
             B("This is a smart cast: a narrower type after a check, with no cast in your code.",
               mark=["wanda"], notes=[["right", "a smart cast", "sand"]]),
             B("But the compiler does not read the body of a function that you call. Wanda is the compiler: she sees only the outside of the bottle.",
               mark=["wanda"], line=[4]),
             B("That is good. Otherwise, a change in one body can stop the build of a different module.",
               mark=["wanda"]),
         ]},
        {"part": 0, "title": "A stamp on the outside: the contract",
         "chips": ["`contract { returns() implies }`", "A promise on the outside", "`@OptIn` for an experimental API"],
         "show": FIELD, "set": {"gas": {"dark": False, "stamp": True}},
         "code": {"title": "ContractsDemo.kt, and its output", "lines": [
             "@OptIn(ExperimentalContracts::class)",
             "fun requirePaper(paper: String?) {",
             "  contract {",
             "    returns() implies (paper != null)",
             "  }",
             "  if (paper == null) throw ...",
             "}",
             "paper = A4"]},
         "beats": [
             B("So Lester gets a stamp, and he stamps the bottle after his look. Wanda reads the stamp on the outside, and goes on.",
               mark=["gas"], move=[["gw", "req", 400]], notes=[["right", "the stamp: a contract", "mint"]]),
             B("In the code, the stamp is a contract: a promise on the outside of the function. You write it as the first statement.",
               mark=["gas"], line=[2, 3, 4]),
             B("Returns implies paper not null says: if this function returns, `paper` is not null.",
               "Returns implies paper not null says: if this function returns, paper is not null.",
               mark=["gas"], line=[3]),
             B("Now the next line compiles, and the demo prints paper equals A four. The function `require` of the standard library has such a contract.",
               "Now the next line compiles, and the demo prints paper equals A four. The function require of the standard library has such a contract.",
               mark=["wanda"], line=[7]),
             B("There is also returns true implies, for a function that answers yes or no.", mark=["gas"]),
             B("Contracts are experimental in Kotlin two point four. Without the opt-in line, the build stops: this declaration needs opt-in.",
               mark=["lester"], line=[0]),
             B("Can a stamp also promise what a function does with a block, and how many times?", mark=["lester"]),
         ]},
        # ---- part 1: a block that runs one time
        {"part": 1, "title": "Light the fire one time, not zero or two",
         "chips": ["`callsInPlace(block, EXACTLY_ONCE)`", "The block runs here, now", "A `val` with no value"],
         "show": FIELD, "set": {"gas": {"stamp": True}},
         "code": {"title": "InPlaceDemo.kt, and its output", "lines": [
             "inline fun step(name: String,",
             "    block: () -> Unit) {",
             "  contract { callsInPlace(block,",
             "    InvocationKind.EXACTLY_ONCE) }",
             "  println(\"step: $name\"); block() }",
             "val sheets: Int; step(\"count the sheets\")",
             "  { sheets = 250 * 2 }",
             "sheets = 500"]},
         "beats": [
             B("It can. Wanda must light the fire, and the order card says: one time, now, in this place.",
               mark=["wanda"], set={"balloon": {"fire": True}}),
             B("Zero times, and the balloon stays on the grass. Two times, and the guests smell it.",
               mark=["balloon"], set={"balloon": {"fire": False, "flat": True}}, notes=[["left", "zero or two: no good", "danger"]]),
             B("In the code, the shop counts the sheets of a job in a step. The result goes into a `val` outside the block.",
               "In the code, the shop counts the sheets of a job in a step. The result goes into a val outside the block.",
               mark=["gas"], line=[5, 6]),
             B("Delete the contract, and the compiler says: val cannot be reassigned, and variable sheets must be initialized.",
               mark=["wanda"], line=[5]),
             B("It does not know how many times `step` runs the block. The word `inline` does not help here.",
               "It does not know how many times step runs the block. The word inline does not help here.",
               mark=["wanda"], line=[0]),
             B("Calls in place says two things. The block runs during this call, and the second argument says how many times.",
               mark=["gas"], line=[2, 3], set={"balloon": {"fire": True, "flat": False}}),
             B("With exactly once, the code compiles, and it prints sheets equals five hundred.",
               mark=["balloon"], line=[7], notes=[["right", "EXACTLY_ONCE: 500", "mint"]]),
         ]},
        {"part": 1, "title": "Four kinds of invocation, four answers",
         "chips": ["`EXACTLY_ONCE`, `AT_MOST_ONCE` ...", "`run`, `let`, `apply` use it", "Choose what is true"],
         "flat": {"code": {"title": "The kinds, compiled with Kotlin 2.4.21", "lines": [
             "Kind            The block runs     val in it   read after",
             "EXACTLY_ONCE    one time           yes         yes",
             "AT_MOST_ONCE    zero or one time   yes         no",
             "AT_LEAST_ONCE   one time or more   no, a var   yes",
             "UNKNOWN         any number         no, a var   no",
             "",
             "val x: Int; run { x = 5 }  // compiles: run has a contract",
             "",
             "// leave the contract, delete block():",
             "warning: Wrong invocation kind 'EXACTLY_ONCE' ...",
             "sheets = 0"]}},
         "beats": [
             B("There are four kinds. With exactly once, the block can give a value to a `val`, and you can read it after the block.",
               "There are four kinds. With exactly once, the block can give a value to a val, and you can read it after the block.",
               line=[0, 1]),
             B("At most once permits the `val`, but you cannot read it after the block, because the block can be skipped.",
               "At most once permits the val, but you cannot read it after the block, because the block can be skipped.",
               line=[2]),
             B("At least once and unknown permit only a `var`. Two runs are one run too many for a `val`.",
               "At least once and unknown permit only a var. Two runs are one run too many for a val.", line=[3, 4]),
             B("You use this each day. `run`, `let`, `apply` and `synchronized` have such a contract.",
               "You use this each day. Run, let, apply and synchronized have such a contract.", line=[6]),
             B("Choose the kind that is true for each path of your function. For a message that you build only for an error, it is at most once.",
               line=[2]),
             B("And if the kind is false? Delete the call of the block, and keep the contract: the compiler only warns, and the program runs.",
               line=[8, 9]),
             B("The demo printed sheets equals zero. In a test, a `val` of the type `String` was null.",
               "The demo printed sheets equals zero. In a test, a val of the type String was null.",
               line=[10]),
             B("All of this is good, as long as Lester is awake.",
               line=[10]),
         ]},
        # ---- part 2: nobody checks the contract
        {"part": 2, "title": "Lester stamps a bottle, and he did not look",
         "chips": ["`returns(true) implies ...`", "The compiler trusts the stamp", "A cast that fails far away"],
         "show": FIELD, "set": {"gas": {"full": False}},
         "beats": [
             B("One morning, Lester had no coffee. He stamps all the bottles, and he looks at none.",
               mark=["lester"], set={"gas": {"stamp": True}}),
             B("Wanda reads the stamp, and takes the bottle. Over the trees, the fire goes out.",
               mark=["wanda"], move=[["gw", "kill", 300]], set={"balloon": {"fly": True}}),
             B("She comes down in a field of cabbages, and she is not hurt. But the mistake was on your field, and not there.",
               mark=["balloon"], set={"balloon": {"fly": False, "flat": True}}, notes=[["right", "the error: far away", "danger"]]),
         ]},
        {"part": 2, "title": "The compiler writes a cast that you never see",
         "chips": ["`lyingIsPrinted()`", "A `checkcast` in the caller", "Data in the metadata only"],
         "show": FIELD, "set": {"gas": {"full": False, "stamp": True}, "balloon": {"flat": True}},
         "code": {"title": "LyingContractDemo.kt, and its output", "lines": [
             "fun JobEvent.lyingIsPrinted(): Boolean {",
             "  contract { returns(true) implies",
             "    (this@lyingIsPrinted is Printed) }",
             "  return true",
             "}",
             "if (jammed.lyingIsPrinted())",
             "  println(jammed.pages)  // no cast here",
             "ClassCastException: ...Jammed ...Printed"]},
         "beats": [
             B("In the code, an event of the shop is `Printed`, with pages, or `Jammed`, with a printer. This function promises: true means `Printed`.",
               "In the code, an event of the shop is Printed, with pages, or Jammed, with a printer. This function promises: true means Printed.",
               mark=["gas"], line=[0, 1, 2]),
             B("But it says true to all events. It compiles, with no warning.",
               mark=["lester"], line=[3]),
             B("The caller reads the pages of a jammed event, with no cast in its code. Then the demo printed a class cast exception.",
               mark=["wanda"], line=[5, 6, 7], notes=[["left", "ClassCastException", "danger"]]),
             B("Where is the cast? In the instructions of the caller, after the call, `javap` shows a `checkcast` to `Printed`.",
               "Where is the cast? In the instructions of the caller, after the call, java P shows a check cast to Printed.",
               mark=["wanda"], line=[6]),
             B("The compiler wrote that cast for the smart cast. The contract is only data for the Kotlin compiler, in the metadata of the class file.",
               mark=["gas"], notes=[["right", "no instruction checks it", "plain"]]),
             B("The design document says the same: the programmer is responsible for a correct contract.", mark=["lester"]),
             B("So write the condition one time in the contract, and one time in the body, in the same words. Read the warnings of the build.",
               mark=["lester"], line=[1, 2, 3]),
             B("If a plain result is sufficient, use it. A function that returns the `String` needs no contract.",
               "If a plain result is sufficient, use it. A function that returns the String needs no contract.",
               mark=["lester"]),
         ]},
        # ---- part 3: context parameters
        {"part": 3, "title": "The logbook goes along, and nobody hands it on",
         "chips": ["`context(logbook: Logbook, shift: Shift)`", "The compiler passes the values", "A call with no logbook"],
         "show": ["lester", "log", "guests", "balloon", "wanda"], "set": {"log": {"lines": 1}},
         "code": {"title": "ContextParamsDemo.kt", "lines": [
             "context(logbook: Logbook, shift: Shift)",
             "fun Job.check(printer: String): Boolean {",
             "  logbook.write(\"[${shift.name}] ...\")",
             "  return copies <= 1_000 }",
             "context(logbook: Logbook, shift: Shift)",
             "fun takeIn(job: Job, printer: String) =",
             "  if (job.check(printer)) \"ACCEPTED\" ...",
             "context(console, Shift(\"early\")) { ... }"]},
         "beats": [
             B("From then on, you want each check in a book. Each line has the name of the shift.",
               mark=["log"]),
             B("At first, Lester gives the book to Wanda, and Wanda gives it to the next one. Each one carries it, also with no line to write.",
               mark=["log"], move=[["ll", "req", 300], ["lw", "req", 1500, "back"]], notes=[["left", "each one carries it", "danger"]]),
             B("So the book gets one place for the shift. Who needs it takes it from there.",
               mark=["log"], set={"log": {"lines": 3}}, move=[["ll", "mine", 300], ["lw", "mine", 1300]]),
             B("In the code, this is a context parameter. In `context`, you give each value a name and a type.",
               "In the code, this is a context parameter. In the context list, you give each value a name and a type.",
               mark=["log"], line=[0], notes=[["right", "a context parameter", "sand"]]),
             B("In the function, you use the name: `logbook.write`. The function `takeIn` calls `check`, and passes nothing by hand.",
               "In the function, you use the name: logbook dot write. The function take in calls check, and passes nothing by hand.",
               mark=["log"], line=[2, 6]),
             B("At a call, the compiler looks for a value of this type around the call. A `context` block of the standard library gives it one.",
               "At a call, the compiler looks for a value of this type around the call. A context block of the standard library gives it one.",
               mark=["log"], line=[7]),
             B("The flyer of two hundred fifty copies was accepted. Five thousand posters were refused.",
               mark=["wanda"], line=[3]),
         ]},
        {"part": 3, "title": "For the JVM, a context is a first parameter",
         "chips": ["`javap`: `check(Logbook, Shift, Job, String)`", "Three places for a value", "`No context argument`"],
         "show": ["lester", "log", "guests", "balloon", "wanda"], "set": {"log": {"lines": 3}},
         "code": {"title": "javap, and the build", "lines": [
             "boolean check(Logbook, Shift, Job, String)",
             "",
             "takeIn(Job(\"menu.pdf\", 40), \"laser-1\")",
             "e: No context argument for",
             "   'logbook: Logbook' found.",
             "",
             "context(_: Logbook)",
             "fun remark(...) = contextOf<Logbook>()..."]},
         "beats": [
             B("What does the JVM see? The context parameters are the first parameters, then the receiver `Job`, and then the rest.",
               "What does the JVM see? The context parameters are the first parameters, then the receiver Job, and then the rest.",
               mark=["log"], line=[0], notes=[["right", "JVM: first parameters", "plain"]]),
             B("So Java can call the function, and it passes all four values by hand.", mark=["wanda"], line=[0]),
             B("The compiler finds a value in three places: the context parameters of the function around the call, a `context` block, or a receiver of `with`.",
               "The compiler finds a value in three places: the context parameters of the function around the call, a context block, or a receiver of with.",
               mark=["log"]),
             B("Without a book, the work does not start. The build stops: no context argument for logbook found.",
               mark=["lester"], line=[2, 3, 4], notes=[["left", "no book: no build", "danger"]]),
             B("Do you only pass the value on? Then write an underscore for the name, and read the value with `contextOf`.",
               "Do you only pass the value on? Then write an underscore for the name, and read the value with context of.",
               mark=["log"], line=[6, 7]),
             B("And what if two books lie on the field?", mark=["wanda"]),
         ]},
        # ---- part 4: the search goes by type
        {"part": 4, "title": "Two books on one table, and the build stops",
         "chips": ["`context(front, back) { }`", "The search goes by type", "A `String` fits any text"],
         "show": ["lester", "front", "guests", "back", "wanda"], "set": {"front": {"lines": 1}},
         "code": {"title": "ScopeDemo.kt, and its output", "lines": [
             "context(front) { note(\"one logbook\") }",
             "context(front) {",
             "  context(back) { note(\"two levels\") } }",
             "front desk: one logbook",
             "back room: two levels",
             "",
             "context(front, back) { note(\"which one?\") }",
             "e: Multiple potential context arguments"]},
         "beats": [
             B("The shop has two logbooks: one at the front desk, and one in the back room. Which one gets the line?",
               mark=["front", "back"]),
             B("With two levels, Lester takes the nearest one. He writes in the book on his own table.",
               mark=["front"], set={"front": {"lines": 2}}, move=[["lf", "mine", 400]], line=[1, 2, 4],
               notes=[["left", "two levels: the nearest", "mint"]]),
             B("You can use this in a test: put a logbook of the test around one call.", mark=["front"], line=[2]),
             B("But with two books on the same table, he stops and asks you. He is right.",
               mark=["lester"], line=[6, 7], notes=[["right", "one level: an error", "danger"]]),
             B("In the code, the compiler does not choose, and the build stops: multiple potential context arguments. That is better than a line in the wrong book.",
               mark=["back"], line=[7]),
             B("The compiler looks for a type, and never for a name. So a `String` as a context takes any text: in a test, it took the receiver any text.",
               "The compiler looks for a type, and never for a name. So a String as a context takes any text: in a test, it took the receiver any text.",
               mark=["front"]),
             B("Do not use `String` or `Int` as a context. Make a small class, such as `Shift`, or an interface, such as `Logbook`.",
               "Do not use String or Int as a context. Make a small class, such as Shift, or an interface, such as Logbook.",
               mark=["front"], notes=[["right", "one level: an error", "danger"], ["right", "a type of its own", "mint"]]),
         ]},
        # ---- part 5: where a context parameter is right
        {"part": 5, "title": "On the second field, nobody knows the shift",
         "chips": ["`ThreadLocal` against `context(shift: Shift)`", "It goes with the call", "`[null]` on a new thread"],
         "show": ["lester", "log", "guests", "field", "wanda"], "set": {"log": {"lines": 2}},
         "code": {"title": "Output of ShiftNameDemo", "lines": [
             "ThreadLocal:",
             "  [early] printing job-7",
             "  [null] printing job-8    // new thread",
             "context(shift: Shift):",
             "  [early] printing job-7",
             "  [early] printing job-8   // new thread"]},
         "beats": [
             B("You open a second field behind the trees. The name of the shift is on a board at the first gate, and nobody sees it there.",
               mark=["field"], move=[["fb", "kill", 400]]),
             B("In the code, the board is a `ThreadLocal`: a variable with one value for each thread. The second field is a new thread.",
               "In the code, the board is a thread local: a variable with one value for each thread. The second field is a new thread.",
               mark=["field"], line=[0], notes=[["left", "a ThreadLocal: one thread", "sand"]]),
             B("Nobody set the name on the new thread, so the line said null.",
               mark=["field"], line=[2], notes=[["left", "a ThreadLocal: one thread", "sand"], ["left", "new thread: [null]", "danger"]]),
             B("So the shift goes with the logbook now, to each field. With a context parameter, the shift is a parameter, so it goes with the call.",
               mark=["log"], move=[["fb", "req", 400]], line=[3, 4, 5], notes=[["right", "context: [early]", "mint"]]),
             B("If you forget it, the program does not compile.", mark=["log"]),
             B("Use a context for a value of one piece of work: the shift, the logbook, the number of the job. Give a helper that lives as long as the object to the constructor.",
               mark=["log"]),
         ]},
        {"part": 5, "title": "What does not work yet, and since when",
         "chips": ["No context on a constructor", "`NoSuchMethodError` for old callers", "Stable in Kotlin 2.4.0"],
         "show": ["lester", "log", "guests", "field", "wanda"], "set": {"log": {"lines": 2}},
         "code": {"title": "From the release notes of Kotlin", "lines": [
             "1.6.20  context receivers, a prototype",
             "2.2.0   context parameters, a preview",
             "2.3.20  context receivers are removed",
             "2.4.0   context parameters are stable",
             "",
             "old caller, new context parameter:",
             "  NoSuchMethodError"]},
         "beats": [
             B("Some things do not work. A constructor and a class cannot have a context parameter.",
               mark=["log"]),
             B("A property can have one only with a getter, because there is no field for the value. A function reference with two colons gives an error.",
               mark=["log"]),
             B("And the same limit as for each parameter: a new context parameter changes the signature.",
               mark=["log"], line=[5]),
             B("An old caller that nobody compiled again stopped with no such method error. So a new context parameter in a library breaks each compiled user.",
               mark=["wanda"], line=[6], notes=[["right", "a new one breaks callers", "danger"]]),
             B("Where are you in old code? Context receivers came first, as a prototype in Kotlin one point six twenty.",
               mark=["log"], line=[0]),
             B("Context parameters came as a preview in Kotlin two point two.",
               mark=["log"], line=[0, 1]),
             B("Context receivers were removed in two point three twenty. Context parameters are stable in Kotlin two point four.",
               mark=["log"], line=[2, 3]),
         ]},
        {"part": 5, "title": "The stamp is true, and the balloon flies",
         "chips": ["A stamp with the same words", "A logbook that goes along", "A type of its own"],
         "show": ["lester", "gas", "guests", "field", "wanda"], "set": {"gas": {"stamp": True}},
         "beats": [
             B("Then the sun comes up again. Lester looks at the gauge first, and then he stamps the bottle.",
               mark=["lester"], move=[["lg", "ping", 300]]),
             B("Wanda reads the stamp, and the guests fly over the cabbages.",
               mark=["field", "guests"], set={"field": {"fly": True}}, move=[["gw", "req", 300]], notes=[["right", "the stamp is true", "mint"]]),
             B("In your code, look for a function that checks a value, and tells nobody. Give it a contract with the same words as the check.",
               mark=["lester"], notes=[["left", "a check that tells nobody?", "sand"]]),
             B("And look for a value that each function only passes on. It can be a context parameter, with a type of its own.",
               mark=["wanda"], notes=[["left", "a check that tells nobody?", "sand"], ["right", "a value only passed on?", "sand"]]),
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

out = ROOT / "content/story/kt-05.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
