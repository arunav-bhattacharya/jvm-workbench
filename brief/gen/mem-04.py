"""Lesson mem-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/mem-04.py

Each number in this lesson comes from a run of a lab demo on the test Mac (Apple M2 Max, 12 cores, 32 GB, macOS 27.0.1,
OpenJDK 25.0.5, G1, Kotlin 2.4.21). The rules of G1 (85%, 5%, 8 pauses, 45%) come from the source code of JDK 25. The
runs, the sources and the choice of each figure are in brief/retrofit/mem-04.md. The isometric scene of part 4 is in
brief/gen/iso/mem-04.js.
"""
import json, pathlib, re, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure, flow, iso, tw


UNIT = "l04"
SRC = "labs/memory/src"
P = f"java/workbench/memory/{UNIT}"
K = f"kotlin/workbench/memory/{UNIT}"
read = lambda p: (ROOT / p).read_text()
run = lambda cls, args="": f"./gradlew -q :memory:demo -Pmain=workbench.memory.{UNIT}.{cls}{' -Pargs=' + args if args else ''} --offline"
def demo(name):
    """A Java demo Foo.java and its Kotlin twin Foo.kt (class FooKt), read from the lab files."""
    d = {"lang": "java", "title": f"{name}.java", "src": read(f"{SRC}/demo/{P}/{name}.java"), "run": run(name), "file": f"{SRC}/demo/{P}/{name}.java"}
    d["alt"] = {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{SRC}/demo/{K}/{name}.kt"), "run": run(name + "Kt"), "file": f"{SRC}/demo/{K}/{name}.kt"}
    return d
def cut(path, first, last):
    """The lines of a lab file from the line that contains `first` to the next line that contains `last`, with no indent."""
    rows = read(f"{SRC}/{path}").splitlines()
    a = next(i for i, r in enumerate(rows) if first in r)
    b = next(i for i, r in enumerate(rows) if i >= a and last in r)
    return textwrap.dedent("\n".join(rows[a:b + 1]))
def jv(name, first, last): return cut(f"demo/{P}/{name}.java", first, last)
def kt(name, first, last): return cut(f"demo/{K}/{name}.kt", first, last)
def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"
def bash(*lines): return {"lang": "bash", "title": "terminal", "src": "\n".join(lines), "run": ""}
def save(L, video_min=0.0):
    """Write the record, and print the time estimate: read time, boxes, task, questions, drill, video."""
    words = sum(len(re.sub(r"```.*?```", " ", s["body"], flags=re.S).split()) for s in L["sections"])
    m = words / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) + 5 + L["drill"]["minutes"] + video_min
    out = ROOT / f"content/lessons/{L['id']}.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, f"{words} words, estimate {m:.0f} min, record says {L['minutes']}")

HS = "https://raw.githubusercontent.com/openjdk/jdk/jdk-25-ga/src/hotspot/share"
REGION = HS + "/gc/g1/g1HeapRegion.cpp"
HEAPH = HS + "/gc/g1/g1CollectedHeap.hpp"
FLAGS = HS + "/gc/g1/g1_globals.hpp"
BARRIER = HS + "/gc/g1/g1BarrierSet.hpp"
CHOOSER = HS + "/gc/g1/g1CollectionSetChooser.cpp"
CONFIG27 = "https://raw.githubusercontent.com/openjdk/jdk/jdk-27-ga/src/hotspot/share/gc/shared/gcConfig.cpp"

# ------------------------------------------------------------------ part 1 (the first video is at this index)
S0 = """Let temporary objects die young. The garbage collector (GC) removes them almost for free. An object that stays alive costs a copy in each collection.

Most objects die young. A request for a thumbnail makes the bytes of the upload, the picture, some strings and the response. After some milliseconds, all of them are garbage. Only a few objects live long, such as the entries of a cache.

So the JVM divides the heap into two generations:

- The young generation has the new objects. They start in eden. A young collection copies the objects that are still alive into a survivor space, and then all of eden is free.
- The old generation has the objects that stayed alive for some collections. The GC looks at it less frequently.

Each object has an age: the number of young collections that it survived. The age is in the header, in 4 bits. At the threshold, the GC copies the object to the old generation. This step is the promotion.

`GenerationsDemo` runs a small thumbnail service for one second, with G1 and a heap of 256 MB. Here are lines from its log on the test Mac, with JDK 25:

```text
GC(0) - age 1: 2912864 bytes
GC(1) - age 2: 2911128 bytes
GC(2) - age 3: 2911128 bytes
GC(3) new threshold 2 (max threshold 15)
GC(3) Old regions: 2->12
```

The same 2.9 MB of cache entries survived three collections. At the fourth, the survivors needed more room than G1 wanted to give. So G1 made the threshold 2, and the older objects went to the old generation.

In the same run, the third collection started with 161 MB and left 20 MB. The other 141 MB were garbage, and the GC did not look at one of these objects.

The expensive objects are the ones with a medium life. The GC copies them again and again, promotes them, and then they die in the old generation. A cache that keeps its entries for ten minutes makes such objects.

Next action: run the box below, and follow one number from age 1 to age 3."""
STEPS0 = [("Eden", "new objects", "mint"), ("Age 1", ("2.9 MB, GC 0", "2.9 MB survive GC(0)"), "butter"), ("Age 2", ("2.9 MB, GC 1", "2.9 MB survive GC(1)"), "butter"),
          ("Age 3", ("2.9 MB, GC 2", "2.9 MB survive GC(2)"), "butter"), (("Old", "Old generation"), ("from GC 3", "promoted at GC(3)"), "acc")]
L0 = "The life of 2.9 MB of cache entries. They start in eden. They survive GC 0 at age 1, GC 1 at age 2 and GC 2 at age 3. At GC 3 they go to the old generation."
FIG0 = figure("The same 2.9 MB moves at each collection, and ends in the old generation",
              "The cache entries from the start of the program, at the first four young collections.",
              flow(L0, STEPS0), flow(L0, STEPS0, wide=False),
              "From `GenerationsDemo` on the test Mac: G1, `-Xmx256m`, JDK 25.0.5, three runs. With other settings, the threshold is different.")

# ------------------------------------------------------------------ part 2
S1 = """To make a young collection short, keep fewer objects alive. More garbage does not make it longer.

A collector has two jobs: find the live objects, and free the rest. To find them, it marks. It starts at the roots, and follows each reference, as in the lesson on reachability. To free the rest, there are three ways:

- Sweep: look at each object, and free the dead ones. The cost grows with the heap.
- Copy: move the live objects to an empty area. Then the old area is free. The cost grows with the live objects.
- Compact: push the live objects together in the same area. This needs no empty area, and it is slower.

A young collection copies. A full GC of G1 compacts the complete heap, and it is the last choice.

`SurvivorCostDemo` shows the cost of a copy. Each case fills an eden of 600 MB, and keeps a different part of it alive. With 5 MB alive, the pause was about 3 ms. With 200 MB alive, it was 57 to 92 ms. The size of eden was the same.

A copy changes the address of an object, so each reference to it must change too. No thread may use the object at that moment. So the JVM stops all threads of the program at a safepoint. This is a place in the code where the JVM knows all references of the thread. The log shows the two parts:

```text
Safepoint "G1CollectForAllocation", Reaching safepoint: 5041 ns, At safepoint: 8459000 ns
```

All threads stopped in 5 microseconds. The collection took 8.5 ms. If the first number is large, do not change the GC. Look for a thread that runs for many milliseconds with no check for a safepoint.

Next action: guess the pause for 100 MB alive, and then run the box."""
R1 = [("200 MB alive", 57.1, "57.1 ms", "butter"), ("100 MB alive", 29.6, "29.6 ms", "butter"), ("50 MB alive", 10.3, "10.3 ms", "butter"), ("5 MB alive", 2.9, "2.9 ms", "butter")]
L1 = "The pause of a young collection with a full eden of 600 MB. With 200 MB alive: 57.1 ms. With 100 MB: 29.6 ms. With 50 MB: 10.3 ms. With 5 MB: 2.9 ms."
FIG1 = figure("The pause follows the bytes that stay alive, and not the garbage",
              "The pause of one young collection. Eden has 600 MB in each case.",
              bars(R1, 57.1, L1, 0), bars(R1, 57.1, L1, 0, wide=False),
              "From `SurvivorCostDemo` on the test Mac: G1, `-Xmx3g -Xmn600m`, JDK 25.0.5. Each bar is the middle one of 5 runs. In three runs of the demo, the longest bar was 57 to 92 ms.")

# ------------------------------------------------------------------ part 3
S2 = """Each time you store a reference in a field, the JVM makes a small note. Because of these notes, a young collection does not read the old generation.

Here is the problem. The cache is in the old generation, and each new entry is a young object. So a reference from an old object keeps a young object alive. Must the GC read all old objects to find such references? That takes as long as a full GC.

The answer is the card table. The JVM divides the heap into cards of 512 bytes, and has one byte for each card. When your code stores a reference, it also marks the card of that field. These additional instructions are the write barrier:

```text
old[i] = photo;                      // the store in your code
card_table[address / 512] = MARKED;  // what the write barrier adds
```

Then a young collection reads the roots and the marked cards, and not the rest.

`CardScanDemo` measures it. It has an old array of 400 MB: 781,250 cards. With no store in that array, the first young collection read 267 cards. They come from the start of the JVM.

With 10 stores, it read 277. With 10,000 stores, it read 10,267. So each store in a new place added exactly one card.

G1 also keeps a list for each part of the heap: the cards in other parts that point into it. The name of this list is the remembered set.

G1 has a second barrier. While G1 marks the old generation, your program runs and changes references. So the barrier keeps the old value of a field before a store. Then G1 finds each object that was alive at the start of the marking. (Not measured on the test Mac. Source: `g1BarrierSet.hpp` of JDK 25, which calls it snapshot-at-the-beginning.)

You pay for the two barriers at each store of a reference, in all of your code.

Next action: run the box below, and subtract the first number from the other two."""
ROWS2 = [("All cards of the old array", 781250, "781,250"), ("Read after 10,000 stores", 10267, "10,267"), ("Read after 10 stores", 277, "277")]
def cards(wide):
    """Bars on one scale. The last bar is too short for a colour, so the accent is on its number."""
    W, H, row = (700, 130, 38) if wide else (340, 158, 50)
    x0, span = (236, 360) if wide else (10, 230)
    s = Svg(W, H, L2)
    for i, (name, n, txt) in enumerate(ROWS2):
        y = 8 + i * row
        s.text(10, y + (17 if wide else 13), name, "lbl", "start")
        by = y if wide else y + 20
        s.rect(x0, by, max(2, span * n / 781250), 24 if wide else 18, "bar lilac", rx=3)
        if i == 2:
            s.card(W - 72, by - 2, 64, 28 if wide else 24, txt, "acc")
        else:
            s.text(W - 14, by + (17 if wide else 14), txt, "lbl num", "end")
    if wide:
        s.line(x0, 4, x0, 8 + 3 * row - 8, "axis")
    return s.svg()
L2 = "Cards of 512 bytes. The old array has 781,250. After 10,000 stores, the young collection reads 10,267. After 10 stores, it reads 277."
FIG2 = figure("A young collection reads only the cards that your code marked",
              "The number of cards of 512 bytes. The old array has 400 MB.",
              cards(True), cards(False),
              "From `CardScanDemo` on the test Mac: G1, `-Xmx3g -Xmn600m`, JDK 25.0.5. The numbers were the same in three runs. 267 of the cards come from the start of the JVM.")

# ------------------------------------------------------------------ part 4 (the second video is at this index)
S3 = """Keep your large arrays smaller than half a region. G1 gives a larger object full regions of its own, and it wastes the end of the last one.

G1 (Garbage-First) is the default collector on a computer with two processors or more and about 2 GB of memory. From JDK 27, it is the default on each computer. (Source: `gcConfig.cpp`.)

G1 has no fixed place for eden and for the old generation. It divides the heap into regions of one size, and gives each region a role: eden, survivor, old, or free. After a young collection, the regions of eden are free, and each can get a new role.

The size of a region is the maximum heap divided by 2,048, then made larger to a power of two. It is 1 MB at least. On the test Mac, `-Xmx1g` gave 1 MB, `-Xmx8g` gave 4 MB, and `-Xmx40g` gave 32 MB. Without a flag, 32 MB is the largest size.

An object that is larger than half a region is humongous. It does not go into eden. It gets regions in a row, and they are for this object only.

`HumongousDemo` makes photos of 3 MiB in a heap of 1 GB, so a region has 1 MB. An array has a header of 16 bytes, so the photo is 3 MiB + 16 bytes. It needs a fourth region for the last 16 bytes. The log shows 48 such regions at the first collection, for 12 photos:

```text
GC(0) Humongous regions: 48->0
```

All 12 photos were dead, so the young collection freed them with no copy. But while a photo lives, it needs four free regions in a row. Many humongous objects also start the marking of G1. The log then says `G1 Humongous Allocation`.

If you see that line frequently, read the file in pieces, as in the comparison below. Or set larger regions with `-XX:G1HeapRegionSize`.

Regions also help G1 to keep its pauses short. It can clean some of the old regions, and not all of them. Its default goal is 200 ms for a pause.

Next action: calculate the regions for a photo of 5 MiB, and then run the box."""
ISO3 = iso("mem-04", "regions")   # the scene is in brief/gen/iso/mem-04.js
FIG3 = figure("A photo of 3 MiB takes four regions, and the last one is almost empty",
              "The heap of G1 as a floor with 16 regions of 1 MB. Each colour is a role.",
              ISO3["svg"], ISO3["phone"],
              "The low region at the front has only 16 bytes of the photo. `HumongousDemo` with `-Xmx1g` logged 48 humongous regions for 12 photos: G1, JDK 25.0.5, three runs.",
              legend=ISO3["legend"])

# ------------------------------------------------------------------ part 5
S4 = """When you see `Evacuation Failure` in a G1 log, give the heap more room, or keep less alive. Do not change the pause goal.

Most of the time, G1 does only young collections, and the old generation grows. When it reaches 45% of the heap, G1 starts a cycle. (Source: `InitiatingHeapOccupancyPercent`. G1 changes the number later.) `G1CycleDemo` shows one, in a heap of 256 MB:

```text
GC(13) Pause Young (Concurrent Start) 247M->203M(256M) 2.098ms
GC(14) Pause Remark 214M->214M(256M) 0.329ms
GC(14) Pause Cleanup 223M->223M(256M) 0.025ms
GC(14) Concurrent Mark Cycle 4.296ms
GC(15) Pause Young (Prepare Mixed) 244M->143M(256M) 0.967ms
GC(16) Pause Young (Mixed) 247M->181M(256M) 2.950ms
```

The cycle starts in a young pause. Then G1 marks the old generation while your program runs. Remark and Cleanup are two short pauses that end the marking. Now G1 knows how much garbage each old region has.

After that, the mixed collections clean all young regions and some old ones. G1 takes the old regions with the most garbage first, and that gives it its name. The source of JDK 25 has the rules:

- A region with 85% live objects or more is not a candidate.
- G1 can leave garbage of up to 5% of the heap.
- It plans to clean the candidates in 8 mixed collections at most.

Two lines in the log are bad news. With `Evacuation Failure`, G1 found no free region for a copy. With `Pause Full`, G1 stopped all threads, and compacted the complete heap.

What helps? The demo can run the same cache with four settings:

```text
-Xmx256m                            75 pauses with an evacuation failure, 1 full GCs
-Xmx256m -XX:MaxGCPauseMillis=20    73 pauses with an evacuation failure, 1 full GCs
-Xmx512m                            23 pauses with an evacuation failure, 0 full GCs
-Xmx1g                               0 pauses with an evacuation failure, 0 full GCs
```

A shorter pause goal makes no free regions. A larger heap does.

Next action: run the box below, and find the steps of the cycle in your log."""
STEPS4 = [("Young", "old grows", "mint"), ("Start", ("young pause", "in a young pause"), "mint"), ("Marking", "program runs", "acc"), ("Remark", "short pause", "mint"), ("Mixed", ("young + old", "young and some old regions"), "mint")]
L4 = "The cycle of G1 in five stages. Young collections, while the old generation grows. A start in a young pause. The marking, while the program runs. The remark, a short pause. Mixed collections, which clean the young regions and some old ones."
FIG4 = figure("G1 marks while your program runs, and cleans the old regions in later pauses",
              "The stages of one cycle. Only the marking runs at the same time as your program.",
              flow(L4, STEPS4), flow(L4, STEPS4, wide=False),
              "The order of the lines in the log of `G1CycleDemo`: G1, `-Xmx256m`, JDK 25.0.5. Remark and Cleanup are one stage here.")

# ------------------------------------------------------------------ the record
L = {
 "id": "mem-04", "format": 2,
 "title": "How garbage collectors work: generations and G1",
 "minutes": 70,
 "goal": "By the end, you can say what a young collection costs, and why each store of a reference has a write barrier. You can calculate the regions of a large array. You can also read a G1 log, and find the line that says the heap is too small.",
 "before": [{"id": "mem-02", "idea": "New objects go into eden. Each thread has its own piece of it, the TLAB."},
            {"id": "mem-03", "idea": "The GC keeps each object that it can reach from a root, and it does not count references."}],
 "warmup": {
  "q": "Two young collections start with the same full eden of 600 MB. In the first, 5 MB of objects are alive. In the second, 200 MB are alive. Which pause is longer?",
  "options": ["The first: it frees more memory", "They are equal: eden is the same", "The second: the GC copies each live object", "There is no pause in a young collection"],
  "answer": 2,
  "why": "`SurvivorCostDemo` measured 2.9 ms for the first and 57.1 ms for the second, with G1 on JDK 25. A young collection copies the live objects, and does not look at the dead ones. So it costs what stays alive, and not what you allocated."
 },
 "sections": [
  {"h": "Most objects die young: the two generations", "body": S0, "figure": FIG0,
   "try": {"title": "Follow 2.9 MB to the old generation", "minutes": 4,
    "steps": ["Run the command of the box from the `labs` folder. `ServiceLoad.java` has the code of the small service.",
              "Find the number at `GC(0) - age 1`. Find it again at `GC(1) - age 2` and `GC(2) - age 3`.",
              "Find the line with `new threshold 2`, and the line `Old regions` of the same GC.",
              "For each `Pause Young`, subtract the second number from the first. That is the garbage."],
    "code": demo("GenerationsDemo"),
    "expect": "On the test Mac: 2,912,864 bytes at age 1, and then 2,911,128 at age 2 and at age 3. At GC(3), the threshold falls to 2, and `Old regions` goes from 2 to 12. The pauses show `48M->4M`, `131M->11M`, `161M->20M` and `165M->28M`. Your numbers can be different."}},
  {"h": "What a collection costs: mark, copy, stop", "body": S1, "figure": FIG1,
   "try": {"title": "Same eden, more survivors", "minutes": 4,
    "steps": ["Run the command of the box. It starts 25 short JVMs, so it needs about 30 seconds.",
              "Compare the pause for 5 MB with the pause for 200 MB.",
              "Run `SafepointDemo` in the same way. Compare `Reaching safepoint` with `At safepoint`."],
    "code": demo("SurvivorCostDemo"),
    "expect": "On the test Mac: about 3 ms for 5 MB, and 10 to 12 ms for 50 MB. It was 27 to 31 ms for 100 MB, and 57 to 92 ms for 200 MB. `SafepointDemo` showed 3 to 9 microseconds to stop the threads, and 2 to 13 ms for the collections. Other programs ran at the same time, so your times can be shorter."}},
  {"h": "Write barriers and the card table", "body": S2, "figure": FIG2,
   "refs": [{"title": "g1BarrierSet.hpp of JDK 25: the two barriers of G1", "url": BARRIER, "kind": "read"}],
   "try": {"title": "Count the cards", "minutes": 4,
    "steps": ["Read `load` in `CardScanDemo`. It stores small new objects in an old array, at places that are far apart.",
              "Run the command of the box.",
              "Subtract the first number of cards from the two others. Compare the result with the number of stores."],
    "code": demo("CardScanDemo"),
    "expect": "On the test Mac: 267, 277 and 10,267 of 781,250 cards, the same in three runs. So 10 stores gave 10 more cards, and 10,000 stores gave 10,000 more. The Kotlin twin started with 391. The pauses took 2 to 8 ms."}},
  {"h": "G1 divides the heap into regions", "body": S3, "figure": FIG3,
   "refs": [{"title": "g1HeapRegion.cpp of JDK 25: the size of a region", "url": REGION, "kind": "read"}],
   "try": {"title": "The regions of a photo", "minutes": 4,
    "steps": ["Run the command of the box. Find `Heap Region Size` and `Humongous regions`.",
              "Divide the number of humongous regions by 4. That is the number of photos.",
              "Change the size of the photo to `3 * 1024 * 1024 - 16`. Write how many regions each photo needs now, and run again.",
              "Put the file back."],
    "code": demo("HumongousDemo"),
    "expect": "`Heap Region Size: 1M`, and then `Humongous regions: 48->0`: 12 photos with four regions each. With 16 bytes less, each photo fits in three regions, and the log shows `36->0`. The result was the same in three runs."}},
  {"h": "The cycle of G1: young, marking, mixed", "body": S4, "figure": FIG4,
   "refs": [{"title": "g1CollectionSetChooser.cpp of JDK 25: which old regions G1 takes", "url": CHOOSER, "kind": "read"}],
   "try": {"title": "Make the heap too small", "minutes": 5,
    "steps": ["Run the command of the box. It runs the service for 3 seconds in a heap of 256 MB, and counts the events.",
              "Find the first line of each stage: Concurrent Start, Remark, Cleanup, Prepare Mixed, Mixed.",
              "Add `-Pargs=room` to the command, and run again. It compares four settings with a cache of one size."],
    "code": demo("G1CycleDemo"),
    "expect": "On the test Mac: 36 to 42 cycles, and 42 to 52 mixed pauses. An evacuation failure came in 68 to 84 pauses, and a full GC 0 to 2 times. With `room`, the goal of 20 ms changed almost nothing: 73 to 82 failures. With 512 MB there were 18 to 23, and with 1 GB none. The numbers change in each run."}}
 ],
 "analogy": "Picture the warehouse again. Near the door are the tables for new boxes, and most of these boxes go out on the same day. At the back is the long-term storage, which changes slowly. So the cleaning crew looks at the tables many times, and at the storage less frequently.\n\nThe crew of G1 paints lines on the floor. Now the warehouse has equal areas, and each one has a card: new boxes, survivors, long-term, or free. The crew can clean the worst areas first, and leave the others.\n\nThe picture breaks in one place. A real crew leaves the good boxes, and takes the waste out. The GC does the opposite. It carries each good box to a free area, and then it calls the full old area empty. That is why the good boxes cost time, and the waste does not.",
 "in_your_world": "You meet this in the GC log of a service. Many short young pauses are normal. Look at the number after each arrow: that is what stays alive. If it grows all day, some code keeps objects.\n\nYou also meet it when a service reads uploads into one array. On a heap of 4 GB, a region has 2 MB, so each array of more than 1 MB is humongous. The lesson on GC logs reads such a log line by line.",
 "mistake": "The usual mistake is a smaller pause goal after the first long pause: `-XX:MaxGCPauseMillis=20`. It looks like the correct flag. But the long pause came because G1 had no free regions, and the goal does not make free regions. In our run, the failures went from 75 to 73.\n\nThe fix is room: a larger heap, or a cache with a maximum size. With the same cache and a heap of 1 GB, the demo had no failure.",
 "compare": {
  "title": "Save an upload in one array, or in pieces",
  "java": {"title": "From StoreUploadDemo.java", "src": jv("StoreUploadDemo", "static void whole", "Files.write(to, photo)") + "\n    }\n}\n\n" + jv("StoreUploadDemo", "static void streamed", "in.transferTo(out)") + "\n    }\n}"},
  "kotlin": {"title": "From StoreUploadDemo.kt", "src": kt("StoreUploadDemo", "private fun whole", "Files.write(to, photo)") + "\n    }\n}\n\n" + kt("StoreUploadDemo", "private fun streamed", "input.copyTo(out)") + "\n    }\n}"},
  "note": f"`StoreUploadDemo` copies a file of 3 MiB, and counts the bytes of each way. On the test Mac, the Java form with one array allocated 3,147,112 bytes, and `transferTo` allocated 1,032. In Kotlin, `readBytes` allocated 6,301,336 bytes, because it collects the pieces first and then makes the array. `copyTo` allocated 9,112.\n\nThe array is humongous in each heap with regions of 4 MB or less. The small buffer never is.\n\nTo make a thumbnail, you still need the full picture in memory. So read in pieces where the program only moves bytes.\n\nRun: `{run('StoreUploadDemo')}`, and then `StoreUploadDemoKt`."
 },
 "worked": {
  "title": "Read the log of a heap that is too small",
  "steps": [
   {"say": "Print the first 80 lines of the log. The service has a heap of 256 MB, and its cache grows to 60% of that.",
    "code": run("G1CycleDemo", "log"), "lang": "bash"},
   {"say": "Look at the number after each arrow. It is 4, then 36, 68 and 84 MB. It grows by about 8 MB at each collection. So some code keeps objects: a cache that fills, or a leak. The old generation grows with it.",
    "code": "GC(0) Pause Young (Normal) (G1 Evacuation Pause) 48M->4M(256M) 1.655ms\nGC(4) Pause Young (Normal) (G1 Evacuation Pause) 171M->36M(256M) 2.893ms\nGC(8) Pause Young (Normal) (G1 Evacuation Pause) 203M->68M(256M) 2.531ms\nGC(10) Pause Young (Normal) (G1 Evacuation Pause) 219M->84M(256M) 2.647ms", "lang": "text"},
   {"say": "Find the first bad line. At GC(11), G1 finds no free region for some copies. At GC(12), it frees only 8 MB. Then the marking and the mixed collections start, and they do not win. At GC(25), G1 stops all threads and compacts the heap.",
    "code": "GC(11) Pause Young (Normal) (G1 Evacuation Pause) (Evacuation Failure: Allocation) 231M->115M(256M) 3.158ms\nGC(12) Pause Young (Normal) (G1 Evacuation Pause) (Evacuation Failure: Allocation) 243M->235M(256M) 4.868ms\nGC(24) Pause Young (Mixed) (G1 Evacuation Pause) (Evacuation Failure: Allocation) 255M->255M(256M) 3.622ms\nGC(25) Pause Full (G1 Compaction Pause) 255M->118M(256M) 3.399ms", "lang": "text"},
   {"say": "The number after the arrow of the full GC is the live data: 118 MB of 256 MB. That leaves too little room for the copies and for the new objects. So give it more room, or keep less alive. Then test your decision, and do not trust a rule. Here, 1 GB had no failure, and 512 MB still had 18 to 23.",
    "code": run("G1CycleDemo", "room"), "lang": "bash"}
  ]
 },
 "lab": {
  "title": "A small collector, and the numbers of G1",
  "minutes": 15,
  "files": ["labs/memory/src/main/kotlin/workbench/memory/l04/ToyHeap.kt", "labs/memory/src/main/kotlin/workbench/memory/l04/G1Model.kt", "labs/memory/src/main/kotlin/workbench/memory/l04/OldRegion.kt"],
  "run": "./gradlew :memory:test --tests 'workbench.memory.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. 14 of 15 fail. The one that passes tests a function that you get.",
   "Write `mark` and `sweep` in `ToyHeap`. Use an `ArrayDeque` with the objects that you must still visit, and no recursion.",
   "Write `regionSize`, `isHumongous` and `regionsFor` in `G1Model`. The comment above each one gives the rule of JDK 25.",
   "Write `mixedCandidates`: filter the regions, sort them, and then remove some from the end.",
   "Run the tests again, until all 15 pass."
  ],
  "hints": [
   "In `mark`, skip an object that has its mark already. That check also ends a ring of references.",
   "For `regionSize`, first limit the value with `coerceIn(MB, 32 * MB)`. Then start at 1 MB, and double it until it is large enough.",
   "In `mixedCandidates`, stop at `minOldRegionsPerMixedGc`, or before the garbage that you leave is more than 5% of the heap."
  ],
  "done_when": "All 15 tests in `ToyHeapTest` and `G1ModelTest` pass."
 },
 "drill": {
  "title": "The regions of a heap of 6 GB, from memory",
  "minutes": 4,
  "prompt": "Close this page. The maximum heap is 6 GB. How large is a region of G1? Is a photo of 2.5 MB humongous? How many regions does it take? Then write `regionSize` from memory.",
  "answer": {"lang": "java", "src": "// 6 GB / 2,048 = 3 MB, and the next power of two is 4 MB.\n// Half a region is 2 MB, so a photo of 2.5 MB is humongous. It takes 1 region.\nstatic long regionSize(long maxHeapBytes) {\n    long mb = 1024 * 1024;\n    long wanted = Math.clamp(maxHeapBytes / 2048, mb, 32 * mb);\n    long size = mb;\n    while (size < wanted) size *= 2;\n    return size;\n}",
   "alt": {"lang": "kotlin", "src": "// 6 GB / 2,048 = 3 MB, and the next power of two is 4 MB.\n// Half a region is 2 MB, so a photo of 2.5 MB is humongous. It takes 1 region.\nfun regionSize(maxHeapBytes: Long): Long {\n    val mb = 1024L * 1024\n    val wanted = (maxHeapBytes / 2048).coerceIn(mb, 32 * mb)\n    var size = mb\n    while (size < wanted) size *= 2\n    return size\n}"}}
 },
 "recap": [
  "Most objects die in eden. The ones that stay alive get older at each young collection, and then go to the old generation.",
  "A young collection copies the live objects, while all threads stop at a safepoint. So it costs what stays alive, and not the garbage.",
  "At each store of a reference, the write barrier marks a card of 512 bytes. A young collection reads only the marked cards of the old generation.",
  "G1 divides the heap into regions of 1 to 32 MB. An object larger than half a region gets full regions in a row.",
  "G1 marks while the program runs, and then cleans the old regions with the most garbage. `Evacuation Failure` and `Pause Full` say that the heap needs more room."
 ],
 "quiz": [
  {"q": "A service runs with G1 and `-Xmx2g`. Which of these objects is humongous?",
   "options": ["`new byte[400_000]` for a thumbnail", "A `HashMap` with 30,000 entries", "`new byte[700_000]` for a piece of a photo", "A `String` with 300,000 letters from a to z"], "answer": 2,
   "why": "2 GB / 2,048 is 1 MB, so half a region is 524,288 bytes. Only the array of 700,000 bytes is larger. A `HashMap` is many small objects. Its table has 65,536 places of 4 bytes, and that is 262,144 bytes."},
  {"q": "Why does a young collection not read the full old generation?",
   "options": ["The write barrier marked the cards that changed", "Old objects never refer to young objects", "The JIT moves such objects to the old generation", "G1 copies the old generation in each young pause"], "answer": 0,
   "why": "Old objects do refer to young ones: a cache gets new entries. Each store of a reference marks a card of 512 bytes. In `CardScanDemo`, 10 stores into an array of 781,250 cards gave 10 more cards to read."},
  {"q": "A G1 log has many lines with `(Evacuation Failure: Allocation)`, and then `Pause Full (G1 Compaction Pause) 1490M->1150M(1536M)`. What do you do first?",
   "options": ["Set `-XX:MaxGCPauseMillis=50`", "Make the young generation larger with `-Xmn`", "Remove the calls of `System.gc()`", "Give the heap more room, or keep less alive"], "answer": 3,
   "why": "After the full GC, 1,150 MB of 1,536 MB are in use, so that is live data. G1 has too little room for copies. A smaller pause goal makes no free regions. A call of `System.gc()` has `System.gc()` in its line."},
  {"q": "A log line says `Reaching safepoint: 48000000 ns, At safepoint: 2100000 ns`. Where do you look first?",
   "options": ["At the size of the heap", "At code that has no safepoint check for many milliseconds", "At the number of GC threads", "At the pause goal of G1"], "answer": 1,
   "why": "The threads needed 48 ms to stop, and the work of the GC took 2.1 ms. So the GC is not the problem. One thread ran for 48 ms before it came to a check. No flag for the GC changes that."},
  {"q": "A loop makes a million small points that go nowhere. C2 compiled it. What does this loop add to the work of the next young collection?",
   "options": ["One copy for each point", "One marked card for each point", "Nothing: C2 makes no object for them", "One region for each point"], "answer": 2,
   "why": "The points do not escape, so C2 keeps their fields in registers, and allocates 0 bytes. With real objects, the dead ones also cost no copy. But they fill eden, so the next collection comes sooner.",
   "from": "mem-02"}
 ],
 "flashcards": [
  {"front": "What does a young collection cost?", "back": "The copy of each object that is still alive. The garbage costs nothing."},
  {"front": "What is the age of an object?", "back": "The number of young collections that it survived. It is in 4 bits of the header, so 15 is the maximum."},
  {"front": "What is a safepoint?", "back": "A place in the code where a thread can stop, and where the JVM knows all its references."},
  {"front": "What does the write barrier of the card table do?", "back": "At each store of a reference, it marks the card of 512 bytes that has the field."},
  {"front": "When is an object humongous in G1?", "back": "When it is larger than half a region. It gets full regions in a row."},
  {"front": "What is a mixed collection?", "back": "A pause that cleans all young regions and some old ones, with the most garbage first."},
  {"front": "What does `Evacuation Failure` tell you?", "back": "G1 found no free region for a copy. The heap needs more room, or the program must keep less."}
 ],
 "terms": [
  {"term": "Young generation", "plain": "The part of the heap for new objects: eden and the survivor spaces."},
  {"term": "Old generation", "plain": "The part of the heap for objects that survived some young collections."},
  {"term": "Promotion", "plain": "The copy of an object from the young to the old generation."},
  {"term": "Safepoint", "plain": "A place in the code where a thread can stop, and where the JVM knows its references."},
  {"term": "Write barrier", "plain": "Instructions that the JVM adds to each store of a reference."},
  {"term": "Card", "plain": "A piece of 512 bytes of the heap. The card table has one byte for each."},
  {"term": "Region", "plain": "One of the equal parts of the heap of G1, from 1 to 32 MB."},
  {"term": "Humongous object", "plain": "An object larger than half a region. G1 gives it full regions."}
 ],
 "explain_back": {
  "prompt": "A person on your team says: \"We allocate too much, so each GC pause is long.\" Explain what makes a young pause long, and what the allocation rate changes.",
  "answer": "A young collection copies the objects that are alive, and then eden is free. It does not look at the dead ones. In our demo, an eden of 600 MB with 5 MB alive had a pause of 3 ms, and with 200 MB alive about 60 ms. So a long pause comes from objects that stay alive. A high allocation rate fills eden sooner, so the pauses come more frequently. It also gives objects less time to die before the next collection. I look at the number after the arrow in the log first."
 },
 "deeper": {
  "minutes": 5,
  "body": "With `-Xlog:gc*`, the log shows the parts of one pause. This is the fourth collection of the service of `GenerationsDemo`, with JDK 25 and `-Xmx256m`:\n\n```text\nGC(3) Using 6 workers of 10 for evacuation\nGC(3)   Pre Evacuate Collection Set: 0.17ms\nGC(3)   Merge Heap Roots: 0.08ms\nGC(3)   Evacuate Collection Set: 3.71ms\nGC(3)   Post Evacuate Collection Set: 0.26ms\nGC(3) Eden regions: 133->0(136)\nGC(3) Survivor regions: 20->17(20)\nGC(3) Old regions: 2->12\nGC(3) Humongous regions: 12->0\n```\n\n\"Evacuate\" is the word of G1 for the copy, and it took 3.71 ms of 4.46. `Merge Heap Roots` is the work with the marked cards. `Eden regions: 133->0(136)` says that 133 regions were eden, and that G1 wants 136 for the next round. G1 changes this number after each pause, to stay near its goal.\n\nYou can also see `Concurrent Undo Cycle`. A humongous object asked for a marking, and G1 did not need it after the young pause. `G1CycleDemo` had 0 to 4 of them in a run.\n\nThe default values in the source of JDK 25 are: `InitiatingHeapOccupancyPercent` 45, `G1MixedGCCountTarget` 8, `G1HeapWastePercent` 5, `G1MixedGCLiveThresholdPercent` 85, `G1ReservePercent` 10, and `MaxTenuringThreshold` 15. Change one only after a measurement shows that you need it."
 },
 "sources": [
  {"title": "g1HeapRegion.cpp of JDK 25: the size of a region", "url": REGION},
  {"title": "g1CollectedHeap.hpp of JDK 25: an object larger than half a region", "url": HEAPH},
  {"title": "g1_globals.hpp of JDK 25: the flags of G1 and their defaults", "url": FLAGS},
  {"title": "g1BarrierSet.hpp of JDK 25: the two barriers of G1", "url": BARRIER},
  {"title": "gcConfig.cpp of JDK 27: G1 is the default on each computer", "url": CONFIG27}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/mem04_stage.py)
from mem04_stage import STAGE
L["stage"] = STAGE
save(L, 11)
