#!/usr/bin/env python3
"""The story video of mem-02, "Allocation, TLABs and escape analysis": writes content/story/mem-02.json
(rules: brief/STORY.md).

The plan:
- The place: your vineyard, on the last day of the harvest.
- The people: Andy with his team of pickers (the threads), and Teresa, who has the scale (the counter of allocated
  bytes).
- The stake: the frost comes tonight, and these grapes pay the team for the full year. The work stops again and again.
- The steps of the idea: a piece of eden for each thread, the TLAB, and the three steps of new; count the bytes of a
  piece of code with ThreadMXBean, and its two traps; escape analysis removes an object that stays in a method, but only
  after C2; boxes, copies and strings make most of the bytes (the four parts of the lesson, in order).
- The first fix that fails: a basket for each picker (a TLAB). The picking is fast now, so the tub is full even sooner.
- The turn: Teresa weighs before and after each part of the work, and she finds the gift boxes: hidden objects.
- The real thing: TlabDemo (236 TLABs, 500 KB each), SharedEdenDemo (93 to 103 ms or 6.9 to 9.1 s),
  getCurrentThreadAllocatedBytes (1,048,592 bytes, 7,456 then 0, -1 on a virtual thread), sumPoints and EscapeDemo
  (10,137,816 bytes, then 0; 32,000,000 with -XX:-DoEscapeAnalysis), totals.merge (1,209,912 bytes or about 4,000).
- The cost or the limit: one new is cheap, and you pay later with a full eden; the zero of escape analysis comes only
  after C2, so a test must not need it; a captured object escapes.
- The return: the last vine is empty before the frost. In your code, look for the lines that box each number, in hot
  loops and in the code of each request.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


BASE = ["vines", "team", "teresa", "tub", "crate"]

STORY = {
    "slug": "mem-02", "lesson": "mem-02", "section": 0,
    "title": "A vineyard before the frost: how new objects get memory, and which lines make them",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric vineyard. Three pickers stand between a row of vines and a woman with a scale. "
           "A large wooden tub is at the back, and a crate of grapes is at the front.",
    "legend": [["a bunch of grapes", "mine"], ["a stop", "kill"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]},
        "low": {"wide": [0, 206]},
    },
    "things": {
        "vines": {"kind": "VineRow", "at": [-13, 0], "name": "Vines", "tag": "over"},
        "team": {"kind": "PickerTeam", "at": [0, 0], "name": "Andy's team", "opts": {"fill": 1}},
        "teresa": {"kind": "GrapeScale", "at": [13, 0], "name": "Teresa",
                   "opts": {"shirt": "pink", "skin": "deep", "hair": "#2a211b", "bun": True}},
        "tub": {"kind": "GrapeTub", "at": [0, 13], "name": "Tub", "tag": "over", "opts": {"level": 1}},
        "crate": {"kind": "GrapeCrate", "at": [0, -13], "name": "Crate"},
    },
    "links": {
        "vt": ["vines", "team"], "tb": ["team", "tub"], "ts": ["team", "teresa"], "tc": ["team", "crate"],
    },
    "steps": [
        # ---- part 0: the TLAB
        {"part": 0, "title": "The frost comes, and the pickers wait at the tub",
         "chips": ["Your vineyard", "The last day of the harvest", "One shared tub"],
         "show": BASE,
         "beats": [
             B("It is the last day of the harvest, and the frost comes tonight. These grapes pay Andy's team for the full year.",
               mark=["vines"], move=[["vt", "mine", 600]]),
             B("Each picker runs to the tub with each bunch. At the tub, they wait for each other.",
               mark=["tub"], move=[["tb", "mine", 300], ["tb", "mine", 800], ["tb", "mine", 1300]]),
             B("In the code, a picker is a thread, and a bunch of grapes is a new object.",
               mark=["team"], notes=[["left", "a picker is a thread", "sand"]]),
             B("The tub is eden, the part of the heap for new objects. All threads share eden.",
               mark=["tub"], notes=[["left", "a picker is a thread", "sand"], ["right", "the tub is eden", "sand"]]),
             B("If each `new` takes its memory directly from eden, the threads must take turns.",
               "If each new takes its memory directly from eden, the threads must take turns.",
               mark=["tub"], move=[["tb", "kill", 300, "back"]]),
         ]},
        {"part": 0, "title": "A basket for each picker: the TLAB",
         "chips": ["Thread-local allocation buffer", "`new`: three small steps", "No lock"],
         "show": BASE,
         "set": {"team": {"baskets": True, "fill": 1}},
         "code": {"title": "new in a TLAB: the fast path", "lines": [
             "1. Does the object fit between",
             "   top and the end?",
             "2. If it fits, move top forward",
             "   by the size of the object.",
             "3. Write the header, and set the",
             "   fields to zero.",
             "",
             "Full TLAB: take a new one from eden."]},
         "beats": [
             B("So everyone gets a basket, and a picker walks to the tub only when the basket is full.",
               mark=["team"], set={"team": {"baskets": True, "fill": 2}}, move=[["vt", "mine", 300], ["vt", "mine", 1200]]),
             B("In the code, the basket is a TLAB, a thread-local allocation buffer. A thread takes a large piece of eden for itself, one time.",
               "In the code, the basket is a T LAB, a thread-local allocation buffer. A thread takes a large piece of eden for itself, one time.",
               mark=["team"], notes=[["left", "a basket is a TLAB", "sand"]]),
             B("No other thread uses that piece. So `new` needs no lock.",
               "No other thread uses that piece. So new needs no lock.", mark=["team"]),
             B("In a TLAB, `new` is three small steps. First: does the object fit between the pointer top and the end?",
               "In a T LAB, new is three small steps. First: does the object fit between the pointer top and the end?",
               mark=["team"], line=[0, 1]),
             B("Second: if it fits, move top forward by the size of the object.", mark=["team"], line=[2, 3]),
             B("Third: write the header, and set the fields to zero. The source code of JDK twenty-five has this fast path in five lines.",
               "Third: write the header, and set the fields to zero. The source code of J D K twenty-five has this fast path in five lines.",
               mark=["team"], line=[4, 5]),
             B("When the TLAB is full, the thread goes to the shared eden for a new one.",
               "When the T LAB is full, the thread goes to the shared eden for a new one.",
               mark=["tub"], line=[7], move=[["tb", "mine", 300]]),
         ]},
        {"part": 0, "title": "One visit to the tub for thirteen thousand arrays",
         "chips": ["`TlabDemo`", "236 TLABs, 118 MB", "8 threads: 93 ms or 6.9 s"],
         "show": BASE,
         "set": {"team": {"baskets": True, "fill": 2}},
         "code": {"title": "Measured on the test Mac, JDK 25", "lines": [
             "TlabDemo: 5,000,000 arrays of 40 bytes",
             "  thrds: 1 refills: 236   (118 MB)",
             "  one TLAB: 500 KB, 13,000 arrays",
             "",
             "SharedEdenDemo: 8 threads x 5,000,000",
             "  with TLABs:     93 to 103 ms",
             "  -XX:-UseTLAB:   6.9 to 9.1 s"]},
         "beats": [
             B("How frequently does a thread go back to eden? A demo made five million arrays of forty bytes, with G1.",
               mark=["team"], line=[0]),
             B("Before the second collection, one thread filled two hundred thirty-six TLABs, with one hundred eighteen megabytes together.",
               "Before the second collection, one thread filled two hundred thirty-six T LABs, with one hundred eighteen megabytes together.",
               mark=["team"], line=[1]),
             B("That is five hundred kilobytes for each TLAB, and thirteen thousand arrays for one visit to eden.",
               "That is five hundred kilobytes for each T LAB, and thirteen thousand arrays for one visit to eden.",
               mark=["tub"], line=[2]),
             B("Now make a guess: what does a shared eden cost? Eight threads made five million arrays each.",
               mark=["tub"], line=[4]),
             B("With TLABs, the first round took ninety-three to one hundred three milliseconds in three runs.",
               "With T LABs, the first round took ninety-three to one hundred three milliseconds in three runs.",
               mark=["team"], line=[5], notes=[["left", "with TLABs: 93 to 103 ms", "mint"]]),
             B("With the TLABs off, it took six point nine to nine point one seconds. The threads waited for each other.",
               "With the T LABs off, it took six point nine to nine point one seconds. The threads waited for each other.",
               mark=["tub"], line=[6], notes=[["left", "with TLABs: 93 to 103 ms", "mint"], ["right", "no TLAB: 6.9 to 9.1 s", "danger"]]),
             B("A very large object does not go into a TLAB. With G1, an object larger than half a region gets regions of its own.",
               "A very large object does not go into a T LAB. With G1, an object larger than half a region gets regions of its own.",
               mark=["tub"]),
         ]},
        {"part": 0, "title": "The picking is fast, so the tub fills sooner",
         "chips": ["One `new` is cheap", "A full eden starts a collection", "The allocation rate"],
         "show": BASE,
         "set": {"team": {"baskets": True, "fill": 3}},
         "beats": [
             B("They pick very fast now. So the tub is full even sooner.",
               mark=["tub"], set={"tub": {"level": 4}}, move=[["tb", "mine", 300], ["tb", "mine", 900]]),
             B("When the tub is full, all the pickers stop until it is empty.",
               mark=["team"], move=[["tb", "kill", 300, "back"]]),
             B("In the code, a full eden starts a garbage collection. So one `new` is cheap, and you pay later.",
               "In the code, a full eden starts a garbage collection. So one new is cheap, and you pay later.",
               mark=["tub"], notes=[["right", "a full eden: a collection", "danger"]]),
             B("The number to look at is the allocation rate: the bytes that your program allocates in one second.",
               mark=["tub"], notes=[["right", "a full eden: a collection", "danger"], ["low", "look at the allocation rate", "sand"]]),
             B("But nobody knows who fills the tub so fast.", mark=["team"]),
         ]},
        # ---- part 1: count the bytes
        {"part": 1, "title": "Teresa weighs before and after",
         "chips": ["`ThreadMXBean`", "`getCurrentThreadAllocatedBytes`", "1,048,592 bytes"],
         "show": BASE,
         "set": {"team": {"baskets": True, "fill": 2}, "tub": {"level": 2}},
         "code": {"title": "AllocationCounterDemo.java", "lines": [
             "var threads = (com.sun.management",
             "    .ThreadMXBean) ManagementFactory",
             "    .getThreadMXBean();",
             "long before = threads",
             "    .getCurrentThreadAllocatedBytes();",
             "byte[] photo = new byte[1 << 20];",
             "long bytes = threads.getCurrent...()",
             "    - before;          // 1,048,592"]},
         "beats": [
             B("So Teresa weighs the basket before one part of the work, and again after it.",
               mark=["teresa"], set={"teresa": {"grapes": True}}, move=[["ts", "mine", 300]]),
             B("In the code, the JVM has such a scale for each thread. It counts the bytes that the thread allocates.",
               mark=["teresa"], notes=[["right", "the scale is a counter", "sand"]]),
             B("You read it with `getCurrentThreadAllocatedBytes`, on the `ThreadMXBean` of the package `com.sun.management`.",
               "You read it with get current thread allocated bytes, on the thread M X bean of the package com dot sun dot management.",
               mark=["teresa"], line=[0, 1, 2, 3, 4]),
             B("Read the counter before the code, and after it. The difference is what the code allocated.",
               mark=["teresa"], line=[3, 4, 6, 7]),
             B("Here the code makes an array of one mebibyte. Make a guess: how many bytes does the counter show?",
               mark=["teresa"], line=[5]),
             B("One million forty-eight thousand five hundred ninety-two. That is the data, and sixteen bytes of header with the length.",
               mark=["teresa"], line=[7], set={"teresa": {"value": "1 MB"}}, notes=[["right", "1,048,576 + 16", "mint"]]),
             B("The demo also made one thousand `Long` objects, and the counter said twenty-four thousand bytes. A `Long` has twenty-four.",
               "The demo also made one thousand long objects, and the counter said twenty-four thousand bytes. A long object has twenty-four.",
               mark=["teresa"], notes=[["right", "1,048,576 + 16", "mint"], ["left", "1,000 Long: 24,000 bytes", "plain"]]),
         ]},
        {"part": 1, "title": "Weigh two times, on a platform thread",
         "chips": ["The first run pays the setup", "7,456 bytes, then 0", "A virtual thread: -1"],
         "show": BASE,
         "set": {"team": {"baskets": True, "fill": 2}, "tub": {"level": 2}, "teresa": {"grapes": True}},
         "code": {"title": "Output of AllocationCounterDemo", "lines": [
             "                          run 1    run 2",
             "new byte[1 MiB]       1,048,592 1,048,592",
             "Long.valueOf(i % 128)     7,456        0",
             "Long.valueOf(1_000 + i)  24,000   24,000",
             "\"img-\" + i           about 100,000 48,000",
             "",
             "on a virtual thread:         -1"]},
         "beats": [
             B("The scale has two traps. The first weight also has the weight of the new basket.",
               mark=["teresa"]),
             B("In the code, the first run also pays for the setup. The first `Long.valueOf` makes two hundred fifty-six objects, for the values minus one hundred twenty-eight to one hundred twenty-seven.",
               "In the code, the first run also pays for the setup. The first long value of makes two hundred fifty-six objects, for the values minus one hundred twenty-eight to one hundred twenty-seven.",
               mark=["teresa"], line=[2]),
             B("It keeps them: seven thousand four hundred fifty-six bytes. The second run allocated zero bytes, because each value was there.",
               mark=["teresa"], line=[2], notes=[["left", "run 1: 7,456, run 2: 0", "danger"]]),
             B("So measure two times, and use the second number.", mark=["teresa"], line=[0]),
             B("The second trap: on a virtual thread, the counter gives minus one. Measure on a platform thread.",
               mark=["team"], line=[6], notes=[["left", "run 1: 7,456, run 2: 0", "danger"], ["right", "virtual thread: -1", "danger"]]),
         ]},
        {"part": 1, "title": "A good test compares the bytes with the result",
         "chips": ["Warm up, then measure", "`long[500]`: 4,016 bytes", "GC log or JFR for the rate"],
         "show": BASE,
         "set": {"team": {"baskets": True, "fill": 2}, "tub": {"level": 2}, "teresa": {"grapes": True}},
         "code": {"title": "A test of allocation, in three steps", "lines": [
             "1. call the method one time, small input",
             "2. measure one call with the real input",
             "3. compare the bytes with the result",
             "",
             "returns a long[500]:  4,016 bytes",
             "allocates 1.5 MB:     objects that",
             "                      nobody asked for"]},
         "beats": [
             B("This gives you a good test, in three steps. Call the method one time with a small input, so that its classes are there.",
               mark=["teresa"], line=[0]),
             B("Then measure one call with the real input. At the end, compare the bytes with the size of the result.",
               mark=["teresa"], line=[1, 2]),
             B("A method that returns an array of five hundred `long` values needs four thousand sixteen bytes.",
               "A method that returns an array of five hundred long values needs four thousand sixteen bytes.",
               mark=["crate"], line=[4]),
             B("If it allocates one point five megabytes, it makes objects that nobody asked for.",
               mark=["crate"], line=[5, 6], notes=[["right", "1.5 MB for 4,016: look", "danger"]]),
             B("The counter tells you which code allocates. For the rate of the full program, use the GC log or Java Flight Recorder.",
               mark=["tub"], notes=[["low", "the rate: GC log or JFR", "sand"]]),
             B("Teresa weighs row after row. On one row, the scale says zero.", mark=["vines"]),
         ]},
        # ---- part 2: escape analysis
        {"part": 2, "title": "Andy eats each grape, and the scale says zero",
         "chips": ["A million points", "`p` never leaves the method", "Round 4: 0 bytes"],
         "show": BASE,
         "set": {"team": {"baskets": True, "fill": 1}, "tub": {"level": 2}},
         "flat": {"code": {"title": "EscapeDemo.java, and its output on the test Mac", "lines": [
             "static long sumPoints(int n) {",
             "    long s = 0;",
             "    for (int i = 0; i < n; i++) {",
             "        Point p = new Point(i, i + 1); // p never leaves",
             "        s += p.x() + p.y();",
             "    }",
             "    return s;",
             "}",
             "",
             "round 0:   10,137,816 bytes",
             "round 1:    8,912,864 bytes",
             "round 2:      262,112 bytes",
             "round 3:      262,112 bytes",
             "round 4:            0 bytes"]}},
         "beats": [
             B("On one row, Andy eats each grape on the spot. It never comes into a basket, so the scale never sees it.",
               line=[3]),
             B("In the code, this loop makes a point with two `long` fields, one million times.",
               "In the code, this loop makes a point with two long fields, one million times.", line=[2, 3, 4]),
             B("A `Point` is twelve, eight and eight, twenty-eight bytes, and that becomes thirty-two. So one call must allocate thirty-two million bytes.",
               "A point is twelve, eight and eight, twenty-eight bytes, and that becomes thirty-two. So one call must allocate thirty-two million bytes.",
               line=[3]),
             B("The demo calls it ten times, and counts each call. Make a guess for the later rounds.", line=[9]),
             B("Round zero allocated about ten million bytes, and round two two hundred sixty-two thousand.",
               line=[9, 10, 11, 12]),
             B("From round four, each call allocated zero bytes. The code still says `new`, and no byte goes to the heap.",
               "From round four, each call allocated zero bytes. The code still says new, and no byte goes to the heap.",
               line=[13]),
         ]},
        {"part": 2, "title": "C2 sees that the object never leaves",
         "chips": ["Escape analysis", "Scalar replacement", "`-XX:-DoEscapeAnalysis`"],
         "show": BASE,
         "set": {"team": {"baskets": True, "fill": 1}, "tub": {"level": 2}},
         "code": {"title": "EscapeDemo on the test Mac", "lines": [
             "Point p = new Point(i, i + 1);",
             "s += p.x() + p.y();",
             "",
             "C2: x and y in registers, no object",
             "",
             "-XX:-DoEscapeAnalysis:",
             "  each round: 32,000,000 bytes"]},
         "beats": [
             B("C2 does this. C2 is the compiler of the JVM for the code that runs most.",
               mark=["vines"], line=[0]),
             B("C2 asks if other code can see the object. The name of this check is escape analysis.",
               mark=["vines"], notes=[["left", "escape analysis", "sand"]]),
             B("Here `p` stays in the method. So C2 keeps `x` and `y` in registers of the processor, and makes no object.",
               "Here p stays in the method. So C2 keeps x and y in registers of the processor, and makes no object.",
               mark=["team"], line=[0, 1, 3]),
             B("That step is scalar replacement. In the story, the grape never comes into the basket.",
               mark=["team"], line=[3], notes=[["left", "escape analysis", "sand"], ["right", "scalar replacement", "sand"]]),
             B("With the flag do escape analysis turned off, each round allocated thirty-two million bytes.",
               mark=["tub"], line=[5, 6], set={"tub": {"level": 4}}),
             B("So do not change your code to remove a small object from a hot loop. The JIT compiler can remove it for you.",
               mark=["team"], set={"tub": {"level": 2}}, notes=[["low", "keep the small object", "mint"]]),
         ]},
        {"part": 2, "title": "Not in the first hour, so no test needs the zero",
         "chips": ["The interpreter and C1 make it", "Round 4, 4 and 6", "A limit: the result + 512"],
         "show": BASE,
         "set": {"team": {"baskets": True, "fill": 1}, "tub": {"level": 2}},
         "code": {"title": "EscapeDemo, three runs on the test Mac", "lines": [
             "round 0:   10,137,816 bytes",
             "round 1:    8,912,864 bytes",
             "first 0:   round 4, 4 and 6",
             "",
             "the tests of the lab allow:",
             "  the size of the result + 512 bytes"]},
         "beats": [
             B("But not in the first hour. Until Andy knows the row, each grape goes into the basket.",
               mark=["team"], set={"team": {"fill": 3}}, move=[["vt", "mine", 300], ["vt", "mine", 900]]),
             B("In the code, the interpreter and the first compiler, C1, make each object. The zero comes only after C2 compiled the method.",
               mark=["team"], line=[0, 1]),
             B("In three runs, the first zero came in round four, four and six.",
               mark=["teresa"], line=[2], notes=[["left", "first 0: round 4, 4 or 6", "danger"]]),
             B("So a test that asks for zero bytes can pass on your computer, and fail on a server with more load.",
               mark=["teresa"], notes=[["left", "first 0: round 4, 4 or 6", "danger"], ["right", "never test for 0 bytes", "danger"]]),
             B("Use a limit that does not need C2: the size of the result, and some room more.",
               mark=["teresa"], line=[4, 5]),
             B("The tests of the lab allow five hundred twelve bytes more than the result.",
               mark=["teresa"], line=[5]),
         ]},
        {"part": 2, "title": "A grape that leaves the row goes into the basket",
         "chips": ["A field, a return, a call", "`last = p`: 32,000,000", "Arrays over 64 elements"],
         "show": BASE,
         "set": {"team": {"baskets": True, "fill": 2}, "tub": {"level": 2}},
         "code": {"title": "When an object escapes", "lines": [
             "you store it in a field, an array",
             "  or a collection",
             "you return it",
             "you give it to a method that C2",
             "  did not copy into the caller",
             "",
             "last = p;   // in the loop:",
             "            // 32,000,000 bytes a round"]},
         "beats": [
             B("When Andy puts a grape in his pocket for later, it must go into the basket.",
               mark=["team"], move=[["vt", "mine", 300]]),
             B("In the code, an object escapes when you store it in a field, an array or a collection.",
               mark=["team"], line=[0, 1]),
             B("It also escapes when you return it, or when you give it to a method that C2 did not copy into the caller.",
               mark=["team"], line=[2, 3, 4]),
             B("The demo has a second form, with `last = p` in the loop. It allocated thirty-two million bytes in each round.",
               "The demo has a second form, with last equals p in the loop. It allocated thirty-two million bytes in each round.",
               mark=["tub"], line=[6, 7], set={"tub": {"level": 4}}, notes=[["right", "last = p: 32,000,000 B", "danger"]]),
             B("C2 also does not remove an array with more than sixty-four elements. The test Mac did not measure this, and the source is a flag of JDK twenty-five.",
               "C2 also does not remove an array with more than sixty-four elements. The test Mac did not measure this, and the source is a flag of J D K twenty-five.",
               mark=["tub"]),
             B("So who fills the tub? Teresa walks to the crate for the shop.", mark=["crate"]),
         ]},
        # ---- part 3: boxes, copies and strings
        {"part": 3, "title": "Each grape has its own gift box",
         "chips": ["A box around a `long`", "`totals.merge(...)`", "1,209,912 bytes, or 4,000"],
         "show": BASE,
         "set": {"team": {"baskets": True, "fill": 2}, "tub": {"level": 4}, "crate": {"wrapped": True}},
         "code": {"title": "HiddenAllocationDemo, 20,000 uploads", "lines": [
             "totals.merge(userIds[i], sizes[i],",
             "    Long::sum);  // boxes the key, the",
             "                 // size and the sum",
             "",
             "HashMap, Java:    1,209,912 bytes",
             "HashMap, Kotlin:  1,528,832 bytes",
             "long[500]:        about 4,000 bytes"]},
         "beats": [
             B("Teresa weighs the crate for the shop, and she laughs. Each grape is in a gift box, with a ribbon.",
               mark=["crate"], notes=[["left", "a grape in a box", "sand"]]),
             B("In the code, a box is an object around a primitive value, such as a `Long` around a `long`.",
               "In the code, a box is an object around a primitive value, such as a long object around a plain long.",
               mark=["crate"]),
             B("The report of a photo site adds the bytes of each user. This one line makes three boxes for each upload.",
               mark=["crate"], line=[0, 1, 2]),
             B("It boxes the key, the size and the sum, and no line says `new`.",
               "It boxes the key, the size and the sum, and no line says new.", mark=["crate"], line=[1, 2]),
             B("For twenty thousand uploads from five hundred users, the Java form allocated one million two hundred nine thousand nine hundred twelve bytes.",
               mark=["tub"], line=[4], notes=[["left", "a grape in a box", "sand"], ["right", "the map: 1,209,912 B", "danger"]]),
             B("The Kotlin form allocated more. It makes one more object of sixteen bytes for each call, to change the lambda into a Java `BiFunction`.",
               "The Kotlin form allocated more. It makes one more object of sixteen bytes for each call, to change the lambda into a Java bi function.",
               mark=["crate"], line=[5]),
             B("The user ids are zero to four hundred ninety-nine, so they can be the index of an array of five hundred `long` values.",
               "The user ids are zero to four hundred ninety-nine, so they can be the index of an array of five hundred long values.",
               mark=["crate"], line=[6], set={"crate": {"wrapped": False}}),
             B("The same totals then cost about four thousand bytes.",
               mark=["crate"], line=[6], set={"crate": {"wrapped": False}, "tub": {"level": 1}},
               move=[["tc", "mine", 300]], notes=[["right", "long[500]: about 4,000 B", "mint"]]),
         ]},
        {"part": 3, "title": "Copies and strings hide in lines with no new",
         "chips": ["`\"img-\" + id`: 48 bytes", "A lambda: 16 bytes", "Weigh, change one line, weigh"],
         "show": BASE,
         "set": {"team": {"baskets": True, "fill": 2}, "tub": {"level": 2}, "crate": {"wrapped": True}},
         "code": {"title": "Bytes for one upload, test Mac", "lines": [
             "totals.merge(...) on a HashMap   ~60",
             "\"img-\" + id                      48",
             "map on a list of Long            28",
             "a lambda with a local variable   16",
             "long[] totals                    0.2",
             "",
             "Java: long[]    Kotlin: LongArray"]},
         "beats": [
             B("Three more lines look free. A text like `\"img-\" + id` makes a string and its array: forty-eight bytes for each name.",
               "Three more lines look free. A text like image dash plus id makes a string and its array: forty-eight bytes for each name.",
               mark=["crate"], line=[1]),
             B("A `map` on a list of `Long` makes a new box for each value, and a new list.",
               "A map on a list of long objects makes a new box for each value, and a new list.",
               mark=["crate"], line=[2]),
             B("A lambda that uses a local variable is a new object each time: sixteen bytes.",
               mark=["crate"], line=[3]),
             B("The array of plain numbers cost zero point two bytes for one upload.",
               mark=["crate"], line=[4], set={"crate": {"wrapped": False}}),
             B("So in a hot loop, use a primitive array: `long[]` in Java, `LongArray` in Kotlin. For a key with three parts, use a record, and not a string.",
               "So in a hot loop, use a primitive array: a long array in Java, a LongArray in Kotlin. For a key with three parts, use a record, and not a string.",
               mark=["crate"], line=[6], notes=[["low", "primitive arrays, record keys", "mint"]]),
             B("Do not go after each allocation. A request that allocates fifty kilobytes is fine.",
               mark=["teresa"]),
             B("Start with the loops over large lists, and with the code that runs for each request. Measure, change one line, and measure again.",
               mark=["teresa"], notes=[["low", "measure, change, measure", "sand"]]),
         ]},
        # ---- the return
        {"part": 3, "title": "The last vine is empty before the frost",
         "chips": ["No lock for `new`", "Measure the second run", "No test needs the zero"],
         "show": BASE,
         "set": {"team": {"baskets": True, "fill": 2}, "tub": {"level": 1}, "crate": {"wrapped": False}},
         "beats": [
             B("The grapes go into the crate as they are. The tub has room, and the pickers do not stop.",
               mark=["tub"], move=[["tc", "mine", 300], ["tb", "mine", 1200]]),
             B("The last vine is empty before the frost.",
               mark=["vines"], set={"vines": {"grapes": 0}}),
             B("In your code, look for the lines that put each number in a box, in hot loops and in the code of each request.",
               mark=["crate"], notes=[["left", "a box for each number?", "sand"]]),
             B("Measure them with the counter of the thread: the second run, on a platform thread.",
               mark=["teresa"], notes=[["left", "a box for each number?", "sand"], ["right", "the second run", "sand"]]),
             B("And look for a test that needs zero bytes. Give it a limit from the size of the result.",
               mark=["teresa"], notes=[["left", "a box for each number?", "sand"], ["right", "the second run", "sand"],
                                       ["low", "no test needs 0 bytes", "danger"]]),
         ]},
    ],
}

SAY = {"C2": "C two", "C1": "C one", "G1": "G one"}
for st in STORY["steps"]:
    for bt in st["beats"]:
        v = bt.get("voice") or bt["say"]
        w = re.sub(r"\b(C2|C1|G1)\b", lambda m: SAY[m.group(1)], v)
        if w != v:
            bt["voice"] = w
    c = st.get("code")
    if c:
        assert len(c["lines"]) <= 8 and all(len(l) <= 44 for l in c["lines"]), (st["title"], [l for l in c["lines"] if len(l) > 44])
    f = (st.get("flat") or {}).get("code")
    if f:
        assert len(f["lines"]) <= 14 and all(len(l) <= 60 for l in f["lines"]), (st["title"], [l for l in f["lines"] if len(l) > 60])

out = ROOT / "content/story/mem-02.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
