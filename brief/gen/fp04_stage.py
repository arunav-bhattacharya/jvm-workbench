"""The stage of lesson fp-04: one story in four chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/fp-04.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your gold camp at a river, in the evening, when all pockets are empty on the tray.
  The people      Russ, who finds the stones, and Pearl, who has the scale.
  The stake       the largest gold stone of the day gets a prize, and the camp is full of people who want it.
  The search      Pearl does four jobs in one walk along the tray, and the prize goes to a grey stone.
  The first fix   she starts again and walks with more care. The grey stone is still first.
  The turn        four walks, and each one has one job. First only the gold stays on the tray.
  The return      the prize goes to Russ, and nobody shouts. Which loop in your code has four jobs?

What each object is in code: the tray is the list, a stone is an element, one walk of Pearl is one operation, the scale with its start weight is
`fold`, and the boxes with names are the map from `groupBy`.
Each number in the text below is a number of the lesson text.

How code is said: `map`, `filter`, `fold` are said as words, `groupBy` is "group by", `associateBy` is "associate by".

Pearl is in the middle, the tray at the upper left, Russ at the lower left, the second tray or the scale at the right.
"""

# "req" is a stone on its way, "kill" is a wrong or a lost stone

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric gold camp. A woman sits at a table in the middle with a scale. A long tray with gold and grey stones is at the left side, "
           "and a man with a hat waits in front. Sorted stones are at the right side.",
    "legend": [["a stone", "req"], ["a wrong or a lost stone", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "tray": {"kind": "StoneRow", "at": [-13, 0], "phone": [-8, 0], "name": "Stones", "opts": {"stones": ["R", "g", "G", "r", "b"]}},
        "pearl": {"kind": "WorkTable", "at": [0, 0], "phone": [0, 0], "name": "Pearl", "opts": {"shirt": "purple", "skin": "deep", "hair": "#8d8d93", "bun": True, "item": "stones", "label": ""}},
        "russ": {"kind": "Visitor", "at": [0, -13], "phone": [0, -9], "name": "Russ", "opts": {"shirt": "orange", "skin": "light", "hair": "#a5632f", "cap": "#8a5a34", "face": "right"}},
        "prize": {"kind": "StoneRow", "at": [0, 13], "phone": [0, 8], "name": "Prize", "tag": "over", "opts": {"stones": [], "label": "prize"}},
        "gold": {"kind": "StoneRow", "at": [13, 0], "phone": [8, 0], "name": "Gold only", "opts": {"stones": []}},
        "scale": {"kind": "CheeseTable", "at": [13, 0], "phone": [8, 0], "name": "Scale", "opts": {"value": "200", "person": False, "cheese": 1, "knife": False}},
        "boxes": {"kind": "Cabinet", "at": [13, 0], "phone": [8, 0], "name": "Drawers"},
    },
    "links": {
        "tp": ["tray", "pearl"],
        "pp": ["pearl", "prize"],
        "pg": ["pearl", "gold"],
        "ps": ["pearl", "scale"],
        "pb": ["pearl", "boxes"],
        "rp": ["russ", "pearl"],
    },
    "steps": [
        {   # chapter 1, part 1: one loop, four results
            "part": 0,
            "title": "The prize goes to a grey stone, because it lay in front",
            "chips": ["`var largest = cookies.first()`", "Four jobs in one loop", "A wrong answer with no error"],
            "show": ["tray", "pearl", "russ", "prize"],
            "beats": [
                {"say": "It is evening in your gold camp, and all stones lie on one tray. The largest gold one gets a prize.",
                 "mark": ["tray"]},
                {"say": "Pearl walks along the tray, and does four jobs at once.",
                 "mark": ["pearl"], "move": [["tp", "req", 500], ["tp", "req", 2300], ["tp", "req", 4100]]},
                {"say": "One of them is the largest stone. But she takes the first stone as her start, and that one is grey.",
                 "mark": ["prize"], "set": {"prize": {"stones": ["R"]}}, "move": [["pp", "kill", 1900]], "notes": [["left", "loop: largest=c0, a raw one of 99 g", "danger"]]},
                {"say": "Russ found the large gold one. He takes his hat off, and that is never good.", "mark": ["russ"]},
                {"say": "In the code, each line of the loop can change each result. So give each job its own walk.",
                 "set": {"prize": {"stones": ["G"]}}, "mark": ["pearl"], "notes": [["right", "chain: largest=c3", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: one operation, one job
            "part": 1,
            "title": "First only the gold stays, and then she looks for the largest",
            "chips": ["`filter { it.status == GOLDEN }`", "One operation, one job", "A null in the middle"],
            "show": ["tray", "pearl", "russ", "gold"],
            "beats": [
                {"say": "On her first walk, she takes only the gold to a second tray. That is a filter.",
                 "mark": ["gold"], "set": {"gold": {"stones": ["g", "G"]}}, "move": [["tp", "req", 300], ["pg", "req", 2000]], "notes": [["left", "filter: keeps some", "plain"]]},
                {"say": "On the next walk, she reads the weight of each one. That is a map: each stone becomes a number.",
                 "mark": ["pearl"], "set": {"pearl": {"label": "45, 50"}}, "notes": [["right", "map: [45, 90, 50, 80, 30]", "plain"]]},
                {"say": "The first tray is still the same, so she can walk again.",
                 "mark": ["tray"]},
                {"say": "In the code, `any` and `find` stop early, when they know the answer. With an empty tray, `maxByOrNull` gives null and no exception.",
                 "voice": "In the code, some walks stop early, when the answer is clear. With an empty tray, max by or null gives null and no exception.",
                 "mark": ["gold"], "notes": [["left", "any: stopped after 2 of the 5", "mint"]]},
                {"say": "Now for the weight of it all.", "mark": ["pearl"]},
            ],
        },
        {   # chapter 3, part 3: fold
            "part": 2,
            "title": "The scale starts at 200, and each stone adds to it",
            "chips": ["`cookies.fold(200) { }`", "Start value, then one step", "reduce on an empty list"],
            "show": ["tray", "pearl", "russ", "scale"],
            "set": {"tray": {"stones": ["g", "r", "G", "b", "g"]}},
            "beats": [
                {"say": "On her scale stands a jar from yesterday, with two hundred grams. So she does not start at zero.",
                 "mark": ["scale"]},
                {"say": "She puts one stone in, and takes the next one. A grey stone adds nothing.",
                 "mark": ["pearl"], "set": {"scale": {"value": "245", "cheese": 2}}, "move": [["tp", "req", 300], ["ps", "req", 1500], ["tp", "kill", 5000]]},
                {"say": "At the end of the tray, the number on the scale is the answer.", "mark": ["scale"], "set": {"scale": {"value": "315", "cheese": 3}},
                 "notes": [["right", "200, 245, 245, 285, 285, 315", "mint"]]},
                {"say": "In the code, this is `fold`: a start value, and one step for each element. Its brother `reduce` has no start value.",
                 "voice": "In the code, this is fold: a start value, and one step for each element. Its brother reduce has no start value.", "mark": ["scale"]},
                {"say": "On a day with no stones, `reduce` throws an exception, and `fold` says two hundred. But whose stones are they?",
                 "voice": "On a day with no stones, reduce throws an exception, and fold says two hundred. But whose stones are they?",
                 "mark": ["tray"], "set": {"tray": {"stones": []}}, "notes": [["left", "reduce, empty: an exception", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: to a map, and the return
            "part": 3,
            "title": "One drawer for each name, and Russ had two stones",
            "chips": ["`groupBy` or `associateBy`", "Many elements, or only one", "The last one wins, silently"],
            "callout": ["warn", "Rule", "Use associateBy only when each key comes one time. If a key can repeat, use groupBy."],
            "show": ["tray", "pearl", "russ", "boxes"],
            "set": {"tray": {"stones": ["G", "g", "G", "g", "b"]}},
            "beats": [
                {"say": "Pearl has a drawer for each person, with place for one stone.",
                 "mark": ["boxes"], "move": [["tp", "req", 600], ["pb", "req", 2200]]},
                {"say": "Russ had two. The second goes in, the first falls out, and nobody hears it on the grass.",
                 "mark": ["russ"], "move": [["pb", "req", 1400], ["pb", "kill", 2700, "back"]], "notes": [["left", "associateBy: c1 and c2 are gone", "danger"]]},
                {"say": "In the code, `associateBy` keeps one element for each key. `groupBy` keeps a list, and all stones stay.",
                 "voice": "In the code, associate by keeps one element for each key. Group by keeps a list, and all stones stay.", "mark": ["boxes"], "notes": [["right", "groupBy: oat=[c1, c3]", "mint"]]},
                {"say": "So the large gold stone is in the drawer of Russ. He gets the prize, and his hat is on again.",
                 "mark": ["russ"], "move": [["rp", "req", 1400, "back"]]},
                {"say": "In your code, which loop has more than one job? Look at its start values first.", "mark": ["pearl"]},
            ],
        },
    ],
}
