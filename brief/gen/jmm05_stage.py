"""The stage of lesson jmm-05: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/jmm05.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your show cave in a mountain. The lamps cost much, so it opens only for the first visitor of the day.
  The people      Ruby and Ivan, two guides, and their visitors. You run the cave.
  The stake       Ivan sees an open door, and he leads his visitors into the dark.
  The search      one key, one guide who opens: the rule was good. So which guide broke it? The one who needed no key.
  The first fix   each guide looks at the door a second time. It stops a second opening, and the cave is still dark.
  The turn        a sign that Ruby hangs last, when the lamps are on. Then: the key for each visit, a stone door that the mountain moves by
                  itself and that a storm breaks for good, and a ready-made door with the sign in it.
  The return      the next morning, Ivan looks at the sign and not at the door, and his visitors see the light. Which lazy field in your
                  code has a double check, and is it volatile?

What each object is in code: the cave is the table, the open door is the reference, the lamps are the writes of the constructor, the key is
the lock, the sign is `volatile`, the stone door is a holder class, and the ready-made door is `by lazy`.
Each number in the text below is a number of the lesson text.

How code is said: `synchronized` is "synchronized", `volatile` is "volatile", `by lazy` is "by lazy", `PUBLICATION` is "publication".

The cave is in the middle. Ruby is at the upper left, Ivan is at the lower right, and the key hangs at the upper right.
"""

# "write" is a change of the cave, "ping" is a look, "mine" is the key, "kill" is a visit that goes wrong

RUBY = {"shirt": "pink", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "right"}
IVAN = {"shirt": "green", "skin": "light", "hair": "#8a8f99", "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric mountain with the door of a show cave in the middle. Two guides and a group of visitors stand round it. "
           "One key hangs on a board.",
    "legend": [["a look", "ping"], ["the key", "mine"], ["lamps or a sign", "write"], ["a visit in the dark", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 434]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 198]},
    },
    "things": {
        "ruby": {"kind": "Person", "at": [-13, 0], "phone": [-8, 0], "name": "Ruby", "opts": RUBY},
        "cave": {"kind": "CaveDoor", "at": [0, 0], "phone": [0, 0], "name": "Cave"},
        "ivan": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Ivan", "opts": IVAN},
        "key": {"kind": "KeyRack", "at": [0, 13], "phone": [0, 8], "name": "One key", "tag": "over", "opts": {"keys": ["*"]}},
        "group": {"kind": "Crowd", "at": [0, -13], "phone": [0, -8], "name": "Visitors", "opts": {"people": 4, "face": "right"}},
        "line": {"kind": "Crowd", "at": [0, -13], "phone": [1, -9], "name": "Eight guides", "opts": {"people": 8, "face": "right"}},
        # chapter 5: the two doors after the storm
        "old": {"kind": "CaveDoor", "at": [-8, -8], "phone": [-4, -4], "name": "Old door"},
        "stone": {"kind": "CaveDoor", "at": [8, 8], "phone": [4, 4], "name": "Stone door", "opts": {"stone": True}},
        "ruby5": {"kind": "Visitor", "at": [-8, 8], "phone": [-4, 4], "name": "Ruby", "tag": "over", "opts": RUBY},
        "ivan5": {"kind": "Person", "at": [8, -8], "phone": [4, -4], "name": "Ivan", "opts": IVAN},
    },
    "links": {
        "rc": ["ruby", "cave"],
        "ic": ["ivan", "cave"],
        "kc": ["key", "cave", {"variant": "dashed"}],
        "gc": ["group", "cave"],
        "lc": ["line", "cave"],
        "ro": ["ruby5", "old"], "is": ["ivan5", "stone"],
    },
    "steps": [
        {   # chapter 1, part 1: the double check on a plain field
            "part": 0,
            "title": "The door is open, and Ivan's visitors stand in the dark",
            "chips": ["`if (table == null)`, no lock", "A caller sees the reference first", "It uses a half-built table"],
            "show": ["ruby", "cave", "ivan", "key", "group"],
            "beats": [
                {"say": "You run a show cave. The lamps cost much, so it opens only for the first visitor of the day.",
                 "mark": ["cave"]},
                {"say": "One key hangs on a board, so only one guide opens. Ruby takes it, and she opens the door.",
                 "mark": ["key"], "set": {"cave": {"open": True}}, "move": [["kc", "mine", 1800], ["rc", "write", 2900]]},
                {"say": "Then she walks in to find the switch. Ivan sees an open door, so he needs no key.",
                 "mark": ["ivan"], "move": [["ic", "ping", 2300], ["gc", "kill", 3800]],
                 "notes": [["low", "half-built tables: 77 to 492 in a round", "danger"]]},
                {"say": "In the code, the open door is the reference, and the lamps are the writes of the constructor.",
                 "mark": ["cave"]},
                {"say": "A child cries in the dark. So you tell each guide to look twice.", "mark": ["group"]},
            ],
        },
        {   # chapter 2, part 2: the second look fails, the sign is the turn
            "part": 1,
            "title": "A second look is not sufficient, and a sign hung last is",
            "chips": ["`private volatile Object table`", "One build, and it is complete", "A test that looks correct"],
            "callout": ["next", "Rule", "The double check needs a volatile field."],
            "show": ["ruby", "cave", "ivan", "key", "group"],
            "beats": [
                {"say": "The second look helps one guide: the guide who waited for the key. He sees that the cave is open, and he stops.",
                 "mark": ["key"], "set": {"cave": {"open": True}}, "move": [["kc", "mine", 1300]],
                 "notes": [["left", "no second check: 8 loads for 8 threads", "danger"]]},
                {"say": "But Ivan never touches the key. He looks two times at an open door, and the cave is still dark.",
                 "mark": ["ivan"], "move": [["ic", "ping", 1500], ["ic", "ping", 2800]]},
                {"say": "So Ruby gets a sign. First she turns on the lamps, and then, as her last act, she hangs it up.",
                 "mark": ["cave"], "set": {"cave": {"light": True, "sign": True}}, "move": [["rc", "write", 1500]],
                 "notes": [["right", "volatile: 1 load, 1 complete table", "mint"]]},
                {"say": "Who sees the sign finds the light. In the code, the sign is a `volatile` field.",
                 "voice": "Who sees the sign finds the light. In the code, the sign is a volatile field.",
                 "mark": ["cave", "ivan"], "move": [["ic", "ping", 400]]},
                {"say": "But do you need a sign at all?", "mark": ["cave"]},
            ],
        },
        {   # chapter 3, part 3: a lock in each call
            "part": 2,
            "title": "The key for each visit is safe, and eight guides stand in line",
            "chips": ["`synchronized Object get()`", "Each call takes the lock", "Slow with many threads"],
            "show": ["ruby", "cave", "ivan", "key"],
            "set": {"cave": {"open": True, "light": True}},
            "beats": [
                {"say": "You can remove the sign, and make a simple rule: each guide takes the key for each visit.",
                 "mark": ["key"], "move": [["kc", "mine", 1900]]},
                {"say": "It is safe. Ruby returns the key only when the lamps are on, so nobody walks into the dark.",
                 "mark": ["ruby"], "move": [["rc", "write", 900]]},
                {"say": "On a quiet day, with one guide, it costs almost nothing. Then comes a holiday, and eight guides stand in line.",
                 "mark": ["line"], "add": ["line"], "move": [["lc", "mine", 3600]],
                 "notes": [["left", "1 thread: about 7 nanoseconds for a call", "mint"], ["low", "8 threads: 2,093 ms, and 33 ms with volatile", "danger"]]},
                {"say": "In the code, this is a `synchronized` getter. Start with it, and change it only when many threads call it all the time.",
                 "voice": "In the code, this is a synchronized getter. Start with it, and change it only when many threads call it all the time.",
                 "mark": ["key"]},
                {"say": "Can a door open itself?", "mark": ["cave"]},
            ],
        },
        {   # chapter 4, part 4: the holder class
            "part": 3,
            "title": "A stone door moves by itself, one time, at the first visit",
            "chips": ["`static final` in a `Holder`", "The JVM locks and checks", "One instance for the program"],
            "show": ["ruby", "cave", "ivan", "group"],
            "set": {"cave": {"stone": True, "name": "Stone door"}},
            "beats": [
                {"say": "On the other side, you build a stone door. It has no key and no sign.",
                 "mark": ["cave"]},
                {"say": "When the first visitor stands in front of it, the stone rolls away, and the lamps are already on.",
                 "mark": ["cave"], "set": {"cave": {"open": True, "light": True}}, "move": [["gc", "ping", 400]],
                 "notes": [["low", "the first call builds the instance", "mint"]]},
                {"say": "All who come at the same moment wait for the stone. The guides have nothing to remember.",
                 "mark": ["ruby", "ivan"], "move": [["rc", "ping", 400], ["ic", "ping", 400]]},
                {"say": "In the code, this is a holder class. The JVM initializes a class one time, at its first use, behind its own lock.",
                 "mark": ["cave"]},
                {"say": "Then, one night, a storm takes the power away.", "mark": ["cave"]},
            ],
        },
        {   # chapter 5, part 5: a failed build
            "part": 4,
            "title": "After the storm, the old door opens and the stone never moves",
            "chips": ["`NoClassDefFoundError`", "A holder class has one attempt", "Each later call fails also"],
            "show": ["ruby5", "old", "stone", "ivan5"],
            "beats": [
                {"say": "In the morning, there is still no power. Ruby tries the old door: no lamps, so she hangs up no sign.",
                 "mark": ["old"], "move": [["ro", "ping", 2300]],
                 "notes": [["left", "call 1: the constructor fails", "danger"]]},
                {"say": "Ivan stands in front of the stone. It starts to roll, it stops halfway, and rocks fall down.",
                 "mark": ["stone"], "set": {"stone": {"blocked": True}}, "move": [["is", "ping", 600]]},
                {"say": "At noon, the power is back. Ruby tries again, and the lamps go on.",
                 "mark": ["old"], "set": {"old": {"open": True, "light": True, "sign": True}}, "move": [["ro", "write", 1800]],
                 "notes": [["left", "double check, call 2: it works", "mint"]]},
                {"say": "But the stone has only one attempt. In the code, a holder class that failed once fails in each later call.",
                 "mark": ["stone"], "move": [["is", "kill", 600]],
                 "notes": [["right", "holder, call 2: NoClassDefFoundError", "danger"]]},
                {"say": "So the stone is only for a cave that cannot fail. You call a door shop.", "mark": ["stone"]},
            ],
        },
        {   # chapter 6, part 6: by lazy, and the return
            "part": 5,
            "title": "A ready-made door has the key, the second look and the sign",
            "chips": ["`by lazy { load() }`", "The library checks two times", "`NONE` with many threads"],
            "show": ["ruby", "cave", "ivan", "group"],
            "set": {"cave": {"name": "New door"}},
            "beats": [
                {"say": "The shop sells a door with a key, a second look and a sign inside. In Kotlin, that is `by lazy`.",
                 "voice": "The shop sells a door with a key, a second look and a sign inside. In Kotlin, that is by lazy.",
                 "mark": ["cave"],
                 "notes": [["left", "SYNCHRONIZED: 1 run, 1 value", "mint"]]},
                {"say": "It has two other modes. With `PUBLICATION`, each guide can do the work, and the first result wins.",
                 "voice": "It has two other modes. With publication, each guide can do the work, and the first result wins.",
                 "mark": ["ruby", "ivan"],
                 "notes": [["right", "PUBLICATION: 8 runs, 1 value", "sand"]]},
                {"say": "`NONE` has no key and no sign, so it is for a guide who works alone.",
                 "voice": "None has no key and no sign, so it is for a guide who works alone.",
                 "mark": ["cave"],
                 "notes": [["low", "NONE: 8 runs, 6 to 8 values", "danger"]]},
                {"say": "The next morning, Ivan looks for the sign. Then his visitors walk into a bright cave.",
                 "mark": ["group"], "set": {"cave": {"open": True, "light": True, "sign": True}}, "move": [["rc", "write", 300], ["ic", "ping", 1400], ["gc", "ping", 3700]]},
                {"say": "Which lazy field in your code has a double check? Is it volatile?", "mark": ["cave"]},
            ],
        },
    ],
}
