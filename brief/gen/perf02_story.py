#!/usr/bin/env python3
"""The story video of perf-02, "Inlining, deoptimization and intrinsics": writes content/story/perf-02.json (rules: brief/STORY.md).

The plan:
- The place: your fish and chips shop at the harbour, in the evening. The last boat of the night leaves soon.
- The people: Hattie (the cook: compiled code in a hot loop) and Kenny (a guest who must catch the last boat).
- The stake: Hattie runs to the recipe book for each order, and Kenny misses his boat.
- The steps of the idea: inlining within a budget of bytes; what C2 can leave out after the copy (escape analysis);
  the types at a call site (one, two, three); uncommon traps and deoptimization; intrinsics (the five parts of the
  lesson, in order).
- The first fix that fails: Hattie copies page twelve onto her card, and it does not fit, because half of the page is
  the text for a fire (the text of the exception).
- The turn: the text for the fire goes onto a page of its own (shortCheck, 21 bytes), and the check fits at each site.
- The real thing: InlineBudgetDemo, AfterInlineDemo, TypeProfileDemo, MegamorphicBench, DeoptDemo, IntrinsicsDemo and
  HandLoopDemo, in code panels, with the numbers of the test Mac.
- The cost or the limit: C2 stops at a depth of 15 and at large machine code; a third type makes a slow lookup; a
  trap costs milliseconds; an intrinsic is no promise for each processor.
- The return: Kenny is on the boat. In your code, look for a long error text in a hot method, a hot call with three
  types, the same trap hours after the start, and your own loop over bytes.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = json.loads((ROOT / "content/lessons/perf-02.json").read_text())["stage"]

SPELL = [(r"\bC1\b", "C one"), (r"\bC2\b", "C two"), (r"\bJVM\b", "J V M"), (r"\bJDK\b", "J D K")]


def B(say, voice=None, **kw):
    b = {"say": say}
    v = voice or say
    for a, w in SPELL:
        v = re.sub(a, w, v)
    if v != say:
        b["voice"] = v
    b.update(kw)
    return b


THINGS = json.loads(json.dumps(ST["things"]))
SLOTS = dict(ST["slots"])
SLOTS.update({"low2": {"wide": [0, 160]}})
CORE = ["book", "hattie", "kenny", "boat"]

STORY = {
    "slug": "perf-02", "lesson": "perf-02", "section": 0,
    "title": "Fish before the last boat: inlining, deoptimization and intrinsics",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"], "alt": ST["alt"], "legend": ST["legend"], "view": ST["view"],
    "slots": SLOTS, "things": THINGS, "links": ST["links"],
    "steps": [
        # ---- part 0: inlining within a budget
        {"part": 0, "title": "Hattie runs to the book for each fish",
         "chips": ["A hot loop", "A call to a page of the book", "The last boat leaves soon"],
         "show": CORE + ["card"],
         "beats": [
             B("It is evening in your fish and chips shop at the harbour. Kenny orders fish, and his boat is the last one tonight.",
               mark=["kenny"], move=[["hk", "req", 1200, "back"]]),
             B("Hattie's card says: make the batter of page twelve. So she runs to the book for each fish.",
               mark=["hattie"], move=[["hb", "req", 900], ["hb", "req", 2200, "back"]]),
             B("Each walk costs time, and the boat does not wait.",
               mark=["boat"], notes=[["right", "the last boat", "danger"]]),
             B("She tries to copy page twelve onto her card. It does not fit, because half of the page says what to do in a fire.",
               mark=["card"], move=[["hb", "write", 700, "back"], ["hc", "kill", 2200, "back"]],
               notes=[["left", "the page does not fit", "danger"]]),
         ]},
        {"part": 0, "title": "C2 copies a small method into its caller",
         "chips": ["Inlining", "325 bytes at a hot site", "35 bytes at a site that is not hot"],
         "show": CORE + ["card"],
         "code": {"title": "ReportChecks.java, 49 bytes", "lines": [
             "static long check(long words) {",
             "  if (words <= 0 || words > MAX_WORDS) {",
             "    throw new IllegalArgumentException(",
             "      String.format(\"word count must",
             "        be between 1 and %d, got %d\",",
             "        MAX_WORDS, words)); }",
             "  return words;",
             "}"]},
         "beats": [
             B("In the code, Hattie is compiled code in a hot loop, and page twelve is a method that it calls.",
               mark=["hattie"], notes=[["low", "a page is a method", "sand"]]),
             B("To copy a method into its caller is called inlining. C2 then compiles the two as one piece.",
               mark=["card"], notes=[["left", "inlining: copy into the caller", "sand"]]),
             B("This check looks small. But it has forty-nine bytes of bytecode in Java, and sixty-six in Kotlin.",
               mark=["card"], line=[0, 6, 7]),
             B("Most of the bytes make the text of the error. The text for the fire is the text of your exception.",
               mark=["book"], line=[2, 3, 4, 5]),
             B("C2 decides at each call site: the place in the caller where the call is.",
               mark=["hattie"]),
             B("A hot call site can take a method of up to three hundred twenty-five bytes. A site is hot when twenty-five percent of the calls of the caller get there.",
               mark=["hattie"], notes=[["low", "hot site: 325 bytes", "plain"]]),
             B("A call site that is not hot can take thirty-five bytes.",
               mark=["hattie"], notes=[["low", "not hot: 35 bytes", "plain"]]),
         ]},
        {"part": 0, "title": "The fire text gets a page of its own",
         "chips": ["`InlineBudgetDemo`", "One call in eight: too big", "`shortCheck`: 21 bytes"],
         "show": CORE + ["card"],
         "code": {"title": "InlineBudgetDemo, on the test Mac", "lines": [
             "always      check (49 bytes) inline (hot)",
             "oneInTwo    check (49 bytes) inline (hot)",
             "oneInEight  check (49 bytes)",
             "            failed to inline: too big",
             "shortOneInEight  shortCheck (21 bytes)",
             "                 inline (hot)",
             "if (words <= 0 || words > MAX_WORDS)",
             "  throw badWordCount(words);"]},
         "beats": [
             B("The demo puts the same check at three call sites, and asks C2.",
               mark=["hattie"], line=[0, 1, 2]),
             B("At the third site, only one call in eight gets to the check. So the limit is thirty-five bytes, and forty-nine is too much.",
               mark=["card"], line=[2, 3], notes=[["left", "check (49 bytes): too big", "danger"]]),
             B("Hattie puts the text for the fire on a page of its own. Now the batter fits on her card.",
               mark=["card"], move=[["hc", "write", 900, "back"]]),
             B("In the code, a new method makes the exception and returns it. The check now has twenty-one bytes, and fits at each site.",
               mark=["card"], line=[4, 5, 6, 7], notes=[["right", "shortCheck (21 bytes): inline", "mint"]]),
             B("The word hot in the output means little. C2 prints it for each normal yes, also at a rare site.",
               mark=["hattie"], line=[5]),
         ]},
        # ---- part 1: what C2 can do after the copy
        {"part": 1, "title": "With both lines on one card, no bowl",
         "chips": ["`new Range(low, high)`", "C2 sees through the copy", "The object can go away"],
         "show": CORE + ["card"],
         "set": {"hattie": {"bowl": True}},
         "code": {"title": "AfterInlineDemo.java", "lines": [
             "static Range range(long words) {",
             "  return new Range(words * 60 / 300,",
             "                   words * 60 / 200); }",
             "",
             "static long spread(long words) {",
             "  Range r = range(words);",
             "  return r.high() - r.low();",
             "}"]},
         "beats": [
             B("The page says: put the batter in a bowl. The card says: take it out of the bowl again.",
               mark=["card"]),
             B("Now both lines are on one card. Hattie puts the batter directly on the fish, with no bowl.",
               mark=["hattie"], set={"hattie": {"bowl": False}}),
             B("In the code, the bowl is a small object. The method `range` makes it, and its caller needs only two numbers of it.",
               mark=["card"], line=[0, 1, 2, 5, 6]),
             B("After the copy, C2 sees both methods as one piece. It sees that the object never leaves `spread`.",
               mark=["hattie"], line=[4, 5, 6]),
             B("So C2 made no object, and kept the two numbers in registers.",
               mark=["hattie"], notes=[["low", "no object on the heap", "mint"]]),
         ]},
        {"part": 1, "title": "A method that C2 does not copy is a wall",
         "chips": ["Escape analysis", "0.0 or 32.0 bytes a call", "At most 15 methods deep"],
         "show": CORE + ["card"],
         "code": {"title": "Output of AfterInlineDemo", "lines": [
             "range() inlined        0.0 bytes a call",
             "range() not inlined   32.0 bytes a call"]},
         "beats": [
             B("The demo counts the bytes that each call puts on the heap. The second JVM has a flag that forbids the copy of `range`.",
               mark=["card"], line=[0, 1]),
             B("With the copy, each call put zero bytes on the heap. With no copy, each call put thirty-two bytes.",
               mark=["card"], line=[0, 1], notes=[["left", "not inlined: 32.0 bytes", "danger"], ["right", "inlined: 0.0 bytes", "mint"]]),
             B("The name of this check is escape analysis. Does an object get out of the code that C2 sees?",
               mark=["hattie"], notes=[["low", "escape analysis", "sand"]]),
             B("C2 can answer only when the methods are copied in. A method that it does not copy is a wall.",
               mark=["book"]),
             B("The copy helps other work too. C2 can calculate with a constant from the caller, and take a fixed check out of a loop.",
               mark=["hattie"]),
             B("There is a limit. C2 stops after fifteen methods inside each other, and it does not copy a method with large machine code.",
               mark=["hattie"], notes=[["low2", "the limit: 15 deep", "plain"]]),
             B("So tiny methods are not the goal. Write clear methods, and look at the few that a profile shows.",
               mark=["hattie"]),
         ]},
        # ---- part 2: types at a call site
        {"part": 2, "title": "One or two bottles stand next to her hand",
         "chips": ["`b.millis()` on an interface", "One type: monomorphic", "Two types: bimorphic"],
         "show": CORE + ["sauce"],
         "code": {"title": "Output of TypeProfileDemo", "lines": [
             "one type",
             "   Paragraph::millis   inline (hot)",
             "two types",
             "   Heading::millis     inline (hot)",
             "   Paragraph::millis   inline (hot)"]},
         "beats": [
             B("The fish is in the oil. Which sauce does Kenny want?",
               mark=["kenny"]),
             B("Nearly all guests take the red sauce. So the bottle stands next to her hand, and she only looks: red?",
               mark=["sauce"], set={"sauce": {"n": 1}}),
             B("In the code, the loop calls `millis()` on each block. `Block` is an interface, so the source code does not say which method runs.",
               mark=["hattie"], line=[1]),
             B("C2 reads the profile of C1: which types came to this call site?",
               mark=["sauce"]),
             B("With one type, C2 copies its method in, with a quick check in front. Such a call is monomorphic.",
               mark=["sauce"], line=[0, 1], notes=[["left", "one type: monomorphic", "mint"]]),
             B("A second bottle finds its place too. With two types, C2 copies both in with two checks, and the call is bimorphic.",
               mark=["sauce"], set={"sauce": {"n": 2}}, line=[2, 3, 4], notes=[["right", "two types: bimorphic", "mint"]]),
         ]},
        {"part": 2, "title": "For the third sauce, she walks to the shelf",
         "chips": ["Three types: megamorphic", "A virtual call", "Three types cost some times more"],
         "show": CORE + ["sauce"],
         "set": {"sauce": {"n": 3}},
         "code": {"title": "TypeProfileDemo and MegamorphicBench", "lines": [
             "three types",
             "   Block::millis",
             "   failed to inline: virtual call",
             "three, one with 96%",
             "   Paragraph::millis   inline (hot)",
             "one type:     764 to 877 ns",
             "two types:  1,121 to 1,570 ns",
             "three types: 4,150 to 4,542 ns"]},
         "beats": [
             B("With a third bottle, Hattie gives up, and she walks to the shelf each time.",
               mark=["hattie"], move=[["hb", "req", 900], ["hb", "req", 2300, "back"]]),
             B("With three or more types, the call is megamorphic. C2 makes a virtual call: the program looks up the method in the class of the object each time.",
               mark=["sauce"], line=[0, 1, 2], notes=[["left", "three types: megamorphic", "danger"]]),
             B("If one type has ninety percent or more, C2 still copies that one in.",
               mark=["sauce"], line=[3, 4]),
             B("Now make a guess: what does the third type cost? A benchmark reads a document of one thousand twenty-four blocks.",
               mark=["hattie"]),
             B("One type took seven hundred sixty-four to eight hundred seventy-seven nanoseconds. Three types took four thousand one hundred fifty to four thousand five hundred forty-two.",
               mark=["sauce"], line=[5, 7], notes=[["right", "3 types: 4,150 to 4,542 ns", "danger"]]),
             B("The Mac had much other work, so use only the order: three types cost some times more.",
               mark=["sauce"], line=[5, 6, 7]),
             B("The word final does not help, because C2 must still know which class comes. This matters only in a loop with millions of laps.",
               mark=["sauce"]),
         ]},
        # ---- part 3: uncommon traps and deoptimization
        {"part": 3, "title": "Kenny wants rice, and her card has no line",
         "chips": ["`if (folded[i])`, never true", "C2 leaves the branch out", "An uncommon trap in its place"],
         "show": CORE + ["rice"],
         "set": {"rice": {"state": "off"}},
         "code": {"title": "DeoptDemo.java", "lines": [
             "long ms = blocks[i].millis();",
             "  // call site: which types?",
             "if (folded[i]) total += GLANCE_MILLIS;",
             "  // branch: ever taken?",
             "else total += ms;"]},
         "beats": [
             B("Kenny takes red sauce, but he does not want chips. He wants rice.",
               mark=["kenny"], move=[["hk", "req", 500, "back"]]),
             B("Nobody ever asked for rice. So her card says only: put the chips next to the fish.",
               mark=["hattie"]),
             B("C2 does the same. It makes code only for what the profile shows, and for all other cases it puts an uncommon trap.",
               mark=["hattie"], notes=[["low", "an uncommon trap", "sand"]]),
             B("In the demo loop, no block is folded in phase one, and the document has only paragraphs.",
               mark=["hattie"], line=[0, 2, 4]),
             B("In phase two, one block is folded. In phase three, headings and quotes come.",
               mark=["rice"], line=[2, 3], set={"rice": {"state": "on"}}),
         ]},
        {"part": 3, "title": "She goes back to the book at the exact line",
         "chips": ["`unstable_if` and `class_check`", "Deoptimization", "New code after 4 ms"],
         "flat": {"code": {"title": "Output of DeoptDemo, shortened", "lines": [
             "phase 2: one folded block per document",
             "  ... readingMillis ... trap_bci=27",
             "      unstable_if reinterpret",
             "  33  24  4  ...readingMillis (52 bytes)",
             "      made not entrant: uncommon trap",
             "  37  27  4  ...readingMillis (52 bytes)",
             "phase 3: headings and quotes arrive",
             "  ... readingMillis ... trap_bci=16",
             "      class_check maybe_recompile",
             "  43  27  4  ...readingMillis (52 bytes)",
             "      made not entrant: uncommon trap",
             "  43  33  4  ...readingMillis (52 bytes)"]}},
         "beats": [
             B("Hattie does not guess. She puts the card away, takes the book, and goes on from the exact line where she was.",
               line=[0]),
             B("In phase two, the trap is an unstable if. C2 left out the branch at instruction twenty-seven: the if of folded.",
               line=[1, 2]),
             B("The JVM moves the call to the interpreter, at the exact instruction, with all its local variables. This step is called deoptimization.",
               line=[3, 4]),
             B("Then the method gets a new profile, and C2 compiles it again. The new code was there after four milliseconds.",
               line=[5]),
             B("In phase three, the trap is a class check at instruction sixteen: the call of `millis()`. A new type came.",
               line=[7, 8]),
             B("Here the new code was there after less than one millisecond. Kenny gets his rice, and the sum stays correct.",
               line=[9, 10, 11]),
         ]},
        {"part": 3, "title": "Some traps are normal, and some need a look",
         "chips": ["Traps after a start: normal", "The same trap for hours: look", "A limit of 400 compiles"],
         "show": CORE + ["rice"],
         "set": {"rice": {"state": "done"}},
         "code": {"title": "Where to look", "lines": [
             "Java Flight Recorder view:",
             "  deoptimizations-by-reason",
             "",
             "globals.hpp:",
             "  PerMethodRecompilationCutoff",
             "  // 400 compiles, then interpreter"]},
         "beats": [
             B("Kenny got his rice. Hattie lost two steps, and not the order.",
               mark=["rice"], move=[["hr", "back", 800]]),
             B("Some traps after a start are normal. They are normal too when a new kind of input comes the first time.",
               mark=["hattie"], notes=[["left", "after a start: normal", "mint"]]),
             B("The same method again and again, hours after the start, is worth a look.",
               mark=["hattie"], notes=[["right", "for hours: look at it", "danger"]]),
             B("Java Flight Recorder has a view for it: deoptimizations by reason.",
               mark=["book"], line=[0, 1]),
             B("The JVM also has a limit. After four hundred compiles of one method, the method stays in the interpreter.",
               mark=["book"], line=[3, 4, 5]),
             B("The test Mac did not measure this limit. The source is a flag of the JVM.",
               mark=["book"], line=[4]),
         ]},
        # ---- part 4: intrinsics
        {"part": 4, "title": "A machine built for one job",
         "chips": ["An intrinsic", "Ready machine code", "Three JDK methods"],
         "show": CORE + ["fry"],
         "code": {"title": "Output of IntrinsicsDemo", "lines": [
             "java.lang.Long::bitCount (61 bytes)",
             "                (intrinsic)",
             "java.lang.Math::addExact (32 bytes)",
             "                (intrinsic)",
             "java.util.Arrays::equals (43 bytes)",
             "                (intrinsic)"]},
         "beats": [
             B("Kenny says: some chips too, please, for the trip. A new cook takes a knife now.",
               mark=["kenny"], move=[["hk", "req", 900, "back"]]),
             B("Hattie pulls the lever of the press, one time. Somebody built this machine for one job only.",
               mark=["fry"], move=[["hf", "back", 900]]),
             B("In the code, that is an intrinsic. Its Java code is in the JDK, but C2 does not compile that code.",
               mark=["fry"], notes=[["low", "the press: an intrinsic", "sand"]]),
             B("C2 puts in machine code that people wrote by hand.",
               mark=["fry"], line=[1, 3, 5]),
             B("The report service uses three. `bitCount` counts the text styles, `addExact` adds the words, and `equals` compares two texts.",
               voice="The report service uses three. Bit count counts the text styles, add exact adds the words, and equals compares two texts.",
               mark=["fry"], line=[0, 2, 4]),
             B("The size in bytes does not matter here. Sixty-one bytes are above the limit of thirty-five, but C2 does not copy them.",
               mark=["fry"], line=[0]),
         ]},
        {"part": 4, "title": "Your own loop is eight to twelve times slower",
         "chips": ["`HandLoopDemo`, two texts of 64 KB", "8 to 12 times as fast", "`@IntrinsicCandidate`: no promise"],
         "show": CORE + ["fry"],
         "code": {"title": "HandLoopDemo, on the test Mac", "lines": [
             "your loop:      19 to 41 us",
             "Arrays.equals:  2.3 to 4.1 us",
             "",
             "// Kotlin gets the same code:",
             "a.contentEquals(b)  // Arrays.equals",
             "n.countOneBits()    // Long.bitCount"]},
         "beats": [
             B("Now make a guess: your own loop compares two equal texts of sixty-four kilobytes. How much slower is it?",
               mark=["hattie"]),
             B("Your loop took nineteen to forty-one microseconds. `Arrays.equals` took two point three to four point one.",
               voice="Your loop took nineteen to forty-one microseconds. Arrays dot equals took two point three to four point one.",
               mark=["fry"], line=[0, 1], notes=[["left", "own loop: 19 to 41 us", "danger"], ["right", "Arrays.equals: 2.3 to 4.1 us", "mint"]]),
             B("In each run, the method of the JDK was eight to twelve times as fast. The loop looks at one byte in each lap, and the ready code looks at many bytes in one step.",
               mark=["fry"], line=[0, 1]),
             B("Kotlin gets the same code. `contentEquals` calls `Arrays.equals`, and `countOneBits` calls `Long.bitCount`.",
               voice="Kotlin gets the same code. Content equals calls Arrays dot equals, and count one bits calls Long dot bit count.",
               mark=["fry"], line=[3, 4, 5]),
             B("In the JDK source, such methods have the annotation intrinsic candidate. A JVM is free to use the Java code, so this is no promise for each processor.",
               mark=["book"]),
         ]},
        {"part": 4, "title": "Kenny is on the last boat",
         "chips": ["Keep the rare text out", "Count the types at a hot call", "Call the method of the JDK"],
         "show": CORE + ["fry"],
         "set": {"hattie": {"cone": True, "fish": False}},
         "beats": [
             B("The boat leaves, and Kenny eats his fish in the wind.",
               mark=["boat"], move=[["hk", "back", 400], ["kb", "back", 1800]]),
             B("Hattie kept the fire text on its own page, kept two bottles at hand, and used the press.",
               mark=["hattie"], notes=[["low", "small, few types, ready code", "mint"]]),
             B("In your code, look for a long error text in a hot method, and for a hot call with three types.",
               mark=["hattie"]),
             B("Also look for the same trap hours after the start, and for your own loop over bytes.",
               mark=["fry"]),
         ]},
    ],
}

out = ROOT / "content/story/perf-02.json"
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
