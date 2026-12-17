#!/usr/bin/env python3
"""The story video of mem-04, "How garbage collectors work: generations and G1": writes content/story/mem-04.json
(rules: brief/STORY.md).

The plan:
- The place: your plant nursery in the spring, with trays of young plants and a glass house.
- The people: Flora, the gardener (the garbage collector), and Doug, who pays the bills. The customers wait in the shop.
- The stake: the shop stops each time Flora cleans a tray. If the customers go, the nursery closes.
- The steps of the idea: most objects die young, so the heap has two generations (eden, survivor, old, age,
  promotion); a young collection copies the live objects while all threads stop at a safepoint; write barriers and the
  card table; G1 divides the heap into regions, and a large object is humongous; the cycle of G1 (young, marking,
  mixed) and the two bad lines of its log (the five parts of the lesson, in order).
- The first fix that fails: Doug gives an order: each stop must be shorter (-XX:MaxGCPauseMillis=20). But the floor is
  full, and the order makes no free place: 75 failures become 73.
- The turn: look for the free squares, and give the plants more floor: with -Xmx1g, no failure.
- The real thing: the age lines of GenerationsDemo, the pauses of SurvivorCostDemo (3 ms to 92 ms), the safepoint line,
  the write barrier and the cards of CardScanDemo (267, 277, 10,267), the region sizes and Humongous regions: 48->0,
  the cycle in the log of G1CycleDemo, and the four settings.
- The cost or the limit: an object with a medium life is copied again and again; a barrier at each store of a
  reference; a humongous object wastes the end of its last region; a pause goal makes no free region.
- The return: the customers go home with flowers. In your log, look for Evacuation Failure and Pause Full, and give the
  heap more room, or keep less alive.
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


TRAY = ["young", "flora", "shop", "glass", "fresh"]
FLOOR = ["young", "flora", "shop", "glass", "floor"]

STORY = {
    "slug": "mem-04", "lesson": "mem-04", "section": 0,
    "title": "A plant nursery in spring: how the garbage collector of G1 cleans the heap",
    "chapter": "Step",
    "plan": [l.strip("- ") for l in __doc__.split("The plan:")[1].strip().splitlines() if l.startswith("- ")],
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric plant nursery. A gardener stands between a tray with young plants and a group of customers. "
           "A glass house with large plants is at the back, and a fresh tray is at the front.",
    "legend": [["a plant that moves", "mine"], ["an order", "msg"], ["a plant with no place", "kill"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186]}, "right": {"wide": [196, -186]},
        "low": {"wide": [0, 206]},
    },
    "things": {
        "young": {"kind": "SeedTray", "at": [-13, 0], "name": "Young plants", "tag": "over", "opts": {"live": 12, "dead": 0}},
        "flora": {"kind": "Person", "at": [0, 0], "name": "Flora",
                  "opts": {"shirt": "green", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}},
        "shop": {"kind": "Crowd", "at": [13, 0], "name": "Customers"},
        "glass": {"kind": "GreenHouse", "at": [0, 13], "name": "Glass house", "tag": "over", "opts": {"plants": 2}},
        "fresh": {"kind": "SeedTray", "at": [0, -13], "name": "Fresh tray", "opts": {"live": 0}},
        "floor": {"kind": "FloorPlots", "at": [0, -13], "name": "Floor", "opts": {"list": "yyo..oy...o."}},
    },
    "links": {
        "yf": ["young", "flora"], "ff": ["flora", "fresh"], "fl": ["flora", "floor"], "fg": ["flora", "glass"],
        "sf": ["shop", "flora"],
    },
    "steps": [
        # ---- part 0: the two generations
        {"part": 0, "title": "Flora cleans a tray, and the shop stops",
         "chips": ["Your plant nursery", "A full shop in spring", "Each clean stops the shop"],
         "show": TRAY,
         "beats": [
             B("It is spring in your plant nursery, and the shop is full. But each time Flora cleans a tray, the shop stops.",
               mark=["shop"], move=[["sf", "msg", 500]]),
             B("Doug, who pays the bills, is afraid. If the customers go, the nursery closes.", mark=["shop"]),
             B("In the code, the nursery is the heap, and Flora is the garbage collector, the GC. A plant is an object.",
               "In the code, the nursery is the heap, and Flora is the garbage collector, the G C. A plant is an object.",
               mark=["flora"], notes=[["left", "Flora is the GC", "sand"]]),
             B("While the GC cleans, the threads of your program stop. The customers wait.",
               "While the G C cleans, the threads of your program stop. The customers wait.",
               mark=["shop"], notes=[["left", "Flora is the GC", "sand"], ["right", "the shop: your threads", "sand"]]),
             B("What makes a stop long, and what makes it short?", mark=["flora"]),
         ]},
        {"part": 0, "title": "Most plants die young",
         "chips": ["Eden and survivor", "The old generation", "Age and promotion"],
         "show": TRAY,
         "beats": [
             B("Most of the young plants die soon. So Flora does not pick out the dead ones.",
               mark=["young"], set={"young": {"live": 3, "dead": 9}}),
             B("In the code, most objects die young. A request for a thumbnail makes bytes, a picture, strings and a response.",
               mark=["young"]),
             B("After some milliseconds, all of them are garbage. Only a few objects live long, such as the entries of a cache.",
               mark=["young"]),
             B("She moves the few that live into a fresh tray, and the old tray is free.",
               mark=["fresh"], set={"young": {"live": 0, "dead": 0}, "fresh": {"live": 3}}, move=[["yf", "mine", 300], ["ff", "mine", 1200]]),
             B("In the code, the tray is eden, and the fresh tray is a survivor space. Together, they are the young generation.",
               mark=["young", "fresh"], notes=[["left", "the tray is eden", "sand"], ["right", "fresh tray: survivor", "sand"]]),
             B("Each object has an age: the number of young collections that it survived. The age is in the header, in four bits.",
               mark=["fresh"]),
             B("At a threshold, the GC copies the object to the old generation, the glass house. This step is the promotion.",
               "At a threshold, the G C copies the object to the old generation, the glass house. This step is the promotion.",
               mark=["glass"], set={"glass": {"plants": 3}}, move=[["fg", "mine", 300]], notes=[["low", "the glass house: old", "sand"]]),
         ]},
        {"part": 0, "title": "The garbage costs nothing, the survivors cost a copy",
         "chips": ["`GenerationsDemo`", "Threshold 2 of 15", "161 MB in, 20 MB out"],
         "show": TRAY,
         "set": {"young": {"live": 3, "dead": 9}, "glass": {"plants": 3}},
         "code": {"title": "GenerationsDemo, G1, JDK 25", "lines": [
             "GC(0) - age 1: 2912864 bytes",
             "GC(1) - age 2: 2911128 bytes",
             "GC(2) - age 3: 2911128 bytes",
             "GC(3) new threshold 2 (max threshold 15)",
             "GC(3) Old regions: 2->12",
             "",
             "the third collection: 161M->20M"]},
         "beats": [
             B("A demo ran a small thumbnail service for one second, with G1 and a heap of two hundred fifty-six megabytes.",
               mark=["young"], line=[0]),
             B("The same two point nine megabytes of cache entries survived three collections: age one, two and three.",
               mark=["fresh"], line=[0, 1, 2]),
             B("At the fourth, the survivors needed more room than G1 wanted to give. So G1 made the threshold two.",
               mark=["fresh"], line=[3]),
             B("The older objects went to the old generation, and the old regions went from two to twelve.",
               mark=["glass"], line=[4], set={"glass": {"plants": 5}}, move=[["fg", "mine", 300]]),
             B("The third collection started with one hundred sixty-one megabytes, and left twenty. The GC did not look at one of the other objects.",
               "The third collection started with one hundred sixty-one megabytes, and left twenty. The G C did not look at one of the other objects.",
               mark=["young"], line=[6], notes=[["right", "141 MB garbage: free", "mint"]]),
             B("So the expensive objects have a medium life. The GC copies them again and again, and then they die in the old generation.",
               "So the expensive objects have a medium life. The G C copies them again and again, and then they die in the old generation.",
               mark=["glass"], notes=[["right", "141 MB garbage: free", "mint"], ["left", "a medium life: expensive", "danger"]]),
             B("A cache that keeps its entries for ten minutes makes such objects.", mark=["glass"]),
         ]},
        # ---- part 1: what a collection costs
        {"part": 1, "title": "The dead plants make no work",
         "chips": ["Mark", "Sweep, copy, compact", "A young collection copies"],
         "show": TRAY,
         "set": {"young": {"live": 3, "dead": 9}, "glass": {"plants": 3}},
         "code": {"title": "Two jobs of a collector", "lines": [
             "1. find the live objects: mark,",
             "   from the roots, along each reference",
             "2. free the rest:",
             "   sweep:   cost grows with the heap",
             "   copy:    cost grows with live objects",
             "   compact: no empty area, slower",
             "",
             "young: copy   full GC of G1: compact"]},
         "beats": [
             B("Doug thinks that the dead plants make the work. Flora laughs: she does not touch one of them.",
               mark=["flora"]),
             B("In the code, a collector has two jobs. First it finds the live objects: it marks, from the roots, along each reference.",
               mark=["flora"], line=[0, 1]),
             B("Then it frees the rest. A sweep looks at each object, so its cost grows with the heap.",
               mark=["young"], line=[2, 3]),
             B("A copy moves the live objects to an empty area, so its cost grows with the live objects.",
               mark=["fresh"], line=[4], move=[["yf", "mine", 300], ["ff", "mine", 1000]]),
             B("Compact pushes the live objects together in the same area. It needs no empty area, and it is slower.",
               mark=["glass"], line=[5]),
             B("A young collection copies. A full GC of G1 compacts the complete heap, and it is the last choice.",
               "A young collection copies. A full G C of G one compacts the complete heap, and it is the last choice.",
               mark=["flora"], line=[7]),
         ]},
        {"part": 1, "title": "More living plants make a longer stop",
         "chips": ["`SurvivorCostDemo`", "Eden of 600 MB", "5 MB: 3 ms, 200 MB: 92 ms"],
         "show": TRAY,
         "set": {"young": {"live": 3, "dead": 9}, "glass": {"plants": 3}},
         "code": {"title": "SurvivorCostDemo on the test Mac", "lines": [
             "eden: 600 MB in each case",
             "",
             "alive     pause",
             "  5 MB    about 3 ms",
             " 50 MB    10 to 12 ms",
             "100 MB    27 to 31 ms",
             "200 MB    57 to 92 ms"]},
         "beats": [
             B("With three living plants in the tray, the stop is short.",
               mark=["fresh"], set={"fresh": {"live": 3}}, move=[["yf", "mine", 300], ["ff", "mine", 1100]]),
             B("In the code, a demo fills an eden of six hundred megabytes, and keeps a different part of it alive.",
               mark=["young"], line=[0]),
             B("With five megabytes alive, the pause was about three milliseconds.",
               mark=["fresh"], line=[3], notes=[["left", "5 MB alive: about 3 ms", "mint"]]),
             B("With two hundred megabytes alive, it was fifty-seven to ninety-two milliseconds. The size of eden was the same.",
               mark=["shop"], line=[6], set={"young": {"live": 12, "dead": 0}, "fresh": {"live": 9}},
               move=[["yf", "mine", 300], ["ff", "mine", 900], ["yf", "mine", 1400], ["ff", "mine", 2000]],
               notes=[["left", "5 MB alive: about 3 ms", "mint"], ["right", "200 MB: 57 to 92 ms", "danger"]]),
             B("Make a guess for one hundred megabytes alive. It was twenty-seven to thirty-one milliseconds.",
               mark=["fresh"], line=[5]),
             B("So to make a young collection short, keep fewer objects alive. More garbage does not make it longer.",
               mark=["flora"], notes=[["low", "keep fewer objects alive", "mint"]]),
         ]},
        {"part": 1, "title": "All threads stop at a safepoint",
         "chips": ["A copy moves the address", "A safepoint", "5 µs to stop, 8.5 ms to clean"],
         "show": TRAY,
         "set": {"young": {"live": 3, "dead": 9}, "glass": {"plants": 3}, "fresh": {"live": 3}},
         "code": {"title": "The safepoint log on the test Mac", "lines": [
             "Safepoint \"G1CollectForAllocation\",",
             "  Reaching safepoint: 5041 ns,",
             "  At safepoint: 8459000 ns"]},
         "beats": [
             B("Why must the customers wait? A copy changes the address of an object, so each reference to it must change too.",
               mark=["shop"]),
             B("No thread may use the object at that moment. So the JVM stops all threads of the program at a safepoint.",
               mark=["shop"], line=[0], move=[["sf", "msg", 300]]),
             B("A safepoint is a place in the code where the JVM knows all references of the thread.",
               mark=["flora"], notes=[["left", "a safepoint: all stop", "sand"]]),
             B("The log shows two parts. All threads stopped in five microseconds, and the collection took eight point five milliseconds.",
               mark=["flora"], line=[1, 2]),
             B("If the first number is large, do not change the GC. Look for a thread that runs for many milliseconds with no check for a safepoint.",
               "If the first number is large, do not change the G C. Look for a thread that runs for many milliseconds with no check for a safepoint.",
               mark=["shop"], line=[1], notes=[["left", "a safepoint: all stop", "sand"], ["right", "a large first number?", "danger"]]),
             B("Then Doug asks: does she also look through the glass house each time?", mark=["glass"]),
         ]},
        # ---- part 2: write barriers and the card table
        {"part": 2, "title": "A flag at each string into the glass house",
         "chips": ["An old object holds a young one", "Cards of 512 bytes", "The write barrier"],
         "show": TRAY,
         "set": {"young": {"live": 3, "dead": 9}, "glass": {"plants": 5}},
         "code": {"title": "The write barrier", "lines": [
             "old[i] = photo;      // your code",
             "",
             "// what the write barrier adds:",
             "card_table[address / 512] = MARKED;"]},
         "beats": [
             B("Some old plants hold a young one with a string. If Flora forgets it, she throws away a plant that lives.",
               mark=["glass"], move=[["fg", "mine", 300, "back"]]),
             B("In the code, the cache is in the old generation, and each new entry is a young object. The old object keeps it alive.",
               mark=["glass"], line=[0]),
             B("Must the GC read all old objects to find such references? That takes as long as a full GC.",
               "Must the G C read all old objects to find such references? That takes as long as a full G C.",
               mark=["glass"]),
             B("So Flora puts a flag there each time she ties a string. When she cleans a tray, she goes only to the flags.",
               mark=["glass"], set={"glass": {"flags": 2}}, move=[["fg", "msg", 300]]),
             B("In the code, the JVM divides the heap into cards of five hundred twelve bytes, with one byte for each card: the card table.",
               mark=["glass"], line=[3], notes=[["left", "a flag is a card", "sand"]]),
             B("When your code stores a reference, it also marks the card of that field. These additional instructions are the write barrier.",
               mark=["flora"], line=[0, 2, 3], notes=[["left", "a flag is a card", "sand"], ["right", "the write barrier", "sand"]]),
             B("Then a young collection reads the roots and the marked cards, and not the rest.",
               mark=["glass"], line=[3]),
         ]},
        {"part": 2, "title": "Each store in a new place marks one card",
         "chips": ["`CardScanDemo`", "781,250 cards", "The remembered set"],
         "show": TRAY,
         "set": {"young": {"live": 3, "dead": 9}, "glass": {"plants": 5, "flags": 2}},
         "code": {"title": "CardScanDemo on the test Mac", "lines": [
             "old array: 400 MB = 781,250 cards",
             "",
             "stores      cards read",
             "     0          267",
             "    10          277",
             "10,000       10,267"]},
         "beats": [
             B("A demo has an old array of four hundred megabytes: seven hundred eighty-one thousand two hundred fifty cards.",
               mark=["glass"], line=[0]),
             B("With no store in that array, the first young collection read two hundred sixty-seven cards. They come from the start of the JVM.",
               mark=["glass"], line=[3]),
             B("Make a guess for ten stores, and for ten thousand.", mark=["glass"], line=[2]),
             B("With ten stores, it read two hundred seventy-seven. With ten thousand stores, it read ten thousand two hundred sixty-seven.",
               mark=["glass"], line=[4, 5], set={"glass": {"flags": 3}}),
             B("So each store in a new place added exactly one card.",
               mark=["glass"], line=[4, 5], notes=[["right", "one store, one card", "mint"]]),
             B("G1 also keeps a list for each part of the heap: the cards in other parts that point into it. This list is the remembered set.",
               mark=["glass"], notes=[["right", "one store, one card", "mint"], ["left", "the remembered set", "sand"]]),
         ]},
        {"part": 2, "title": "Two barriers, at each store, in all your code",
         "chips": ["Snapshot-at-the-beginning", "The old value is kept", "The price of each store"],
         "show": TRAY,
         "set": {"young": {"live": 3, "dead": 9}, "glass": {"plants": 5, "flags": 3}},
         "beats": [
             B("G1 has a second barrier. While G1 marks the old generation, your program runs and changes references.",
               mark=["glass"]),
             B("So the barrier keeps the old value of a field before a store. Then G1 finds each object that was alive at the start of the marking.",
               mark=["flora"], notes=[["left", "keep the old value", "sand"]]),
             B("The source code of JDK twenty-five calls it snapshot-at-the-beginning. The test Mac did not measure it.",
               "The source code of J D K twenty-five calls it snapshot at the beginning. The test Mac did not measure it.",
               mark=["flora"]),
             B("You pay for the two barriers at each store of a reference, in all of your code.",
               mark=["flora"], notes=[["left", "keep the old value", "sand"], ["right", "a price at each store", "danger"]]),
             B("Then a large tree arrives at the nursery.", mark=["shop"]),
         ]},
        # ---- part 3: regions
        {"part": 3, "title": "Squares on the floor: the regions of G1",
         "chips": ["Garbage-First", "A role for each region", "1 MB to 32 MB"],
         "show": FLOOR,
         "set": {"young": {"live": 3, "dead": 9}, "glass": {"plants": 5, "flags": 2}},
         "code": {"title": "Region size on the test Mac", "lines": [
             "size = max heap / 2,048,",
             "       up to a power of two, 1 MB or more",
             "",
             "-Xmx1g     1 MB",
             "-Xmx8g     4 MB",
             "-Xmx40g   32 MB  (the largest, no flag)"]},
         "beats": [
             B("Flora paints squares on the floor. Each square is for young plants, or for old ones, or it is free.",
               mark=["floor"], move=[["fl", "mine", 300]]),
             B("In the code, this is G1, Garbage-First. It is the default on a computer with two processors or more and about two gigabytes of memory.",
               "In the code, this is G one, garbage first. It is the default on a computer with two processors or more and about two gigabytes of memory.",
               mark=["flora"]),
             B("From JDK twenty-seven, it is the default on each computer.",
               "From J D K twenty-seven, it is the default on each computer.", mark=["flora"]),
             B("G1 divides the heap into regions of one size, and gives each region a role: eden, survivor, old, or free.",
               mark=["floor"], notes=[["left", "a square is a region", "sand"]]),
             B("After a young collection, the regions of eden are free, and each can get a new role.",
               mark=["floor"], set={"floor": {"list": "..o..o....o."}}),
             B("The size of a region is the maximum heap divided by two thousand forty-eight, then made larger to a power of two.",
               mark=["floor"], line=[0, 1]),
             B("On the test Mac, one gigabyte gave regions of one megabyte, and forty gigabytes gave thirty-two megabytes.",
               mark=["floor"], line=[3, 4, 5], set={"floor": {"list": "yyo..oy...o."}}),
         ]},
        {"part": 3, "title": "A large tree takes a full row",
         "chips": ["Humongous", "3 MiB + 16 bytes: 4 regions", "`G1 Humongous Allocation`"],
         "show": FLOOR,
         "set": {"young": {"live": 3, "dead": 9}, "glass": {"plants": 5, "flags": 2}},
         "code": {"title": "HumongousDemo, heap of 1 GB", "lines": [
             "Heap Region Size: 1M",
             "a photo: byte[3 MiB] + 16 bytes header",
             "  = 4 regions",
             "",
             "GC(0) Humongous regions: 48->0",
             "",
             "-XX:G1HeapRegionSize   larger regions"]},
         "beats": [
             B("The large tree does not fit into one square. It takes a row, and nobody can use the rest of the last square.",
               mark=["floor"], set={"floor": {"list": "yyo.tttto.y."}}),
             B("In the code, an object larger than half a region is humongous. It does not go into eden.",
               mark=["floor"], notes=[["left", "a large tree: humongous", "sand"]]),
             B("It gets regions in a row, and they are for this object only.", mark=["floor"]),
             B("A demo makes photos of three mebibytes, with regions of one megabyte. Make a guess: how many regions does one photo take?",
               mark=["floor"], line=[0, 1]),
             B("Four. An array has a header of sixteen bytes, so the photo needs a fourth region for the last sixteen bytes.",
               mark=["floor"], line=[1, 2], notes=[["left", "a large tree: humongous", "sand"], ["right", "3 MiB + 16 B: 4 regions", "danger"]]),
             B("The log shows forty-eight such regions at the first collection, for twelve photos. All were dead, so G1 freed them with no copy.",
               mark=["floor"], line=[4], set={"floor": {"list": "yyo.....o.y."}}),
             B("But while a photo lives, it needs four free regions in a row. Many humongous objects also start the marking of G1.",
               mark=["floor"], set={"floor": {"list": "yyo.tttto.y."}}),
             B("If you see the line humongous allocation frequently, read the file in pieces. Or set larger regions with a flag.",
               mark=["flora"], line=[6]),
             B("Regions also keep the pauses short: G1 can clean some old regions, and not all. Its default goal is two hundred milliseconds for a pause.",
               mark=["floor"], notes=[["low", "default goal: 200 ms", "sand"]]),
         ]},
        # ---- part 4: the cycle of G1
        {"part": 4, "title": "Flora marks while the shop is open",
         "chips": ["45% of the heap", "Concurrent mark", "Mixed: the most garbage first"],
         "show": FLOOR,
         "set": {"young": {"live": 3, "dead": 9}, "glass": {"plants": 6, "flags": 2}, "floor": {"list": "yyoyooyyoyo."}},
         "flat": {"code": {"title": "G1CycleDemo, heap of 256 MB, on the test Mac", "lines": [
             "GC(13) Pause Young (Concurrent Start) 247M->203M 2.098ms",
             "GC(14) Pause Remark  214M->214M  0.329ms",
             "GC(14) Pause Cleanup 223M->223M  0.025ms",
             "GC(14) Concurrent Mark Cycle 4.296ms",
             "GC(15) Pause Young (Prepare Mixed) 244M->143M 0.967ms",
             "GC(16) Pause Young (Mixed) 247M->181M 2.950ms",
             "",
             "the rules in the source of JDK 25:",
             "  85% live or more: not a candidate",
             "  garbage of up to 5% of the heap can stay",
             "  the candidates in 8 mixed collections at most"]}},
         "beats": [
             B("Most of the time, G1 does only young collections, and the old generation grows.", line=[0]),
             B("When the old generation reaches forty-five percent of the heap, G1 starts a cycle. G1 changes this number later.",
               line=[0]),
             B("The cycle starts in a young pause. Then G1 marks the old generation while your program runs.", line=[0, 3]),
             B("Remark and Cleanup are two short pauses that end the marking. Now G1 knows how much garbage each old region has.",
               "Remark and cleanup are two short pauses that end the marking. Now G1 knows how much garbage each old region has.",
               line=[1, 2]),
             B("After that, the mixed collections clean all young regions and some old ones.", line=[4, 5]),
             B("G1 takes the old regions with the most garbage first, and that gives it its name: Garbage-First.",
               "G1 takes the old regions with the most garbage first, and that gives it its name: garbage first.",
               line=[5]),
             B("A region with eighty-five percent live objects or more is not a candidate. G1 can leave garbage of up to five percent of the heap.",
               line=[8, 9]),
             B("It plans to clean the candidates in eight mixed collections at most.", line=[10]),
         ]},
        {"part": 4, "title": "No free square, and a shorter order does not help",
         "chips": ["`Evacuation Failure`", "`Pause Full`", "`MaxGCPauseMillis=20`: 73"],
         "show": FLOOR,
         "set": {"young": {"live": 9, "dead": 3}, "glass": {"plants": 6, "flags": 2}, "floor": {"list": "yyoyooyyoyoy"}},
         "code": {"title": "G1CycleDemo, the same cache", "lines": [
             "                     evacuation  full",
             "                     failures    GCs",
             "-Xmx256m                  75       1",
             "-Xmx256m",
             "  -XX:MaxGCPauseMillis=20 73       1",
             "-Xmx512m                  23       0",
             "-Xmx1g                     0       0"]},
         "beats": [
             B("More plants come. Flora has a living plant in her hand, she finds no free square, and the shop stops.",
               mark=["flora"], move=[["yf", "mine", 300], ["fl", "kill", 1400]]),
             B("In the code, two lines in the log are bad news. With evacuation failure, G1 found no free region for a copy.",
               mark=["floor"], notes=[["left", "Evacuation Failure", "danger"]]),
             B("With pause full, G1 stopped all threads, and compacted the complete heap.",
               mark=["shop"], notes=[["left", "Evacuation Failure", "danger"], ["right", "Pause Full", "danger"]]),
             B("So Doug gives an order: each stop must be shorter! Flora runs, and the floor is still full.",
               mark=["shop"], move=[["sf", "msg", 300]]),
             B("In the code, that is a shorter pause goal of twenty milliseconds. Make a guess: how many failures go away?",
               mark=["floor"], line=[3, 4]),
             B("With two hundred fifty-six megabytes, seventy-five pauses had a failure. With the goal of twenty milliseconds, seventy-three had one.",
               mark=["floor"], line=[2, 3, 4]),
             B("A shorter pause goal makes no free regions. A larger heap does.",
               mark=["floor"], notes=[["low", "a pause goal: no free region", "danger"]]),
         ]},
        # ---- the return
        {"part": 4, "title": "More floor, and the customers go home",
         "chips": ["`-Xmx1g`: no failure", "Room, or less alive", "Read the log"],
         "show": FLOOR,
         "set": {"young": {"live": 3, "dead": 9}, "glass": {"plants": 6, "flags": 2}, "floor": {"list": "yyoyooyyoyoy"}},
         "code": {"title": "G1CycleDemo, the same cache", "lines": [
             "-Xmx512m     23 failures, 0 full GCs",
             "-Xmx1g        0 failures, 0 full GCs"]},
         "beats": [
             B("Then they open the wall, and the floor has more squares. Each plant that moves finds a place.",
               mark=["floor"], set={"floor": {"rows": 4, "list": "yyo.oy..o...y..."}}, move=[["fl", "mine", 300]]),
             B("In the code, five hundred twelve megabytes had twenty-three failures. One gigabyte had none.",
               mark=["floor"], line=[0, 1], notes=[["right", "-Xmx1g: 0 failures", "mint"]]),
             B("A cache with a maximum size also helps, because it keeps less alive.", mark=["glass"]),
             B("The customers go home with flowers, and the shop stops only for short moments.",
               mark=["shop"], move=[["sf", "mine", 300, "back"]]),
             B("In your GC log, look for evacuation failure and pause full. They say that the heap needs more room.",
               "In your G C log, look for evacuation failure and pause full. They say that the heap needs more room.",
               mark=["flora"], notes=[["left", "Evacuation Failure? Pause Full?", "sand"]]),
             B("Then give the heap more room, or keep less alive. Do not change the pause goal.",
               mark=["flora"], notes=[["left", "Evacuation Failure? Pause Full?", "sand"], ["low", "more room, or less alive", "mint"]]),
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

out = ROOT / "content/story/mem-04.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
print("wrote", out.relative_to(ROOT))
