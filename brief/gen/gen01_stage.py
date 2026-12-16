"""The stage of lesson gen-01: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/gen-01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the storeroom of your fruit shop, early in the morning, before the first customer.
  The people      Walt, who fills the boxes in the night, and Audrey, who writes the sign in the window.
  The stake       the shop opens at eight, and the sign must have the name of today's apple.
  The search      a wrong paper is in the box. Who made the mistake, and who feels it?
  The first fix   a label on each box, and a guard at the door who reads it. Then old boxes with no label come in past him.
  The turn        the guard protects only what has a label. So the old boxes get a label too.
  The return      the sign is in the window at eight. Which box in your code has no label?

What each object is in code: the box is a generic class, the gap on its label is the type parameter, the word in the gap is the type argument,
the guard at the door is the compiler, and Audrey's hand in the box is the read.
Each number in the text below is a number of the lesson text.

How code is said: `Any` is "Any", `Box<String>` is "a box of String", `T` is "T", `List` is "list".

The box is in the middle. Walt is at the upper left, the door at the upper right, Audrey at the lower right, and the store shelf at the lower left.
"""

# "req" is a correct paper, "kill" is the wrong paper, "back" is an answer, "ping" is a look

WALT = {"shirt": "orange", "skin": "mid", "hair": "#8a8f99", "face": "right"}
AUDREY = {"shirt": "pink", "skin": "light", "hair": "#a5632f", "bun": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric storeroom of a fruit shop. An open box with a label stands in the middle, between a man who fills it and a woman who "
           "reads from it. A door and a shelf with boxes are behind and in front.",
    "legend": [["a paper with a name", "req"], ["the wrong paper", "kill"], ["an answer", "back"], ["a look", "ping"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "walt": {"kind": "Person", "at": [-13, 0], "phone": [-9, 1], "name": "Walt", "opts": WALT},
        "box": {"kind": "FruitCrate", "at": [0, 0], "phone": [0, 0], "name": "Box"},
        "door": {"kind": "SignDoor", "at": [0, 13], "phone": [-1, 9], "name": "Door guard", "tag": "over", "opts": {"signs": ["label?"]}},
        "audrey": {"kind": "Person", "at": [13, 0], "phone": [9, 0], "name": "Audrey", "opts": AUDREY},
        "shelf": {"kind": "CrateRack", "at": [0, -13], "phone": [1, -9], "name": "Shelf"},
        "second": {"kind": "FruitCrate", "at": [0, -13], "phone": [1, -9], "name": "Second box", "opts": {"label": "counts", "tone": "blue", "goods": ["note"]}},
        "old": {"kind": "FruitCrate", "at": [0, -13], "phone": [1, -9], "name": "Old box", "opts": {"old": True, "goods": ["note"]}},
    },
    "links": {
        "wb": ["walt", "box"], "ba": ["box", "audrey"], "db": ["door", "box", {"variant": "dashed"}],
        "sb": ["shelf", "box", {"variant": "dashed"}], "nb": ["second", "box", {"variant": "dashed"}], "ob": ["old", "box"],
    },
    "steps": [
        {   # chapter 1, part 1: a cast from Any fails at the read
            "part": 0,
            "title": "Walt makes the mistake at night, and Audrey feels it at eight",
            "chips": ["`(String) box.value`", "The cast fails at the read", "The bug is far away"],
            "show": ["walt", "box", "audrey", "shelf"],
            "beats": [
                {"say": "The fruit shop opens at eight. Audrey must paint the sign with the name of today's apple.",
                 "mark": ["audrey"]},
                {"say": "In the night, Walt puts a paper in a box for her. It has no label, so he writes a count: twelve.",
                 "mark": ["walt", "box"], "set": {"box": {"goods": ["note"]}}, "move": [["wb", "kill", 1200]]},
                {"say": "Nobody stops him. Hours later, she puts her hand in, looks for a name, and finds a number.",
                 "mark": ["audrey"], "move": [["ba", "kill", 2800]], "notes": [["right", "signFor(): ClassCastException", "danger"]]},
                {"say": "In the code, this is a field of type `Any`, with a cast at the read. The error names her line, and the bug is in his.",
                 "voice": "In the code, this is a field of type Any, with a cast at the read. The error names her line, and the bug is in his.",
                 "mark": ["box"]},
                {"say": "Who can stop him in time?", "mark": ["walt"]},
            ],
        },
        {   # chapter 2, part 2: a type parameter
            "part": 1,
            "title": "A label with a gap, and a guard who reads it at the door",
            "chips": ["`class Box<T>`", "The check is at the write", "The line does not compile"],
            "callout": ["next", "Rule", "Give the box a type parameter. Then the compiler stops the wrong write."],
            "show": ["walt", "box", "door", "audrey", "shelf"],
            "set": {"box": {"label": ""}},
            "beats": [
                {"say": "You print labels with a gap: box of, and then a line. The printer does not know what comes in.",
                 "mark": ["box"]},
                {"say": "Audrey writes one word in the gap: names. Now a guard at the door reads each label.",
                 "mark": ["box", "door"], "set": {"box": {"label": "names", "tone": "green"}}, "move": [["db", "ping", 3600]]},
                {"say": "Walt comes with his twelve, and the guard stops him, with the paper still in his hand.",
                 "mark": ["walt", "door"], "set": {"door": {"state": "stop"}}, "links": {"wb": "off"},
                 "notes": [["left", "'Int', but 'String' was expected", "danger"]]},
                {"say": "In the code, the gap is the type parameter `T`, and the word is the type argument. The guard is the compiler.",
                 "voice": "In the code, the gap is the type parameter T, and the word is the type argument. The guard is the compiler.",
                 "mark": ["door"], "notes": [["right", "Box<String>: no cast at the read", "mint"]]},
                {"say": "The shop is still closed, so no customer sees it. And if a box needs counts?",
                 "mark": ["audrey"]},
            ],
        },
        {   # chapter 3, part 3: fill the blank
            "part": 2,
            "title": "One printed label, two words, two different boxes",
            "chips": ["`count.replace(\"Fuji\")`", "Put Int for each T", "Two types, not one"],
            "show": ["walt", "box", "door", "audrey", "second"],
            "set": {"box": {"label": "names", "tone": "green", "goods": ["note"]}},
            "beats": [
                {"say": "Then you take a second label from the same stack, and you write counts in the gap.",
                 "mark": ["second"]},
                {"say": "Now Walt has a place for his twelve. But a name does not go in there, and the guard says no again.",
                 "mark": ["walt", "door"], "set": {"door": {"state": "stop"}}, "notes": [["left", "count is a Box<Int>: \"Fuji\" does not fit", "danger"]]},
                {"say": "How do you know it before? Read the label aloud, and put your word in each gap.",
                 "mark": ["second"], "move": [["nb", "ping", 3900]]},
                {"say": "In the code, replace takes a `T` and gives back a `T`. For a box of `Int`, read it as: takes an `Int`, gives an `Int`.",
                 "voice": "In the code, replace takes a T and gives back a T. For a box of Int, read it as: takes an Int, gives an Int.",
                 "mark": ["second"], "notes": [["right", "Box<String>.replace: Gala, now Fuji", "mint"]]},
                {"say": "Must each gap be on a box?", "mark": ["box"]},
            ],
        },
        {   # chapter 4, part 4: a generic function
            "part": 3,
            "title": "A small order with its own gap: what goes in decides",
            "chips": ["`<T> T firstOrNull(List<T>)`", "The same T goes in and out", "The box can be empty"],
            "show": ["walt", "box", "door", "audrey", "shelf"],
            "set": {"box": {"label": "names", "tone": "green", "goods": ["note", "note"]}},
            "beats": [
                {"say": "No. Audrey gives Walt a small order: go to any box, and bring me the first thing in it.",
                 "mark": ["audrey", "walt"]},
                {"say": "From a box of names she gets a name, and from a box of counts, a count.",
                 "mark": ["shelf", "box"], "move": [["sb", "req", 1800], ["ba", "req", 2600]]},
                {"say": "In the code, the function has its own type parameter. The argument fills it, and the result has the same type.",
                 "mark": ["box"], "notes": [["left", "List<Int> goes in: Int? comes out", "mint"]]},
                {"say": "And if the box is empty? Walt comes back with empty hands.",
                 "mark": ["walt"], "set": {"box": {"goods": ["empty"]}}},
                {"say": "So the order says: the first thing, or nothing. In Kotlin, that is one question mark, and you must handle it.",
                 "mark": ["audrey"], "notes": [["right", "expected 'String', actual 'String?'", "danger"]]},
            ],
        },
        {   # chapter 5, part 5: inference
            "part": 4,
            "title": "The guard writes the word for you, if he can see something",
            "chips": ["`var none = emptyList()`", "The compiler finds the type", "An empty list says nothing"],
            "show": ["walt", "box", "door", "audrey", "shelf"],
            "set": {"box": {"label": "", "goods": ["note", "note"]}},
            "beats": [
                {"say": "It is almost eight, and nobody has time to write words on labels. So the guard helps.",
                 "mark": ["door"]},
                {"say": "He looks into the box, sees names, and writes names on it. You write nothing.",
                 "mark": ["box", "door"], "set": {"box": {"label": "names", "tone": "green"}}, "move": [["db", "ping", 500]]},
                {"say": "Then an empty box comes. He looks in, he looks at you, and he shrugs.",
                 "mark": ["box"], "set": {"box": {"label": "", "tone": "white", "goods": []}}, "notes": [["left", "emptyList(): cannot infer T", "danger"]]},
                {"say": "In the code, this is type inference. It reads the values and the type that you expect, and with nothing to read, you say the word.",
                 "mark": ["door"], "notes": [["right", "Java: no error, but List<Object>", "sand"]]},
                {"say": "The guard is good. Only one kind of box gets past him.", "mark": ["shelf"]},
            ],
        },
        {   # chapter 6, part 6: raw types. The first fix fails in a new way, the turn and the return
            "part": 5,
            "title": "An old box with no label walks past the guard",
            "chips": ["`void addOldStock(List names)`", "A raw type: no check", "A number in a list of names"],
            "show": ["walt", "box", "door", "audrey", "old"],
            "set": {"box": {"label": "names", "tone": "green", "goods": ["apple"]}},
            "beats": [
                {"say": "In the corner are your father's old boxes, with no label. The guard has nothing to read, so he lets them pass.",
                 "mark": ["old", "door"]},
                {"say": "Out of one, a number falls into the box of names. The label still says names.",
                 "mark": ["box"], "set": {"box": {"goods": ["apple", "note"]}}, "move": [["ob", "kill", 500]],
                 "notes": [["left", "size = 2, nothing failed yet", "plain"]]},
                {"say": "Audrey takes the first one: Gala. She takes the second one, and has the old trouble again.",
                 "mark": ["audrey"], "move": [["ba", "req", 500], ["ba", "kill", 3200]], "notes": [["right", "the second read: ClassCastException", "danger"]]},
                {"say": "In the code, this is a raw type in Java. So give the old box a label, and the guard works again.",
                 "mark": ["old"], "set": {"old": {"label": "names", "tone": "green", "goods": []}, "box": {"goods": ["apple"]}}},
                {"say": "At eight, the sign says Gala. Which box in your code has no label?",
                 "mark": ["audrey"]},
            ],
        },
    ],
}
