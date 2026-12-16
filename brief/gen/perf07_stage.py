"""The stage of lesson perf-07: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/perf-07.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your wedding barn on a Saturday, with one hundred guests at the tables.
  The people      Lorna, who leads the kitchen, and Stuart, who washes the plates.
  The stake       it is the only dinner that this bride has. And table nine waits, with the mother of the bride.
  The search      most plates come fast, and a few come very late. Who is too slow?
  The first fix   Lorna tells the cooks to go faster. That changes nothing, because they are not slow.
  The turn        the late plates all come when Stuart has no clean ones, and the full kitchen stops. Use fewer plates.
  The return      table nine eats, and Lorna knows when to stop. What is the budget of your own hot step?

What each object is in code: a plate is a new object, Stuart is the garbage collector, his stop is a GC pause, Lorna is you,
the dinner is the report step, and the big sheet is the recording of JFR.
Each number in the text below is a number of the lesson text.

Stuart and his sink are in the middle, between Lorna and the wedding table. The cooks are at the upper right, and the thing of the chapter is in front.
"""

# "back" is a dinner, "req" is a clean plate, "kill" is a thing that must wait, "write" is a note

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric kitchen of a wedding barn. A man with yellow gloves washes plates at a sink in the middle. A woman in a green jacket, a cook and a long table with a white cloth are around him.",
    "legend": [["a dinner", "back"], ["a clean plate", "req"], ["it must wait", "kill"], ["a note", "write"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "lorna": {"kind": "Visitor", "at": [-13, 0], "phone": [-8, 0], "name": "Lorna", "tag": "over", "opts": {"shirt": "green", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "right"}},
        "stuart": {"kind": "PlateWash", "at": [0, 0], "phone": [0, 0], "name": "Stuart", "opts": {"clean": 4, "dirty": 2}},
        "table": {"kind": "WeddingTable", "at": [13, 0], "phone": [8, 0], "name": "Table nine", "opts": {"plates": 8}},
        "cooks": {"kind": "HeadCook", "at": [0, 13], "phone": [0, 8], "name": "The cooks", "tag": "over", "opts": {"shirt": "blue", "skin": "light", "hair": "#a5632f"}},
        "watch": {"kind": "Stopwatch", "at": [0, -13], "phone": [0, -8], "name": "Your watch", "opts": {"value": 0.2}},
        "notes": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "Her notes", "opts": {"rows": [{}, {}, {}]}},
        "sheet": {"kind": "LogBook", "at": [0, -13], "phone": [0, -8], "name": "List of plates", "opts": {"lines": 3}},
        "bin": {"kind": "Bin", "at": [0, -13], "phone": [0, -8], "name": "Waste bin"},
        "budget": {"kind": "RuleCard", "at": [0, -13], "phone": [0, -8], "name": "Budget", "opts": {"word": "300", "tone": "blue", "lines": 0}},
        "scale": {"kind": "Tally", "at": [0, -13], "phone": [0, -8], "name": "Plate count", "opts": {"marks": 3}},
    },
    "links": {
        "ls": ["lorna", "stuart"],
        "st": ["stuart", "table"],
        "cs": ["cooks", "stuart"],
        "ws": ["watch", "stuart", {"variant": "dashed"}],
        "ns": ["notes", "stuart", {"variant": "dashed"}],
        "hs": ["sheet", "stuart", {"variant": "dashed"}],
        "bs": ["bin", "stuart"],
        "gs": ["budget", "stuart", {"variant": "dashed"}],
        "ks": ["scale", "stuart", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: the symptom: the slowest calls and the GC count. The stake
            "part": 0,
            "title": "Most plates come fast, and table nine waits",
            "chips": ["`slow(Document d)`", "The average looks good", "Look at the slowest calls"],
            "show": ["lorna", "stuart", "table", "cooks", "watch"],
            "beats": [
                {"say": "It is a wedding, and the barn is full. Dinner after dinner leaves the kitchen, quick and warm.",
                 "mark": ["stuart"], "move": [["cs", "back", 500], ["st", "back", 1500]]},
                {"say": "Only table nine waits, and the mother of the bride sits there. She does not care about the other tables.",
                 "mark": ["table"], "move": [["st", "kill", 2200, "back"]]},
                {"say": "In the code, the middle call is the p fifty. The slowest of ten thousand calls is the one that people remember.",
                 "mark": ["watch"], "set": {"watch": {"value": 0.9}},
                 "notes": [["left", "p50 <700ns", "mint"], ["right", "p99.99 <42100ns", "danger"]]},
                {"say": "Lorna tells the cooks to go faster. They do, and table nine waits again.",
                 "mark": ["lorna"]},
            ],
        },
        {   # chapter 2, part 2: test the suspect: do the slow calls meet a pause?
            "part": 1,
            "title": "When the plates are gone, the full kitchen stops",
            "chips": ["Slow calls, and GC pauses", "Did they meet in time?", "Test the idea before you change"],
            "show": ["lorna", "stuart", "table", "cooks", "notes"],
            "beats": [
                {"say": "So Lorna writes down the time of each late dinner. And next to it, what the kitchen did then.",
                 "mark": ["notes"], "move": [["ls", "write", 500]]},
                {"say": "Each time it is the same. The clean plates are gone, Stuart washes, and all the others stand still.",
                 "mark": ["stuart"], "set": {"stuart": {"clean": 0, "dirty": 6, "stop": True}, "notes": {"rows": [{"mark": "bad"}, {"mark": "bad"}, {"mark": "bad"}]}}, "move": [["cs", "kill", 1700, "back"]]},
                {"say": "In the code, Stuart is the garbage collector, and this is a pause. Nearly all the slow calls met one.",
                 "mark": ["stuart"],
                 "notes": [["left", "calls over 0.5 ms: 507", "danger"], ["right", "met a GC pause: 475", "sand"]]},
                {"say": "So the cooks are not slow. But who uses so many plates?",
                 "mark": ["cooks"]},
            ],
        },
        {   # chapter 3, part 3: JFR names the allocation, your first frame names the line
            "part": 2,
            "title": "Lorna asks who took each plate",
            "chips": ["`jfr view allocation-by-site`", "The top method is not yours", "Go down to your own line"],
            "show": ["lorna", "stuart", "table", "cooks", "sheet"],
            "set": {"stuart": {"clean": 1, "dirty": 5}},
            "beats": [
                {"say": "The list on the wall says: the cupboard gave the plates. That is true, and it helps nobody.",
                 "mark": ["sheet"]},
                {"say": "She asks one step further. Who sent the boy to the cupboard?",
                 "mark": ["lorna"], "move": [["hs", "write", 600, "back"]]},
                {"say": "Now there are three names. One cook takes a plate for a card that nobody reads.",
                 "mark": ["cooks"],
                 "notes": [["left", "line 21: 43 to 48 of 100 bytes", "danger"], ["right", "line 17: 24 to 28 of 100 bytes", "sand"]]},
                {"say": "In the code, you go down the stack to the first line of your own. That line you can change.",
                 "mark": ["sheet"]},
                {"say": "She wants to change all three at one time. Stuart shakes his head: then you never know which one helped.",
                 "mark": ["stuart"]},
            ],
        },
        {   # chapter 4, part 4: fix one thing, then profile again
            "part": 3,
            "title": "No more cards for the bin, and half of the stops are gone",
            "chips": ["`static final Pattern LANGUAGE`", "Make it one time, outside", "Count GCs per million calls"],
            "show": ["lorna", "stuart", "table", "cooks", "bin"],
            "set": {"stuart": {"clean": 2, "dirty": 4}},
            "beats": [
                {"say": "The first thing is waste. A card for each dinner goes from the pen to the bin, and nobody reads it.",
                 "mark": ["bin"], "move": [["bs", "kill", 700, "back"]]},
                {"say": "So nobody writes it now. And the cook makes his stamp one time, and not for each dinner.",
                 "mark": ["cooks"], "set": {"stuart": {"clean": 4, "dirty": 2}}},
                {"say": "In the code, people call this hoisting. The work moves out of the part that runs each time.",
                 "mark": ["cooks"],
                 "notes": [["left", "GCs: 170 before, 77 after", "sand"], ["right", "p99.99: 42 before, 20 after", "mint"]]},
                {"say": "She looks at the list again, and the order is new. The smallest of the three is now the largest.",
                 "mark": ["lorna"]},
            ],
        },
        {   # chapter 5, part 5: stop when you are under the budget
            "part": 4,
            "title": "One cook counts words with plates, and then Lorna stops",
            "chips": ["`countWords(d.text())`", "No object for a word", "Under 300 bytes: stop"],
            "callout": ["next", "Rule", "Set a budget first, and stop when you are under it."],
            "show": ["lorna", "stuart", "table", "cooks", "budget"],
            "set": {"stuart": {"clean": 4, "dirty": 2}},
            "beats": [
                {"say": "A cook puts each word of an order on a plate of its own, only to count the words. Now he counts with a finger.",
                 "mark": ["cooks"], "set": {"stuart": {"clean": 6, "dirty": 1}}},
                {"say": "Stuart has a full stack of clean plates. He washes a few times in the evening, and nobody notices.",
                 "mark": ["stuart"],
                 "notes": [["left", "GCs: 8 in place of 170", "mint"]]},
                {"say": "One small plate is left. Lorna wants that one too.",
                 "mark": ["lorna"]},
                {"say": "Her own sign says no. In the code, the budget was set before the work, and this step is under it.",
                 "mark": ["budget"],
                 "notes": [["right", "56 bytes of 300", "plain"]]},
                {"say": "But how does she prove it to the owner of the barn?",
                 "mark": ["lorna"]},
            ],
        },
        {   # chapter 6, part 6: prove it, and keep it with a test. The return
            "part": 5,
            "title": "She counts plates, because a watch changes its mind",
            "chips": ["`assertThat(perCall)`", "Time changes, bytes do not", "A test keeps the repair"],
            "show": ["lorna", "stuart", "table", "cooks", "scale"],
            "set": {"stuart": {"clean": 6, "dirty": 1}},
            "beats": [
                {"say": "A watch says something else each evening. The number of plates for one dinner does not change.",
                 "mark": ["scale"],
                 "notes": [["left", "time: 196 ns, error 189", "sand"], ["right", "bytes: 832, error 0.004", "mint"]]},
                {"say": "In the code, bytes are the proof. A test counts them, and it fails when somebody brings the cards back.",
                 "mark": ["scale"]},
                {"say": "Table nine gets its dinner, hot. The mother of the bride asks for the name of the cook.",
                 "mark": ["table"], "move": [["cs", "back", 500], ["st", "back", 1500]]},
                {"say": "Stuart dries his hands, and goes to dance.",
                 "mark": ["stuart"]},
                {"say": "What is the budget of your own hot step?",
                 "mark": ["lorna"]},
            ],
        },
    ],
}
