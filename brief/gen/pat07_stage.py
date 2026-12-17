"""The stage of lesson pat-07, one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/pat07.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your parcel shop, at the end of a tram line.
  The people      Kevin, the clerk, and Irene, who sends medicine to her sister.
  The stake       the medicine must be there today, and Kevin always picks the cheapest way.
  The search      which part of Kevin's work changes, and which part stays the same?
  The first fix   a table with one line for each way. A drone comes, the table has no line for it, and the first customer sees it.
  The turn        the steps stay on one card, and only one line of it changes. The line comes from the person at the counter.
  The return      Irene says "the fastest", and the medicine is there in 20 minutes. Which `default` guesses in your code?

What each object is in code: Kevin is the code that stays the same, the rule of the day is a strategy, the price board is a `switch` or a map,
the card is a template method, its blank is a hook, and the word of Irene is a lambda.
Each number in the text below is a number of the lesson text.

How code is said: `switch` is "switch", `null` is "null", `default` is "default".

Kevin is in the middle, between Irene and the ways to deliver. The board or the card is at the upper right.
"""

import pathlib as _pl, sys as _sys
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
from pat07_uml import strategy, template
# the "In the code" beat of a chapter shows the UML class diagram of its pattern in place of the shop (key "uml" of the
# beat: the parts that the voice names). The picture has no mark of its own: the beat marks it.
UML_S = {"svg": strategy(True, mark=()), "phone": strategy(False, mark=())}
UML_T = {"svg": template(True, mark=()), "phone": template(False, mark=())}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric parcel shop. A clerk stands behind a yellow counter with a parcel. A customer is on one side, and a van is on the other side. A board stands behind him.",
    "legend": [["a parcel or a wish", "req"], ["an answer", "back"], ["an error", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "irene": {"kind": "Visitor", "at": [-13, 0], "phone": [-9, 1], "name": "Irene", "tag": "over", "opts": {"shirt": "pink", "skin": "light", "hair": "#8d8d93", "bun": True, "glasses": True, "face": "right"}},
        "kev": {"kind": "PostCounter", "at": [0, 0], "phone": [0, 0], "name": "Kevin", "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b"}},
        "van": {"kind": "Van", "at": [13, 0], "phone": [9, -1], "name": "Van"},
        "bike": {"kind": "Bicycle", "at": [0, -13], "phone": [1, -9], "name": "Bike"},
        "drone": {"kind": "Drone", "at": [0, -13], "phone": [1, -9], "name": "Drone"},
        "rule": {"kind": "WallBoard", "at": [0, 13], "phone": [-1, 9], "name": "Rule of the day", "tag": "over", "opts": {"rows": ["cheap", "first", ""]}},
        "card": {"kind": "StepCard", "at": [0, 13], "phone": [-1, 9], "name": "Step card", "tag": "over"},
    },
    "links": {
        "ik": ["irene", "kev"],
        "kv": ["kev", "van"],
        "kb": ["kev", "bike"],
        "kd": ["kev", "drone"],
        "kr": ["kev", "rule"],
        "kc": ["kev", "card"],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "Kevin sorts in the same way, and one rule changes the winner",
            "chips": ["`sorted(cheapest)`", "The rule comes from outside", "A rule that remembers"],
            "show": ["irene", "kev", "van", "bike", "rule"],
            "uml": UML_S,
            "beats": [
                {"say": "Irene brings medicine for her sister, and it must be there today. Kevin always takes the cheapest way, and that one is slow.",
                 "mark": ["irene"], "move": [["ik", "req", 2300]]},
                {"say": "You do not need a second Kevin for her. His work is the same: compare the offers, and take the first one.",
                 "mark": ["kev"]},
                {"say": "Only one question changes: which one goes first? So you write the rule of the day on a board.",
                 "mark": ["rule"], "set": {"rule": {"rows": ["fast", "first", ""]}}, "move": [["kr", "back", 3600, "back"]], "notes": [["left", "the fastest: 20 minutes", "mint"]]},
                {"say": "In the code, the rule is a strategy, and a lambda is sufficient.",
                 "mark": ["rule"], "uml": ["str", "i1", "i2"]},
                {"say": "The rule is good. But how does Kevin know his prices?",
                 "mark": ["kev"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "The short price rule costs one cent more",
            "chips": ["`j.grams() * 40 / 1_000`", "Old and new, the same inputs", "A test with easy numbers"],
            "show": ["irene", "kev", "van", "bike", "rule"],
            "set": {"rule": {"rows": ["bike", "van", "pickup"], "name": "Price board"}},
            "beats": [
                {"say": "From an old book with many special cases. You write a shorter one, and it looks equal.",
                 "mark": ["rule"]},
                {"say": "Before you use it, Kevin takes 30 parcels, and he asks both books for each price.",
                 "voice": "Before you use it, Kevin takes thirty parcels, and he asks both books for each price.",
                 "mark": ["kev"], "move": [["kr", "req", 1500], ["kr", "req", 2600], ["kr", "req", 3700]]},
                {"say": "One parcel is different: the new book takes one cent more. It weighs almost one kilogram.",
                 "mark": ["kev"], "move": [["kr", "kill", 900, "back"]], "notes": [["left", "999 g: old 238, new 239", "danger"], ["right", "1,000 g: no difference", "plain"]]},
                {"say": "In the code, the old book divides two times, and the new one divides one time. Each division cuts something off.",
                 "mark": ["rule"]},
                {"say": "So pin the old prices first, and then change the book. Then you buy a drone.",
                 "mark": ["kev"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "The drone flies, and the price board has no line for it",
            "chips": ["`switch (j.way())`", "The build finds the new case", "A map with a missing key"],
            "show": ["irene", "kev", "van", "drone", "rule"],
            "set": {"rule": {"rows": ["bike", "van", "pickup"], "name": "Price board"}},
            "beats": [
                {"say": "Irene wants to use it at once. Kevin looks at the board, and the drone is not on it.",
                 "mark": ["drone"], "set": {"drone": {"mark": True}}, "move": [["kr", "req", 3400]]},
                {"say": "He stands there with her parcel. The error came to the customer, and not to you.",
                 "mark": ["irene"], "move": [["ik", "kill", 1800, "back"]], "notes": [["left", "a map: an exception at run time", "danger"]]},
                {"say": "With a different plan, the painter of the board asks you: what does a drone cost? He does not finish before you answer.",
                 "mark": ["rule"], "set": {"rule": {"rows": ["van", "pickup", "!drone"]}, "drone": {"mark": False}}, "notes": [["right", "a switch: the build stops", "mint"]]},
                {"say": "In the code, that is a `switch` with no `default`. Use a map when the names come from outside.",
                 "voice": "In the code, that is a switch with no default. Use a map when the names come from outside.",
                 "mark": ["rule"]},
                {"say": "The prices are complete. But Kevin forgets steps.",
                 "mark": ["kev"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "The card has all steps, and one line of it is empty",
            "chips": ["`final T execute()`", "Fixed steps, one blank", "A parent that changes later"],
            "show": ["irene", "kev", "van", "bike", "card"],
            "uml": UML_T,
            "beats": [
                {"say": "For each call to a courier, he writes a start line and an end line. When a call fails, he forgets the end.",
                 "mark": ["kev"]},
                {"say": "So you print a card. The first and the last line are fixed, and the middle line is empty.",
                 "mark": ["card"]},
                {"say": "For each kind of call, a helper fills in that one line.",
                 "mark": ["card"], "set": {"card": {"blank": "book", "done": 3}}, "move": [["kc", "req", 1200]], "notes": [["left", "a good call: start, end", "mint"], ["right", "an exception: start, end", "mint"]]},
                {"say": "In the code, the card is a template method in a base class, and the empty line is a hook.",
                 "mark": ["card"], "uml": ["base.execute", "base.doCall"]},
                {"say": "It works for a week. Then a card comes out with a strange word.",
                 "mark": ["kev"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "The printer reads the line before anybody writes in it",
            "chips": ["`label = ... + name()`", "The base class runs first", "A field with no value yet"],
            "callout": ["next", "Rule", "Do not call a hook from the constructor of a base class."],
            "show": ["irene", "kev", "van", "bike", "card"],
            "beats": [
                {"say": "On the card is the word `null`. Irene asks: who is that?",
                 "voice": "On the card is the word null. Irene asks: who is that?",
                 "mark": ["irene"], "set": {"card": {"blank": "null", "bad": True}}},
                {"say": "The printer prints a title on each card, and for that it reads the empty line. But the helper writes later.",
                 "mark": ["card"], "notes": [["left", "start outbound booking via null", "danger"]]},
                {"say": "In the code, the base constructor calls the hook. The fields of the subclass have no values at that moment.",
                 "mark": ["card"]},
                {"say": "So print the title later, when the card is complete. Never call a hook from a constructor.",
                 "mark": ["card"], "set": {"card": {"blank": "name", "bad": False, "done": 3}}, "notes": [["right", "label in execute(): the correct name", "mint"]]},
                {"say": "And for one empty line, do you need so many cards?",
                 "mark": ["kev"]},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "Irene says the middle line at the counter",
            "chips": ["`logged(\"book\", () -> ...)`", "A lambda fills the blank", "A wrong order of two functions"],
            "show": ["irene", "kev", "van", "bike", "card"],
            "beats": [
                {"say": "No. Kevin keeps one card, and the person at the counter says the middle line.",
                 "mark": ["irene"], "move": [["ik", "req", 2400]]},
                {"say": "In the code, the card is now one function. It takes the step as a lambda, so you need no subclass.",
                 "mark": ["card"], "set": {"card": {"blank": "lambda", "done": 3}}, "move": [["kc", "req", 900]]},
                {"say": "A second function can go inside it, such as three attempts. The order of the two decides what the log shows.",
                 "mark": ["card"], "notes": [["left", "log outside: 1 start line", "plain"], ["right", "log inside: 1 for each attempt", "plain"]]},
                {"say": "Irene says: the fastest, please. The medicine is at her sister's door in 20 minutes.",
                 "voice": "Irene says: the fastest, please. The medicine is at her sister's door in twenty minutes.",
                 "mark": ["irene"], "move": [["ik", "req", 500], ["kv", "req", 2400]]},
                {"say": "In your code, where does a `default` guess the answer?",
                 "voice": "In your code, where does a default guess the answer?",
                 "mark": ["kev"]},
            ],
        },
    ],
}
