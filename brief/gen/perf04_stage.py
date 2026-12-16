"""The stage of lesson perf-04: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/perf-04.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your sandwich bar, at noon, next to a large building site.
  The people      Josie, who cuts onions, and Archie, who cuts peppers.
  The stake       the builders have a short lunch break. Who waits too long goes back to work hungry.
  The search      you have two good cooks, and they are slower than you can explain. What do they wait for?
  The first fix   you put a second board next to the first one. It helps a little, and their elbows still meet.
  The turn        they share no food, but they share a place. Each one needs a board alone, with enough space around it.
  The return      each builder eats. Which two threads of yours write next to each other?

What each object is in code: a cook is a core with its thread, the onion and the pepper are two fields, a board is a cache line,
empty trays are padding, and the paper with the marks is a counter.
Each number in the text below is a number of the lesson text.

The table is in the middle, between Josie and Archie. The builders are at the upper right, and the thing of the chapter is in front.
"""

# "req" is the board that goes to a cook, "back" is a sandwich, "kill" is a cook who must wait, "write" is a mark on a paper

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric sandwich bar. A long table with a cutting board, an onion and a pepper is in the middle. Two cooks with white hats and a group of hungry builders are around it.",
    "legend": [["the board goes to a cook", "req"], ["a sandwich", "back"], ["a cook who waits", "kill"], ["a mark on a paper", "write"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "josie": {"kind": "HeadCook", "at": [-13, 0], "phone": [-8, 0], "name": "Josie", "tag": "over", "opts": {"shirt": "purple", "skin": "light", "hair": "#a5632f"}},
        "table": {"kind": "CutTable", "at": [0, 0], "phone": [0, 0], "name": "Table", "opts": {"knife": "left"}},
        "archie": {"kind": "Chef", "at": [13, 0], "phone": [8, 0], "name": "Archie", "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b"}},
        "men": {"kind": "Crowd", "at": [0, 13], "phone": [0, 8], "name": "Builders", "tag": "over", "opts": {"people": 5}},
        "pantry": {"kind": "Cabinet", "at": [0, -13], "phone": [0, -8], "name": "Pantry"},
        "watch": {"kind": "Stopwatch", "at": [0, -13], "phone": [0, -8], "name": "Lunch break", "opts": {"value": 0.7}},
        "ruler": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "Your tries", "opts": {"rows": [{}, {}, {}]}},
        "trays": {"kind": "LetterTray", "at": [0, -13], "phone": [0, -8], "name": "Empty tray", "opts": {"letters": 0}},
        "sign": {"kind": "RuleCard", "at": [0, -13], "phone": [0, -8], "name": "Ready sign", "opts": {"word": "only me", "tone": "red", "lines": 0}},
        "tally": {"kind": "Tally", "at": [0, -13], "phone": [0, -8], "name": "Sandwiches", "opts": {"marks": 3}},
    },
    "links": {
        "tj": ["table", "josie"],
        "ta": ["table", "archie"],
        "tm": ["table", "men"],
        "pt": ["pantry", "table"],
        "wt": ["watch", "table", {"variant": "dashed"}],
        "rt": ["ruler", "table"],
        "yt": ["trays", "table"],
        "st": ["sign", "table"],
        "lt": ["tally", "table"],
    },
    "steps": [
        {   # chapter 1, part 1: caches move memory in lines, not in fields. The stake
            "part": 0,
            "title": "The board comes from the pantry with all that lies on it",
            "chips": ["`volatile long parsed, written;`", "Memory moves in blocks", "Both fields are in one block"],
            "show": ["josie", "table", "archie", "men", "pantry"],
            "beats": [
                {"say": "It is noon, and the builders stand at your door. Their break is short, so each minute counts.",
                 "mark": ["men"]},
                {"say": "The pantry is far. So nobody brings one onion, you always bring a full board.",
                 "mark": ["pantry"], "move": [["pt", "req", 1500]]},
                {"say": "For Josie alone, that is good. She takes the onion, and the pepper is there too.",
                 "mark": ["josie"], "move": [["tj", "req", 500]]},
                {"say": "In the code, a board is a cache line. The memory moves in blocks, and all the fields of a block travel together.",
                 "mark": ["table"],
                 "notes": [["left", "parsed at offset 16", "plain"], ["right", "written at offset 24", "plain"]]},
                {"say": "The queue gets longer. So you call a second cook.",
                 "mark": ["archie"]},
            ],
        },
        {   # chapter 2, part 2: false sharing: two threads, two fields, one line
            "part": 1,
            "title": "Two cooks, one board, and it goes from hand to hand",
            "chips": ["Two threads, two counters", "Each write takes the line away", "The result is right, and late"],
            "show": ["josie", "table", "archie", "men", "watch"],
            "beats": [
                {"say": "Josie cuts onions, and Archie cuts peppers. They share no food, so you expect two times the speed.",
                 "mark": ["josie", "archie"]},
                {"say": "But both need the board. Josie takes it, Archie takes it back, and then Josie again.",
                 "mark": ["table"], "set": {"table": {"knife": "right"}}, "move": [["tj", "req", 400], ["ta", "req", 1600], ["tj", "kill", 2800, "back"], ["ta", "kill", 4000, "back"]]},
                {"say": "In the code, this is false sharing. The program shares nothing, and the hardware shares the line.",
                 "mark": ["table"],
                 "notes": [["left", "neighbors: 922 ms", "danger"]]},
                {"say": "No sandwich is wrong, and no error comes. It only takes seven times as long.",
                 "mark": ["watch"],
                 "notes": [["right", "64 bytes between them: 139 ms", "mint"]]},
                {"say": "Two builders look at the clock, and go. So you buy a second board.",
                 "mark": ["men"], "set": {"men": {"people": 3}}},
            ],
        },
        {   # chapter 3, part 3: how far apart is far enough?
            "part": 2,
            "title": "The second board is too near, and their elbows meet",
            "chips": ["Padding: how many bytes?", "Less than 64 bytes: one line", "128 bytes are safe"],
            "show": ["josie", "table", "archie", "men", "ruler"],
            "set": {"table": {"boards": 2, "gap": "near"}, "men": {"people": 3}},
            "beats": [
                {"say": "You put it directly next to the first one. It is better, but Archie's elbow still hits Josie's onion.",
                 "mark": ["table"], "move": [["tj", "kill", 1900, "back"]]},
                {"say": "So you move it, and you take the time again. And again.",
                 "mark": ["ruler"], "set": {"ruler": {"rows": [{"mark": "bad"}, {"mark": "bad"}, {}]}},
                 "notes": [["left", "64 bytes apart: 485 ms", "sand"]]},
                {"say": "Then, at two hands of space, both cooks are quick.",
                 "mark": ["table"], "set": {"table": {"gap": "far"}, "ruler": {"rows": [{"mark": "bad"}, {"mark": "bad"}, {"mark": "ok"}]}}, "move": [["tj", "req", 400], ["ta", "req", 600], ["tm", "back", 2200]],
                 "notes": [["right", "128 bytes apart: 200 ms", "mint"]]},
                {"say": "In the code, the space is the distance between two fields. Each chip has its own rule, so measure it.",
                 "mark": ["ruler"]},
                {"say": "You are happy, and you go home. In the night, somebody cleans the kitchen.",
                 "mark": ["men"]},
            ],
        },
        {   # chapter 4, part 4: padding with a chain of classes
            "part": 3,
            "title": "The cleaner moves the boards, so empty trays go between them",
            "chips": ["`long p1, p2, p3, ...`", "The JVM can move your fields", "A chain of classes keeps them"],
            "show": ["josie", "table", "archie", "men", "trays"],
            "set": {"table": {"boards": 2, "gap": "far"}},
            "beats": [
                {"say": "The cleaner likes a tidy table. In the morning, the boards are in a new order.",
                 "mark": ["table"],
                 "notes": [["left", "JDK 21: written at 16, parsed at 152", "sand"]]},
                {"say": "In the code, that is the JVM. It can change the order of the fields in one class.",
                 "mark": ["table"]},
                {"say": "So you build three layers: a board, then empty trays, then the second board.",
                 "mark": ["trays"], "set": {"table": {"trays": True}}, "move": [["yt", "write", 900]]},
                {"say": "In the code, each layer is a class of its own. The fields of the parent always come first.",
                 "mark": ["trays"],
                 "notes": [["right", "72 bytes apart on both JDKs", "mint"]]},
                {"say": "It costs room, so do it only for these two. Then a man comes to sell you a sign.",
                 "mark": ["archie"]},
            ],
        },
        {   # chapter 5, part 5: Contended works for the JDK, and not for you
            "part": 4,
            "title": "The sign says only me, and nobody in your kitchen reads it",
            "chips": ["`@Contended` on your field", "The JVM ignores it", "No warning tells you"],
            "show": ["josie", "table", "archie", "men", "sign"],
            "set": {"table": {"boards": 2, "gap": "near"}},
            "beats": [
                {"say": "Put this sign on a board, he says, and all others keep away. That is easier than trays.",
                 "mark": ["sign"], "move": [["st", "req", 900]]},
                {"say": "You put it up, and the elbows meet again. Nobody is angry, and nobody says a word.",
                 "mark": ["josie", "archie"], "move": [["tj", "kill", 900, "back"], ["ta", "kill", 1100, "back"]]},
                {"say": "In the code, the sign is an annotation of the JDK. For your own classes, the JVM ignores it.",
                 "voice": "In the code, the sign is an annotation of the J D K. For your own classes, the JVM ignores it.",
                 "mark": ["sign"],
                 "notes": [["left", "no flag: 16 and 24, as before", "danger"]]},
                {"say": "It works in the kitchens of the man who made it. There, it holds a lot of space free.",
                 "mark": ["sign"],
                 "notes": [["right", "with the flag: 144 and 280", "sand"]]},
                {"say": "You bring the trays back. Now only the paper is left.",
                 "mark": ["table"], "set": {"table": {"gap": "far", "trays": True}}},
            ],
        },
        {   # chapter 6, part 6: LongAdder. The return
            "part": 5,
            "title": "One paper for all marks is slow, and a paper each is quick",
            "chips": ["`AtomicLong`, many writers", "One field, all threads wait", "`LongAdder` has many cells"],
            "callout": ["next", "Rule", "Give each writer a place alone, and add it up later."],
            "show": ["josie", "table", "archie", "men", "tally"],
            "set": {"table": {"boards": 2, "gap": "far", "trays": True}},
            "beats": [
                {"say": "For each sandwich, a cook makes a mark on one paper. So both of them wait for the pen.",
                 "mark": ["tally"], "move": [["lt", "kill", 900, "back"]],
                 "notes": [["left", "AtomicLong: 580 ms", "danger"]]},
                {"say": "No tray helps here, because it is the same paper. So each cook gets one, and you add them when you close.",
                 "mark": ["josie", "archie"], "set": {"tally": {"marks": 10}}, "move": [["tj", "write", 1700, "back"], ["ta", "write", 1900, "back"]]},
                {"say": "In the code, that is a LongAdder. The cells stand far apart, and the sum comes at the end.",
                 "mark": ["tally"],
                 "notes": [["right", "LongAdder: 82 ms", "mint"]]},
                {"say": "The last builder takes his sandwich, and he is back on the site in time.",
                 "mark": ["men"], "move": [["tm", "back", 600]]},
                {"say": "Which two threads of yours write next to each other?",
                 "mark": ["table"]},
            ],
        },
    ],
}
