"""The stage of lesson gen-02: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/gen-02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the door of your fruit shop, on the day of a contest: the heaviest fruit wins a cake.
  The people      Tanya, who has the scales, and Rupert, who brings his best apple.
  The stake       Rupert promised the cake to his daughter.
  The search      what may Tanya do with a thing, when anybody can bring anything?
  The first fix   a sign at the door: fruit only. Now she can weigh, but "better" still has no meaning.
  The turn        the order must come from the thing itself, or from a judge. Each sign gives Tanya one more right.
  The return      Rupert's apple wins, and it comes back to him as an apple. Which door in your code has no sign?

What each object is in code: the door is the type parameter, a sign is a bound, the scales are the body of the function, a person in the queue is a
caller, the judge is a `Comparator`, and an empty plate is `null`.
Each number in the text below is a number of the lesson text.

How code is said: `T : Fruit` is "T is a Fruit", `Comparable` is "comparable", `Any` is "Any", `null` is "null".

The door is in the middle. The things of the callers are at the upper left, Tanya at the upper right, the scales at the lower right, and Rupert at the lower left.
"""

# "req" is a thing that goes in, "back" is the winner that goes out, "kill" is a thing that the door refuses, "ping" is a look

TANYA = {"shirt": "green", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "left"}
RUPERT = {"shirt": "blue", "skin": "light", "hair": "#a5632f", "face": "right"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric door with a sign, at a fruit shop. A crate with different things is in front of it, and a pair of scales on a table is "
           "behind it. A woman has the scales, and a man waits with an apple.",
    "legend": [["a thing goes in", "req"], ["it comes back", "back"], ["refused", "kill"], ["a look", "ping"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "things": {"kind": "FruitCrate", "at": [-13, 0], "phone": [-9, 1], "name": "Things", "opts": {"goods": ["apple", "hammer", "note", "stone", "lemon"]}},
        "door": {"kind": "SignDoor", "at": [0, 0], "phone": [0, 0], "name": "Door"},
        "tanya": {"kind": "Visitor", "at": [0, 13], "phone": [-1, 9], "name": "Tanya", "tag": "over", "opts": TANYA},
        "scales": {"kind": "PairScale", "at": [13, 0], "phone": [8, 0], "name": "Scales"},
        "rupert": {"kind": "Person", "at": [0, -13], "phone": [1, -9], "name": "Rupert", "opts": RUPERT},
    },
    "links": {
        "td": ["things", "door"], "ds": ["door", "scales"], "yd": ["tanya", "door", {"variant": "dashed"}], "rd": ["rupert", "door"],
    },
    "steps": [
        {   # chapter 1, part 1: no bound
            "part": 0,
            "title": "A door with no sign: Tanya can only say that it is a thing",
            "chips": ["`<T> String describe(T x)`", "Only the members of Any?", "x.length does not compile"],
            "show": ["things", "door", "tanya", "scales", "rupert"],
            "beats": [
                {"say": "Today, the heaviest fruit wins a cake. Rupert promised the cake to his daughter.",
                 "mark": ["rupert"]},
                {"say": "But the door has no sign, so people bring an apple, a hammer, a letter.",
                 "mark": ["things", "door"], "move": [["td", "req", 2800], ["td", "req", 3700], ["td", "req", 4400]]},
                {"say": "Tanya stands behind it, and she has one rule for all of it. How heavy is a letter from your mother?",
                 "mark": ["tanya"]},
                {"say": "In the code, this is a type parameter with no bound. The body knows only what each value can do: a text form and a hash code.",
                 "mark": ["door"], "notes": [["left", "describe(180): value=180, hash=180", "mint"], ["right", "Unresolved reference 'length'", "danger"]]},
                {"say": "So she cannot even start. She needs a sign.", "mark": ["scales"]},
            ],
        },
        {   # chapter 2, part 2: an upper bound
            "part": 1,
            "title": "Fruit only: the sign stops the hammer, and lets her weigh",
            "chips": ["`<T extends Fruit> T heavier`", "Fewer callers, more members", "A look-alike is refused"],
            "callout": ["next", "Rule", "A bound shuts callers out, and it gives the body more."],
            "show": ["things", "door", "tanya", "scales", "rupert"],
            "set": {"door": {"signs": ["fruit"]}},
            "beats": [
                {"say": "Fruit only. The man with the hammer goes home, and that is the first thing that the sign does.",
                 "mark": ["door"], "set": {"things": {"goods": ["apple", "stone", "lemon"]}}, "move": [["td", "kill", 1300]],
                 "notes": [["left", "'String', but 'Fruit' was expected", "danger"]]},
                {"say": "The second thing is better. Behind the door, each thing is a fruit, so Tanya can put it on the scales.",
                 "mark": ["scales", "tanya"], "set": {"scales": {"left": "apple", "right": "lemon", "low": "left"}}, "move": [["ds", "req", 3100]]},
                {"say": "Then a grey stone comes, with a name and a weight. It never says that it is a fruit, so it stays outside.",
                 "mark": ["things"], "move": [["td", "kill", 3600]]},
                {"say": "In the code, `T` has an upper bound. And the winner comes back with its own type: an apple, and not only a fruit.",
                 "voice": "In the code, T has an upper bound. And the winner comes back with its own type: an apple, and not only a fruit.",
                 "mark": ["rupert"], "move": [["rd", "back", 4200, "back"]], "notes": [["right", "two apples in: an Apple out", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: Comparable
            "part": 2,
            "title": "Which one is better? The thing must say it, or a judge",
            "chips": ["`<T extends Comparable<T>>`", "compareTo gives the order", "An Apple has no order"],
            "show": ["things", "door", "tanya", "scales", "rupert"],
            "set": {"door": {"signs": ["order"]}, "things": {"goods": ["apple", "apple"]}, "scales": {"left": "apple", "right": "apple"}},
            "beats": [
                {"say": "Two apples are left, and somebody calls: take the better one! Better by weight, or by name?",
                 "mark": ["scales"]},
                {"say": "An apple does not say. A number does, and a date does: they bring their own order with them.",
                 "mark": ["things"], "notes": [["left", "maxOf2(Apple, Apple): does not compile", "danger"]]},
                {"say": "In the code, that sign is the bound comparable of `T`. It says: one `T` can be compared with a second `T`.",
                 "voice": "In the code, that sign is the bound comparable of T. It says: one T can be compared with a second T.",
                 "mark": ["door"]},
                {"say": "The other way is a judge. Tanya says before the contest: today, weight counts.",
                 "mark": ["tanya"], "set": {"scales": {"low": "left"}}, "move": [["yd", "ping", 3000]], "notes": [["right", "maxWith(a, b, order): Gala, 180 g", "mint"]]},
                {"say": "In the code, the judge is a comparator, and then the apple needs no order of its own.",
                 "mark": ["tanya"]},
            ],
        },
        {   # chapter 4, part 4: where
            "part": 3,
            "title": "Two signs on one door, and a thing must pass the two",
            "chips": ["`T : CharSequence, Comparable`", "Each bound must fit", "Only one bound is a class"],
            "show": ["things", "door", "tanya", "scales", "rupert"],
            "set": {"door": {"signs": ["text", "order"]}, "things": {"goods": ["note", "stone", "note"]}, "scales": {"card": "names"}},
            "beats": [
                {"say": "Tanya also makes the name list for the wall. She must sort the names, and know how long they are.",
                 "mark": ["scales", "tanya"]},
                {"say": "So the door gets two signs. One says: it has a length, and the other one says: it has an order.",
                 "mark": ["door"], "move": [["yd", "ping", 800]]},
                {"say": "A number has an order, but no length. It passes one sign, and stays outside.",
                 "mark": ["things"], "set": {"door": {"state": "stop"}}, "move": [["td", "kill", 2600]], "notes": [["left", "sortedLabel(42, 7): refused", "danger"]]},
                {"say": "In the code, this is a where clause with two bounds. Java writes them with an and sign, and the class comes first.",
                 "mark": ["door"], "set": {"door": {"state": "open"}}, "notes": [["right", "fig (3) then kiwi (4)", "mint"]]},
                {"say": "Each sign sends people home, so ask only for your needs.", "mark": ["door"]},
            ],
        },
        {   # chapter 5, part 5: T : Any, and the return
            "part": 4,
            "title": "An empty plate: did nobody come, or is it a zero?",
            "chips": ["`SafeCache<K : Any, V : Any>`", "null has one meaning", "Two reasons, one null"],
            "show": ["things", "door", "tanya", "scales", "rupert"],
            "set": {"door": {"signs": ["fruit"]}, "things": {"goods": ["apple", "empty"]}, "scales": {"left": "apple", "right": "empty"}},
            "beats": [
                {"say": "One plate is empty. Did this person not come, or is it empty on purpose?",
                 "mark": ["scales"], "notes": [["left", "apples: null, figs: null", "danger"]]},
                {"say": "Tanya cannot see the difference, and the cake waits. So she writes on the sign: full plates only.",
                 "mark": ["tanya", "door"], "set": {"door": {"signs": ["fruit", "full"]}, "things": {"goods": ["apple"]}}},
                {"say": "In the code, this is the bound `Any`. It keeps null out, so a null from get has one meaning: no entry.",
                 "voice": "In the code, this is the bound Any. It keeps null out, so a null from get has one meaning: no entry.",
                 "mark": ["door"], "notes": [["right", "V : Any: String? is refused", "mint"]]},
                {"say": "Java has no such sign. There you check each value when the program runs.",
                 "mark": ["door"]},
                {"say": "Rupert's apple wins, and he carries the cake home. Which function in your code has a door with no sign?",
                 "mark": ["rupert"], "set": {"scales": {"right": None, "low": "left"}}, "move": [["rd", "back", 600, "back"]]},
            ],
        },
    ],
}
