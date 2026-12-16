"""The stage of lesson jmm-03: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/jmm03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your zoo, on the first warm day of the year.
  The people      Owen, who leads the tigers, and Bella, who leads a school class. You have the zoo.
  The stake       the tigers and the class use one narrow path, and they must not meet there.
  The search      each one turns on a lamp, and looks at the other lamp. How can the two lamps look dark?
  The first fix   new electric signs everywhere. The path is safe, but the count is too low, and the last seat of the train is sold two times.
  The turn        ask one question for each sign: who writes it, and does the new text need the old one? Then take a sign, a counter or a key.
  The return      the next day, the tigers cross alone, and each child has a seat. Which volatile field in your code has a plus plus?

What each object is in code: a new lamp is a `volatile` field and an old lamp is a plain field, the display is a `volatile int`, the
counter with one button is an `AtomicInteger`, the key is a lock, and the arrow sign is a `volatile` reference to the plan of the day.
Each number in the text below is a number of the lesson text.

How code is said: `volatile` is "volatile", `AtomicInteger` is "atomic integer".

In chapter 1, Owen and Bella are a mirror pair, and the two lamps are between them, over and under the path. After that, the sign of the
chapter is in the middle.
"""

# "write" is a change of a sign, "ping" is a look at a sign, "mine" is the key, "req" is a ticket

OWEN = {"shirt": "blue", "skin": "mid", "hair": "#2a211b", "face": "right"}
BELLA = {"shirt": "purple", "skin": "deep", "hair": "#1f1a17", "bun": True, "face": "left"}
G3 = {"shirt": "green", "skin": "light", "hair": "#a5632f", "face": "right"}
G4 = {"shirt": "yellow", "skin": "light", "hair": "#8a8f99", "glasses": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric zoo. A tiger with its keeper and a school class stand at the two ends of one path. A signal lamp stands at each "
           "side of the path.",
    "legend": [["a change of a sign", "write"], ["a look", "ping"], ["a ticket", "req"], ["the key", "mine"]],
    "view": {"wide": [-350, -200, 700, 424], "phone": [-170, -214, 340, 424]},
    "slots": {
        "left": {"wide": [-196, -180], "phone": [0, -196]},
        "right": {"wide": [196, -180], "phone": [0, -165]},
        "low": {"wide": [0, 200], "phone": [0, 192]},
    },
    "things": {
        "tiger": {"kind": "Tiger", "at": [-8, -8], "phone": [-4, -4], "name": "Owen", "opts": {"keeper": OWEN}},
        "class": {"kind": "Crowd", "at": [8, 8], "phone": [4, 4], "name": "Bella's class", "opts": {"people": 4, "from": 4, "face": "left"}},
        "la": {"kind": "SignalLamp", "at": [-8, 8], "phone": [-5, 5], "name": "Owen's lamp"},
        "lb": {"kind": "SignalLamp", "at": [8, -8], "phone": [5, -5], "name": "Bella's lamp"},
        "path": {"kind": "Gate", "at": [0, 0], "phone": [0, 0], "name": "Path", "opts": {"state": "closed"}},
        "owen": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Owen", "opts": OWEN},
        "bella": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Bella", "opts": BELLA},
        "g3": {"kind": "Person", "at": [-13, 0], "phone": [-8, 0], "name": "Gate 3", "opts": G3},
        "g4": {"kind": "Person", "at": [0, 13], "phone": [0, 8], "name": "Gate 4", "opts": G4},
        "count": {"kind": "BidBoard", "at": [0, 0], "phone": [0, 0], "name": "Visitors", "opts": {"value": "41"}},
        "train": {"kind": "ZooTrain", "at": [0, 0], "phone": [0, 0], "name": "Train", "opts": {"people": 3}},
        "key": {"kind": "KeyRack", "at": [-13, 0], "phone": [-8, 0], "name": "One key", "opts": {"keys": ["*"]}},
        "two": {"kind": "Crowd", "at": [0, 13], "phone": [0, 8], "name": "Two children", "tag": "over", "opts": {"people": 2, "from": 5, "face": "left"}},
        # chapter 4: the four signs round you
        "you": {"kind": "Person", "at": [0, 0], "phone": [0, 0], "name": "You", "opts": {"shirt": "green", "skin": "light", "hair": "#5a3a24", "face": "right"}},
        "s1": {"kind": "SignalLamp", "at": [-13, 0], "phone": [-8, 0], "name": "Closed lamp", "tag": "over", "opts": {"fresh": True, "on": True}},
        "s2": {"kind": "BidBoard", "at": [13, 0], "phone": [8, 0], "name": "Visitors", "opts": {"value": "42"}},
        "s3": {"kind": "ZooTrain", "at": [0, -13], "phone": [1, -8], "name": "Train", "opts": {"people": 4}},
        "s4": {"kind": "WallBoard", "at": [0, 13], "phone": [0, 8], "name": "Plan of the day", "tag": "over", "opts": {"rows": ["seals", "bears"]}},
        # chapter 5: the arrow sign and the plans
        "arrow": {"kind": "BidBoard", "at": [0, 0], "phone": [0, 0], "name": "Arrow sign", "opts": {"value": "Plan A"}},
        "wait": {"kind": "Crowd", "at": [-13, 0], "phone": [-8, 0], "name": "Visitors", "opts": {"people": 4, "face": "right"}},
        "pa": {"kind": "WallBoard", "at": [13, 0], "phone": [8, 0], "name": "Plan A", "tag": "over", "opts": {"rows": ["seals", "bears"]}},
        "pb": {"kind": "WallBoard", "at": [0, 13], "phone": [0, 8], "name": "Plan B", "tag": "over", "opts": {"rows": ["!lions", "!bears"]}},
    },
    "links": {
        "oa": ["tiger", "la"], "ob": ["tiger", "lb", {"variant": "dashed"}],
        "bb": ["class", "lb"], "ba": ["class", "la", {"variant": "dashed"}],
        "c1": ["owen", "count"], "c2": ["bella", "count"], "c3": ["g3", "count"], "c4": ["g4", "count"],
        "t1": ["owen", "train"], "t2": ["bella", "train"], "tk": ["key", "train", {"variant": "dashed"}],
        "y1": ["you", "s1", {"variant": "dashed"}], "y2": ["you", "s2", {"variant": "dashed"}], "y3": ["you", "s3", {"variant": "dashed"}], "y4": ["you", "s4", {"variant": "dashed"}],
        "wa": ["wait", "arrow"], "aa": ["arrow", "pa"], "ab": ["arrow", "pb"], "oo": ["owen", "arrow"],
    },
    "steps": [
        {   # chapter 1, part 1: three promises, and the two threads must use it
            "part": 0,
            "title": "One new lamp is not sufficient: the tigers meet the class",
            "chips": ["`volatile int x, y;`", "All volatile accesses have one order", "Only one field is `volatile`"],
            "show": ["tiger", "class", "la", "lb"],
            "beats": [
                {"say": "It is a warm day in your zoo. Owen's tigers and Bella's school class use the same narrow path.",
                 "mark": ["tiger", "class"]},
                {"say": "So each one turns on a lamp, and looks at the other lamp. If it is dark, they go.",
                 "mark": ["la", "lb"], "set": {"la": {"on": True}, "lb": {"on": True}}, "move": [["oa", "write", 300], ["bb", "write", 300], ["ob", "ping", 2600], ["ba", "ping", 2600]]},
                {"say": "But the lamps are old, and the light comes late. Owen gets a new lamp, and they still meet.",
                 "mark": ["la"], "set": {"la": {"fresh": True, "on": True}, "lb": {"on": True}}, "move": [["ba", "ping", 3000], ["ob", "ping", 3000]],
                 "notes": [["left", "only x volatile: both read 0 in 17,068", "danger"]]},
                {"say": "Then Bella gets one too. Now the second one who looks always sees a light.",
                 "mark": ["la", "lb"], "set": {"lb": {"fresh": True}}, "move": [["ob", "ping", 2800]],
                 "notes": [["left", "both volatile: 0 of 524,288", "mint"]]},
                {"say": "In the code, a new lamp is a `volatile` field. So you buy more electric signs.",
                 "voice": "In the code, a new lamp is a volatile field. So you buy more electric signs.",
                 "mark": ["la", "lb"]},
            ],
        },
        {   # chapter 2, part 2: count++ on a volatile field
            "part": 1,
            "title": "Two gates read 41, and each one writes 42",
            "chips": ["`visitors++;`", "A read, an add and a write", "More than half of the count is lost"],
            "show": ["count", "owen", "bella", "g3", "g4"],
            "beats": [
                {"say": "The next sign is a display with the number of visitors. The four gates use it, and each one adds its own.",
                 "mark": ["count"]},
                {"say": "Owen reads 41. Before he writes, Bella also reads 41.",
                 "voice": "Owen reads forty-one. Before he writes, Bella also reads forty-one.",
                 "mark": ["owen", "bella"], "move": [["c1", "ping", 300, "back"], ["c2", "ping", 2300, "back"]],
                 "notes": [["left", "Owen: 41", "plain"], ["right", "Bella: 41", "plain"]]},
                {"say": "Owen writes 42, and then Bella writes 42. Two visitors came in, and the display is new and bright, and wrong.",
                 "voice": "Owen writes forty-two, and then Bella writes forty-two. Two visitors came in, and the display is new and bright, and wrong.",
                 "mark": ["count"], "set": {"count": {"value": "42", "bad": True}}, "move": [["c1", "write", 300], ["c2", "write", 2000]],
                 "notes": [["low", "volatile: 1,600,256 of 4,000,000", "danger"]]},
                {"say": "So you put a counter with one button there. One press reads, adds and writes: that is an atomic integer.",
                 "mark": ["count"], "set": {"count": {"value": "43", "bad": False, "stamp": "+1"}}, "move": [["c1", "write", 2600], ["c2", "write", 3300]],
                 "notes": [["low", "atomic: 4,000,000 of 4,000,000", "mint"], ["left", "incrementAndGet()", "mint"], ["right", "one step", "mint"]]},
                {"say": "Now you trust your signs again. And then the train leaves.", "mark": ["count"]},
            ],
        },
        {   # chapter 3, part 3: check-then-act
            "part": 2,
            "title": "Owen and Bella sell the last seat to two children",
            "chips": ["`if (status == SEAT_LEFT)`", "A check, and then a write", "Two threads pass the check"],
            "show": ["train", "owen", "bella", "two"],
            "beats": [
                {"say": "The train has one free seat, and an electric sign says so. Owen and Bella sell the tickets.",
                 "mark": ["train"]},
                {"say": "Owen looks at the sign: one seat. Bella looks too: one seat.",
                 "mark": ["owen", "bella"], "move": [["t1", "ping", 300], ["t2", "ping", 2000]]},
                {"say": "Each one sells a ticket, and then the sign changes to full. Two children run to one seat, and one cries.",
                 "mark": ["train"], "remove": ["two"], "set": {"train": {"people": 5}}, "move": [["t1", "req", 600], ["t2", "req", 1100]],
                 "notes": [["low", "sold two times: 31,817 of 524,288", "danger"]]},
                {"say": "The sign was correct each time. But a check and a sale are two steps.",
                 "mark": ["owen", "bella"]},
                {"say": "So only the person with the key looks and sells. In the code, that is a lock, and your other signs worry you.",
                 "mark": ["key"], "add": ["key"], "set": {"train": {"people": 4}}, "move": [["tk", "mine", 1500]],
                 "notes": [["low", "with a lock: 0 of 524,288", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: which tool for which field
            "part": 3,
            "title": "One question for each sign: who writes it, and from what?",
            "chips": ["`volatile`, atomic, or a lock", "The writers decide", "One tool for all the fields"],
            "callout": ["next", "Rule", "A new value that needs the old value is no job for volatile alone."],
            "show": ["you", "s1", "s2", "s3", "s4"],
            "beats": [
                {"say": "You walk through the zoo with a list, and you ask about each sign: who writes it, and from what?",
                 "mark": ["you"]},
                {"say": "One person turns on the lamp that says closed, and does not need its old state. An electric lamp is sufficient.",
                 "mark": ["s1"], "move": [["y1", "ping", 600]],
                 "notes": [["left", "one writer: volatile", "mint"]]},
                {"say": "Many gates add to one number. That needs the button.",
                 "mark": ["s2"], "move": [["y2", "ping", 600]],
                 "notes": [["right", "many writers, one variable: atomic", "mint"]]},
                {"say": "The seats and the word full belong together. That needs the key.",
                 "mark": ["s3"], "move": [["y3", "ping", 600]],
                 "notes": [["low", "two fields, one rule: a lock", "mint"]]},
                {"say": "Nobody changes the plan of the day: you hang up a new one. At least, that is the rule.",
                 "mark": ["s4"], "move": [["y4", "ping", 600]]},
            ],
        },
        {   # chapter 5, part 5: a volatile reference, and the return
            "part": 4,
            "title": "The arrow is electric, and the plan behind it is paper",
            "chips": ["`volatile List<Tour> tours`", "Only the reference is `volatile`", "A change inside the list"],
            "show": ["wait", "arrow", "pa", "owen"],
            "beats": [
                {"say": "An electric arrow shows the visitors the plan of the day. It shows plan A, on paper.",
                 "mark": ["arrow"], "move": [["wa", "ping", 1200], ["aa", "ping", 2300]]},
                {"say": "Owen changes one line of that paper. The arrow does not change, so the visitors see nothing, and they wait.",
                 "mark": ["pa"], "set": {"pa": {"rows": ["!lions", "bears"]}}, "move": [["wa", "ping", 4600, "back"]],
                 "notes": [["low", "open[0] = true: still waiting after 3 s", "danger"]]},
                {"say": "In the code, the arrow is a `volatile` reference, and the paper is the object behind it.",
                 "voice": "In the code, the arrow is a volatile reference, and the paper is the object behind it.",
                 "mark": ["arrow", "pa"]},
                {"say": "So Owen writes a new plan, and then turns the arrow. The tigers cross alone, and each child has a seat.",
                 "mark": ["arrow"], "remove": ["pa"], "add": ["pb"], "set": {"arrow": {"value": "Plan B"}}, "move": [["oo", "write", 2400], ["wa", "ping", 4200]],
                 "notes": [["low", "tours = List.copyOf(fresh)", "mint"]]},
                {"say": "In your code, which `volatile` field has a plus plus, or a list that changes?",
                 "voice": "In your code, which volatile field has a plus plus, or a list that changes?",
                 "mark": ["arrow"]},
            ],
        },
    ],
}
