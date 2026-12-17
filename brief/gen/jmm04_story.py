#!/usr/bin/env python3
"""The story video of jmm-04, "Safe publication, final fields and escaping this": writes content/story/jmm-04.json (rules: brief/STORY.md).

The plan:
- The place: your small airfield, early in the morning. The office writes a flight folder for each plane, and the pilot
  takes it through a hatch in the wall.
- The people: Cora (the office clerk: the loader thread that builds an object) and Glen (the pilot: the request thread
  that reads it).
- The stake: Glen gets the folder with an empty fuel page, just before he starts.
- The steps of the idea: a reader can get an object before its fields; a clean test run proves nothing, because the
  count depends on the JIT compiler; four safe ways to publish; final fields arrive complete, also through a data race;
  final fields do not deliver the reference; a constructor that gives out this shows the object too early (the six
  parts of the lesson, in order).
- The first fix that fails: a full day of tests at the hatch with no fault; then glued pages (final fields) with no
  seal, and the folder never arrives.
- The turn: a seal on the hatch (a volatile reference) carries each page; glued pages and a seal together (an immutable
  object behind a volatile reference); first finish the folder, then give it away (a factory method).
- The real thing: HalfBuiltDemo with the default JIT, with only C1 and with only C2; the registry with a volatile field;
  the Quote with final fields; WaitForCardDemo; ThisEscapeDemo and the factory method, in code panels.
- The cost or the limit: the fault is rare and no exception reports it; a seal covers only the pages before it; glue
  does not deliver the folder; a start() on the last line of a constructor is still too early.
- The return: Glen reads four full pages, and the red plane takes off. In your code, look for a shared field that holds
  an object and is not final and not volatile, and for a constructor that starts a thread or registers a listener.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = json.loads((ROOT / "content/lessons/jmm-04.json").read_text())["stage"]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


ALL = ["cora", "hatch", "glen", "folder", "plane"]
CORA = {"shirt": "purple", "skin": "mid", "hair": "#2a211b", "bun": True, "name": "Cora"}
FAST = {"shirt": "yellow", "skin": "light", "hair": "#8a8f99", "bun": False, "name": "Fast clerk"}

STORY = {
    "slug": "jmm-04", "lesson": "jmm-04", "section": 0,
    "title": "A folder through a hatch: how an object reaches a second thread complete",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"],
    "alt": ST["alt"],
    "legend": ST["legend"],
    "view": ST["view"],
    "slots": ST["slots"],
    "things": ST["things"],
    "links": ST["links"],
    "steps": [
        # ---- part 0: a reader can get an object before its fields
        {"part": 0, "title": "Glen has the folder, and the fuel page is empty",
         "chips": ["A folder of four pages", "Through a hatch in the wall", "An empty page, with no error"],
         "show": ALL,
         "set": {"folder": {"none": True}, "hatch": {"folder": "none", "seal": False}},
         "beats": [
             B("It is early on your airfield. Cora, in the office, writes a folder of four pages for the red plane, and one page is the fuel.",
               mark=["cora"]),
             B("She puts the folder into a hatch in the wall, and Glen, the pilot, takes it.",
               mark=["hatch"], set={"hatch": {"folder": "in"}}, move=[["ch", "write", 400], ["gh", "write", 2000]]),
             B("You expect four full pages. But the fuel page is empty.",
               mark=["folder"], set={"folder": {"none": False, "pages": 3}, "hatch": {"folder": "none"}}, move=[["hf", "kill", 600]],
               notes=[["low", "the fuel page is empty", "danger"]]),
             B("Cora wrote that page. How did the folder come through before the ink?",
               mark=["cora", "folder"]),
         ]},
        {"part": 0, "title": "To publish is to store the reference",
         "chips": ["`registry.current = card;`", "Three steps in the loader", "No promise in the reader"],
         "show": ALL,
         "set": {"folder": {"none": False, "pages": 3}},
         "code": {"title": "Publish a rate card", "lines": ["RateCard card =", "    new RateCard(\"EUR\", fees);", "    // 1. make, 2. run the constructor", "registry.current = card;", "    // 3. publish: store the reference"]},
         "beats": [
             B("In the code, the folder is an object, the pages are its fields, and the hatch is a plain field.",
               mark=["folder", "hatch"], notes=[["left", "the folder is an object", "sand"]]),
             B("To publish an object is to store its reference where a second thread can find it.",
               mark=["hatch"], line=[3, 4]),
             B("First, the JVM makes the object with each field at its default value: null or zero. Then the constructor writes the real values.",
               mark=["cora"], line=[0, 1, 2]),
             B("Last, the loader stores the reference. In the loader thread, the three steps run in this order.",
               mark=["cora"], line=[3]),
             B("The request thread gets no such promise. It can see the reference before a field, so it gets a half-built object.",
               mark=["glen"], move=[["hf", "kill", 500]], notes=[["low", "a half-built object", "danger"]]),
         ]},
        {"part": 0, "title": "Seven half-built cards in thirty-one million",
         "chips": ["`HalfBuiltDemo`", "2,097,152 cards in each round", "`currency=null visa=0`"],
         "show": ALL,
         "set": {"folder": {"none": False, "pages": 3}},
         "code": {"title": "Output of HalfBuiltDemo", "lines": ["half-built cards, plain reference:", "round 1: 1", "round 2: 0", "round 3: 3", "each round: 2,097,152 cards", "", "one half-built card:", "currency=null visa=0 mc=135 amex=300"]},
         "beats": [
             B("A test counts them. In each round, a loader publishes about two million cards, and a request thread reads the four fields of each one.",
               mark=["cora", "glen"], line=[4], move=[["ch", "write", 300], ["hf", "write", 1400]]),
             B("Fifteen rounds gave seven half-built cards of about thirty-one million. No round gave more than three.",
               mark=["folder"], line=[0, 1, 2, 3], notes=[["low", "7 of about 31 million", "danger"]]),
             B("One card had no currency and a fee of zero for VISA. That is a real card with wrong values.",
               voice="One card had no currency, and a fee of zero for the VISA card. That is a real card with wrong values.",
               mark=["folder"], line=[6, 7], notes=[["right", "currency=null visa=0", "danger"]]),
             B("The bug is rare, and no exception reports it.",
               mark=["glen"]),
         ]},
        # ---- part 1: a clean test run proves nothing
        {"part": 1, "title": "A full day of clean folders proves nothing",
         "chips": ["`-XX:-TieredCompilation`", "Only C2: 0 in 15 rounds", "A clean run hides the race"],
         "show": ALL,
         "set": {"folder": {"none": False, "pages": 4}, "cora": CORA},
         "beats": [
             B("So you stand next to the hatch for a full day. Folder after folder comes through, and each one is complete.",
               mark=["folder"], move=[["ch", "write", 300], ["hf", "write", 1300], ["ch", "write", 2400], ["hf", "write", 3400]]),
             B("In the code, a JVM with only the C two compiler gave no half-built card in fifteen rounds.",
               mark=["folder"], notes=[["left", "only C2: 0 in 15 rounds", "mint"]]),
             B("With only the interpreter, five rounds also gave none. So you almost believe that Glen made a mistake.",
               mark=["glen"], notes=[["right", "-Xint: 0 in 5 rounds", "mint"]]),
         ]},
        {"part": 1, "title": "A faster clerk empties page after page",
         "chips": ["`-XX:TieredStopAtLevel=1`", "Only C1: 38 to 1,183", "The same race in each run"],
         "show": ALL,
         "set": {"folder": {"none": False, "pages": 4}, "cora": FAST},
         "code": {"title": "Output with only C1", "lines": ["half-built cards, plain reference:", "round 1:   154", "round 2:   327", "round 3:   355", "round 4:    49", "round 5: 1,183"]},
         "beats": [
             B("Then a faster clerk comes for one morning. Now page after page is empty, in the same office, with the same hatch.",
               mark=["cora", "folder"], set={"folder": {"pages": 2}}, move=[["hf", "kill", 500], ["hf", "kill", 1700]]),
             B("HotSpot has two JIT compilers. C one compiles fast, and C two optimizes the code that runs most.",
               voice="HotSpot has two JIT compilers. C one compiles fast, and C two optimizes the code that runs most.",
               mark=["cora"], notes=[["left", "C1: fast; C2: optimizes", "plain"]]),
             B("With only C one, fifteen rounds gave thirty-eight to one thousand one hundred eighty-three half-built cards in a round.",
               mark=["folder"], line=[1, 2, 3, 4, 5], notes=[["right", "only C1: up to 1,183 in a round", "danger"]]),
             B("In the story, each clerk is a compiler. The code has the same data race in each run, and the setting changes only how frequently it shows.",
               mark=["cora", "hatch"], notes=[["low", "the hatch is wrong, not the clerk", "sand"]]),
         ]},
        {"part": 1, "title": "A barrier in C2 is a detail, not a promise",
         "chips": ["C2 adds a barrier", "jcstress on x86 and ARM", "A clean run on one computer"],
         "show": ALL,
         "set": {"folder": {"none": False, "pages": 3}, "cora": CORA},
         "code": {"title": "jcstress BasicJMM_08_Finals", "lines": ["half-built objects:", "x86:  18,306 of about 219 million", "ARM:  10,345 of about 600 million"]},
         "beats": [
             B("Why zero with C two? Its source says that it adds a barrier after the first writes of a new object.",
               mark=["hatch"]),
             B("The barrier keeps the processor from a swap of those writes with the write of the reference. But the Java rules do not promise it.",
               mark=["hatch"], notes=[["low", "a detail of one compiler", "plain"]]),
             B("A second computer gives a second result. jcstress, the stress test tool of the OpenJDK, found eighteen thousand half-built objects on an x eighty-six computer.",
               voice="A second computer gives a second result. J C stress, the stress test tool of the OpenJDK, found eighteen thousand, three hundred six half-built objects on an x eighty-six computer.",
               mark=["folder"], line=[1]),
             B("On a sixty-four bit ARM computer, it found ten thousand. So you change the hatch, and not the clerk.",
               voice="On a sixty-four bit ARM computer, it found ten thousand, three hundred forty-five. So you change the hatch, and not the clerk.",
               mark=["hatch"], line=[2], notes=[["right", "only safe publication: 0", "mint"]]),
         ]},
        # ---- part 2: four safe ways
        {"part": 2, "title": "A seal on the hatch carries each page",
         "chips": ["`private volatile RateCard current;`", "The constructor writes arrive", "A plain getter takes no link"],
         "show": ALL,
         "set": {"folder": {"none": True}, "hatch": {"seal": True, "folder": "none"}},
         "code": {"title": "RateCardRegistry", "lines": ["private volatile RateCard current;", "", "void publish(RateCard card) {", "  current = card;   // the release", "}", "RateCard current() {", "  return current;   // the acquire", "}"]},
         "beats": [
             B("You put a red seal and a lamp on the hatch. Cora closes the seal only after the last page.",
               mark=["hatch"], line=[2, 3], set={"hatch": {"folder": "in"}}, move=[["ch", "write", 1200]]),
             B("Who opens the seal finds each page that was there when she closed it. In the code, the seal is a volatile field.",
               mark=["folder"], line=[0, 6], set={"folder": {"none": False, "pages": 4}, "hatch": {"folder": "none"}}, move=[["hf", "write", 600]],
               notes=[["left", "the seal is a volatile field", "sand"]]),
             B("The volatile write is the release, and the volatile read is the acquire. The link carries each write of the constructor.",
               mark=["hatch"], line=[3, 6]),
             B("A plain card behind a volatile reference gave zero half-built cards in each round, also with only C one.",
               mark=["folder"], notes=[["low", "volatile reference: 0 half-built", "mint"]]),
         ]},
        {"part": 2, "title": "Java gives four safe ways to publish",
         "chips": ["`static final`, `volatile`, `final`, a lock", "Each one is a link", "A later change has no link"],
         "show": ALL,
         "set": {"folder": {"none": False, "pages": 4}, "hatch": {"seal": True, "folder": "none"}},
         "code": {"title": "Safe publication", "lines": ["1 a static initializer", "  static final RateCard DEFAULT = ...;", "2 a volatile field or AtomicReference", "3 a final field of a safe object", "4 a lock, or java.util.concurrent", "  byCurrency.put(id, card);"]},
         "beats": [
             B("This is safe publication: the reader gets the reference and the fields together. Java gives four ways.",
               mark=["hatch"], line=[0, 2, 3, 4]),
             B("First, a static initializer. The JVM guards the initialization of a class with a lock.",
               mark=["hatch"], line=[0, 1]),
             B("Second, a volatile field or an atomic reference. Third, a final field of an object that is itself safely built.",
               mark=["hatch"], line=[2, 3]),
             B("Fourth, a field that a lock guards, or a class of java util concurrent. A put happens-before the get that returns the element.",
               mark=["hatch"], line=[4, 5]),
             B("The seal covers only the pages that were there. If Cora adds a line later, that change needs a link of its own.",
               mark=["cora"], move=[["ch", "kill", 400]], notes=[["low", "a later change: no link", "danger"]]),
         ]},
        # ---- part 3: final fields arrive complete
        {"part": 3, "title": "Glued pages arrive, also through the old hatch",
         "chips": ["`private final String scheme;`", "The freeze at the end of the constructor", "A plain field can show 0"],
         "show": ALL,
         "set": {"folder": {"none": True}, "hatch": {"seal": False, "folder": "none"}},
         "code": {"title": "Quote.java", "lines": ["final class Quote {", "  private final String scheme;", "  private final Map<String, Long> fees;", "  private long hits;   // plain", "  Quote(String s, Map<String, Long> f) {", "    this.scheme = s;", "    this.fees = Map.copyOf(f);", "  } }"]},
         "beats": [
             B("A printer can glue the four pages into the cover. Nobody can take a page out or change it.",
               mark=["cora"]),
             B("You send it through the old hatch, with no seal. Glen opens it, and each page is there.",
               mark=["folder"], set={"folder": {"none": False, "pages": 4, "glue": True}}, move=[["ch", "write", 400], ["hf", "write", 1600]]),
             B("In the code, a glued page is a final field. The Java rules promise its value to each thread that gets the reference after the constructor ends.",
               mark=["folder"], line=[1, 2], notes=[["left", "a glued page: a final field", "sand"]]),
             B("The end of the constructor is the freeze. The map behind a final field is covered too, as it was at the freeze.",
               mark=["folder"], line=[6, 7]),
             B("A plain field gets no promise. A reader in a data race can see zero hits.",
               mark=["folder"], line=[3], notes=[["right", "plain hits: can be 0", "danger"]]),
         ]},
        {"part": 3, "title": "A record and a val give final fields",
         "chips": ["`record`, `val`", "Final fields: 0 half-built", "A map that the caller changes"],
         "show": ALL,
         "set": {"folder": {"none": False, "pages": 4, "glue": True}, "hatch": {"seal": False}},
         "code": {"title": "Output of HalfBuiltDemo, only C1", "lines": ["round   plain   volatile   final", "  1       154        0       0", "  2       327        0       0", "  5     1,183        0       0"]},
         "beats": [
             B("A card with four final fields behind a plain reference gave zero half-built cards in each round. With only C one, the plain card gave up to one thousand one hundred eighty-three.",
               mark=["folder"], line=[0, 1, 2, 3], notes=[["low", "final fields: 0 half-built", "mint"]]),
             B("jcstress gives the same result. With final fields, a reader got no object or the complete object, and nothing between.",
               voice="J C stress gives the same result. With final fields, a reader got no object or the complete object, and nothing between.",
               mark=["glen"]),
             B("A record component compiles to a final field, and so does a Kotlin val. A Kotlin var gives a plain field.",
               mark=["folder"], notes=[["right", "record, val: final; var: plain", "plain"]]),
             B("The promise has two conditions. No thread gets the reference before the constructor ends, and no code changes the map after the freeze.",
               mark=["cora"]),
             B("The caller still holds the original map, so the constructor glues in a copy.",
               mark=["cora"], notes=[["left", "Map.copyOf(fees)", "mint"]]),
         ]},
        # ---- part 4: final fields do not deliver the reference
        {"part": 4, "title": "A perfect folder lies in the hatch, and Glen waits",
         "chips": ["A record behind a plain reference", "The loop never sees it", "Still waiting after 3 seconds"],
         "show": ALL,
         "set": {"folder": {"none": True}, "hatch": {"seal": False, "folder": "none"}},
         "code": {"title": "Output of WaitForCardDemo", "lines": ["loader published a card for EUR", "request thread still waiting", "  3 s later? true"]},
         "beats": [
             B("Glue is cheaper than a seal, so you remove the seal. The next morning, Cora puts a glued folder into the hatch.",
               mark=["hatch"], set={"hatch": {"folder": "in"}}, move=[["ch", "write", 1400]]),
             B("Glen stands there, and he still waits. The hatch has no lamp, so nothing tells him that the folder came.",
               mark=["glen"], line=[0, 1, 2], move=[["gh", "ping", 300, "back"], ["gh", "ping", 1800, "back"]]),
             B("In the code, the card is a record, so each field is final. A request thread loops until the plain field is not null.",
               mark=["glen"], line=[1]),
             B("In each of three runs, the request thread still waited three seconds after the loader published the card.",
               mark=["glen"], line=[1, 2], notes=[["low", "still waiting 3 s later? true", "danger"]]),
         ]},
        {"part": 4, "title": "Glue makes it complete, and the seal delivers it",
         "chips": ["`volatile` reference, `final` fields", "Complete, and it arrives", "A change in place"],
         "show": ALL,
         "set": {"folder": {"none": True}, "hatch": {"seal": False, "folder": "in"}},
         "code": {"title": "Reference, fields: complete? arrives?", "lines": ["plain     plain   not always  not always", "plain     final   yes         not always", "volatile  plain   yes*        yes", "volatile  final   yes         yes", "", "* until a later change"]},
         "beats": [
             B("A shared object has two questions: is it complete when a reader gets it, and does the reference arrive?",
               mark=["folder", "hatch"], line=[0, 1, 2, 3]),
             B("Final fields answer the first question only. A plain reference does not always arrive.",
               mark=["hatch"], line=[1], notes=[["left", "final: complete", "mint"], ["right", "plain reference: not always", "danger"]]),
             B("So the seal comes back, and the glue stays. Glen gets the folder, and each page is in it.",
               mark=["folder"], line=[3], set={"hatch": {"seal": True, "folder": "none"}, "folder": {"none": False, "pages": 4, "glue": True}}, move=[["hf", "write", 600]],
               notes=[["right", "volatile reference: it arrives", "mint"]]),
             B("With a volatile reference, the request thread got the card and stopped, in three runs of three.",
               mark=["glen"]),
             B("An immutable object is one that no code can change after its constructor ends. To change a fee, the loader builds a new card and replaces the reference.",
               mark=["cora"], notes=[["low", "immutable, behind a volatile reference", "mint"]]),
         ]},
        # ---- part 5: escape of this
        {"part": 5, "title": "Cora gives out the folder while she still writes",
         "chips": ["`beat.start()` in the constructor", "`this` leaves too early", "`sends to: null`"],
         "show": ALL,
         "set": {"folder": {"none": True}, "hatch": {"seal": True, "folder": "none"}},
         "code": {"title": "ThisEscapeDemo.java", "lines": ["HeartbeatSender(String name) {", "  Thread beat = new Thread(", "      this::sendHeartbeat, \"heartbeat\");", "  beat.start();   // this leaves here", "  this.endpoint = resolve(name);", "}", "", "heartbeat thread sends to: null"]},
         "beats": [
             B("One busy morning, Glen is in a hurry. So Cora gives him the folder at once, and she still writes.",
               mark=["cora"], move=[["ch", "write", 400], ["hf", "write", 1500]]),
             B("He opens it, and it is empty. No glue and no seal can help, because the work was not done.",
               mark=["folder"], set={"folder": {"none": False, "pages": 0}}, notes=[["low", "heartbeat thread sends to: null", "danger"]]),
             B("In the code, this is the reference to the object that the constructor builds. A constructor gave this to a second thread before its last line.",
               mark=["cora"], line=[1, 2, 3]),
             B("The heartbeat thread read the final field endpoint as null, in each of three runs. The promise for final fields starts only at the end of the constructor.",
               mark=["glen"], line=[4, 7]),
             B("This fault is an escape of this. A constructor causes it when it starts a thread, registers a listener, gives out a lambda, or calls a method that a subclass can override.",
               voice="This fault is an escape of this. A constructor causes it when it starts a thread, registers a listener, gives out a lambda, or calls a method that a subclass can override.",
               mark=["cora"], notes=[["right", "an escape of this", "sand"]]),
         ]},
        {"part": 5, "title": "First finish the folder, then give it away",
         "chips": ["A private constructor", "A static factory method", "`start()` on the last line"],
         "show": ALL,
         "set": {"folder": {"none": True}, "hatch": {"seal": True, "folder": "none"}},
         "code": {"title": "The factory method", "lines": ["private HeartbeatSender(String name) {", "  this.endpoint = resolve(name);", "}", "static HeartbeatSender start(String n) {", "  var s = new HeartbeatSender(n);", "  new Thread(s::sendHeartbeat).start();", "  return s;", "}"]},
         "beats": [
             B("The fault needs no second thread. In the lab, a fraud monitor registered itself on an event bus, and the bus called it back at once.",
               mark=["cora"], notes=[["left", "NullPointerException in the constructor", "danger"]]),
             B("So a new rule: a constructor sets fields, and nothing more. The fix is a private constructor and a factory method.",
               mark=["cora"], line=[0, 1, 2]),
             B("A factory method is a static method that builds an object and returns it. It builds the object first, and then it starts the thread.",
               mark=["cora"], line=[3, 4, 5, 6]),
             B("With this change, three runs printed the real address in the line of the heartbeat thread.",
               mark=["glen"], set={"folder": {"none": False, "pages": 4, "glue": True}}, move=[["ch", "write", 300], ["hf", "write", 1300]],
               notes=[["low", "build, then start", "mint"]]),
             B("Is a start on the last line of the constructor enough? No, because the constructor of a subclass runs after that line.",
               mark=["cora"], notes=[["right", "the last line: still too early", "danger"]]),
         ]},
        # ---- the return
        {"part": 5, "title": "Glen reads four pages, and the plane takes off",
         "chips": ["`volatile` reference, `final` fields", "Build first, then give away", "A plain shared field"],
         "show": ALL,
         "set": {"folder": {"none": False, "pages": 4, "glue": True}, "hatch": {"seal": True, "folder": "none"}},
         "beats": [
             B("Back on the airfield: glued pages, a seal on the hatch, and a folder that Cora finished before she gave it away.",
               mark=["hatch", "folder"], move=[["ch", "write", 300], ["hf", "write", 1500]]),
             B("Glen reads four full pages, and the red plane takes off.",
               mark=["plane"], set={"plane": {"fly": True}}),
             B("In your code, look for a shared field that holds an object and is not final and not volatile.",
               mark=["hatch"], notes=[["low", "not final, not volatile?", "sand"]]),
             B("And look for each constructor that starts a thread or registers a listener.",
               mark=["cora"], notes=[["low", "a thread from a constructor?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/jmm-04.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
