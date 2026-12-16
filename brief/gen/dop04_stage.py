"""The stage of lesson dop-04: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/dop-04.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your costume hire shop, in the week of the carnival.
  The people      Mavis, who sits at the desk, and Nigel, who needs a pirate coat for the parade.
  The stake       the parade starts at eight, and Nigel walks in the first row.
  The search      a letter from the store says ready, and there is no coat. How can a letter say two things?
  The first fix   each helper reads the letters again, and each one finds a different mistake.
  The turn        three small cards in place of one large form, and one door where all letters come in.
  The return      Nigel walks as a pirate. Which form of yours has boxes that fight each other?

What each object is in code: a small card is a record, the three cards together are a sealed type, Mavis is the function at the edge,
the rule book is the set of functions, and a costume is an object on the heap.
Each number in the text below is a number of the lesson text.

Mavis is in the middle, between the rail with the costumes and Nigel. The thing of the chapter is in front, and the carnival is at the upper right.
"""

# "req" is a letter, "back" is a good answer, "kill" is a letter that does not pass, "write" is a card that somebody writes

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric costume shop. A woman stands behind a counter. A rail with three costumes, a man who wants a pirate coat and a round tent with a flag are around her.",
    "legend": [["a letter", "req"], ["a good answer", "back"], ["it does not pass", "kill"], ["a card", "write"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "rack": {"kind": "CostumeRack", "at": [-13, 0], "phone": [-8, 0], "name": "Costumes", "tag": "over"},
        "mavis": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Mavis", "opts": {"bun": True, "glasses": True, "skin": "light", "shirt": "green", "hair": "#a5632f"}},
        "nigel": {"kind": "PirateGuest", "at": [13, 0], "phone": [8, 0], "name": "Nigel", "opts": {"skin": "deep", "hair": "#2a211b"}},
        "tent": {"kind": "CircusTent", "at": [0, 13], "phone": [0, 8], "name": "Carnival", "tag": "over"},
        "form": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "Old form", "opts": {"rows": [{}, {}, {}, {}]}},
        "cards": {"kind": "CardRing", "at": [0, -13], "phone": [0, -8], "name": "Three cards"},
        "door": {"kind": "PostBox", "at": [0, -13], "phone": [0, -8], "name": "Letter box"},
        "rules": {"kind": "LogBook", "at": [0, -13], "phone": [0, -8], "name": "Rule book", "opts": {"lines": 2}},
        "twin": {"kind": "CostumeRack", "at": [0, -13], "phone": [0, -8], "name": "Two red coats", "opts": {"twin": True}},
        "plan": {"kind": "PlanBoard", "at": [0, -13], "phone": [0, -8], "name": "Plan"},
        "slip": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "Ticket", "opts": {"rows": [{}]}},
    },
    "links": {
        "rm": ["rack", "mavis"],
        "mn": ["mavis", "nigel"],
        "tm": ["tent", "mavis", {"variant": "dashed"}],
        "fm": ["form", "mavis"],
        "cm": ["cards", "mavis"],
        "dm": ["door", "mavis"],
        "um": ["rules", "mavis"],
        "wm": ["twin", "mavis"],
        "pm": ["plan", "mavis", {"variant": "dashed"}],
        "sm": ["slip", "mavis"],
    },
    "steps": [
        {   # chapter 1, part 1: a wrong mix cannot exist. The stake
            "part": 0,
            "title": "The letter says ready, and there is no coat",
            "chips": ["`HoldReplyDto` with many fields", "Some mixes make no sense", "One record for each good mix"],
            "show": ["rack", "mavis", "nigel", "tent", "form"],
            "beats": [
                {"say": "The parade starts at eight, and Nigel walks in the first row. He still has no coat.",
                 "mark": ["nigel"]},
                {"say": "The store sent a form. The word ready has a tick, and the box for the number of the coat is empty.",
                 "mark": ["form"], "set": {"form": {"rows": [{"mark": "ok"}, {"mark": "bad"}, {}, {}]}}, "move": [["fm", "req", 900]],
                 "notes": [["left", "shelf 12, code null", "danger"]]},
                {"say": "One form has a box for everything. So it can say ready and lost at the same time.",
                 "mark": ["form"],
                 "notes": [["right", "48 mixes, and 3 make sense", "plain"]]},
                {"say": "You tear it up, and print three small cards: ready, not here, wait. Each card has only its own boxes.",
                 "mark": ["mavis"], "add": ["cards"], "remove": ["form"]},
                {"say": "In the code, each card is a record. But who writes the cards?",
                 "mark": ["cards"]},
            ],
        },
        {   # chapter 2, part 2: read the outside data in one place
            "part": 1,
            "title": "All letters come through one door",
            "chips": ["`parse(RawHold raw)`", "One function at the edge", "A value, or a reason"],
            "callout": ["next", "Rule", "Check the data one time, at the door."],
            "show": ["rack", "mavis", "nigel", "tent", "door"],
            "beats": [
                {"say": "Yesterday, each helper read the letters again, in front of the rail. Each one found a different mistake.",
                 "mark": ["rack"]},
                {"say": "Now all letters fall into one box, and only Mavis opens it. She writes a card, or she sends it back with a reason.",
                 "mark": ["mavis"], "move": [["dm", "req", 700], ["dm", "kill", 2600, "back"]],
                 "notes": [["left", "ready with no code or no shelf", "danger"]]},
                {"say": "She is not angry when a letter is wrong. That happens each day.",
                 "mark": ["mavis"]},
                {"say": "In the code, this is the edge of your program. After it, nobody checks again.",
                 "mark": ["door"]},
                {"say": "The card for Nigel's coat is good. But can he take the hat for free?",
                 "mark": ["nigel"], "set": {"nigel": {"half": True}}},
            ],
        },
        {   # chapter 3, part 3: one rule, one function
            "part": 2,
            "title": "One rule stands on one page",
            "chips": ["`historyLine(Activity a)`", "The records have only data", "The rules are outside of them"],
            "show": ["rack", "mavis", "nigel", "tent", "rules"],
            "set": {"nigel": {"half": True}},
            "beats": [
                {"say": "Before, each costume had its own rules on a paper in the pocket. To change one, you went to each pocket.",
                 "mark": ["rack"]},
                {"say": "Now there is one book, and one page for each rule. Mavis reads the page for hats.",
                 "mark": ["rules"], "move": [["um", "req", 900]]},
                {"say": "A new rule for the carnival is only a new page. No costume changes.",
                 "mark": ["rules"], "set": {"rules": {"lines": 4}},
                 "notes": [["left", "a new rule: no old line changed", "mint"]]},
                {"say": "A new kind of costume costs more. In the code, you must then visit each switch, and the compiler shows you where.",
                 "mark": ["mavis"],
                 "notes": [["right", "a new type: one error in each switch", "sand"]]},
                {"say": "The hat is free. Nigel points to a coat, and there are two of them.",
                 "mark": ["nigel"]},
            ],
        },
        {   # chapter 4, part 4: two equal records are two objects
            "part": 3,
            "title": "Two equal coats are two coats",
            "chips": ["`a.equals(b)` and `a == b`", "Same data, two objects", "Do not ask: is it this one?"],
            "show": ["rack", "mavis", "nigel", "tent", "twin"],
            "set": {"nigel": {"half": True}},
            "beats": [
                {"say": "Two red coats hang there: same size, same buttons, same price. Are they the same?",
                 "mark": ["twin"]},
                {"say": "For Nigel, yes. He takes any of them, because he looks at the data.",
                 "mark": ["nigel"],
                 "notes": [["left", "equals: true", "mint"]]},
                {"say": "For the rail, no. It knows two hooks, and a coat on each.",
                 "mark": ["twin"],
                 "notes": [["right", "==: false", "danger"]]},
                {"say": "In the code, that is identity. A list of records holds only the way to each object, and not the object.",
                 "mark": ["twin"]},
                {"say": "So never ask for the coat on the left hook. Tomorrow, somebody hangs them the other way around.",
                 "mark": ["mavis"]},
            ],
        },
        {   # chapter 5, part 5: Project Valhalla is not in your JDK yet
            "part": 4,
            "title": "The plan on the wall is not a coat",
            "chips": ["`value record Spot(...)`", "Only a preview, in JDK 28", "Write records, and do not wait"],
            "show": ["rack", "mavis", "nigel", "tent", "plan"],
            "set": {"nigel": {"half": True}},
            "beats": [
                {"say": "On the wall hangs a plan for a new rail. It needs no hooks, and the coats lie flat in one box.",
                 "mark": ["plan"]},
                {"say": "In the code, that is Project Valhalla. An object has no identity there, so the JVM can store only its data.",
                 "mark": ["plan"],
                 "notes": [["left", "JDK 28: 23 March 2027", "plain"]]},
                {"say": "Nigel cannot wear a plan. The carnival is tonight.",
                 "mark": ["nigel"]},
                {"say": "But you can get ready for it. Who never asks for the hook changes only one word later.",
                 "mark": ["mavis"],
                 "notes": [["right", "64 bits or more: normally not flat", "sand"]]},
                {"say": "Mavis writes the ticket, and her pen stops. Is this the number of the coat, or his phone?",
                 "mark": ["mavis"]},
            ],
        },
        {   # chapter 6, part 6: a value class of Kotlin works today. The return
            "part": 5,
            "title": "A small label costs nothing, and Nigel walks in the first row",
            "chips": ["`value class Isbn`", "A type of its own", "Most of the time, no object"],
            "show": ["rack", "mavis", "nigel", "tent", "slip"],
            "set": {"nigel": {"half": True}},
            "beats": [
                {"say": "Two numbers stand on the ticket, and they look the same. So Mavis puts a colour on each kind.",
                 "mark": ["slip"], "set": {"slip": {"rows": [{"mark": "ok"}, {"mark": "ok"}]}}, "move": [["sm", "write", 700, "back"]]},
                {"say": "In the code, that is a value class of Kotlin. The compiler sees the colour, and takes it off when the program runs.",
                 "mark": ["slip"],
                 "notes": [["left", "describeIsbn takes a String", "mint"]]},
                {"say": "In a list, the label comes back, with a small box around it. That is the price.",
                 "mark": ["slip"],
                 "notes": [["right", "in a List: an Isbn object", "sand"]]},
                {"say": "Nigel puts on his warm coat. At eight, he walks in the first row, and the children shout.",
                 "mark": ["nigel"], "set": {"nigel": {"pirate": True, "half": False}, "rack": {"count": 3}}, "move": [["rm", "back", 300], ["mn", "back", 1500]]},
                {"say": "Which form of yours has boxes that fight each other?",
                 "mark": ["mavis"]},
            ],
        },
    ],
}
