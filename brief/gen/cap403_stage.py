"""The stage of lesson cap4-03, one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cap4-03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your night market, which you build up each evening.
  The people      Conrad, who builds it up, and Delia, who is first in the line and hungry.
  The stake       the line waits outside until the last stall stands, and Delia wants her soup.
  The search      where does the time go, in each sale or in the start of the evening?
  The first fix   faster sales. They cost almost nothing, so the line outside does not move.
  The turn        Conrad writes the full plan one time, in spring, and each evening he only follows it.
  The return      the gate opens sooner, and Delia has her soup. What does your program find out again at each start?

What each object is in code: a stall is a component, Conrad is the container, the truck of the carpenter is Byte Buddy, the sheet is the
generated registry, and the photo of the truck is the archive of classes.
Each number in the text below is a number of the lesson text.

How code is said: `synchronized` is not used; AOT is "A O T", CDS is "C D S".

Conrad is in the middle, the line is at the upper left, and the stall is at the lower right. The sheet is at the upper right, and the truck of the carpenter is at the lower left.
"""

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric night market. A man with papers stands in the middle between a line of people and a stall with a striped awning. A truck with wooden boards stands in front.",
    "legend": [["a question or work", "req"], ["a finished thing", "back"], ["a problem", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "line": {"kind": "Crowd", "at": [-13, 0], "phone": [-9, 1], "name": "Delia's line", "opts": {"people": 6}},
        "sign": {"kind": "RuleCard", "at": [-13, 0], "phone": [-9, 1], "name": "Town sign", "tag": "over", "opts": {"word": "market", "tone": "blue", "lines": 1}},
        "con": {"kind": "NoteReader", "at": [0, 0], "phone": [0, 0], "name": "Conrad", "opts": {"papers": 4, "shirt": "orange", "skin": "mid", "hair": "#3b2a20"}},
        "stall": {"kind": "Stall", "at": [13, 0], "phone": [9, -1], "name": "Soup stall"},
        "sheet": {"kind": "NoteCard", "at": [0, 13], "phone": [-1, 9], "name": "Sheet", "tag": "over", "opts": {"title": "plan", "blank": True}},
        "truck": {"kind": "LoadTruck", "at": [0, -13], "phone": [1, -9], "name": "Carpenter's truck", "opts": {"load": "plank", "fill": 4}},
        "bin": {"kind": "Bin", "at": [0, -13], "phone": [1, -9], "name": "Paper bits"},
        "photo": {"kind": "PhotoAlbum", "at": [0, 13], "phone": [-1, 9], "name": "Tool photos", "tag": "over", "opts": {"pages": ["saw", "drill", "nails"]}},
    },
    "links": {
        "gc": ["sign", "con", {"variant": "dashed"}],
        "lc": ["line", "con"],
        "cs": ["con", "stall"],
        "sc": ["sheet", "con"],
        "tc": ["truck", "con"],
        "bc": ["bin", "con", {"variant": "dashed"}],
        "pc": ["photo", "con"],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "A sale through a helper leaves some paper, and nobody sees it",
            "chips": ["`ProxyCallBench`, in bytes", "Count the bytes, not only the time", "A helper in a tight loop"],
            "show": ["line", "con", "stall", "bin", "sheet"],
            "beats": [
                {"say": "Each evening, you build up a night market. Delia is the first in the line, and she is hungry.",
                 "mark": ["line"], "move": [["lc", "req", 2500]]},
                {"say": "Is the sale too slow? Each order goes through a helper, and he leaves a few bits of paper.",
                 "mark": ["bin"], "move": [["cs", "req", 2000]], "notes": [["left", "a JDK proxy: 208 bytes a call", "plain"]]},
                {"say": "For a soup, that is nothing. If he counts 10,000 chairs one by one, you see the paper.",
                 "voice": "For a soup, that is nothing. If he counts ten thousand chairs one by one, you see the paper.",
                 "mark": ["stall"], "notes": [["right", "10,000 seats: 2 MB in each pass", "sand"]]},
                {"say": "In the code, the helper is a proxy. Put it in front of a remote service, and not in front of arithmetic.",
                 "mark": ["con"]},
                {"say": "So the sales are fast. Why does the line not move?",
                 "mark": ["line"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "The carpenter unpacks his full truck for one small door",
            "chips": ["`-Xlog:class+load`", "Count the classes of a start", "A thousand classes for one"],
            "show": ["line", "con", "stall", "truck", "sheet"],
            "beats": [
                {"say": "The line waits for the start. Conrad reads the card of each stall, each evening, and finds out who needs whom.",
                 "mark": ["con"], "move": [["cs", "req", 2700]]},
                {"say": "The soup stall needs one small door. So a carpenter comes, and unpacks his full truck to make it.",
                 "mark": ["truck"], "move": [["tc", "req", 2500]], "notes": [["left", "1,243 more classes at the start", "danger"]]},
                {"say": "Most of the time goes into that truck, and not into the door.",
                 "mark": ["truck"], "notes": [["right", "820 of them are Byte Buddy", "danger"]]},
                {"say": "In the code, he is a library that writes a subclass at run time. He is not slow, but he does one job again each evening.",
                 "mark": ["stall"]},
                {"say": "And the stalls are the same each evening.",
                 "mark": ["con"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "Conrad writes one sheet in spring, and then he only reads it",
            "chips": ["`class PriceList_Holder { ... }`", "Find out in the build", "A cycle that stops the build"],
            "show": ["line", "con", "stall", "truck", "sheet"],
            "beats": [
                {"say": "So he does all of it one time, in spring. He reads the cards, finds the order, and writes it on one sheet.",
                 "mark": ["sheet"], "set": {"sheet": {"blank": False, "rows": ["1 power", "2 stove", "3 soup"]}}, "move": [["sc", "req", 3300, "back"]]},
                {"say": "The carpenter comes in spring too. He makes the door, and it stays in the stall.",
                 "mark": ["truck"], "set": {"truck": {"fill": 0}}, "move": [["tc", "back", 2000]]},
                {"say": "If two stalls need each other first, Conrad sees it in spring, and not with the line outside.",
                 "mark": ["con"], "notes": [["left", "a circle: the build fails", "mint"]]},
                {"say": "In the code, the sheet is a generated registry. At the start, it only creates the objects.",
                 "mark": ["sheet"], "notes": [["right", "14 components: 156 lines", "plain"]]},
                {"say": "What do you give up for that?",
                 "mark": ["line"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "What is not on the sheet is not on the market",
            "chips": ["`NoClassDefFoundError`", "A holder has one try", "A constructor that can fail"],
            "callout": ["next", "Rule", "A constructor in a holder only stores its parameters."],
            "show": ["line", "con", "stall", "truck", "sheet"],
            "set": {"sheet": {"blank": False, "rows": ["1 power", "2 stove", "3 soup"]}},
            "beats": [
                {"say": "A man comes with a cake stall, and he is not on the sheet. Conrad must say no until the next spring.",
                 "mark": ["sheet"], "move": [["sc", "kill", 3700]]},
                {"say": "And one evening, the gas for the soup is missing. The old Conrad tried again when the gas came.",
                 "mark": ["stall"], "set": {"stall": {"closed": True}}, "move": [["cs", "kill", 1600]], "notes": [["left", "a cell: it tries again", "mint"]]},
                {"say": "With the sheet, the stall has a red seal after one failure. It stays shut all night.",
                 "mark": ["stall"], "notes": [["right", "a holder: broken until the end", "danger"]]},
                {"say": "In the code, the seal is a class that failed in its static initializer. So a constructor must only store its parameters.",
                 "mark": ["con"]},
                {"say": "Then the night is over, and you take all down.",
                 "mark": ["line"], "set": {"line": {"people": 2}}},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "After the night, Conrad looks at what still stands on the field",
            "chips": ["`jcmd <pid> GC.class_histogram`", "Count from outside", "Static fields that never go"],
            "show": ["sign", "con", "stall", "truck", "sheet"],
            "set": {"sheet": {"blank": False, "rows": ["1 power", "2 stove", "3 soup"]}},
            "beats": [
                {"say": "The people go home. Conrad walks over the field with a list, and he counts what is there.",
                 "mark": ["con"], "move": [["cs", "req", 2400]], "notes": [["left", "13 cells, and 1 prototype", "plain"]]},
                {"say": "The truck of the carpenter goes away with all its tools, because nobody holds it.",
                 "mark": ["truck"], "notes": [["right", "its class loader: collected", "mint"]]},
                {"say": "One thing stays: the sign at the entrance. It belongs to the town, and not to you.",
                 "mark": ["sign"]},
                {"say": "In the code, that is the class of the JDK proxy. And a registry has its objects in static fields, so they stay too.",
                 "voice": "In the code, that is the class of the J D K proxy. And a registry has its objects in static fields, so they stay too.",
                 "mark": ["sheet"]},
                {"say": "Can the old way start faster, with a trick?",
                 "mark": ["con"]},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "A photo of the tools helps, and the sheet still wins",
            "chips": ["`-XX:AOTCache=app.aot`", "Classes that are ready to use", "Things made in the evening"],
            "show": ["line", "con", "stall", "truck", "photo"],
            "set": {"line": {"people": 6}},
            "beats": [
                {"say": "Another market takes photos of all its tools, so each one is in its place at once. That helps.",
                 "mark": ["photo"], "move": [["pc", "mine", 2600]], "notes": [["left", "container: 241 ms, then 132", "mint"]]},
                {"say": "But the small door is new each evening. Nobody can have a photo of it.",
                 "mark": ["truck"], "move": [["tc", "req", 1500]]},
                {"say": "In the code, the photos are an archive of classes. A class that the program makes as it runs is not in it.",
                 "mark": ["photo"]},
                {"say": "Your market has the sheet, and it opens even sooner. Delia sits under the lamps with her soup.",
                 "mark": ["line"], "set": {"line": {"people": 3}}, "move": [["cs", "back", 1300, "back"], ["lc", "back", 2700, "back"]], "notes": [["right", "registry: 80 ms, then 43", "mint"]]},
                {"say": "What does your program find out again at each start?",
                 "mark": ["con"]},
            ],
        },
    ],
}
