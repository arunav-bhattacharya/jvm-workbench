#!/usr/bin/env python3
"""The story video of mem-03, "Reachability: strong, soft, weak and phantom references": writes content/story/mem-03.json
(rules: brief/STORY.md).

The plan:
- The place: your small marina, in the evening before a storm.
- The people: Maggie, the harbour master (her pier is a GC root), and Neil, who has the old boat of his grandfather.
  The night crew is the garbage collector.
- The stake: the night crew takes each loose boat away. Neil's boat must stay, and the boats of the guests must not
  fill the marina.
- The steps of the idea: the GC keeps what a root can reach (roots, a ring of three, System.gc is a request); strong,
  soft, weak and phantom references and the ReferenceQueue; soft references make a bad cache; weak references, and
  the trap of WeakHashMap; close() and Cleaner (the five parts of the lesson, in order).
- The first fix that fails: rubber ropes (soft references) for the boats of all the guests. They hold too long, and
  then they all break in one night.
- The turn: ask for each rope: must I hold this boat, or do I only want to know it? Wool for a name card, a fixed list
  for the guests, a bell for a boat that is gone.
- The real thing: GcRootsDemo (kept, kept, kept, collected), ReferenceLadderDemo and the queue, the GC log of
  SoftCacheDemo (42M->42M, then 42M->1M), WeakHashMapDemo (0 and 1), CleanerDemo (only B is freed).
- The cost or the limit: no time for a collection; a soft cache keeps the heap full and then empties at one moment; a
  value that holds its key stays; a cleaner action that holds this never runs; a cleaner is only the net.
- The return: the storm passes, and Neil's boat is there. In your code, look for the path that holds an object that
  nobody needs.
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


BASE = ["neil", "pier", "crew", "ring", "guest"]

STORY = {
    "slug": "mem-03", "lesson": "mem-03", "section": 0,
    "title": "A marina before a storm: which reference holds an object, and which only knows it",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric marina. A harbour master stands on a wooden pier, with a sailing boat on each side of her. "
           "Three small boats are tied only to each other, and a red crew boat waits at the right.",
    "legend": [["the crew follows a rope", "req"], ["a rope breaks", "kill"], ["a message", "msg"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]},
        "low": {"wide": [0, 206]},
    },
    "things": {
        "neil": {"kind": "SailBoat", "at": [-13, 0], "name": "Neil's boat"},
        "pier": {"kind": "Pier", "at": [0, 0], "name": "Maggie's pier",
                 "opts": {"shirt": "yellow", "skin": "light", "hair": "#8a4b2a", "bun": True}},
        "crew": {"kind": "Ship", "at": [13, 0], "name": "Night crew", "opts": {"mat": {"top": "#f0796d", "side": "#b84a40"}}},
        "ring": {"kind": "BoatRing", "at": [0, 13], "name": "Three boats", "tag": "over"},
        "guest": {"kind": "SailBoat", "at": [0, -13], "name": "Guest boat",
                  "opts": {"mat": {"top": "#b9d6f3", "side": "#5d8fc7"}, "sail": "#fbe3ec"}},
    },
    "links": {
        "pn": ["pier", "neil"], "pg": ["pier", "guest"], "cp": ["crew", "pier"],
    },
    "steps": [
        # ---- part 0: the GC keeps what a root can reach
        {"part": 0, "title": "A storm comes, and the crew takes loose boats",
         "chips": ["Your marina", "The night crew", "Which boat stays?"],
         "show": BASE,
         "beats": [
             B("A storm comes to your marina. Tonight, the night crew takes away each boat that nothing holds.",
               mark=["crew"]),
             B("Neil is afraid for the old boat of his grandfather. Maggie, the harbour master, tells him how the crew works.",
               mark=["neil"]),
             B("They start at the pier, and they follow each rope. A boat that they find stays.",
               mark=["pier"], move=[["cp", "req", 300], ["pn", "req", 1500], ["pg", "req", 1500]]),
             B("In the code, a boat is an object, and a rope is a reference. The crew is the garbage collector, the GC.",
               "In the code, a boat is an object, and a rope is a reference. The crew is the garbage collector, the G C.",
               mark=["crew"], notes=[["left", "a rope is a reference", "sand"], ["right", "the crew is the GC", "sand"]]),
             B("You do not tell the GC that you are done with an object. It finds that out by itself, and it looks only for paths.",
               "You do not tell the G C that you are done with an object. It finds that out by itself, and it looks only for paths.",
               mark=["crew"]),
         ]},
        {"part": 0, "title": "The pier is a root, and the ring is garbage",
         "chips": ["Roots", "Can a root reach it?", "The GC counts no references"],
         "show": BASE,
         "code": {"title": "Roots, and the output of GcRootsDemo", "lines": [
             "a root: a local variable of a method",
             "        that runs now, a static field,",
             "        a reference in native code",
             "",
             "static field               kept",
             "through the static field   kept",
             "local variable             kept",
             "ring of three              collected"]},
         "beats": [
             B("In the code, the pier is a root: a place where the running program holds a reference directly.",
               mark=["pier"], line=[0], notes=[["left", "the pier is a root", "sand"]]),
             B("A root is a local variable of a method that runs now, a static field, or a reference in native code.",
               mark=["pier"], line=[0, 1, 2]),
             B("From the roots, the GC follows each reference, and then each reference in that object. It keeps each object that it finds.",
               "From the roots, the G C follows each reference, and then each reference in that object. It keeps each object that it finds.",
               mark=["pier"], move=[["pn", "req", 300], ["pg", "req", 300]], line=[4, 5, 6]),
             B("Those three boats are tied, but only to each other. Make a guess: does the crew take them?",
               mark=["ring"]),
             B("Yes, all three. No root leads to the ring, so the GC took it.",
               "Yes, all three. No root leads to the ring, so the G C took it.",
               mark=["ring"], set={"ring": {"gone": True}}, line=[7], notes=[["right", "ring of three: collected", "danger"]]),
             B("The GC does not count references. It asks one question: can a root reach this object?",
               "The G C does not count references. It asks one question: can a root reach this object?",
               mark=["crew"], line=[7]),
         ]},
        {"part": 0, "title": "Nobody knows when the crew comes",
         "chips": ["When the heap needs room", "`System.gc()` is a request", "`-XX:+DisableExplicitGC`"],
         "show": BASE,
         "set": {"ring": {"gone": True}},
         "code": {"title": "System.gc()", "lines": [
             "System.gc();   // a request",
             "",
             "no guarantee in its documentation",
             "-XX:+DisableExplicitGC: the JVM",
             "                        ignores it"]},
         "beats": [
             B("When does the crew come? When the marina needs room.", mark=["crew"]),
             B("In the code, the GC runs when the heap needs room. In a busy service, that can be many times in a second.",
               "In the code, the G C runs when the heap needs room. In a busy service, that can be many times in a second.",
               mark=["crew"]),
             B("In a quiet service, it can be not one time in an hour. So never make a plan that needs the time of a collection.",
               mark=["crew"], notes=[["low", "no plan on GC time", "danger"]]),
             B("`System.gc()` is a request. Its documentation gives no guarantee.",
               "System dot G C is a request. Its documentation gives no guarantee.", mark=["pier"], line=[0, 2]),
             B("With the flag disable explicit GC, the JVM ignores it. The demos use it, but do not use it in the code of a service.",
               "With the flag disable explicit G C, the JVM ignores it. The demos use it, but do not use it in the code of a service.",
               mark=["pier"], line=[3, 4]),
         ]},
        # ---- part 1: strong, soft, weak and phantom
        {"part": 1, "title": "Four kinds of rope, from steel to a bell",
         "chips": ["`java.lang.ref`", "As safe as its strongest path", "`get()` gives the object"],
         "show": BASE,
         "set": {"ring": {"gone": True}},
         "code": {"title": "ReferenceLadderDemo, G1, JDK 25", "lines": [
             "path        cleared            get()",
             "                               after 1 GC",
             "strong      never              the object",
             "Soft...     memory is short    the object",
             "Weak...     the next GC        null",
             "Phantom...  the next GC        null, also",
             "                               before"]},
         "beats": [
             B("Neil has a steel rope. In the code, that is a usual, strong reference, and the GC never cuts it.",
               "Neil has a steel rope. In the code, that is a usual, strong reference, and the G C never cuts it.",
               mark=["neil"], move=[["pn", "req", 300]], line=[2]),
             B("Sometimes you want to know an object, but not hold it. The package `java.lang.ref` has three kinds of reference object for that.",
               "Sometimes you want to know an object, but not hold it. The package java dot lang dot ref has three kinds of reference object for that.",
               mark=["pier"], line=[0]),
             B("A rubber rope is a `SoftReference`. It holds until the marina needs the place: the GC clears it when memory is short.",
               "A rubber rope is a soft reference. It holds until the marina needs the place: the G C clears it when memory is short.",
               mark=["guest"], line=[3]),
             B("A thread of wool is a `WeakReference`. You know the boat, but the next crew that finds it takes it.",
               "A thread of wool is a weak reference. You know the boat, but the next crew that finds it takes it.",
               mark=["guest"], line=[4], move=[["pg", "kill", 600]], notes=[["left", "weak: null after one GC", "danger"]]),
             B("The last one is only a bell, a `PhantomReference`. It never shows you the boat, and it rings when the boat is gone.",
               "The last one is only a bell, a phantom reference. It never shows you the boat, and it rings when the boat is gone.",
               mark=["pier"], line=[5, 6], move=[["pg", "msg", 300, "back"]]),
             B("An object is as safe as its strongest path from a root. The demo put an array behind each kind, and asked for one GC.",
               "An object is as safe as its strongest path from a root. The demo put an array behind each kind, and asked for one G C.",
               mark=["crew"], line=[1, 2, 3, 4, 5]),
         ]},
        {"part": 1, "title": "The bell rings on a queue",
         "chips": ["`ReferenceQueue`", "Weak and phantom came", "No time, from any collector"],
         "show": BASE,
         "set": {"ring": {"gone": True}},
         "code": {"title": "ReferenceLadderDemo.java", "lines": [
             "ReferenceQueue<byte[]> queue =",
             "    new ReferenceQueue<>();",
             "WeakReference<byte[]> weak =",
             "    new WeakReference<>(",
             "        new byte[1_000], queue);",
             "System.gc();   // a request, fine in a demo",
             "Reference<?> gone = queue.remove(500);",
             "              // the same object as weak"]},
         "beats": [
             B("For the bell, you give the reference a `ReferenceQueue`.",
               "For the bell, you give the reference a reference queue.", mark=["pier"], line=[0, 1, 2, 3, 4]),
             B("When the GC clears a reference, it puts the reference object on that queue, and your code can take it.",
               "When the G C clears a reference, it puts the reference object on that queue, and your code can take it.",
               mark=["pier"], line=[5, 6], move=[["pg", "msg", 300, "back"]], notes=[["right", "a message on a queue", "plain"]]),
             B("`queue.remove(500)` waits five hundred milliseconds at most. It gave back the same object as `weak`.",
               "Queue dot remove waits five hundred milliseconds at most. It gave back the same object as weak.",
               mark=["pier"], line=[6, 7]),
             B("In the demo, the weak and the phantom reference came to the queue. The soft one did not, because the heap had much room.",
               mark=["guest"]),
             B("The table gives no time, and no collector promises one. With Shenandoah, a different collector, the same demo also cleared the soft reference.",
               mark=["crew"], notes=[["right", "a message on a queue", "plain"], ["left", "no collector promises a time", "danger"]]),
             B("Rubber sounds good for the boats of the guests. So Maggie buys a lot of it.", mark=["guest"]),
         ]},
        # ---- part 2: soft references make a bad cache
        {"part": 2, "title": "Rubber ropes keep the marina full",
         "chips": ["A soft cache", "A heap of 64 MB", "Two photos of 40 MB"],
         "show": BASE,
         "set": {"ring": {"gone": False}},
         "code": {"title": "SoftCacheDemo", "lines": [
             "heap: 64 MB, G1, JDK 25",
             "",
             "a beach photo of 40 MB",
             "  behind a SoftReference",
             "",
             "then: decode a dog photo of 40 MB"]},
         "beats": [
             B("Now the old boats of all the guests stay. The marina is full, and the crew finds nothing to take.",
               mark=["guest", "ring"], move=[["cp", "req", 300]]),
             B("A `SoftReference` sounds right for a cache: keep the object if there is room.",
               "A soft reference sounds right for a cache: keep the object if there is room.", mark=["guest"], line=[3]),
             B("Its documentation promises one thing only. The JVM clears all soft references before it throws an `OutOfMemoryError`.",
               "Its documentation promises one thing only. The JVM clears all soft references before it throws an out of memory error.",
               mark=["crew"], notes=[["right", "one promise: before OOM", "sand"]]),
             B("So the demo makes the memory short. A heap of sixty-four megabytes keeps one photo of forty megabytes behind a soft reference.",
               mark=["guest"], line=[0, 2, 3]),
             B("Then it needs room for a second photo of forty megabytes. Make a guess: what does the GC do?",
               "Then it needs room for a second photo of forty megabytes. Make a guess: what does the G C do?",
               mark=["crew"], line=[5]),
         ]},
        {"part": 2, "title": "Then all the rubber ropes break at once",
         "chips": ["Two full GCs", "`42M->1M`", "Use a maximum size"],
         "show": BASE,
         "code": {"title": "The GC log on the test Mac", "lines": [
             "beach photo cached: true",
             "GC(5) Pause Full (G1 Compaction Pause)",
             "      42M->42M(64M) 1.493ms",
             "GC(6) Pause Full (G1 Compaction Pause)",
             "      42M->1M(64M) 2.096ms",
             "after decoding a 40 MB dog photo:",
             "  beach photo cached: false"]},
         "beats": [
             B("A full GC collects the complete heap while all threads stop. The first one kept the photo, and forty-two megabytes stayed in use.",
               "A full G C collects the complete heap while all threads stop. The first one kept the photo, and forty-two megabytes stayed in use.",
               mark=["crew"], line=[1, 2]),
             B("There was no room. So G1 did a second full GC, and that one cleared the soft reference.",
               "There was no room. So G one did a second full G C, and that one cleared the soft reference.",
               mark=["guest"], line=[3, 4, 6], set={"guest": {"gone": True}}, move=[["pg", "kill", 300]]),
             B("Now think of a thousand photos in such a cache. The cache keeps the heap full, so the GC has much work all the time.",
               "Now think of a thousand photos in such a cache. The cache keeps the heap full, so the G C has much work all the time.",
               mark=["crew"], notes=[["left", "the heap is always full", "danger"]]),
             B("Then all the rubber ropes break in the same minute. The cache becomes empty at one moment, when memory is short.",
               mark=["ring", "guest"], set={"ring": {"gone": True}},
               notes=[["left", "the heap is always full", "danger"], ["right", "then empty at one moment", "danger"]]),
             B("Then each request must decode its photo again, while the service is slow. And you cannot see how much heap you need.",
               mark=["pier"]),
             B("So Maggie writes a list with a fixed number of places. In the code, use a cache with a maximum size and a time limit for each entry.",
               mark=["pier"], set={"guest": {"gone": False}}, notes=[["low", "a cache with a maximum size", "mint"]]),
             B("You choose the size, and you give the heap room for it. But who reads the names on the boats?",
               mark=["guest"]),
         ]},
        # ---- part 3: weak references and WeakHashMap
        {"part": 3, "title": "A name card on wool leaves with its boat",
         "chips": ["`WeakHashMap`", "Weak keys, strong values", "Data on objects of other code"],
         "show": BASE,
         "set": {"ring": {"gone": True}, "guest": {"card": True}},
         "code": {"title": "WeakHashMapDemo.java", "lines": [
             "Map<Photo, Preview> previews =",
             "    new WeakHashMap<>();",
             "previews.put(beach, new Preview(160));",
             "beach = null;  // the photo is deleted:",
             "               // after a GC, size is 0"]},
         "beats": [
             B("For each guest boat, Maggie has a name card. She ties it with wool, so it does not hold the boat.",
               mark=["guest"]),
             B("In the code, use a weak reference to add data to an object that belongs to other code. Never use one for a cache.",
               mark=["guest"], notes=[["left", "weak: data on others", "sand"]]),
             B("`WeakHashMap` is a map with this idea. Its keys are weak, and its values are strong.",
               "A weak hash map is a map with this idea. Its keys are weak, and its values are strong.",
               mark=["pier"], line=[0, 1, 2]),
             B("When no other path leads to a key, the GC clears it. The next call of `size`, `get` or `put` then removes the entry.",
               "When no other path leads to a key, the G C clears it. The next call of size, get or put then removes the entry.",
               mark=["guest"], line=[3, 4], set={"guest": {"gone": True, "card": False}}, move=[["pg", "kill", 300]]),
             B("When the boat is gone, its card goes too.", mark=["guest"], line=[4]),
         ]},
        {"part": 3, "title": "A card with a steel rope keeps the boat",
         "chips": ["`Thumbnail` holds its photo", "`thumbnails left: 1`", "A value must not reach its key"],
         "show": BASE,
         "set": {"ring": {"gone": True}, "guest": {"card": True}},
         "code": {"title": "Output of WeakHashMapDemo", "lines": [
             "record Preview(int width)",
             "record Thumbnail(Photo source, int width)",
             "",
             "previews left:   0",
             "thumbnails left: 1"]},
         "beats": [
             B("But one card has a steel rope to its boat. The pier holds the card, and the card holds the boat.",
               mark=["guest"], move=[["pg", "req", 300]]),
             B("In the code, the demo has two maps with one photo each. A `Preview` has only a width.",
               "In the code, the demo has two maps with one photo each. A preview has only a width.",
               mark=["guest"], line=[0]),
             B("A `Thumbnail` has a field with its photo. So the map holds the thumbnail, and the thumbnail holds the key.",
               "A thumbnail has a field with its photo. So the map holds the thumbnail, and the thumbnail holds the key.",
               mark=["guest"], line=[1]),
             B("After the GC, the previews map had zero entries, and the thumbnails map had one.",
               "After the G C, the previews map had zero entries, and the thumbnails map had one.",
               mark=["guest"], line=[3, 4], notes=[["left", "thumbnails left: 1", "danger"]]),
             B("The path from the root is strong, and the entry stays as long as the map. Nobody knows why.",
               mark=["crew"], move=[["cp", "req", 300], ["pg", "req", 1200]]),
             B("So the value of a weak hash map must not have a path to its own key.",
               mark=["pier"], notes=[["left", "thumbnails left: 1", "danger"], ["low", "a value must not reach its key", "mint"]]),
         ]},
        {"part": 3, "title": "Weak listeners need an owner",
         "chips": ["A list of listeners", "A removed plugin stays", "`WeakListenerDemo`"],
         "show": BASE,
         "set": {"ring": {"gone": True}, "guest": {"card": True}},
         "code": {"title": "WeakListenerDemo, after a GC", "lines": [
             "a lambda that the owner holds:  there",
             "a lambda with a local variable: gone",
             "a lambda with no variable:      there",
             "  (the JVM keeps one object for it)"]},
         "beats": [
             B("A list of listeners has the same problem. A plugin registers to hear about each new thumbnail.",
               mark=["pier"]),
             B("If the list holds it strongly, a plugin that you removed stays in memory. With a `WeakReference` for each listener, it goes.",
               "If the list holds it strongly, a plugin that you removed stays in memory. With a weak reference for each listener, it goes.",
               mark=["guest"]),
             B("But then each owner must keep a reference to its listener. The demo registered three lambdas.",
               mark=["pier"], line=[0, 1, 2]),
             B("After a GC, the held one was there. The one that uses a local variable was gone.",
               "After a G C, the held one was there. The one that uses a local variable was gone.",
               mark=["guest"], line=[0, 1]),
             B("The third one uses no variable, so the JVM makes one object for it and keeps it. It stayed, but do not depend on that.",
               mark=["guest"], line=[2, 3], notes=[["right", "do not depend on it", "danger"]]),
             B("So ask for each rope: must I hold this boat, or do I only want to know it?", mark=["pier"]),
         ]},
        # ---- part 4: close() and Cleaner
        {"part": 4, "title": "The boat is gone, and its lamp still burns",
         "chips": ["Native memory", "`finalize()` is deprecated", "40 MB: one GC more"],
         "show": BASE,
         "set": {"ring": {"gone": True}, "guest": {"gone": True, "lamp": "on"}},
         "code": {"title": "FinalizerHeapDemo, 40 MB object", "lines": [
             "with finalize():  still there after",
             "                  one GC, gone at the",
             "                  second",
             "with a Cleaner:   gone at the first"]},
         "beats": [
             B("At the empty place, the lamp still burns. The crew does not see lamps.",
               mark=["guest"]),
             B("In the code, the lamp is native memory, such as the memory of a library in C. The GC does not see it.",
               "In the code, the lamp is native memory, such as the memory of a library in C. The G C does not see it.",
               mark=["guest"], notes=[["left", "the lamp: native memory", "sand"]]),
             B("When the GC takes the Java object, that memory stays in use. Some code must give it back.",
               "When the G C takes the Java object, that memory stays in use. Some code must give it back.",
               mark=["guest"]),
             B("`finalize()` was the first tool for this. Do not use it: it is deprecated, and Java will remove it.",
               "Finalize was the first tool for this. Do not use it: it is deprecated, and Java will remove it.",
               mark=["crew"], line=[0]),
             B("It also keeps objects longer. An object of forty megabytes with `finalize` was still there after one GC, and went at the second.",
               "It also keeps objects longer. An object of forty megabytes with finalize was still there after one G C, and went at the second.",
               mark=["crew"], line=[0, 1, 2]),
             B("With a `Cleaner`, it went at the first. A night guard walks along the places, and he looks for lamps that people forget.",
               "With a cleaner, it went at the first. A night guard walks along the places, and he looks for lamps that people forget.",
               mark=["pier"], line=[3]),
         ]},
        {"part": 4, "title": "The note of the guard must not hold the boat",
         "chips": ["`CLEANER.register(this, action)`", "A lambda that holds `this`", "A record that holds the handle"],
         "show": BASE,
         "set": {"ring": {"gone": True}, "guest": {"gone": True, "lamp": "on"}},
         "flat": {"code": {"title": "CleanerDemo.java, and its output on the test Mac", "lines": [
             "static class LambdaBuffer {             // buffer A",
             "    LambdaBuffer(String handle) {",
             "        this.handle = handle;",
             "        CLEANER.register(this, () -> free(this.handle));",
             "    }",
             "}",
             "static class RecordBuffer {             // buffer B",
             "    RecordBuffer(String handle) {",
             "        CLEANER.register(this, new Release(handle));",
             "    }",
             "    record Release(String handle) implements Runnable {...}",
             "}",
             "free B (the record holds the handle) on thread Cleaner-0",
             "20 collections are done"]}},
         "beats": [
             B("In the code, you register an object with a `Cleaner`, and you give it an action.",
               "In the code, you register an object with a cleaner, and you give it an action.", line=[3, 8]),
             B("When only phantom references lead to the object, the thread of the cleaner runs the action.", line=[12]),
             B("Here are two buffers, and one of them has a bug. The demo forgets both, and it asks for twenty collections.",
               line=[0, 6, 13]),
             B("Make a guess: which buffer does the cleaner free?", line=[0, 6]),
             B("Only buffer B. The record `Release` holds only the text of the handle.",
               "Only buffer B. The record release holds only the text of the handle.", line=[8, 10, 12]),
             B("Buffer A never came. Its lambda reads the field `handle`, and that is `this.handle`.",
               "Buffer A never came. Its lambda reads the field handle, and that is this dot handle.", line=[3]),
             B("So the cleaner holds the lambda, the lambda holds the buffer, and the GC can never take it.",
               "So the cleaner holds the lambda, the lambda holds the buffer, and the G C can never take it.", line=[3]),
             B("In Java, give the action a record or a static nested class. In Kotlin, give it a nested class.",
               line=[10]),
         ]},
        {"part": 4, "title": "The owner switches off the lamp: close()",
         "chips": ["`cleanable.clean()`", "try-with-resources, `use {}`", "`--finalization=disabled`"],
         "show": BASE,
         "set": {"ring": {"gone": True}, "guest": {"gone": True, "lamp": "on"}},
         "code": {"title": "The safety net comes late", "lines": [
             "buffer C, made just before the end:",
             "  no GC occurred, nothing freed it",
             "",
             "close() calls cleanable.clean():",
             "  the action runs one time at most",
             "",
             "FinalizerDemo --finalization=disabled:",
             "  finalized 0 of 1000"]},
         "beats": [
             B("The demo also made a buffer C just before the end. No GC occurred, so nothing freed it.",
               "The demo also made a buffer C just before the end. No G C occurred, so nothing freed it.",
               mark=["guest"], line=[0, 1]),
             B("That is why a cleaner is only the net. The owner must switch off the lamp before he leaves.",
               mark=["guest"], set={"guest": {"gone": True, "lamp": "off"}}),
             B("In the code, free native memory in `close()`. It calls `cleanable.clean()`, which runs the action one time at most.",
               "In the code, free native memory in close. It calls cleanable dot clean, which runs the action one time at most.",
               mark=["guest"], line=[3, 4], notes=[["right", "close(): now, one time", "mint"]]),
             B("So a second `close()` is safe. Your code uses try-with-resources in Java, or `use` in Kotlin.",
               "So a second close is safe. Your code uses try with resources in Java, or use in Kotlin.",
               mark=["pier"], line=[4]),
             B("To find old finalizers, run your tests with the flag finalization disabled. The demo then finalized zero of one thousand objects.",
               mark=["crew"], line=[6, 7]),
         ]},
        # ---- the return
        {"part": 4, "title": "The storm passes, and Neil's boat is there",
         "chips": ["A path from a root", "Soft, weak or phantom", "`close()` first"],
         "show": BASE,
         "set": {"ring": {"gone": True}, "guest": {"lamp": "off"}},
         "beats": [
             B("In the morning, the storm passes. Neil's boat is there, and his steel rope held it.",
               mark=["neil"], move=[["pn", "req", 300]]),
             B("The loose boats are gone, and the marina has room for the ferry.", mark=["crew"]),
             B("In your code, look for the path from a root that holds an object that nobody needs.",
               mark=["pier"], notes=[["left", "which path holds it?", "sand"]]),
             B("Look for a cache of soft references, and for a value that holds its own key.",
               mark=["guest"], notes=[["left", "which path holds it?", "sand"], ["right", "soft cache? value to key?", "sand"]]),
             B("And look for a cleaner action that reads a field. Then call `close()` first.",
               "And look for a cleaner action that reads a field. Then call close first.",
               mark=["pier"], notes=[["left", "which path holds it?", "sand"], ["right", "soft cache? value to key?", "sand"],
                                     ["low", "close() first, the cleaner last", "mint"]]),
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

out = ROOT / "content/story/mem-03.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
