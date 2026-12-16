"""The stage of lesson mem-07: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/mem-07.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the lost property office of the trains, with shelves, a list on the wall and lockers.
  The people      Tara, who works there, Steve, her chief, and Jenny, a child who lost her toy bear.
  The stake       the office is so full that Tara cannot find the bear, and Jenny does not sleep without it.
  The search      what fills the office, and who holds it?
  The first fix   Steve calls the cleaners again. They do good work, but they keep each thing on the list, and nothing goes.
  The turn        follow one thing back to the list, and give the list a limit. Then look outside the room too.
  The return      Jenny holds her bear. In your program, which list only grows?

What each object is in code: the shelf is the heap, a lost thing is an object, the list is a static map and a root, the cleaners are the
garbage collector, the lockers are memory outside the heap, one card for all lockers is an arena.
Each number in the text below is a number of the lesson text.

How code is said: JVM is said letter by letter, `close` is a word, `Arena` is "an arena", `jcmd` is not spoken.

Jenny, Tara and the shelf stand on one line. The list is at the upper right. The lockers are at the lower left.
"""

# "req" is a question or a search, "back" is the answer or the bear, "heavy" is a lost thing, "kill" is a line that goes away

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric lost property office. A clerk stands between a child and a high shelf with umbrellas, bags and hats. "
           "A long list hangs on a board at the back, and six lockers stand at the front.",
    "legend": [["a search", "req"], ["a lost thing", "heavy"], ["it leaves the list", "kill"]],
    "view": {"wide": [-350, -206, 700, 432], "phone": [-170, -220, 340, 448]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 206], "phone": [0, 212]},
    },
    "things": {
        "jenny": {"kind": "BearChild", "at": [-13, 0], "phone": [-9, 0], "name": "Jenny", "opts": {"sad": True}},
        "tara": {"kind": "Person", "at": [0, 0], "phone": [0, 0], "name": "Tara", "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b"}},
        "shelf": {"kind": "LostShelf", "at": [13, 0], "phone": [8, 0], "name": "Lost things", "opts": {"fill": 6}},
        "list": {"kind": "NameList", "at": [0, 13], "phone": [0, 9], "name": "List on the wall", "tag": "over", "opts": {"lines": 4}},
        "lockers": {"kind": "LockerWall", "at": [0, -13], "phone": [0, -8], "name": "Lockers", "opts": {"used": 1}},
    },
    "links": {
        "jt": ["jenny", "tara"], "ts": ["tara", "shelf"], "tl": ["tara", "list"], "tk": ["tara", "lockers"],
    },
    "steps": [
        {   # chapter 1, part 1: a leak in Java. The first fix that fails
            "part": 0,
            "title": "The shelf is full, and the cleaners take nothing",
            "chips": ["`jcmd <pid> GC.class_histogram`", "A leak: reachable, but not used", "A cache with no limit"],
            "show": ["jenny", "tara", "shelf", "list", "lockers"],
            "beats": [
                {"say": "Jenny lost her toy bear on the train, and she cannot sleep without it. She asks at your lost property office.",
                 "mark": ["jenny"], "move": [["jt", "req", 2600]]},
                {"say": "But the shelf is so full that Tara finds nothing. Her chief, Steve, calls the cleaners again.",
                 "mark": ["shelf"], "set": {"shelf": {"fill": 12}, "list": {"lines": 7}}, "move": [["ts", "req", 700]]},
                {"say": "They clean well, and the shelf stays full. They may not take a thing that is on the list.",
                 "mark": ["list"]},
                {"say": "In the code, the shelf is the heap, and the cleaners are the garbage collector. This is a leak: the list never lets go.",
                 "mark": ["shelf", "list"]},
                {"say": "So Tara counts the things of each kind.",
                 "mark": ["tara"], "move": [["ts", "req", 600]], "notes": [["left", "20,000 uploads: 20,000 thumbnails", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: the holder. The turn
            "part": 1,
            "title": "Who holds this umbrella? Follow it back to the list",
            "chips": ["`jcmd <pid> GC.heap_dump`", "Retained: what goes with it", "A dump stops the program"],
            "show": ["jenny", "tara", "shelf", "list", "lockers"],
            "set": {"shelf": {"fill": 12}, "list": {"lines": 7}},
            "beats": [
                {"say": "She knows what fills the shelf, but not why it stays. So she takes a photo of the full room.",
                 "mark": ["shelf"], "notes": [["left", "the photo: a file, app.hprof", "plain"]]},
                {"say": "Then she takes one umbrella, and she asks: who holds you? Its label leads to a line on the list.",
                 "mark": ["list"], "set": {"list": {"hot": 3}}, "move": [["ts", "back", 300, "back"], ["tl", "req", 4200]]},
                {"say": "In the code, the photo is a heap dump, and you follow the path to a root.",
                 "mark": ["tara"]},
                {"say": "The list is only a piece of paper. But if it goes, almost all of the things can go with it.",
                 "mark": ["list", "shelf"], "notes": [["right", "a map of 64 bytes holds 44.6 MB", "danger"]]},
                {"say": "That is its retained size. But Tara needs the list!", "mark": ["tara"]},
            ],
        },
        {   # chapter 3, part 3: a cache with a limit
            "part": 2,
            "title": "A red line on the list, and the oldest thing leaves",
            "chips": ["`removeEldestEntry`", "Least recently used goes first", "Two threads and no lock"],
            "callout": ["tip", "Good to know", "Give each cache a maximum size. The map removes the old entries."],
            "show": ["jenny", "tara", "shelf", "list", "lockers"],
            "set": {"shelf": {"fill": 12}, "list": {"lines": 7}},
            "beats": [
                {"say": "She draws a red line on the list, and that is the limit. For each new thing, one old thing must go.",
                 "mark": ["list"], "set": {"list": {"lines": 4, "limit": True}}, "move": [["tl", "kill", 2800, "back"]]},
                {"say": "Which one? The thing that nobody asked for, for the longest time.",
                 "mark": ["list"], "set": {"list": {"hot": 1}}},
                {"say": "The cleaners come, and this time they can work. The shelf has room again.",
                 "mark": ["shelf"], "set": {"shelf": {"fill": 4}}, "move": [["ts", "heavy", 500, "back"], ["ts", "heavy", 1500, "back"]], "notes": [["right", "limit 1,000: 2.5 MB, and it stays", "mint"]]},
                {"say": "In the code, this is a cache with a maximum size. Without it, the heap grows with each upload.",
                 "mark": ["list"], "notes": [["left", "no limit, 100,000 uploads: 223.3 MB", "danger"]]},
                {"say": "But the station calls: your office still takes more and more room! And the bear is not on the shelf.", "mark": ["tara"]},
            ],
        },
        {   # chapter 4, part 4: native memory tracking
            "part": 3,
            "title": "The shelf is fine, and the office still grows",
            "chips": ["`VM.native_memory baseline`", "The heap is only one part", "A heap dump shows nothing"],
            "show": ["jenny", "tara", "shelf", "list", "lockers"],
            "set": {"shelf": {"fill": 4}, "list": {"lines": 4, "limit": True}, "lockers": {"used": 5}},
            "beats": [
                {"say": "Tara looks at her photo again, and the shelf is almost empty. So the photo cannot help her here.",
                 "mark": ["shelf"]},
                {"say": "She measures each room now, and again some hours later. Then she compares the two.",
                 "mark": ["tara"], "move": [["ts", "req", 600], ["tl", "req", 1500], ["tk", "req", 2400]]},
                {"say": "Only one number is larger: the lockers in the next room.",
                 "mark": ["lockers"], "set": {"lockers": {"used": 6}}, "notes": [["left", "Other: committed +64 MB", "danger"]]},
                {"say": "In the code, the lockers are memory outside the heap: direct buffers, and the stacks of threads. The JVM can count it, if you start it with a flag.",
                 "mark": ["lockers"], "notes": [["right", "the heap: no change", "plain"]]},
                {"say": "Is the bear in one of them?", "mark": ["jenny"], "move": [["jt", "req", 300]]},
            ],
        },
        {   # chapter 5, part 5: arenas, and the return
            "part": 4,
            "title": "One card opens all the lockers, and Jenny sleeps",
            "chips": ["`Arena.ofConfined()`", "You choose the moment: `close()`", "A quiet heap, and no GC"],
            "show": ["jenny", "tara", "shelf", "list", "lockers"],
            "set": {"shelf": {"fill": 3}, "list": {"lines": 4, "limit": True}, "lockers": {"used": 6}},
            "beats": [
                {"say": "The lockers are shut, and their keys lie on the shelf. A locker opens only when a cleaner finds its key.",
                 "mark": ["lockers"]},
                {"say": "But the shelf is clean now, so no cleaner comes. The lockers wait, and Jenny waits too.",
                 "mark": ["shelf"], "notes": [["left", "no GC for 3 seconds: still 64 MB", "danger"]]},
                {"say": "So Tara takes one card for all the lockers. When she closes the card, each locker is free at once.",
                 "mark": ["lockers"], "set": {"lockers": {"used": 0, "one": True}}, "move": [["tk", "req", 2600]], "notes": [["right", "arena closed: from 32 MB to 0 MB", "mint"]]},
                {"say": "In the code, the card is an arena. And in the last locker sits the bear!",
                 "mark": ["lockers"], "move": [["tk", "back", 2400, "back"]]},
                {"say": "Jenny holds it, and she sleeps tonight. In your program, which list only grows?",
                 "mark": ["jenny"], "set": {"jenny": {"sad": False, "bear": True}}, "move": [["jt", "back", 100, "back"]]},
            ],
        },
    ],
}
