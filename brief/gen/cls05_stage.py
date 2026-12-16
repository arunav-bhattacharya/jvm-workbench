"""The stage of lesson cls-05: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cls-05.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the costume workshop of your street parade, and then the street.
  The people      Dolly, who sews, and Wilbur, who walks in the parade and throws sweets.
  The stake       children run for the sweets, and a wagon with a heavy drum comes behind them. A roar must come before each throw.
  The search      why does the lion sometimes throw with no roar?
  The first fix   Dolly opens a seam. It helps, and the next day the sweets fly again with no roar.
  The turn        the question is not how the costume looks. It is who is in it: Wilbur, or a second man who only passes the word on.
  The return      each throw has its roar, and the drum rolls on. When your bean calls itself, who hears it?

What each object is in code: the costume is the generated subclass, the roar is the work of the interceptor, for example a transaction,
Wilbur is the target, the children are the callers, and the sack of sweets is a field of the object.
Each number in the text below is a number of the lesson text.

The lion is in the middle, between Dolly and Wilbur. The children are at the upper right, and the drum comes from the front.
"""

# "req" is a call for sweets, "back" is a throw with a roar, "kill" is a throw with no roar, "mine" is a word to Wilbur

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric street parade. A person in a lion costume stands on a small green float. A woman with a sewing machine, a group of children, a man, and a wagon with a large drum are around it.",
    "legend": [["a call for sweets", "req"], ["a throw with a roar", "back"], ["a throw with no roar", "kill"], ["a word to Wilbur", "mine"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "dolly": {"kind": "SewTable", "at": [-13, 0], "phone": [-8, 0], "name": "Dolly", "tag": "over", "opts": {"shirt": "green", "skin": "light", "hair": "#8d8790", "bun": True, "glasses": True, "face": "left"}},
        "lion": {"kind": "LionSuit", "at": [0, 0], "phone": [0, 0], "name": "Lion costume"},
        "kids": {"kind": "Crowd", "at": [0, 13], "phone": [0, 8], "name": "Children", "tag": "over", "opts": {"people": 4}},
        "drum": {"kind": "DrumWagon", "at": [0, -13], "phone": [0, -8], "name": "Drum wagon"},
        "sack": {"kind": "CandySack", "at": [13, 0], "phone": [8, 0], "name": "Wilbur's sweets"},
        "wilbur": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Wilbur", "opts": {"shirt": "yellow", "skin": "deep", "hair": "#2a211b", "face": "left"}},
    },
    "links": {
        "dl": ["dolly", "lion"],
        "kl": ["kids", "lion"],
        "rl": ["drum", "lion", {"variant": "dashed"}],
        "ls": ["lion", "sack"],
        "lw": ["lion", "wilbur"],
    },
    "steps": [
        {   # chapter 1, part 1: a subclass can stand in for a class with no interface. The stake
            "part": 0,
            "title": "Dolly sews a full costume, because Wilbur has no list of jobs",
            "chips": ["`class CueRunner`, no interface", "A subclass can stand in", "Your work, then `super.run(cue)`"],
            "show": ["dolly", "lion", "kids", "drum", "sack"],
            "beats": [
                {"say": "In your parade, Wilbur throws sweets. The children run for them, and a heavy drum wagon comes behind him.",
                 "mark": ["drum"]},
                {"say": "So the lion must roar before each throw. Then the driver stops.",
                 "mark": ["lion"], "set": {"lion": {"roar": True}}, "move": [["kl", "req", 500], ["kl", "back", 2200, "back"]]},
                {"say": "Wilbur never wrote down what he does. So Dolly cannot use a list, and she sews a full costume around him.",
                 "mark": ["dolly"]},
                {"say": "In the code, the costume is a generated subclass. It does its own work, and then it runs the method of the parent.",
                 "mark": ["lion"],
                 "notes": [["left", "intercepted run, then original.call()", "sand"]]},
                {"say": "The first test is at nine. The lion throws, and nobody hears a roar.",
                 "mark": ["kids"], "set": {"lion": {"roar": False}}, "move": [["kl", "kill", 1900, "back"]]},
            ],
        },
        {   # chapter 2, part 2: a generated class takes over only what it can override
            "part": 1,
            "title": "One pocket has a seam, and the costume cannot cover it",
            "chips": ["`public final void finalCue()`", "No override for final or private", "No error tells you"],
            "callout": ["next", "Rule", "Look for final before you blame the tool."],
            "show": ["dolly", "lion", "kids", "drum", "sack"],
            "set": {"lion": {"pocket": "shut"}},
            "beats": [
                {"say": "Wilbur threw from a pocket with a red seam. Somebody closed it for good, so the costume cannot go over it.",
                 "mark": ["lion"]},
                {"say": "In the code, that is a final method. A subclass cannot replace it, so your interceptor never sees the call.",
                 "mark": ["lion"],
                 "notes": [["left", "saw [all, publicCue, protectedCue]", "sand"]]},
                {"say": "No error comes, and no warning. The sweets fly, and it looks like a success.",
                 "mark": ["sack"], "move": [["ls", "kill", 900, "back"]]},
                {"say": "In Kotlin, each seam is closed until you write open.",
                 "mark": ["dolly"],
                 "notes": [["right", "Kotlin saw [all, openCue, protectedCue, ...]", "sand"]]},
                {"say": "Dolly opens the seam, and the lion roars. But on the morning of the parade, the roar is gone again.",
                 "mark": ["dolly"], "set": {"lion": {"pocket": "", "roar": True}}, "move": [["dl", "mine", 900]]},
            ],
        },
        {   # chapter 3, part 3: is the proxy the object, or does it forward?
            "part": 2,
            "title": "A second man is in the costume, and Wilbur sits in the van",
            "chips": ["`this.check(cue)`", "One object, or two objects", "The target does not know its proxy"],
            "show": ["dolly", "lion", "kids", "drum", "wilbur"],
            "beats": [
                {"say": "It is hot, so a second man wears the lion. Wilbur sits in the van, and gets each call from him.",
                 "mark": ["wilbur"], "move": [["kl", "req", 500], ["lw", "mine", 1900]]},
                {"say": "Now Wilbur says to himself: and one more. He throws from the van, and the lion does not hear it.",
                 "mark": ["wilbur"], "move": [["lw", "kill", 2300, "back"]]},
                {"say": "In the code, the first lion is the object, and a call on this comes back to it.",
                 "mark": ["lion"],
                 "notes": [["left", "[intercepted run, intercepted check]", "mint"]]},
                {"say": "The second lion only forwards. A call on this stays with the target.",
                 "mark": ["wilbur"],
                 "notes": [["right", "forwarding: [forwarded run]", "danger"]]},
                {"say": "They look the same from the street. Then a small girl reaches into his pocket.",
                 "mark": ["kids"]},
            ],
        },
        {   # chapter 4, part 4: a proxy that forwards has its own empty fields
            "part": 3,
            "title": "The pocket of the second man is empty",
            "chips": ["`bookFinal(seat)` on the proxy", "The proxy has its own fields", "The real data is in the target"],
            "show": ["dolly", "lion", "kids", "drum", "wilbur"],
            "set": {"lion": {"pocket": "empty"}},
            "beats": [
                {"say": "It is the pocket with the old seam, and the second man cannot pass it on. So she looks into his own pocket.",
                 "mark": ["kids"], "move": [["kl", "req", 1200]]},
                {"say": "It is empty. All the sweets are in the van with Wilbur.",
                 "mark": ["lion"], "set": {"lion": {"pocket": "empty", "sad": True}}, "move": [["kl", "kill", 500, "back"]]},
                {"say": "In the code, a final method runs on the proxy itself, and nobody filled the fields of the proxy.",
                 "mark": ["lion"],
                 "notes": [["left", "this.store is null: NullPointerException", "danger"]]},
                {"say": "An open method goes to the target, and there the store is full.",
                 "mark": ["wilbur"],
                 "notes": [["right", "book: begin, saved B12", "mint"]]},
                {"say": "Dolly opens this seam too. The parade turns into the market street.",
                 "mark": ["dolly"], "set": {"lion": {"pocket": "", "sad": False}}},
            ],
        },
        {   # chapter 5, part 5: Spring forwards, so a call on this gets no transaction
            "part": 4,
            "title": "Wilbur empties three bags, and the drum rolls at the children",
            "chips": ["`this.book(seat)` in `bookAll`", "Spring forwards", "No transaction, and no error"],
            "show": ["dolly", "lion", "kids", "drum", "wilbur"],
            "beats": [
                {"say": "Somebody calls: all bags, please. Wilbur in the van opens one after the other, and no roar comes.",
                 "mark": ["wilbur"], "move": [["kl", "req", 400], ["lw", "mine", 1600], ["lw", "kill", 3200, "back"], ["lw", "kill", 4000, "back"]]},
                {"say": "The children run, and the driver sees them very late. The drum stops one step before them.",
                 "mark": ["drum"], "set": {"drum": {"stop": True}}},
                {"say": "In the code, the roar is a transaction, and this is Spring. A call on this goes past the proxy.",
                 "mark": ["lion"],
                 "notes": [["left", "bookAll: book B1, book B2, no begin", "danger"]]},
                {"say": "The best repair: put the throw into a second bean. Then each throw comes through a proxy.",
                 "mark": ["wilbur"],
                 "notes": [["right", "book: begin, book A1, commit", "mint"]]},
                {"say": "You do that, and all is quiet. Then the next town wants your lion.",
                 "mark": ["lion"]},
            ],
        },
        {   # chapter 6, part 6: in Quarkus, the bean is the generated subclass. The return
            "part": 5,
            "title": "In the next town, Wilbur wears the lion, and each throw roars",
            "chips": ["The same class in Quarkus", "There, the bean is the subclass", "Write a test before you move"],
            "show": ["dolly", "lion", "kids", "drum", "sack"],
            "beats": [
                {"say": "There, it is cool, and the rule is different. Wilbur himself goes into the costume.",
                 "mark": ["lion"]},
                {"say": "He empties all the bags, and the lion roars before each one.",
                 "mark": ["lion"], "set": {"lion": {"roar": True}}, "move": [["kl", "back", 600, "back"], ["kl", "back", 2000, "back"]],
                 "notes": [["left", "begin, book B1, commit, begin, book B2, ...", "mint"]]},
                {"say": "In the code, this is Quarkus. The subclass is the bean, so a call on this does start the transaction.",
                 "mark": ["lion"]},
                {"say": "Not one line changed, and the result is different. So count the roars in a test before you move.",
                 "mark": ["dolly"]},
                {"say": "The drum rolls on, and the children eat. When your own class calls itself, who hears it?",
                 "mark": ["kids"]},
            ],
        },
    ],
}
