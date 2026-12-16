"""The stage of lesson kt-03: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/kt-03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your old castle, where guests eat dinner, and where a butler does nothing himself.
  The people      Cecil, the butler, Doris, the old cook, and Trudy, the new cook.
  The stake       Doris leaves the kitchen today, and tonight the guests want soup.
  The search      why does Cecil still go to the empty kitchen? Because of one name in his book, in ink.
  The first fix   a new name on the kitchen door. Cecil does not read the door.
  The turn        each thing in the castle has a keeper, and you can ask the keeper in the morning and not at dinner.
  The return      the guests come, Cecil goes to Trudy, and the soup is hot. Which object in your code has a name in ink?

What each object is in code: Cecil is a class with `by`, his book is the hidden final field, the cooks are the objects behind the interface,
a keeper is the delegate of a property, the cellar is the block of `lazy`, and the key board is the map with the settings.
Each number in the text below is a number of the lesson text.

How code is said: `by` is "by" with the word "word" next to it, `$$delegate_0` is "a hidden field", `by lazy` is "by lazy".

Cecil or a keeper is in the middle. The castle is at the upper left, the guests at the lower left, and the cooks at the right.
"""

# "req" is an order, "kill" is an order that goes wrong, "ping" is a word

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric castle with guests in front of it. A butler stands in the middle. An old cook stands at the upper right, "
           "and a new cook at the lower right. Later, a keeper with a lantern sits in the middle.",
    "legend": [["an order", "req"], ["an order that goes wrong", "kill"], ["a word", "ping"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "castle": {"kind": "OldCastle", "at": [-12, 1], "phone": [-9, 2], "name": "Your castle"},
        "book": {"kind": "NameBook", "at": [-13, 0], "phone": [-8, 0], "name": "Cecil's book", "opts": {"name": "Doris", "lock": True}},
        "cecil": {"kind": "Waiter", "at": [0, 0], "phone": [0, 0], "name": "Cecil", "opts": {"manager": True, "skin": "light", "hair": "#8d8d93"}},
        "keeper": {"kind": "RoomKeeper", "at": [0, 0], "phone": [0, 0], "name": "Keeper", "opts": {"value": "NEW", "shirt": "green", "skin": "deep", "hair": "#2a211b"}},
        "guests": {"kind": "Crowd", "at": [0, -13], "phone": [1, -10], "name": "Guests", "opts": {"people": 5}},
        "doris": {"kind": "HeadCook", "at": [0, 13], "phone": [0, 9], "name": "Doris", "tag": "over", "opts": {"shirt": "orange", "skin": "light", "hair": "#b9b9bf", "face": "left"}},
        "trudy": {"kind": "Chef", "at": [13, 0], "phone": [10, 0], "name": "Trudy", "opts": {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "face": "left"}},
        "cellar": {"kind": "FrontDoor", "at": [0, 13], "phone": [0, 9], "name": "Cellar", "tag": "over"},
        "lamp": {"kind": "FloorLamp", "at": [0, 13], "phone": [0, 9], "name": "Hall lamp", "tag": "over"},
        "keys": {"kind": "KeyRack", "at": [0, 13], "phone": [0, 9], "name": "Key board", "tag": "over", "opts": {"keys": ["", "*"]}},
        "table": {"kind": "WeddingTable", "at": [13, 0], "phone": [7, 1], "name": "Dinner table", "opts": {"cake": False, "plates": 1}},
    },
    "links": {
        "gc": ["guests", "cecil"],
        "cd": ["cecil", "doris"],
        "ct": ["cecil", "trudy"],
        "cb": ["cecil", "book"],
        "gk": ["guests", "keeper"], "kl": ["keeper", "lamp"],
        "kc": ["keeper", "cellar"],
        "kk": ["keeper", "keys"],
        "kt": ["keeper", "table"],
    },
    "steps": [
        {   # chapter 1, part 1: class delegation
            "part": 0,
            "title": "A new cook, but Cecil still goes to the old one",
            "chips": ["`FrontDesk : Printer by printer`", "The first object stays", "A swap with no effect"],
            "show": ["castle", "cecil", "guests", "doris"],
            "beats": [
                {"say": "Guests come to dinner in your castle. Cecil, your butler, takes each order, and he gives it to Doris, the cook.",
                 "mark": ["cecil"], "move": [["gc", "req", 2200], ["cd", "req", 5200]]},
                {"say": "Today Doris stops, and Trudy starts. You write Trudy on the kitchen door, and the first guest orders soup.",
                 "mark": ["trudy"], "add": ["trudy"], "move": [["gc", "req", 4600]]},
                {"say": "Cecil goes to Doris. She sits on her suitcase.", "mark": ["doris"], "move": [["cd", "kill", 200]],
                 "notes": [["left", "after the swap: still laser-1", "danger"]]},
                {"say": "On his first day, he wrote her name in his book, in ink. He never reads the door.",
                 "mark": ["book"], "remove": ["castle"], "add": ["book"]},
                {"say": "In the code, the word `by` writes a hidden field, and it is final. So write `private val`, and nobody tries a swap.",
                 "voice": "In the code, the word by writes a hidden field, and it is final. So write private val, and nobody tries a swap.",
                 "mark": ["book"], "notes": [["right", "printer changed, $$delegate_0 did not", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: the own calls of the inner object
            "part": 1,
            "title": "Three plates leave the kitchen, and Cecil counted none",
            "chips": ["`override fun printOne`", "The inner object calls itself", "A count that is too small"],
            "callout": ["next", "Rule", "With by, the inner object never calls your override. Override each method that leads to the work."],
            "show": ["castle", "cecil", "guests", "doris"],
            "beats": [
                {"say": "For tonight, Doris stays. You ask Cecil to count the plates, and he counts each plate that he carries.",
                 "mark": ["cecil"], "set": {"cecil": {"hold": "pad"}}},
                {"say": "One guest orders a full menu of three plates. Cecil gives the menu to Doris, and she hands out all three at her own window.",
                 "mark": ["doris"], "move": [["gc", "req", 800], ["cd", "req", 3000]], "add": ["table"], "set": {"table": {"plates": 3}}},
                {"say": "The count of Cecil is zero.", "mark": ["cecil"], "notes": [["left", "by: 3 documents, count = 0", "danger"]]},
                {"say": "In the code, the inner object calls its own method. It does not know your class, so your override does not run.",
                 "mark": ["doris"], "notes": [["right", "inheritance: 3 documents, count = 3", "plain"]]},
                {"say": "So Cecil must count the menus too. And who looks after the small things, such as a lamp?", "mark": ["cecil"]},
            ],
        },
        {   # chapter 3, part 3: delegated properties
            "part": 2,
            "title": "Nobody touches the lamp: you ask its keeper",
            "chips": ["`var status by Audited(\"NEW\")`", "getValue and setValue", "A plain name hides a call"],
            "show": ["castle", "keeper", "guests", "lamp"],
            "set": {"keeper": {"value": "NEW"}, "lamp": {"on": False}},
            "beats": [
                {"say": "In your castle, each small thing has a keeper. This one has the lamp of the hall, and a book.",
                 "mark": ["keeper"]},
                {"say": "A guest wants the lamp on. The keeper writes the old state and the new state, and then he does it.",
                 "mark": ["keeper"], "move": [["gk", "req", 700], ["kl", "req", 3600]], "set": {"keeper": {"value": "READY"}, "lamp": {"on": True}}, "notes": [["left", "status: NEW -> READY", "mint"]]},
                {"say": "A guest asks how the lamp is. The answer comes from the keeper.",
                 "mark": ["guests"], "move": [["gk", "ping", 2600], ["gk", "ping", 3800, "back"]]},
                {"say": "In the code, this is `by` after a property. The keeper is the delegate, and each read and each write calls it.",
                 "voice": "In the code, this is the word by after a property. The keeper is the delegate, and each read and each write calls it.",
                 "mark": ["keeper"], "notes": [["right", "the class has only status$delegate", "plain"]]},
                {"say": "Not each keeper has work from the morning on.", "mark": ["keeper"]},
            ],
        },
        {   # chapter 4, part 4: the price of lazy
            "part": 3,
            "title": "The keeper who waits for the first question also costs money",
            "chips": ["`val size by lazy { ... }`", "The value comes at the first read", "64 bytes for each object"],
            "show": ["castle", "keeper", "guests", "cellar"],
            "set": {"keeper": {"value": "", "lamp": False, "name": "Wine keeper"}},
            "beats": [
                {"say": "The wine keeper, for example, only sits there. When a guest asks for wine, he goes down to the cellar.",
                 "mark": ["keeper"], "move": [["gk", "req", 2600], ["kc", "req", 4200]], "set": {"cellar": {"open": True}}},
                {"say": "He goes one time. After that, the bottle is on his desk.", "mark": ["keeper"], "set": {"keeper": {"value": "wine", "lamp": True}},
                 "move": [["kc", "req", 300, "back"]]},
                {"say": "In the code, this is `by lazy`. For one cellar, such a keeper is very good.",
                 "voice": "In the code, this is by lazy. For one cellar, such a keeper is very good.", "mark": ["keeper"], "notes": [["right", "a field: 24 bytes, a getter: 16 bytes", "mint"]]},
                {"say": "But give a keeper to each of a hundred thousand candles. Each one wants a desk and a lamp, also when nobody asks him.",
                 "mark": ["castle"], "notes": [["left", "by lazy: 64 bytes for each page", "danger"]]},
                {"say": "Use a getter there. And do you train each keeper yourself?", "mark": ["keeper"]},
            ],
        },
        {   # chapter 5, part 5: the standard delegates
            "part": 4,
            "title": "One keeper says no to 500 plates, and he tells nobody",
            "chips": ["`Delegates.vetoable(1) { ... }`", "The keeper can refuse a write", "The value is lost, silently"],
            "show": ["castle", "keeper", "guests", "table"],
            "set": {"keeper": {"value": "1", "name": "Plate keeper"}, "table": {"plates": 1}},
            "beats": [
                {"say": "No, because a good house sends you trained ones. One of them rings a bell after each change.", "mark": ["keeper"],
                 "notes": [["left", "observable: after each write", "plain"]]},
                {"say": "The plate keeper asks first: is this number permitted? You want five hundred plates, and he shakes his head.",
                 "mark": ["keeper"], "move": [["gk", "req", 3800], ["gk", "kill", 5000, "back"]],
                 "notes": [["right", "vetoable: 500 is refused, still 1", "danger"]]},
                {"say": "He says nothing to you. One plate is on the table, and the hall is full.", "mark": ["table"]},
                {"say": "In the code, `vetoable` keeps the old value, with no exception. If the caller must know, write a setter that throws.",
                 "voice": "In the code, vetoable keeps the old value, with no exception. If the caller must know, write a setter that throws.",
                 "mark": ["keeper"], "set": {"keeper": {"value": "50"}, "table": {"plates": 8}}},
                {"say": "One keeper is still there, and he has the keys.", "mark": ["keeper"]},
            ],
        },
        {   # chapter 6, part 6: provideDelegate, and the return
            "part": 5,
            "title": "Ask for the key in the morning, and not at dinner",
            "chips": ["`provideDelegate`", "One check, in the constructor", "An error late at night"],
            "show": ["castle", "keeper", "guests", "keys"],
            "set": {"keeper": {"value": "keys", "name": "Key keeper"}, "keys": {"keys": ["", "*"]}},
            "beats": [
                {"say": "The key of the kitchen is missing. He finds out at dinner, when Cecil wants to go in.",
                 "mark": ["keys"], "move": [["kk", "kill", 3000]], "notes": [["left", "at the read: key is missing in the map", "danger"]]},
                {"say": "So he gets one rule. He looks at his board in the morning, before he sits down.",
                 "mark": ["keeper"], "move": [["kk", "req", 2600]], "set": {"keys": {"keys": ["*", "*"]}}, "notes": [["right", "at the build: missing key 'timeoutMs'", "mint"]]},
                {"say": "In the code, `provideDelegate` runs in the constructor. A wrong setting stops the program at its start.",
                 "voice": "In the code, provide delegate runs in the constructor. A wrong setting stops the program at its start.",
                 "mark": ["keeper"]},
                {"say": "Then the guests come again. Cecil has a new book with the name Trudy, and the soup is hot.",
                 "mark": ["cecil", "trudy"], "remove": ["keeper", "keys"], "add": ["cecil", "trudy"], "move": [["gc", "req", 800], ["ct", "req", 2600]]},
                {"say": "Where does your code change an object behind the word `by`? That name is in ink.",
                 "voice": "Where does your code change an object behind the word by? That name is in ink.", "mark": ["cecil"]},
            ],
        },
    ],
}
