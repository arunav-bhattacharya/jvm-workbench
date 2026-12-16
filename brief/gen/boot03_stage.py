"""The stage of lesson boot-03: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/boot-03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your shop in a van. A factory fills it, and it drives to the mountain villages.
  The people      Rudy, who sells from the van, and Lottie, a farmer. A cow of hers gets a calf soon.
  The stake       Lottie needs a lamp for her dark barn, and the lamp is not in the van.
  The search      how does the factory decide what goes into the van?
  The first fix   you put the lamp on a list. The lamp comes, with no plug.
  The turn        the list names each part, in the right order, and one van drives to a test village before the others.
  The return      the lamp shines in the barn, and the calf stands. Which class in your code has a name that comes only from data?

What each object is in code: the van is the native image, the factory is the build, the catalogue is the code from `main`, the paper of Lottie is a
name from data, the list is `reachability-metadata.json`, the plug is a member of a class, and the test village is the integration test of the binary.
Each number in the text below is a number of the lesson text.

The van is in the middle, between the factory and the barn. Lottie stands in front, and the thing that the chapter is about is at the upper right.
"""

# "req" is a thing on its way, "ping" is a wish, "write" is a line on a list, "kill" is a thing that is not there

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric village square. A green shop van with an open side stands in the middle. A factory is at the back, a farmer stands in front, and a red barn with a cow is at the right.",
    "legend": [["a thing on its way", "req"], ["a wish", "ping"], ["a line on a list", "write"], ["it is not there", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "factory": {"kind": "Factory", "at": [-13, 0], "phone": [-8, 0], "name": "Factory", "tag": "over"},
        "van": {"kind": "ShopVan", "at": [0, 0], "phone": [0, 0], "name": "Rudy's van"},
        "barn": {"kind": "Barn", "at": [13, 0], "phone": [8, 0], "name": "Lottie's barn"},
        "lottie": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Lottie", "opts": {"shirt": "yellow", "skin": "light", "hair": "#c98b45", "bun": True, "face": "right"}},
        "book": {"kind": "RecipeBook", "at": [0, 13], "phone": [0, 8], "name": "Catalogue", "tag": "over"},
        "shop": {"kind": "ShopDoor", "at": [0, 13], "phone": [0, 8], "name": "Normal shop", "tag": "over"},
        "list": {"kind": "Form", "at": [0, 13], "phone": [0, 8], "name": "Your list", "tag": "over", "opts": {"rows": [{"mark": "ok"}, {}, {}]}},
        "tool": {"kind": "Tool", "at": [0, 13], "phone": [0, 8], "name": "Tool", "tag": "over"},
        "clock": {"kind": "AlarmClock", "at": [0, 13], "phone": [0, 8], "name": "Van clock", "tag": "over"},
        "village": {"kind": "Village", "at": [0, 13], "phone": [0, 8], "name": "Test village", "tag": "over"},
    },
    "links": {
        "fv": ["factory", "van"],
        "vb": ["van", "barn"],
        "lv": ["lottie", "van"],
        "bv": ["book", "van", {"variant": "dashed"}],
        "sv": ["shop", "van", {"variant": "dashed"}],
        "iv": ["list", "van", {"variant": "dashed"}],
        "tv": ["van", "tool"],
        "cv": ["van", "clock"],
        "wv": ["van", "village"],
    },
    "steps": [
        {   # chapter 1, part 1: the closed world. The stake
            "part": 0,
            "title": "The factory fills the van, and the lamp is not in it",
            "chips": ["The build follows `main`", "Only what it reaches goes in", "A name that comes from data"],
            "show": ["factory", "van", "barn", "lottie", "book"],
            "beats": [
                {"say": "Your shop is a van. A factory fills it, and Rudy drives it to the mountain villages.",
                 "mark": ["factory", "van"], "move": [["fv", "req", 1800]]},
                {"say": "Lottie has a farm there. One cow gets a calf soon, and the barn is dark.",
                 "mark": ["barn"]},
                {"say": "She reads a name from a piece of paper: a barn lamp. Rudy does not have it.",
                 "mark": ["lottie"], "move": [["lv", "ping", 600], ["lv", "kill", 3300, "back"]],
                 "notes": [["left", "ClassNotFoundException: ...ParcelScanned", "danger"]]},
                {"say": "The factory follows your catalogue. Each thing on a page goes in, and nothing else.",
                 "mark": ["book"], "move": [["bv", "write", 900]]},
                {"say": "In the code, the van is a native image. The build follows each call from main, and it keeps only what it reaches.",
                 "mark": ["van"]},
            ],
        },
        {   # chapter 2, part 2: what a native image wins, and what it costs
            "part": 1,
            "title": "The van sells at once, and a full day is not its strength",
            "chips": ["A native image or a JVM", "Quick start, little memory", "Less speed at full load"],
            "show": ["factory", "van", "barn", "lottie", "shop"],
            "beats": [
                {"say": "Why not a normal shop? Because Rudy stops, opens the side, and sells.",
                 "mark": ["van"], "move": [["lv", "ping", 900], ["vb", "req", 2400]],
                 "notes": [["left", "first request: 581 ms, the JVM: 4,417 ms", "mint"]]},
                {"say": "But on a market day, the line gets long. A normal shop learns what its guests want, and it changes the shelves.",
                 "mark": ["shop"]},
                {"say": "The van cannot learn. The factory packed it one time, for all days.",
                 "mark": ["van"],
                 "notes": [["right", "requests per second: 5,411, not 13,265", "danger"]]},
                {"say": "In the code, the JIT compiler of a JVM learns while the program runs. A native image has no such compiler.",
                 "voice": "In the code, the jit compiler of a JVM learns while the program runs. A native image has no such compiler.",
                 "mark": ["van", "shop"]},
                {"say": "For small villages, the van is the right choice. But Lottie still needs her lamp.",
                 "mark": ["lottie"]},
            ],
        },
        {   # chapter 3, part 3: reflection needs an entry for each class and member. The first fix
            "part": 2,
            "title": "The lamp comes with no plug, because the list has only its name",
            "chips": ["`reachability-metadata.json`", "One entry for a class", "Each member needs a line too"],
            "show": ["factory", "van", "barn", "lottie", "list"],
            "beats": [
                {"say": "So you write a list for the factory. It has one line: barn lamp.",
                 "mark": ["list"]},
                {"say": "The next van brings the lamp. Lottie takes it home, and it has no plug.",
                 "mark": ["barn"], "move": [["fv", "req", 300], ["vb", "req", 1800]]},
                {"say": "The factory did its job. You listed the lamp, and you did not list its parts.",
                 "mark": ["factory"], "set": {"list": {"rows": [{"mark": "ok"}, {"mark": "bad"}, {"mark": "bad"}]}},
                 "notes": [["left", "only the class: no constructor, no method", "danger"]]},
                {"say": "In the code, an entry names the class and each member that your code uses: the constructor, and each method.",
                 "mark": ["list"], "set": {"list": {"rows": [{"mark": "ok"}, {"mark": "ok"}, {"mark": "ok"}]}}, "move": [["iv", "write", 1800]],
                 "notes": [["right", "the entry has <init> and parcelId", "mint"]]},
                {"say": "Lottie laughs, and then she asks for one more thing.",
                 "mark": ["lottie"]},
            ],
        },
        {   # chapter 4, part 4: a proxy needs its interfaces in the right order
            "part": 3,
            "title": "A hook with a knife is not the same as a knife with a hook",
            "chips": ["A proxy with two interfaces", "The order is part of the name", "The build takes a wrong order"],
            "show": ["factory", "van", "barn", "lottie", "tool"],
            "beats": [
                {"say": "She wants a farm tool with two ends: first a hook, then a knife.",
                 "mark": ["tool"]},
                {"say": "You write the knife first, and then the hook. The factory makes exactly that, and it says nothing.",
                 "mark": ["factory"], "move": [["fv", "req", 2200]]},
                {"say": "In the village, the handle is on the wrong end. Two parts in a different order are a different tool.",
                 "mark": ["tool"], "move": [["tv", "kill", 600]]},
                {"say": "In the code, this is a proxy. Java makes one class for each list of interfaces, and the order counts.",
                 "mark": ["van"],
                 "notes": [["left", "(DepotApi, AutoCloseable): $Proxy0", "sand"], ["right", "(AutoCloseable, DepotApi): $Proxy1", "sand"]]},
                {"say": "So you copy the order from the code. Then Rudy looks at his clock, and it is wrong.",
                 "mark": ["van"]},
            ],
        },
        {   # chapter 5, part 5: the build is your program's first run
            "part": 4,
            "title": "Each van has the same wrong time, from the day in the factory",
            "chips": ["`Instant.now()` in static code", "The build can run static code", "All copies have one value"],
            "callout": ["next", "Rule", "Make a time, a random number or a password in a method that runs at the start."],
            "show": ["factory", "van", "barn", "lottie", "clock"],
            "beats": [
                {"say": "The clock shows the time when the factory filled the van. All your vans show that same time.",
                 "mark": ["clock"], "move": [["cv", "kill", 900]]},
                {"say": "The factory also chose a lucky number for each van, for a game. Each van has the same number.",
                 "mark": ["factory"],
                 "notes": [["left", "both starts: wait 60 ms", "danger"]]},
                {"say": "In the code, the build runs some static code, and it stores the results in the file.",
                 "mark": ["van"]},
                {"say": "A list of villages can come from the factory. A time or a random number cannot.",
                 "mark": ["clock"]},
                {"say": "Now Rudy sets his clock when he opens the van. But who writes this long list for all goods?",
                 "mark": ["van"], "set": {"clock": {"ringing": True}},
                 "notes": [["right", "static code at each start: 217 and 98 ms", "mint"]]},
            ],
        },
        {   # chapter 6, part 6: Quarkus writes most of the metadata. The return
            "part": 5,
            "title": "One van drives to a test village, and the lamp shines",
            "chips": ["`@RegisterForReflection`", "Quarkus writes the entries", "Only a test finds a gap"],
            "show": ["factory", "van", "barn", "lottie", "village"],
            "beats": [
                {"say": "You put a small label on each thing in the shop: take me along. The factory writes the list from the labels.",
                 "mark": ["factory"]},
                {"say": "In the code, the label is an annotation, and Quarkus makes the entry in the build.",
                 "mark": ["van"],
                 "notes": [["left", "@RegisterForReflection on your own class", "mint"]]},
                {"say": "But one label can be missing. So the first van drives to a test village, and you ask for each thing.",
                 "mark": ["village"], "move": [["wv", "req", 1600], ["wv", "req", 3000]],
                 "notes": [["right", "the test of the binary: verify -Dnative", "sand"]]},
                {"say": "That evening, the lamp shines in the barn, and a small calf stands up.",
                 "mark": ["barn"], "set": {"barn": {"lit": True, "calf": True}}, "move": [["vb", "req", 300]]},
                {"say": "In your code, which class has a name that comes only from data?",
                 "mark": ["lottie"]},
            ],
        },
    ],
}
