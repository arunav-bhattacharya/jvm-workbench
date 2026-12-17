#!/usr/bin/env python3
"""The story video of perf-01, "From bytecode to machine code": writes content/story/perf-01.json (rules: brief/STORY.md).

The plan:
- The place: your pizzeria, on the first morning of a new cook. The same pizza is slow in the morning and fast at night.
- The people: Connie (the cook: the JVM that runs a method) and Cliff (the driver on the scooter: the user who waits).
- The stake: Cliff waits for each pizza in the morning, and the guests wait for Cliff. A load test in the first minute
  measures the slow cook, and you draw the wrong conclusion.
- The steps of the idea: the interpreter, C1 and C2 with a profile; the tiers and the count of calls; one line of
  -XX:+PrintCompilation; OSR, new code in the middle of a loop; made not entrant and deoptimization; the code cache;
  each new JVM starts cold (the seven parts of the lesson, in order).
- The first fix that fails: you tell Connie to be quick, and it does not help; then a larger wall for the notes, when
  the wall is half empty.
- The turn: let her count and write notes. Measure after the warm-up, read the log, and send the notes of an earlier
  run (an AOT cache) to the new shop.
- The real thing: WarmupDemo, TierStepsDemo, the log of Hot, javap -c, -Xlog:deoptimization, the code cache and the
  AOT cache commands, in code panels, with the numbers of the test Mac.
- The cost or the limit: C2 leaves out what never occurred, so a new type costs a trap and milliseconds; the code
  cache is full with no warning; an AOT cache fits one JAR and one JDK, and keeps no machine code.
- The return: Cliff leaves on time from the second shop. In your code, look for a measure in the first minute, a long
  loop in main, and the words after made not entrant.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = json.loads((ROOT / "content/lessons/perf-01.json").read_text())["stage"]

SPELL = [(r"\bC1\b", "C one"), (r"\bC2\b", "C two"), (r"\bOSR\b", "O S R"), (r"\bAOT\b", "A O T"),
         (r"\bJVM\b", "J V M"), (r"\bJDK\b", "J D K"), (r"\bJIT\b", "jit"), (r"\bJAR\b", "jar")]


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
THINGS["log"]["opts"]["lines"] = 4
THINGS["parcel"]["name"] = "A copy of the notes"
SLOTS = dict(ST["slots"])
SLOTS.update({"low2": {"wide": [0, 160]}})
CORE = ["oven", "connie", "cliff", "wall"]

STORY = {
    "slug": "perf-01", "lesson": "perf-01", "section": 0,
    "title": "A new cook gets fast: how the JVM turns bytecode into machine code",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ST["labels"], "alt": ST["alt"], "legend": ST["legend"], "view": ST["view"],
    "slots": SLOTS, "things": THINGS, "links": ST["links"],
    "steps": [
        # ---- part 0: interpreter, C1, C2
        {"part": 0, "title": "The same pizza is slow at nine, fast at night",
         "chips": ["The first morning of a new cook", "Nobody changed the recipe", "Cliff waits outside"],
         "show": CORE + ["card"],
         "set": {"connie": {"mode": "card", "pizzas": 0}, "wall": {"notes": 0}},
         "beats": [
             B("It is the first morning of your new cook in your pizzeria. Connie reads the recipe card, one line at a time, for each pizza.",
               mark=["connie"], move=[["kc", "req", 1600]]),
             B("Cliff sits on his scooter outside and waits. Each late pizza is a guest who waits too.",
               mark=["cliff"]),
             B("You tell Connie: be quick. It does not help, because she must read each line.",
               mark=["card"], notes=[["left", "be quick: no help", "danger"]]),
             B("At night, the same pizza is ready before Cliff has his helmet on. Nobody changed the recipe.",
               mark=["cliff"], set={"connie": {"mode": "heart", "pizzas": 3}, "cliff": {"boxes": 2, "sad": False}},
               move=[["cc", "back", 1200]], notes=[["right", "the same recipe, faster", "mint"]]),
             B("What did Connie do between the morning and the night?", mark=["connie"]),
         ]},
        {"part": 0, "title": "The same batch fell from 503 to 17 us",
         "chips": ["`readingSeconds(long words)`", "400 batches of 20,000 calls", "Two steps down"],
         "show": CORE + ["card"],
         "set": {"connie": {"mode": "card", "pizzas": 1}},
         "code": {"title": "WarmupDemo, on the test Mac", "lines": [
             "static long readingSeconds(long words) {",
             "  return (words * 60 + 237) / 238; }",
             "batch   1:    503 us",
             "batch   4:    215 us",
             "batch   5:     75 us",
             "batch  50:     58 us",
             "batch 100:     17 us",
             "batch 400:     16 us"]},
         "beats": [
             B("In the code, the pizza is a small method. It says how many seconds a person needs to read a document.",
               mark=["card"], line=[0, 1]),
             B("A demo calls it for twenty thousand documents, and measures the batch. Then it does the same batch again, four hundred times.",
               mark=["connie"], notes=[["low", "400 batches of 20,000 calls", "plain"]]),
             B("Batch one took five hundred three microseconds. Batch one hundred took seventeen.",
               mark=["connie"], line=[2, 6], notes=[["left", "batch 1: 503 us", "danger"], ["right", "batch 100: 17 us", "mint"]]),
             B("The time went down in two steps: one near batch five, and one near batch one hundred.",
               mark=["connie"], line=[4, 6]),
             B("Nobody changed a line. The program that runs your code changed.",
               mark=["connie"], set={"connie": {"mode": "heart", "pizzas": 3}}),
         ]},
        {"part": 0, "title": "A card, a note, then by heart",
         "chips": ["The interpreter, C1 and C2", "C1 code writes a profile", "The JIT works while you run"],
         "show": CORE + ["card"],
         "set": {"connie": {"mode": "card", "pizzas": 1}, "wall": {"notes": 0}},
         "code": {"title": "Measured on the test Mac", "lines": [
             "all tiers:          503 -> 16 us",
             "interpreter only:   625 to 1,196 us",
             "                    batch 400 no faster",
             "C1, no profile:     17 to 33 us",
             "                    (batch 12)"]},
         "beats": [
             B("In the code, Connie is the JVM. The compiler `javac` writes bytecode: short instructions for the JVM.",
               mark=["connie"], notes=[["low", "Connie is the JVM", "sand"]]),
             B("The card is the interpreter: it reads one instruction at a time, and does it. It is ready at once, and slow.",
               mark=["card"], notes=[["left", "the card: the interpreter", "sand"]]),
             B("The note is C1, a quick compiler. It makes machine code, and this code also takes notes.",
               mark=["wall"], set={"connie": {"mode": "note"}, "wall": {"notes": 1}}, move=[["cw", "write", 600]],
               notes=[["left", "the note: C1", "sand"]]),
             B("The notes are the profile. They say which branches ran, and which types came to each call.",
               mark=["wall"]),
             B("By heart is C2. It takes more time, it reads the profile, and it makes faster machine code.",
               mark=["connie"], set={"connie": {"mode": "heart", "pizzas": 2}}, notes=[["right", "by heart: C2", "mint"]]),
             B("C1 and C2 work while your program runs. So people call them the JIT: just in time.",
               mark=["connie"]),
             B("With the interpreter only, each batch took six hundred twenty-five to one thousand one hundred ninety-six microseconds. Batch four hundred was no faster.",
               mark=["card"], line=[1, 2]),
             B("With C1 and no profile, batch twelve took seventeen to thirty-three microseconds. For this short method, C2 did not win.",
               mark=["wall"], line=[3, 4]),
         ]},
        # ---- part 1: how many calls
        {"part": 1, "title": "She counts the orders before she writes a note",
         "chips": ["Five tiers, 0 to 4", "The JVM counts calls", "Count calls, not seconds"],
         "show": CORE + ["marks"],
         "set": {"connie": {"mode": "card", "pizzas": 1}, "wall": {"notes": 0}, "marks": {"marks": 3}},
         "code": {"title": "The tiers of HotSpot", "lines": [
             "tier 0  interpreter  counts calls, loops",
             "tier 1  C1           no profile",
             "tier 2  C1           counts only",
             "tier 3  C1           full profile",
             "tier 4  C2           uses the profile",
             "",
             "tier 3: 200 calls, checked each 128",
             "tier 4: 5,000 more, checked each 1,024"]},
         "beats": [
             B("Connie makes a mark for each order. One pizza in a week gets no note.",
               mark=["marks"], move=[["mc", "req", 900]]),
             B("After many marks, she writes a note and puts it on the wall. After many more, she knows the pizza by heart.",
               mark=["wall"], set={"connie": {"mode": "note"}, "wall": {"notes": 1}, "marks": {"marks": 8}}, move=[["cw", "write", 900]]),
             B("The JVM does the same. It compiles a method when the method was called often enough.",
               mark=["connie"], notes=[["low", "count calls, not seconds", "sand"]]),
             B("It has five levels, the tiers. Tier zero is the interpreter, tiers one to three are C1, and tier four is C2.",
               mark=["connie"], line=[0, 1, 2, 3, 4]),
             B("The limit for tier three is two hundred calls. But the interpreter looks at its counter only each one hundred twenty-eight calls.",
               mark=["marks"], line=[6]),
             B("The limit for tier four is five thousand more calls, and tier three looks each one thousand twenty-four calls.",
               mark=["marks"], line=[7], set={"marks": {"marks": 10}}),
         ]},
        {"part": 1, "title": "Three methods take three ways to C2",
         "chips": ["`TierStepsDemo`", "One `if`: C2 at call 5,376", "Numbers as a size, not a promise"],
         "show": CORE + ["marks"],
         "set": {"connie": {"mode": "note", "pizzas": 1}, "wall": {"notes": 2}, "marks": {"marks": 10}},
         "code": {"title": "Output of TierStepsDemo", "lines": [
             "words     tier 1 at call 128",
             "seconds   tier 3 at call 256,",
             "          tier 4 at call 1,280",
             "checked   tier 3 at call 256,",
             "          tier 4 at call 5,376"]},
         "beats": [
             B("Now make a guess: a method has one `if`. At which call does C2 take it?",
               mark=["marks"]),
             B("The method `checked` got tier three at call two hundred fifty-six, and tier four at call five thousand three hundred seventy-six.",
               mark=["wall"], line=[3, 4], notes=[["right", "C2: call 5,376", "mint"]]),
             B("That is the usual way. The demo waits for each compile, so the count is exact.",
               mark=["connie"], line=[3, 4]),
             B("The method `words` only reads a field. C2 cannot make it better, so it gets tier one and stays there.",
               mark=["connie"], line=[0]),
             B("The method `seconds` has no branch and no call. There is nothing to note, so it goes to C2 early.",
               mark=["connie"], line=[1, 2], set={"connie": {"mode": "heart", "pizzas": 2}}),
             B("In a real program, the compilers work in the background. When many methods wait, the JVM makes the limits higher.",
               mark=["connie"], notes=[["low", "a size, not a promise", "plain"]]),
             B("Old texts say ten thousand calls. That flag counts only when you turn the tiers off.",
               mark=["marks"], notes=[["low", "CompileThreshold: tiers off only", "plain"]]),
         ]},
        # ---- part 2: one line of PrintCompilation
        {"part": 2, "title": "Your log has one line for each compile",
         "chips": ["`-XX:+PrintCompilation`", "Time, number, flags, tier", "The digit is the tier"],
         "flat": {"code": {"title": "Output of Hot, with -XX:+PrintCompilation", "lines": [
             "59   23 %     3   ...Hot::readingMillis @ 11 (42 bytes)",
             "59   24       3   ...Hot::readingMillis (42 bytes)",
             "59   25 %     4   ...Hot::readingMillis @ 11 (42 bytes)",
             "61   26       4   ...Hot::readingMillis (42 bytes)",
             "63   24       3   ...Hot::readingMillis",
             "                     made not entrant: not used",
             "74   26       4   ...Hot::readingMillis",
             "                     made not entrant: uncommon trap"]}},
         "beats": [
             B("You want to know where Connie is tonight, so you read her log. In the code, the log comes from one flag: print compilation.",
               notes=[]),
             B("The demo method `readingMillis` adds up the reading time of the blocks of a document.",
               line=[0, 1, 2, 3]),
             B("Read the third line. Fifty-nine milliseconds after the start, compile number twenty-five started.",
               line=[2]),
             B("The percent sign says that it is for a loop. The four is the tier, so C2 did the work.",
               line=[2]),
             B("Forty-two bytes is the size of the bytecode. It is not the size of the machine code.",
               line=[2]),
             B("A second kind of line says that the JVM stopped the use of some code. The compile number connects the two lines.",
               line=[1, 4, 5]),
         ]},
        {"part": 2, "title": "Five flags, and two warnings",
         "chips": ["`%`, `s`, `!`, `b`, `n`", "Times change with each run", "Keep only your package"],
         "show": CORE + ["log"],
         "set": {"connie": {"mode": "note", "pizzas": 2}, "wall": {"notes": 3}},
         "code": {"title": "The flag places of a line", "lines": [
             "%   a compile for a loop",
             "s   a synchronized method",
             "!   a method with a try",
             "b   the program waited for it",
             "n   a method in C: System.arraycopy",
             "",
             "24 ... 3  started at 59 ms",
             "24 ... 3  not entrant at 63 ms"]},
         "beats": [
             B("Between the number and the tier, the line has five places for flags.",
               mark=["log"], line=[0, 1, 2, 3, 4], move=[["lc", "write", 600, "back"]]),
             B("The percent sign is a loop. The letter s is a synchronized method, and the exclamation mark is a method with a try.",
               mark=["log"], line=[0, 1, 2]),
             B("The letter b is a compile that the program waited for. The letter n is a method in C.",
               mark=["log"], line=[3, 4]),
             B("Compile twenty-four started at fifty-nine milliseconds. At sixty-three milliseconds, the JVM stopped its use.",
               mark=["log"], line=[6, 7], notes=[["left", "the number links two lines", "plain"]]),
             B("Another night has other times. So do not compare two logs line by line.",
               mark=["log"], notes=[["right", "each run differs", "danger"]]),
             B("The JVM also compiles its own methods. Keep only the lines with the name of your package.",
               mark=["connie"]),
         ]},
        # ---- part 3: OSR
        {"part": 3, "title": "Fifty pizzas in one order, and no note",
         "chips": ["`longLoop`: 50 million laps", "One call, far below 200", "The JVM counts laps too"],
         "show": CORE + ["order"],
         "set": {"connie": {"mode": "card", "pizzas": 1}, "wall": {"notes": 3}},
         "code": {"title": "Output of Hot and TierStepsDemo", "lines": [
             "22  15 %  3  ...Hot::longLoop @ 4",
             "22  17 %  4  ...Hot::longLoop @ 4",
             "",
             "scanBook  tier 3 at lap 60,416,",
             "          tier 4 at lap 101,376"]},
         "beats": [
             B("A school orders fifty pizzas in one order. It is only one mark, so there is no note yet.",
               mark=["order"], move=[["oc", "req", 900]]),
             B("In the code, the method `longLoop` is called one time. Its loop has fifty million laps.",
               mark=["order"], notes=[["low", "1 call, 50,000,000 laps", "plain"]]),
             B("Must she read the card all night? Connie counts the pizzas too, and not only the orders.",
               mark=["connie"]),
             B("The JVM counts the laps of a loop. A method with one long loop got tier three at lap sixty thousand four hundred sixteen.",
               mark=["connie"], line=[3], set={"connie": {"mode": "note", "pizzas": 2}}, notes=[["left", "tier 3 at lap 60,416", "sand"]]),
             B("It got tier four at lap one hundred one thousand three hundred seventy-six. The log shows a percent sign at both compiles.",
               mark=["connie"], line=[0, 1, 4], set={"connie": {"mode": "heart", "pizzas": 3}}, notes=[["right", "tier 4 at lap 101,376", "mint"]]),
         ]},
        {"part": 3, "title": "New code with a door at the loop",
         "chips": ["On-stack replacement, OSR", "`@ 4` is the door", "A loop in main measures OSR code"],
         "show": CORE + ["order"],
         "set": {"connie": {"mode": "heart", "pizzas": 3}, "wall": {"notes": 3}},
         "code": {"title": "javap -c, longLoop", "lines": [
             " 0: lconst_0",
             " 4: iload_2       // the door: loop top",
             " 5: ldc #13       // 50,000,000",
             " 7: if_icmpge 25  // leave the loop",
             "22: goto 4        // one more lap",
             "25: lload_0",
             "26: lreturn"]},
         "beats": [
             B("Between two pizzas, Connie puts the card down, and goes on from the note.",
               mark=["connie"]),
             B("Normal machine code starts at the first line of a method. That does not help a call at lap sixty thousand.",
               mark=["order"], line=[0]),
             B("So the JVM makes a second version, with its door at the top of the loop. It copies the local variables, and the call goes on there.",
               mark=["connie"], line=[1, 4], notes=[["low", "a door at the loop", "mint"]]),
             B("The name is on-stack replacement, OSR. The number after the at sign is the door: instruction four.",
               mark=["order"], line=[1], notes=[["left", "@ 4: the door", "sand"]]),
             B("This matters when you measure. A long loop in `main` measures the loop version of your code.",
               mark=["order"]),
             B("A service calls its methods many times, so it runs the normal version.",
               mark=["cliff"]),
         ]},
        # ---- part 4: made not entrant
        {"part": 4, "title": "A guest asks for no cheese",
         "chips": ["`b.millis()` with a new type", "C2 leaves out what never occurred", "Back to the interpreter"],
         "show": CORE + ["guest"],
         "set": {"connie": {"mode": "heart", "pizzas": 2}, "wall": {"notes": 3, "old": 0}},
         "code": {"title": "Words after made not entrant", "lines": [
             "not used",
             "  a newer compile took over: normal",
             "OSR invalidation of lower level",
             "  C2 loop code took over: normal",
             "uncommon trap",
             "  C2 left it out, and it occurred:",
             "  look at it"]},
         "beats": [
             B("For weeks, each guest wanted cheese. So Connie does not ask any more, she only throws the cheese on.",
               mark=["connie"]),
             B("In the code, the first documents have only paragraphs. The profile says: one type came to `millis()`.",
               mark=["wall"], notes=[["left", "one type: paragraphs", "plain"]]),
             B("So C2 makes code for paragraphs, and a trap for all other types.",
               mark=["connie"]),
             B("Now a guest says: no cheese, please. Connie stops, and takes the card again.",
               mark=["guest"], set={"connie": {"mode": "card", "pizzas": 1}}, move=[["gc", "req", 500]]),
             B("In the code, a document with headings and quotes came at seventy-four milliseconds. Both versions of C2 ended at the same time.",
               mark=["wall"], set={"wall": {"notes": 3, "old": 2}}, move=[["cw", "kill", 1200, "back"]],
               notes=[["right", "74 ms: two C2 versions end", "danger"]]),
             B("Not entrant means that no new call goes in. The log gives a reason, and three reasons are common.",
               mark=["wall"], line=[0, 2, 4]),
             B("Not used and OSR invalidation are normal. An uncommon trap is the one to look at.",
               mark=["wall"], line=[4, 5, 6]),
         ]},
        {"part": 4, "title": "Deoptimization costs time, and no result",
         "chips": ["`-Xlog:deoptimization=debug`", "The trap at the exact instruction", "A new compile at once"],
         "show": CORE + ["guest"],
         "set": {"connie": {"mode": "card", "pizzas": 1}, "wall": {"notes": 3, "old": 2}},
         "code": {"title": "Output of -Xlog:deoptimization", "lines": [
             "Hot.longLoop()J",
             "  trap_bci=7 osr_bci=4",
             "  unstable_if reinterpret",
             "Hot.readingMillis(...)J",
             "  trap_bci=27",
             "  class_check maybe_recompile"]},
         "beats": [
             B("The guest gets the right pizza. It only took longer.",
               mark=["guest"], move=[["gc", "back", 400, "back"]]),
             B("This is deoptimization. The trap gives the call back to the interpreter at the exact instruction, so the sum stays correct.",
               mark=["connie"], notes=[["low", "you lose milliseconds, no result", "sand"]]),
             B("A new compile started at once, with a new profile.",
               mark=["wall"], set={"connie": {"mode": "note", "pizzas": 2}, "wall": {"notes": 4, "old": 2}}, move=[["cw", "write", 600]]),
             B("The log does not say which instruction had the trap. A second flag tells more.",
               mark=["wall"], line=[0, 3]),
             B("Instruction seven of `longLoop` is the exit of the loop. The profile of C1 said that the exit was never used.",
               mark=["connie"], line=[1, 2]),
             B("Instruction twenty-seven of `readingMillis` is the call of `millis()`. A class check failed there.",
               mark=["guest"], line=[3, 4, 5]),
         ]},
        # ---- part 5: the code cache
        {"part": 5, "title": "The wall of notes is the code cache",
         "chips": ["240 MB reserved, in three parts", "`javac` used 5 MB", "About 2,100 compiled methods"],
         "show": CORE,
         "set": {"connie": {"mode": "heart", "pizzas": 2}, "wall": {"notes": 6, "old": 0}},
         "code": {"title": "Code cache at the end of javac", "lines": [
             "'non-profiled nmethods'",
             "    size=120032Kb used=502Kb",
             "'profiled nmethods'",
             "    size=120032Kb used=3164Kb",
             "'non-nmethods'",
             "    size=5712Kb used=1264Kb",
             "CodeCache: size=245776Kb",
             "    used=4930Kb free=240843Kb"]},
         "beats": [
             B("Soon the wall gets full of notes, and you plan to buy a larger wall. Wait, and count first.",
               mark=["wall"], set={"wall": {"notes": 12}}),
             B("In the code, the wall is the code cache. Compiled code lives there, in memory outside the heap.",
               mark=["wall"], notes=[["left", "the wall: the code cache", "sand"]]),
             B("With the tiers on, the JVM reserves two hundred forty megabytes, in three parts.",
               mark=["wall"], line=[6], notes=[["right", "240 MB reserved", "plain"]]),
             B("One part is for tier one and tier four, and one part is for the code with counters. A small part is for the JVM itself.",
               mark=["wall"], line=[0, 2, 4]),
             B("A compile of the lesson demos with `javac` used five megabytes of the two hundred forty.",
               mark=["wall"], line=[6, 7], notes=[["low", "javac: 5 MB of 240", "mint"]]),
             B("An nmethod is one compiled method. About two thousand one hundred of them were in the cache.",
               voice="An n method is one compiled method. About two thousand one hundred of them were in the cache.",
               mark=["wall"], line=[0, 2]),
         ]},
        {"part": 5, "title": "A small wall drops cold notes, with no warning",
         "chips": ["A 3 MB code cache", "About 850 methods stay", "`jcmd <pid> Compiler.codecache`"],
         "show": CORE + ["bin"],
         "set": {"connie": {"mode": "heart", "pizzas": 2}, "wall": {"notes": 12, "old": 4}},
         "code": {"title": "Ask a program that runs", "lines": [
             "jcmd -l",
             "jcmd <pid> Compiler.codecache",
             "",
             "// look at used before you change",
             "-XX:ReservedCodeCacheSize"]},
         "beats": [
             B("Now make the wall small. With three megabytes, the same `javac` worked, and kept only about eight hundred fifty compiled methods.",
               mark=["wall"], notes=[["left", "3 MB: about 850 methods", "sand"]]),
             B("Connie takes down the notes for pizzas that nobody orders now. The JVM threw cold code away, with no error and no warning.",
               mark=["bin"], set={"wall": {"notes": 8, "old": 0}}, move=[["bc", "kill", 900, "back"]]),
             B("The methods that it threw away ran in the interpreter again.",
               mark=["connie"], set={"connie": {"mode": "card", "pizzas": 1}}),
             B("With no room at all, the source of the JVM prints a warning: the code cache is full. Then the compiler stops.",
               mark=["wall"], notes=[["right", "CodeCache is full", "danger"]]),
             B("So ask a program that runs. The tool `jcmd` gives the process number, and then the state of the code cache.",
               mark=["wall"], line=[0, 1]),
             B("Look at used first. If it is far below size, a larger cache does not help.",
               mark=["wall"], line=[3, 4], notes=[["low", "look at used first", "mint"]]),
         ]},
        # ---- part 6: every new JVM starts cold
        {"part": 6, "title": "The second shop starts at the first card",
         "chips": ["Each restart, each new version", "Batch 1 again: 458 to 746 us", "Practice before the first user"],
         "show": CORE + ["card"],
         "set": {"connie": {"mode": "card", "pizzas": 0}, "wall": {"notes": 0, "old": 0}, "cliff": {"boxes": 0, "sad": True}},
         "beats": [
             B("On Saturday, you open a second shop. The new cook takes the card and reads the first line.",
               mark=["connie"], move=[["kc", "req", 900]]),
             B("In the code, all machine code is gone when the process ends. Each new JVM starts cold.",
               mark=["wall"], notes=[["left", "a new JVM: no notes", "danger"]]),
             B("Five starts of the same demo gave four hundred fifty-eight to seven hundred forty-six microseconds for batch one.",
               mark=["card"], notes=[["right", "batch 1: 458 to 746 us", "danger"]]),
             B("After a new version goes live, the first thousands of requests run in the interpreter and in C1.",
               mark=["cliff"]),
             B("The compilers need processor time too, and they take it from the same machine. A load test in the first minute measures this state.",
               mark=["oven"], notes=[["low", "measure after the warm-up", "sand"]]),
             B("The first answer: let the new cook make practice pizzas before the door opens, the same kinds that your guests order.",
               mark=["connie"], set={"connie": {"mode": "note", "pizzas": 3}, "wall": {"notes": 3}}),
         ]},
        {"part": 6, "title": "Connie sends her notes to the new shop",
         "chips": ["`-XX:AOTCacheOutput`, then `-XX:AOTCache`", "Batch 2: 68 to 83 us", "One JAR, one JDK"],
         "show": CORE + ["parcel"],
         "set": {"connie": {"mode": "card", "pizzas": 1}, "wall": {"notes": 0}, "cliff": {"boxes": 0, "sad": True}},
         "code": {"title": "JDK 25, WarmupDemo", "lines": [
             "java -XX:AOTCacheOutput=warm.aot \\",
             "     -cp warm.jar ...WarmupDemo",
             "java -XX:AOTCache=warm.aot \\",
             "     -cp warm.jar ...WarmupDemo",
             "",
             "batch 2, no file:   404 to 411 us",
             "batch 2, AOT cache:  68 to 83 us"]},
         "beats": [
             B("The second answer: Connie sends a copy of her notes. The new cook does not have to count first.",
               mark=["parcel"], set={"wall": {"notes": 6}}, move=[["pc", "write", 700]]),
             B("In the code, this is an AOT cache. The first command writes the file, and the second command uses it.",
               mark=["parcel"], line=[0, 1, 2, 3]),
             B("Batch two took sixty-eight to eighty-three microseconds, in place of four hundred four to four hundred eleven.",
               mark=["connie"], line=[5, 6], set={"connie": {"mode": "heart", "pizzas": 3}},
               notes=[["left", "no file: 404 to 411 us", "sand"], ["right", "AOT cache: 68 to 83 us", "mint"]]),
             B("The cache keeps loaded classes and the profiles of methods. It does not keep the machine code.",
               mark=["wall"], notes=[["low", "profiles, not machine code", "plain"]]),
             B("The limits: the program must be in a JAR, and the file fits only this JAR and this JDK.",
               mark=["parcel"], notes=[["low", "one JAR, one JDK", "danger"]]),
             B("Cliff leaves on time with the first order. A new JVM is cold, so warm it up before your users come.",
               mark=["cliff"], set={"cliff": {"boxes": 3, "sad": False}}, move=[["cc", "back", 600]]),
             B("In your code, look for a measure in the first minute and a long loop in `main`. In the log, read the words after made not entrant.",
               mark=["connie"]),
         ]},
    ],
}

out = ROOT / "content/story/perf-01.json"
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
