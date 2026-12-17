#!/usr/bin/env python3
"""The story video of jmm-05, "Lazy init done right: double-checked locking and holders": writes content/story/jmm-05.json (rules: brief/STORY.md).

The plan:
- The place: your show cave in a mountain. The lamps cost much, so the cave opens only for the first visitor of the
  day.
- The people: Ruby and Ivan, two guides (two threads), and a group of visitors.
- The stake: Ivan sees an open door, and he takes his visitors into a dark cave.
- The steps of the idea: a double check on a plain field can give out a half-built table; one volatile field makes the
  double check correct; a lock in each call is correct, and slow only under load; a holder class lets the JVM do the
  lock and the check; a failed build breaks a holder class for good; in Kotlin, by lazy is the double check, with three
  modes (the six parts of the lesson, in order).
- The first fix that fails: a second look (the second check) with no sign; it helps only the guide who waited for the
  key. Then a test with eight guides that passes with no sign.
- The turn: a sign that Ruby hangs last (the volatile field); a key for each visit (a synchronized getter) on a quiet
  day; a stone door (a holder class) for a build that cannot fail; the ready-made door from the shop (by lazy).
- The real thing: BrokenDclDemo with only C1, the correct double check, DclDemo, LockCostDemo, HolderIdiomDemo,
  FailedBuildDemo and LazyModesDemo, with their output on the test Mac, in code panels.
- The cost or the limit: a test that passes proves nothing; a lock in each call costs much with eight threads; a holder
  class holds one instance and has one attempt; NONE is for one thread only.
- The return: Ivan looks for the sign, and his visitors walk into a bright cave. In your code, look for each lazy field
  with a double check, and ask: is it volatile?
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = json.loads((ROOT / "content/lessons/jmm-05.json").read_text())["stage"]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


BASE = ["ruby", "cave", "ivan", "key", "group"]
DARK = {"open": True, "light": False, "sign": False, "stone": False, "blocked": False}
BRIGHT = {"open": True, "light": True, "sign": True, "stone": False, "blocked": False}

STORY = {
    "slug": "jmm-05", "lesson": "jmm-05", "section": 0,
    "title": "A show cave that opens at the first visit: lazy initialization done right",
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
        # ---- part 0: a double check on a plain field
        {"part": 0, "title": "The door is open, and the cave is dark",
         "chips": ["Build at the first use", "One key for the door", "Visitors in the dark"],
         "show": BASE,
         "set": {"cave": {"open": False, "light": False, "sign": False}},
         "beats": [
             B("You run a show cave in a mountain. The lamps cost much, so the cave opens only for the first visitor of the day.",
               mark=["cave"]),
             B("One key hangs on a board, so only one guide opens the door. Ruby takes the key, and she opens the door.",
               mark=["key"], set={"cave": {"open": True}}, move=[["kc", "mine", 600], ["rc", "write", 1800]]),
             B("Then she walks in to find the switch. Ivan sees an open door, so he does not take the key.",
               mark=["ivan"], move=[["ic", "ping", 600]]),
             B("He takes his visitors in, and they stand in the dark. A child cries.",
               mark=["group"], move=[["gc", "kill", 500]], notes=[["low", "an open door, a dark cave", "danger"]]),
         ]},
        {"part": 0, "title": "One look outside the lock, one look inside",
         "chips": ["Double-checked locking", "The first check takes no lock", "A half-built table"],
         "show": BASE,
         "set": {"cave": DARK},
         "code": {"title": "A double check on a plain field", "lines": ["private IssuerTable table;  // plain", "", "if (table == null) {      // no lock", "  synchronized (this) {", "    if (table == null)      // locked", "      table = new IssuerTable();", "  }", "} return table;"]},
         "beats": [
             B("In the code, the cave is a table that the program builds at its first use. This is lazy initialization.",
               mark=["cave"], notes=[["left", "build at the first use", "sand"]]),
             B("Double-checked locking is one way to do it. It has one check outside a lock, and one check inside the lock.",
               mark=["key"], line=[2, 3, 4, 5]),
             B("The lock and the second check do their job: only one thread builds the table.",
               mark=["key"], line=[3, 4, 5]),
             B("The fault is in the first check. A caller that finds a table there takes no lock, so nothing links its read to the builder.",
               mark=["ivan"], line=[2], move=[["ic", "ping", 400]]),
             B("The open door is the reference, and the lamps are the writes of the constructor. Ivan saw the reference before the lamps.",
               mark=["cave"], line=[0], notes=[["low", "the reference before the fields", "danger"]]),
         ]},
        {"part": 0, "title": "With only C1, hundreds of dark caves",
         "chips": ["`BrokenDclDemo`", "Two threads, one lazy, one moment", "77 to 492 in a round"],
         "show": BASE,
         "set": {"cave": DARK},
         "code": {"title": "Output of BrokenDclDemo, only C1", "lines": ["half-built tables, plain field:", "round 1: 402   volatile field: 0", "round 2:  77   volatile field: 0", "round 3: 236   volatile field: 0", "", "one half-built table:", "rows=0 firstIssuer=Northwind Bank"]},
         "beats": [
             B("A test asks 2,097,152 lazies for a table, with two threads at the same moment for each one.",
               voice="A test asks two million, ninety-seven thousand lazies for a table, with two threads at the same moment for each one.",
               mark=["ruby", "ivan"], move=[["rc", "ping", 300], ["ic", "ping", 300]]),
             B("With only the C one compiler, a round gave seventy-seven to four hundred ninety-two half-built tables.",
               mark=["group"], line=[1, 2, 3], notes=[["low", "only C1: 77 to 492 in a round", "danger"]]),
             B("One table had zero rows, and a bank name. Its constructor wrote three rows.",
               mark=["cave"], line=[6]),
             B("The default setting gave none in fifteen rounds, and C two alone gave none. The race is the same, and only the count changes.",
               mark=["cave"], notes=[["right", "default and C2: 0 in 15 rounds", "plain"]]),
             B("On an ARM computer, a jcstress test ran about 2.33 billion samples. It found 1,789,381 objects with no data.",
               voice="On an ARM computer, a J C stress test ran about two point three three billion samples. It found one million, seven hundred eighty-nine thousand objects with no data.",
               mark=["group"], notes=[["left", "1,789,381 of about 2.33 billion", "danger"]]),
         ]},
        # ---- part 1: one volatile field makes it correct
        {"part": 1, "title": "A sign hung last makes the double check correct",
         "chips": ["`private volatile Object table;`", "One `volatile` read on the fast path", "A missing second check"],
         "show": BASE,
         "set": {"cave": {"open": False, "light": False, "sign": False}},
         "code": {"title": "The correct double check", "lines": ["private volatile Object table;", "", "Object t = table;       // 1. fast path", "if (t != null) return t;", "synchronized (this) {   // 2. slow path", "  t = table;            // 3. check again", "  if (t != null) return t;", "  t = load(); table = t; // 4. publish"]},
         "beats": [
             B("So Ruby gets a sign with the word open. First she turns on the lamps, and then, as her last act, she hangs up the sign.",
               mark=["cave"], line=[7], set={"cave": {"open": True, "light": True, "sign": True}}, move=[["kc", "mine", 300], ["rc", "write", 1800]]),
             B("Who sees the sign finds the light. In the code, the sign is a volatile field, and its write is the release.",
               mark=["cave", "ivan"], line=[0, 7], move=[["ic", "ping", 400]], notes=[["left", "the sign is a volatile field", "sand"]]),
             B("On the fast path, one volatile read is the acquire. A caller that sees the reference also sees each write of the constructor.",
               mark=["ivan"], line=[2, 3]),
             B("The lock lets one thread at a time into the slow path. The second check stops a thread that waited for the lock.",
               mark=["key"], line=[4, 5, 6]),
             B("The local variable t keeps the fast path to one volatile read.",
               mark=["cave"], line=[2]),
         ]},
        {"part": 1, "title": "Remove one piece, and see what breaks",
         "chips": ["`DclDemo`, 8 threads", "No second check: 8 loads", "No `volatile`: the test still passes"],
         "show": ["ruby", "cave", "ivan", "key", "line"],
         "set": {"cave": BRIGHT},
         "code": {"title": "Output of DclDemo", "lines": ["correct:", "  table loaded 1 time(s),", "  threads saw 1 distinct table(s)", "no second check:", "  table loaded 8 time(s),", "  threads saw 8 distinct table(s)", "no volatile:", "  loaded 1 time(s), saw 1 table(s)"]},
         "beats": [
             B("A test starts eight threads that ask for the table at the same time. Its load sleeps fifty milliseconds.",
               mark=["line"], move=[["lc", "ping", 300]]),
             B("The correct code loaded the table one time, in each of nine rounds.",
               mark=["cave"], line=[0, 1, 2], notes=[["left", "1 load, 1 table", "mint"]]),
             B("With the second check deleted, each thread that waited for the key built its own table: eight loads, eight tables.",
               mark=["key"], line=[3, 4, 5], move=[["kc", "mine", 300], ["kc", "mine", 900], ["kc", "mine", 1500]],
               notes=[["right", "no second check: 8 loads", "danger"]]),
             B("With volatile deleted, the output did not change. This test counts tables, and it does not look inside them.",
               mark=["cave"], line=[6, 7], notes=[["low", "no volatile: the test passed", "danger"]]),
             B("So a test that passes is no proof for a double check. Read the declaration of the field.",
               mark=["cave"], line=[6, 7]),
         ]},
        # ---- part 2: a lock in each call
        {"part": 2, "title": "A key for each visit is correct",
         "chips": ["`synchronized Object get()`", "Each call takes the lock", "Time, when many threads call"],
         "show": ["ruby", "cave", "ivan", "key"],
         "set": {"cave": {"open": True, "light": True, "sign": False}},
         "code": {"title": "A synchronized getter", "lines": ["private Object table;   // plain: correct", "", "synchronized Object get() {", "  if (table == null) table = load();", "  return table;", "}"]},
         "beats": [
             B("A simpler rule needs no sign: each guide takes the key for each visit.",
               mark=["key"], line=[2], move=[["kc", "mine", 300], ["ic", "ping", 1500]]),
             B("It is safe. Ruby returns the key only when the lamps are on, so nobody walks into the dark.",
               mark=["ruby"], move=[["rc", "write", 400]]),
             B("In the code, this is a synchronized getter. The lock gives each caller a link to the writes of the builder, also with a plain field.",
               mark=["key"], line=[0, 2, 3], notes=[["low", "a plain field is correct here", "mint"]]),
             B("Each call takes the lock, also long after the first build. The price is time, and it depends on the number of threads.",
               mark=["key"], line=[2]),
         ]},
        {"part": 2, "title": "On a holiday, eight guides stand in line",
         "chips": ["`LockCostDemo`, 10,000,000 calls each", "8 threads wait for one lock", "1,957 to 3,349 ms"],
         "show": ["ruby", "cave", "ivan", "key", "line"],
         "set": {"cave": {"open": True, "light": True, "sign": False}},
         "code": {"title": "Measured on the test Mac", "lines": ["synchronized method  2,093 ms", "volatile double check  33 ms", "holder class           46 ms", "each time: 8 thread(s),", "  10,000,000 calls for each thread", "", "1 thread, synchronized: 66 to 71 ms"]},
         "beats": [
             B("On a quiet day, with one guide, the key costs almost nothing. Then comes a holiday, and eight guides stand in line.",
               mark=["line"], move=[["lc", "mine", 300], ["kc", "mine", 1500]]),
             B("Make a guess: how long do eight threads need for eighty million calls through the lock?",
               mark=["key"], line=[3, 4]),
             B("The synchronized getter took 1,957 to 3,349 milliseconds. The double check took 24 to 33 milliseconds.",
               voice="The synchronized getter took one thousand nine hundred fifty-seven to three thousand three hundred forty-nine milliseconds. The double check took twenty-four to thirty-three milliseconds.",
               mark=["key"], line=[0, 1], notes=[["left", "lock: 1,957 to 3,349 ms", "danger"], ["right", "double check: 24 to 33 ms", "mint"]]),
             B("With one thread, ten million calls took sixty-six to seventy-one milliseconds. That is about seven nanoseconds for a call.",
               mark=["ruby"], line=[6], notes=[["low", "1 thread: about 7 ns for a call", "mint"]]),
             B("So start with the synchronized getter. Change it only when many threads call it all the time.",
               mark=["key"]),
         ]},
        # ---- part 3: a holder class
        {"part": 3, "title": "A stone door rolls away at the first visit",
         "chips": ["`private static final class Holder`", "The JVM does the lock and the check", "One instance for the program"],
         "show": ["ruby", "cave", "ivan", "group"],
         "set": {"cave": {"open": False, "light": False, "sign": False, "stone": True}},
         "code": {"title": "A holder class", "lines": ["final class LazyBins {", "  private static final class Holder {", "    static final LazyBins INSTANCE =", "        new LazyBins();", "  }", "  static LazyBins instance() {", "    return Holder.INSTANCE; }", "}"]},
         "beats": [
             B("On the other side of the mountain, you build a stone door. It has no key and no sign.",
               mark=["cave"]),
             B("When the first visitor stands in front of it, the stone rolls away, and the lamps are already on.",
               mark=["cave"], set={"cave": {"open": True, "light": True}}, move=[["gc", "ping", 400]], notes=[["low", "the first call builds it", "mint"]]),
             B("In the code, this is a holder class: the instance is in a static final field of a small nested class.",
               mark=["cave"], line=[1, 2, 3], notes=[["left", "the stone door: a holder class", "sand"]]),
             B("The JVM initializes a class at its first use, and not when the program starts. So the holder stays untouched until the first call of instance.",
               mark=["cave"], line=[5, 6]),
             B("The JVM also gives each class one initialization lock. One thread runs the static initializer, and a later thread waits for the complete instance.",
               mark=["ruby", "ivan"], move=[["rc", "ping", 400], ["ic", "ping", 400]]),
         ]},
        {"part": 3, "title": "The table comes at the call of instance()",
         "chips": ["`HolderIdiomDemo`", "Step 2 builds nothing", "A holder for a field of an object"],
         "show": ["ruby", "cave", "ivan", "group"],
         "set": {"cave": {"open": True, "light": True, "sign": False, "stone": True}},
         "code": {"title": "Output of HolderIdiomDemo", "lines": ["1. call EagerBins.tableSize()", "     EagerBins built", "2. call LazyBins.tableSize()", "3. call LazyBins.instance()", "     LazyBins built", "4. call LazyBins.instance() again", "5. call EnumBins.tableSize()", "     EnumBins.INSTANCE built"]},
         "beats": [
             B("A test prints a line when a table is built. The eager class keeps its instance in its own static field, so its first use builds the table.",
               mark=["cave"], line=[0, 1]),
             B("The lazy class builds nothing in step two. It builds the table in step three, at the call of instance.",
               mark=["cave"], line=[2, 3, 4], notes=[["low", "built at step 3, not step 2", "mint"]]),
             B("An enum with one constant builds at the first use of the enum class. A Kotlin object does the same.",
               mark=["cave"], line=[6, 7]),
             B("The holder class has two limits. It holds one instance for the program, so it does not fit a field of an object.",
               mark=["cave"], notes=[["right", "one instance for the program", "plain"]]),
             B("And its build gets only one attempt. Then, one night, a storm takes the power away.",
               mark=["cave"]),
         ]},
        # ---- part 4: a failed build
        {"part": 4, "title": "After the storm, the stone never moves again",
         "chips": ["`ExceptionInInitializerError`", "Then `NoClassDefFoundError`", "One attempt only"],
         "show": ["ruby5", "old", "stone", "ivan5"],
         "set": {"old": {"open": False, "light": False, "sign": False}, "stone": {"blocked": False}},
         "code": {"title": "Output of FailedBuildDemo", "lines": ["double check, call 1:", "  IllegalStateException: printer is off", "holder class, call 1:", "  ExceptionInInitializerError", "-- the printer is on now --", "double check, call 2: got a printer", "holder class, call 2:", "  NoClassDefFoundError"]},
         "beats": [
             B("In the morning, there is still no power. Ruby tries the old door: no lamps, so she hangs up no sign.",
               mark=["old"], line=[0, 1], move=[["ro", "ping", 600]], notes=[["left", "call 1: the build fails", "danger"]]),
             B("Ivan stands in front of the stone. It starts to roll, it stops, and rocks fall down.",
               mark=["stone"], line=[2, 3], set={"stone": {"blocked": True}}, move=[["is", "ping", 400]]),
             B("At noon, the power is back. Ruby tries again, and the lamps go on.",
               mark=["old"], line=[4, 5], set={"old": {"open": True, "light": True, "sign": True}}, move=[["ro", "write", 600]],
               notes=[["left", "double check, call 2: it works", "mint"]]),
             B("The double check stores nothing when the constructor throws. So the field stays null, and the next call builds again.",
               mark=["old"], line=[5]),
             B("The stone has only one attempt. When a static initializer throws, the JVM marks the class as erroneous, and each later use throws an error.",
               mark=["stone"], line=[6, 7], move=[["is", "kill", 400]], notes=[["right", "call 2: NoClassDefFoundError", "danger"]]),
         ]},
        {"part": 4, "title": "The build decides the tool",
         "chips": ["`by lazy` and `object` in Kotlin", "The same two results", "A build that uses the network"],
         "show": ["ruby5", "old", "stone", "ivan5"],
         "set": {"old": {"open": True, "light": True, "sign": True}, "stone": {"blocked": True}},
         "code": {"title": "Output of FailedBuildDemoKt", "lines": ["by lazy, call 1:", "  IllegalStateException", "object,  call 1:", "  ExceptionInInitializerError", "by lazy, call 2: got a printer", "object,  call 2:", "  NoClassDefFoundError"]},
         "beats": [
             B("The message of that error names only the class. On JDK twenty-five, its cause still carried the text of the first exception.",
               mark=["stone"], line=[5, 6]),
             B("The Kotlin twin uses by lazy and an object, and it showed the same two results.",
               mark=["old", "stone"], line=[0, 2, 4, 5]),
             B("So the build decides the tool. A build from constants, or from files that come with the program, can use a holder class.",
               mark=["stone"], notes=[["right", "constants: a holder class", "mint"]]),
             B("A build that uses the network, a database or a device needs a double check or by lazy.",
               mark=["old"], notes=[["left", "a device: a double check", "mint"]]),
         ]},
        # ---- part 5: by lazy
        {"part": 5, "title": "The door from the shop is by lazy",
         "chips": ["`val table by lazy { load() }`", "A `Lazy` object in a final field", "`NONE` for many threads"],
         "show": ["ruby", "cave", "ivan", "group"],
         "set": {"cave": {"open": False, "light": False, "sign": False, "stone": False}},
         "code": {"title": "by lazy in Kotlin", "lines": ["val table: CardTable by lazy {", "  load()", "}   // SYNCHRONIZED, the default", "", "// compiled: a private final field", "//   table$delegate: Lazy", "// inside: a @Volatile field, a lock,", "//   and a second check"]},
         "beats": [
             B("You call a door shop. It sells a door with a key, a second look and a sign inside: in Kotlin, `by lazy`.",
               voice="You call a door shop. It sells a door with a key, a second look and a sign inside: in Kotlin, by lazy.",
               mark=["cave"], line=[0, 1, 2]),
             B("The compiler stores a lazy object in a private final field. The getter asks that object for the value.",
               mark=["cave"], line=[4, 5]),
             B("The default mode uses the same code: a volatile field, one read into a local variable, a lock and a second check.",
               mark=["cave"], line=[6, 7], set={"cave": {"open": True, "light": True, "sign": True}}, move=[["rc", "write", 600]],
               notes=[["low", "the double check, ready-made", "mint"]]),
         ]},
        {"part": 5, "title": "Three modes make three different promises",
         "chips": ["`SYNCHRONIZED`, `PUBLICATION`, `NONE`", "8 threads ask at once", "`NONE`: 6 to 8 values"],
         "show": ["ruby", "cave", "ivan", "group"],
         "set": {"cave": BRIGHT},
         "code": {"title": "Output of LazyModesDemo", "lines": ["SYNCHRONIZED initializer ran 1 time(s),", "  threads saw 1 distinct value(s)", "PUBLICATION  initializer ran 8 time(s),", "  threads saw 1 distinct value(s)", "NONE         initializer ran 8 time(s),", "  threads saw 6 distinct value(s)"]},
         "beats": [
             B("A test asks eight threads for one lazy value at the same time. Its initializer sleeps fifty milliseconds.",
               mark=["ruby", "ivan"], move=[["rc", "ping", 300], ["ic", "ping", 300]]),
             B("With synchronized, the default, one thread runs the initializer, and the other threads wait for it.",
               mark=["cave"], line=[0, 1], notes=[["left", "SYNCHRONIZED: 1 run, 1 value", "mint"]]),
             B("With publication, each guide can do the work, and the first result wins. Use it when a second run does no harm.",
               mark=["ruby", "ivan"], line=[2, 3], notes=[["right", "PUBLICATION: 8 runs, 1 value", "sand"]]),
             B("None has no key and no sign. It gave six to eight values for eight threads, so it is for a value that one thread owns.",
               mark=["cave"], line=[4, 5], notes=[["low", "NONE: 8 runs, 6 to 8 values", "danger"]]),
             B("A failed build is not final. If the initializer throws, the next access runs it again.",
               mark=["cave"]),
         ]},
        # ---- the return
        {"part": 5, "title": "Look for the sign before you walk in",
         "chips": ["`volatile` double check, holder, `by lazy`", "The fast path takes no lock", "A double check with no `volatile`"],
         "show": BASE,
         "set": {"cave": {"open": False, "light": False, "sign": False, "stone": False}},
         "beats": [
             B("The next morning, Ruby opens the door, turns on the lamps, and then she hangs up the sign.",
               mark=["ruby"], set={"cave": {"open": True, "light": True, "sign": True}}, move=[["kc", "mine", 300], ["rc", "write", 1400]]),
             B("Ivan looks for the sign. Then his visitors walk into a bright cave.",
               mark=["group"], move=[["ic", "ping", 300], ["gc", "ping", 1400]]),
             B("The usual mistake is a sentence: the write is inside the synchronized block, so it is safe. But the fast path takes no lock.",
               mark=["ivan"], notes=[["low", "the fast path takes no lock", "danger"]]),
             B("In your code, look for each lazy field with a double check, and ask: is it volatile?",
               mark=["cave"], notes=[["low", "a double check: is it volatile?", "sand"]]),
         ]},
    ],
}

out = ROOT / "content/story/jmm-05.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
