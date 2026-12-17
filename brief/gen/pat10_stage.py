"""The stage of lesson pat-10, one story in seven chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/pat10.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your youth hostel, in the week before it opens.
  The people      Agatha, the inspector, Brian, who has the pantry, and Lorraine at the telephone.
  The stake       the first guests come on Saturday, and Agatha must say yes to the pantry.
  The search      who knows what to do at each thing, where is the tea, and what did the shelf look like before?
  The first fix   a photo that points to the shelf itself. Brian clears the shelf, and the photo is empty too.
  The turn        a true copy of the shelf, and one person at the telephone who knows who must hear what.
  The return      Saturday comes, the pantry is correct, and the first guests have breakfast. Which copy in your code shares its list?

What each object is in code: Agatha is a visitor, the kinds of food are the classes, the crates from the farm are pages behind an iterator,
the photo is a memento, and Lorraine is the mediator.
Each number in the text below is a number of the lesson text.

How code is said: `accept` is "accept", `switch` is "switch", `while` is "while", `finally` is "finally".

The pantry is in the middle, between Agatha and Brian. Her lists are at the upper right, and the farm van or the photo is at the lower left.
"""

import pathlib as _pl, sys as _sys
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parent))
from pat10_uml import visitor, iterator, memento, mediator
# the "In the code" beat of a chapter shows the UML class diagram of its pattern in place of the scene (key "uml" of the
# beat: the parts that the voice names). The picture has no mark of its own: the beat marks it.
UML_V = {"svg": visitor(True, mark=()), "phone": visitor(False, mark=())}
UML_IT = {"svg": iterator(True, mark=()), "phone": iterator(False, mark=())}
UML_MM = {"svg": memento(True, mark=()), "phone": memento(False, mark=())}
UML_MD = {"svg": mediator(True, mark=()), "phone": mediator(False, mark=())}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric pantry of a youth hostel. A shelf with bread, jam and milk stands between an inspector and a cook. Later, a woman at a telephone stands in the middle.",
    "legend": [["a question or a call", "req"], ["an answer", "back"], ["an error", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "aga": {"kind": "Visitor", "at": [-13, 0], "phone": [-9, 1], "name": "Agatha", "tag": "over", "opts": {"shirt": "green", "skin": "light", "hair": "#8d8d93", "bun": True, "glasses": True, "face": "right"}},
        "shelf": {"kind": "PantryShelf", "at": [0, 0], "phone": [0, 0], "name": "Pantry"},
        "bri": {"kind": "Person", "at": [13, 0], "phone": [9, -1], "name": "Brian", "opts": {"shirt": "orange", "skin": "deep", "hair": "#2a211b", "face": "left"}},
        "list": {"kind": "WallBoard", "at": [0, 13], "phone": [-1, 9], "name": "Agatha's lists", "tag": "over", "opts": {"rows": ["price", "", ""]}},
        "van": {"kind": "Van", "at": [0, -13], "phone": [1, -9], "name": "Farm van"},
        "photo": {"kind": "Photo", "at": [0, -13], "phone": [1, -9], "name": "Photo"},
        "lor": {"kind": "CallDesk", "at": [0, 0], "phone": [0, 0], "name": "Lorraine", "opts": {"talk": True, "shirt": "purple", "skin": "light", "hair": "#c98a2e"}},
        "bike": {"kind": "Bicycle", "at": [0, -13], "phone": [1, -9], "name": "Bike"},
        "van2": {"kind": "Van", "at": [13, 0], "phone": [9, -1], "name": "Van"},
        "shelf2": {"kind": "PantryShelf", "at": [0, 13], "phone": [-1, 9], "name": "Pantry", "tag": "over"},
    },
    "links": {
        "as": ["aga", "shelf"],
        "sb": ["shelf", "bri"],
        "sl": ["shelf", "list"],
        "vs": ["van", "shelf"],
        "ps": ["photo", "shelf", {"variant": "dashed"}],
        "al": ["aga", "lor"],
        "lb": ["lor", "bike"],
        "lv": ["lor", "van2"],
        "ls": ["lor", "shelf2"],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "Agatha has one list, and each food picks its own line",
            "chips": ["`g.accept(visitor)`", "The food says its kind", "A new kind, a new method"],
            "show": ["aga", "shelf", "bri", "list"],
            "uml": UML_V,
            "beats": [
                {"say": "Your youth hostel opens on Saturday. Agatha, the inspector, comes to the pantry, and you need her yes.",
                 "mark": ["aga"], "move": [["as", "req", 3500]]},
                {"say": "Today, her list is for the price. At each food, she asks what it is, and the milk says: I am fresh food.",
                 "mark": ["shelf"], "move": [["as", "req", 2900], ["as", "back", 4300, "back"]]},
                {"say": "So she looks at the line for fresh food. It is the last day of the milk, and it costs half.",
                 "mark": ["list"], "move": [["sl", "req", 700]], "notes": [["left", "milk: 120, last day: 60", "plain"], ["right", "the full box: 1060 cents", "mint"]]},
                {"say": "In the code, Agatha is a visitor. The food has only `accept`, and the job is in her class.",
                 "voice": "In the code, Agatha is a visitor. The food has only accept, and the job is in her class.",
                 "mark": ["aga"], "uml": ["price", "g.accept"]},
                {"say": "After lunch, she comes back with a new list.",
                 "mark": ["aga"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "A new list is cheap, and a new food changes all her lists",
            "chips": ["`visitFrozen(Frozen f)`", "Rows are foods, jobs are columns", "The wrong side grows"],
            "callout": ["next", "Rule", "Ask first what will grow: the kinds or the jobs."],
            "show": ["aga", "shelf", "bri", "list"],
            "beats": [
                {"say": "The new list is for the dates. You change nothing in the pantry, and she starts immediately.",
                 "mark": ["list"], "set": {"list": {"rows": ["price", "!dates", ""]}}, "notes": [["left", "a new job: 1 new class", "mint"]]},
                {"say": "Then Brian puts frozen peas on the shelf. Not one of her lists has a line for them.",
                 "mark": ["bri"], "set": {"shelf": {"peas": True}}, "move": [["sb", "req", 600, "back"], ["sl", "kill", 3000]]},
                {"say": "So she must write a new line on each list.",
                 "mark": ["list"], "set": {"list": {"rows": ["price", "dates", "!frozen"]}}, "notes": [["right", "a new kind, 4 visitors: 6 changes", "danger"]]},
                {"say": "In the code, a visitor makes a new job cheap and a new kind expensive. A method in each class does the opposite.",
                 "mark": ["shelf"]},
                {"say": "Ask what will grow. And can a simpler list do the same?",
                 "mark": ["aga"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "The pantry has a closed list of foods, and no line is missing",
            "chips": ["`case Fresh(...) when ...`", "The compiler knows all kinds", "The wide case comes first"],
            "show": ["aga", "shelf", "bri", "list"],
            "set": {"shelf": {"peas": True}, "list": {"rows": ["price", "dates", ""]}},
            "beats": [
                {"say": "Yes, because the pantry is yours. You know each kind of food, and you write one closed list.",
                 "mark": ["shelf"]},
                {"say": "Agatha makes one page for each job. The printer does not print a page with a missing line.",
                 "mark": ["list"], "notes": [["left", "peas: 1 error for each job", "mint"]]},
                {"say": "On a page, the line for the last day comes before the line for all fresh food. If not, the milk is too expensive.",
                 "mark": ["list"], "notes": [["right", "wrong order in Kotlin: 270, not 120", "danger"]]},
                {"say": "In the code, that is a `switch` over sealed types. You need no visitor and no `accept`.",
                 "voice": "In the code, that is a switch over sealed types. You need no visitor and no accept.",
                 "mark": ["aga"]},
                {"say": "The pantry is in order, but it needs more food.",
                 "mark": ["bri"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "One crate is empty, and the tea is in the next one",
            "chips": ["`while (... cursor != null)`", "A page comes when you need it", "An empty page in the middle"],
            "show": ["aga", "shelf", "bri", "van"],
            "set": {"shelf": {"milk": False}},
            "uml": UML_IT,
            "beats": [
                {"say": "The farm has many crates. Brian asks for one crate, unpacks it, and asks for the next one only when he needs it.",
                 "mark": ["bri"], "move": [["vs", "req", 2300], ["vs", "req", 5300]]},
                {"say": "The second crate is empty. A new helper thinks: that is the end, and he sends the van home.",
                 "mark": ["van"], "move": [["vs", "kill", 700]], "notes": [["left", "with if: the tea is gone", "danger"]]},
                {"say": "But the tea was in the third crate, and nobody saw an error.",
                 "mark": ["shelf"]},
                {"say": "In the code, the crates are pages, and Brian is an iterator. He asks in a loop, until he finds food or the crates end.",
                 "mark": ["bri"], "uml": ["page", "pi", "pi.hasNext"], "move": [["vs", "req", 3200], ["vs", "req", 4400]], "notes": [["right", "with while: 3 pages, all items", "mint"]]},
                {"say": "And he does not always need each crate.",
                 "mark": ["bri"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "Brian stops after one bread, and the gate stays open",
            "chips": ["`try (Connection c = ...)`", "A walk can stop early", "`finally` in the walk"],
            "show": ["aga", "shelf", "bri", "van"],
            "set": {"shelf": {"milk": False}},
            "beats": [
                {"say": "The rule was: who unpacks the last crate closes the gate of the yard. Today, Brian needs only one bread.",
                 "mark": ["bri"]},
                {"say": "He takes it from the first crate, and he leaves. So nobody closes the gate, and the goats walk in.",
                 "mark": ["van"], "move": [["vs", "req", 700]], "notes": [["left", "1 item: no line with closed", "danger"]]},
                {"say": "In the code, the gate is a connection. The reader left the walk, so its `finally` did not run.",
                 "voice": "In the code, the gate is a connection. The reader left the walk, so its finally did not run.",
                 "mark": ["van"]},
                {"say": "Now the person who opens the gate closes it too: the caller, and not the walk.",
                 "mark": ["bri"], "notes": [["right", "the caller closes it: 1 item or all", "mint"]]},
                {"say": "After the goats, the pantry is a mess. Brian wants to arrange it again.",
                 "mark": ["shelf"]},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "The photo shares the shelf, so it gets empty too",
            "chips": ["`new Photo(List.copyOf(items))`", "A copy, in and out", "A photo with the same list"],
            "show": ["aga", "shelf", "bri", "photo"],
            "set": {"shelf": {"milk": False, "jam": False}},
            "uml": UML_MM,
            "beats": [
                {"say": "First he takes a photo, so he can go back. Then he puts jam in front, and it looks bad.",
                 "mark": ["photo"], "set": {"shelf": {"jam": True}}, "move": [["ps", "req", 900, "back"]]},
                {"say": "He clears the shelf, and looks at the photo. It is empty, because it was only a window to the shelf.",
                 "mark": ["photo"], "set": {"shelf": {"bread": False, "jam": False}}, "notes": [["left", "a shared list: restored: []", "danger"]]},
                {"say": "In the code, the photo is a memento. If it keeps the same list, each change is also in the photo.",
                 "mark": ["photo"], "uml": ["photo", "ip", "photo.items"]},
                {"say": "So copy the list when you save, and when you go back. Now the bread is there.",
                 "mark": ["shelf"], "set": {"shelf": {"bread": True}}, "move": [["ps", "back", 900], ["ps", "back", 2500]], "notes": [["right", "copied: [rye bread]", "mint"]]},
                {"say": "The shelf is good. Who brings the last heavy box?",
                 "mark": ["bri"]},
            ],
        },
        {   # chapter 7, part 7
            "part": 6,
            "title": "Lorraine knows who must hear what, and the bike knows only her",
            "chips": ["`dispatcher.on(\"too heavy\", van)`", "One place for the rules", "A desk that does all the work"],
            "show": ["aga", "lor", "van2", "bike", "shelf2"],
            "uml": UML_MD,
            "beats": [
                {"say": "The bike rider looks at the box: 30 kg, and his limit is 10. He does not know who has a van.",
                 "voice": "The bike rider looks at the box: thirty kg, and his limit is ten. He does not know who has a van.",
                 "mark": ["bike"], "set": {"lor": {"ring": False}}, "notes": [["left", "bike says: too heavy", "sand"]]},
                {"say": "He calls Lorraine, as all of them do. She has the rules on her desk, and she calls the van.",
                 "mark": ["lor"], "move": [["lb", "req", 600, "back"], ["lv", "req", 3600]], "notes": [["right", "van: comes for the parcel", "mint"]]},
                {"say": "In the code, she is a mediator. She passes messages on, and the work stays with the others.",
                 "mark": ["lor"], "uml": ["d", "d.send", "col.receive"]},
                {"say": "On Saturday, the box is there, the shelf is full, and Agatha says yes. The first guests have breakfast.",
                 "mark": ["aga"], "move": [["ls", "req", 600]]},
                {"say": "In your code, which copy still shares its list?",
                 "mark": ["shelf2"]},
            ],
        },
    ],
}
