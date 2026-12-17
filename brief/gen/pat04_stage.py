"""The stage of lesson pat-04, one story in four chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/pat04.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your campsite in a foreign country, in the holidays.
  The people      Ingrid, who speaks two languages, and Harvey, a guest with a wet tent.
  The stake       it rains into Harvey's tent, and he must get to the town. The taxi office does not know his language.
  The search      who can speak to the taxi office, and who must not need to?
  The first fix   Ingrid translates the good answers only. Then the office is closed, and Harvey hears words that he does not know.
  The turn        all goes through her: the question, the answer and the bad news. And the reception does the full job with one call.
  The return      a new taxi company comes, and only one person is new. Which words of another program are in your code?

What each object is in code: Harvey is the code of the shop, the taxi office is the old library, Ingrid is the adapter, her card is a
function for data, the reception is the facade, and the kitchen is the stock.
Each number in the text below is a number of the lesson text.

How code is said: `catch` is "catch", `IOException` is "I O exception".

Ingrid or the reception is in the middle, between Harvey and the taxi. The kitchen is at the lower left.
"""

import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from pat04_uml import adapter, facade, ports
# the "In the code" beat of a chapter shows the UML class diagram of its pattern in place of the camp (key "uml" of the
# step; the beat names the ids that it marks)
UML_A = {"svg": adapter(True, mark=()), "phone": adapter(False, mark=())}
UML_F = {"svg": facade(True, mark=()), "phone": facade(False, mark=())}
UML_P = {"svg": ports(True, mark=()), "phone": ports(False, mark=())}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric campsite. A woman with two speech bubbles stands between a tent with a hole and a taxi. Later, a reception hut stands in the middle, next to a table with lunch boxes.",
    "legend": [["a question", "req"], ["an answer", "back"], ["bad news", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "tent": {"kind": "Tent", "at": [-13, 0], "phone": [-9, 1], "name": "Harvey's tent", "tag": "over", "opts": {"rip": True}},
        "ing": {"kind": "Interpreter", "at": [0, 0], "phone": [0, 0], "name": "Ingrid", "opts": {"shirt": "yellow", "skin": "light", "hair": "#c98a2e", "bun": True, "face": "right"}},
        "taxi": {"kind": "Taxi", "at": [13, 0], "phone": [9, -1], "name": "Old taxi office"},
        "card": {"kind": "WallBoard", "at": [0, 13], "phone": [-1, 9], "name": "Ingrid's card", "tag": "over", "opts": {"rows": ["pounds", "= grams", ""]}},
        "hut": {"kind": "CampHut", "at": [0, 0], "phone": [0, 0], "name": "Your reception", "opts": {"sign": "camp", "shirt": "blue", "skin": "mid"}},
        "ing2": {"kind": "Interpreter", "at": [0, 13], "phone": [-1, 9], "name": "Ingrid, for the taxi", "tag": "over", "opts": {"shirt": "yellow", "skin": "light", "hair": "#c98a2e", "bun": True, "face": "right"}},
        "food": {"kind": "LunchTable", "at": [0, -13], "phone": [1, -9], "name": "Kitchen", "opts": {"boxes": 3}},
        "new": {"kind": "Interpreter", "at": [13, 0], "phone": [9, -1], "name": "New helper", "opts": {"shirt": "green", "skin": "deep", "hair": "#2a211b", "face": "left", "m": "#e7ddf5"}},
    },
    "links": {
        "ti": ["tent", "ing"],
        "ix": ["ing", "taxi"],
        "ic": ["ing", "card"],
        "th": ["tent", "hut"],
        "hi": ["hut", "ing2"],
        "hf": ["hut", "food"],
        "hn": ["hut", "new"],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "Ingrid translates the question, the answer and the bad news",
            "chips": ["`implements Courier`", "Three things are translated", "An error that nobody translates"],
            "callout": ["next", "Rule", "Translate the request, the answer and the error."],
            "show": ["tent", "ing", "taxi"],
            "uml": UML_A,
            "beats": [
                {"say": "It rains into Harvey's tent, and he wants to go to the town. But the taxi office does not speak his language.",
                 "mark": ["tent"]},
                {"say": "Ingrid speaks both. Harvey asks her, she asks the office, and she brings the answer back.",
                 "mark": ["ing"], "move": [["ti", "req", 1300], ["ix", "req", 2500], ["ix", "back", 4000, "back"], ["ti", "back", 5200, "back"]]},
                {"say": "Then the office is closed, and she only holds out the telephone. Harvey hears words that he does not know.",
                 "mark": ["tent"], "set": {"ing": {"says": "no"}}, "move": [["ix", "kill", 600, "back"], ["ti", "kill", 2300, "back"]], "notes": [["left", "no catch: IOException: 503", "danger"]]},
                {"say": "In the code, Ingrid is an adapter. She must translate the error too, and Kotlin does not warn you.",
                 "mark": ["ing"], "notes": [["right", "with catch: CourierUnavailable", "mint"]], "uml": ["adapter", "throws", "exc"]},
                {"say": "But does each small word need a person?",
                 "mark": ["ing"], "set": {"ing": {"says": None}}},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "For the price list, a card with one line is sufficient",
            "chips": ["`SupplierItem.toProduct()`", "One function changes the data", "A unit that nobody knows"],
            "show": ["tent", "ing", "taxi", "card"],
            "beats": [
                {"say": "It does not. The shop in the town sends a list of food, and the weights are in pounds.",
                 "mark": ["card"]},
                {"say": "So Ingrid writes a card: this many pounds are this many grams. Harvey reads the card alone.",
                 "mark": ["card"], "move": [["ic", "req", 800]], "notes": [["left", "1.5 pounds: 680 grams", "mint"]]},
                {"say": "In the code, the card is one function. For data, you need no interface and no class.",
                 "mark": ["card"]},
                {"say": "One day, the list has a unit that is not on the card. She does not guess: she stops.",
                 "mark": ["ing"], "move": [["ic", "kill", 1600, "back"]], "notes": [["right", "unknown unit: an exception", "sand"]]},
                {"say": "The next day, it still rains. Harvey wants to leave early, with food, and with a taxi.",
                 "mark": ["tent"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "Harvey asks one time, and the reception does three things",
            "chips": ["`String order(...)`", "One call, and a fixed order", "A lunch box that nobody gets"],
            "show": ["tent", "hut", "ing2", "food"],
            "uml": UML_F,
            "beats": [
                {"say": "He must ask the kitchen, Ingrid and the night guard. Each guest forgets a different one.",
                 "mark": ["tent"]},
                {"say": "So you build a reception, and he asks one time. You hold a lunch box, you book the taxi, you wake him.",
                 "mark": ["hut"], "set": {"food": {"held": True}}, "move": [["th", "req", 600], ["hf", "req", 2700], ["hi", "req", 4200], ["th", "back", 5900, "back"]]},
                {"say": "One morning, no taxi can come. The lunch box stays there with his name, and no other guest gets it.",
                 "mark": ["food"], "move": [["hi", "kill", 700, "back"]], "notes": [["left", "no undo: 2 reserved, 1 order", "danger"]]},
                {"say": "In the code, the reception is a facade. It has the order of the steps, and it gives the box back.",
                 "mark": ["hut"], "set": {"food": {"held": False}}, "move": [["hf", "back", 3600]], "notes": [["right", "with undo: 1 reserved, 1 order", "mint"]], "uml": ["desk.order", "s1", "stock.release"]},
                {"say": "And why does no taxi come? The old company closed.",
                 "mark": ["ing2"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "A new taxi company comes, and only one person is new",
            "chips": ["`interface Store`", "One adapter for each program", "A foreign word in your code"],
            "show": ["tent", "hut", "ing2", "food", "new"],
            "uml": UML_P,
            "beats": [
                {"say": "The new company speaks a third language. You do not teach it to Harvey, and you do not learn it.",
                 "mark": ["new"]},
                {"say": "You hire a second interpreter, who gives the same three answers: yes, no, or try again later.",
                 "mark": ["new"], "move": [["hn", "req", 600], ["hn", "back", 2600, "back"]], "notes": [["left", "51 and -1: the same no", "mint"]]},
                {"say": "In the code, your reception knows only a port. Each outside program has its own adapter behind it.",
                 "mark": ["hut"], "notes": [["right", "a timeout: try again later", "sand"]], "uml": ["use", "store", "olds", "news"]},
                {"say": "The next wet morning, Harvey asks one time. He gets his box, the taxi comes, and he never hears a foreign word.",
                 "mark": ["tent"], "set": {"food": {"boxes": 2}}, "move": [["th", "req", 600], ["hn", "req", 1800], ["th", "back", 4300, "back"]]},
                {"say": "Search your own code: which words of another program do you find there?",
                 "mark": ["hut"]},
            ],
        },
    ],
}
