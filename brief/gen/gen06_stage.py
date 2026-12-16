"""The stage of lesson gen-06: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/gen-06.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the cold room of your fruit shop, with one crate that all helpers use.
  The people      Delia, who brings fruit to the hospital, and Jerome, who writes the cards at the door.
  The stake       the visiting hour at the hospital starts soon, and the basket is empty.
  The search      the crate gives and takes, so it can have no word of its own. How does Delia get in?
  The first fix   Jerome lets nobody in with the wrong word, and Delia stands in front of the door.
  The turn        the card is for the job, and not for the crate: take only, or put only.
  The return      the basket is at the hospital in time. Which function of yours needs a card?

What each object is in code: the crate is a `MutableList`, a job is a function, the card is the `out` or the `in` on one parameter, Jerome is the
compiler, and the basket is the list that takes the copy.
Each number in the text below is a number of the lesson text.

How code is said: `MutableList<out Fruit>` is "a mutable list, out fruit", `? extends` is "question mark, extends", `clear()` is "clear".

The crate is in the middle. Delia is at the upper left, Jerome at the upper right, the basket at the lower right, and the card at the lower left.
"""

# "req" is a piece of fruit, "kill" is a thing that Jerome refuses, "ping" is a question, "write" is a card

DELIA = {"shirt": "pink", "skin": "light", "hair": "#a5632f", "bun": True, "face": "right"}
JEROME = {"shirt": "blue", "skin": "deep", "hair": "#2a211b", "glasses": True, "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric cold room. One crate of apples stands in the middle. A woman comes to take fruit, a man at the back writes a card, and a "
           "basket waits at the right.",
    "legend": [["fruit", "req"], ["refused", "kill"], ["a question", "ping"], ["a card", "write"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "delia": {"kind": "Person", "at": [-13, 0], "phone": [-9, 1], "name": "Delia", "opts": DELIA},
        "crate": {"kind": "FruitCrate", "at": [0, 0], "phone": [0, 0], "name": "Crate", "opts": {"label": "apples", "tone": "red", "goods": ["apple", "apple", "apple", "apple"]}},
        "jerome": {"kind": "Visitor", "at": [0, 13], "phone": [-1, 9], "name": "Jerome", "tag": "over", "opts": JEROME},
        "basket": {"kind": "FruitCrate", "at": [13, 0], "phone": [8, 0], "name": "Hospital box", "opts": {"label": "fruit", "tone": "green", "goods": []}},
        "card": {"kind": "RuleCard", "at": [0, -13], "phone": [1, -9], "name": "Card", "opts": {"word": "?", "tone": "grey", "lines": 1}},
    },
    "links": {
        "dc": ["delia", "crate"], "cb": ["crate", "basket"], "jc": ["jerome", "crate", {"variant": "dashed"}], "kc": ["card", "crate", {"variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: a projection. The first fix fails, then the turn
            "part": 0,
            "title": "One job, one card: take only, and Delia may go in",
            "chips": ["`Array<out Fruit>`", "One use gets a word", "The plain type is refused"],
            "show": ["delia", "crate", "jerome", "basket", "card"],
            "beats": [
                {"say": "Delia packs a box of fruit for the hospital, and the visiting hour starts soon. The box is empty.",
                 "mark": ["delia", "basket"]},
                {"say": "Your crate says apples, and her job says: a crate of fruit. So Jerome stops her at the door, because she can put a lemon in.",
                 "mark": ["jerome"], "move": [["dc", "kill", 3400]], "notes": [["left", "Array<Apple> for Array<Fruit>: refused", "danger"]]},
                {"say": "But I only take, she says. So he writes it on a card for this one job: take only.",
                 "mark": ["card", "jerome"], "set": {"card": {"word": "take", "tone": "green"}}, "move": [["kc", "write", 2300]]},
                {"say": "In the code, this is a projection: out on one use of the type. The crate itself does not change.",
                 "mark": ["crate"], "set": {"basket": {"goods": ["apple", "apple"]}}, "move": [["cb", "req", 600]], "notes": [["right", "window: Gala, Fuji", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: the out-projection
            "part": 1,
            "title": "With take only, she cannot add, not even a good apple",
            "chips": ["`MutableList<out Fruit>`", "A read gives a Fruit", "clear() is still open"],
            "show": ["delia", "crate", "jerome", "basket", "card"],
            "set": {"card": {"word": "take", "tone": "green"}, "basket": {"goods": ["apple", "apple"]}, "crate": {"label": "", "tone": "white"}},
            "beats": [
                {"say": "It is dark in the cold room, and she cannot read the label. It is one kind of fruit, she knows no more.",
                 "mark": ["crate"]},
                {"say": "Taking is easy: each thing is a fruit. But she may not put one apple back.",
                 "mark": ["jerome"], "move": [["dc", "kill", 3600]], "notes": [["left", "crate.add(Apple): prohibited", "danger"]]},
                {"say": "Perhaps she stands in front of the lemons. Jerome cannot see it, so he closes that way for all.",
                 "mark": ["crate"]},
                {"say": "In the code, add is closed, because a `T` goes in. But clear takes nothing, so she can still empty the crate on the floor.",
                 "voice": "In the code, add is closed, because a T goes in. But clear takes nothing, so she can still empty the crate on the floor.",
                 "mark": ["crate"], "set": {"crate": {"goods": []}}, "notes": [["right", "after clear: []", "sand"]]},
                {"say": "Then who fills it again?", "mark": ["delia"]},
            ],
        },
        {   # chapter 3, part 3: the in-projection
            "part": 2,
            "title": "With put only, three crates are right, and a look says little",
            "chips": ["`MutableList<in Apple>`", "An Apple goes in", "A read gives only Any?"],
            "show": ["delia", "crate", "jerome", "basket", "card"],
            "set": {"card": {"word": "put", "tone": "blue"}, "basket": {"goods": ["apple", "apple"]}, "crate": {"label": "", "tone": "white", "goods": ["lemon"]}},
            "beats": [
                {"say": "Delia does, with a new card: put only, and only apples.",
                 "mark": ["delia", "card"], "move": [["kc", "write", 700]]},
                {"say": "Which crate is right now? The one for apples, the one for fruit, and also the one for anything.",
                 "mark": ["crate"], "set": {"crate": {"goods": ["lemon", "apple", "apple"]}}, "move": [["dc", "req", 1600], ["dc", "req", 3200]],
                 "notes": [["left", "apples, fruit, anything: all compile", "mint"]]},
                {"say": "Only the crate of lemons is wrong, because it takes no apple.",
                 "mark": ["jerome"], "notes": [["right", "restock(lemons, 1): refused", "danger"]]},
                {"say": "In the code, this is an in projection. The add is open, and a read gives you only `Any`, with a question mark.",
                 "voice": "In the code, this is an in projection. The add is open, and a read gives you only Any, with a question mark.",
                 "mark": ["card"]},
                {"say": "She looks at the first thing in the crate. It can be a paper bag, so she learns almost nothing.",
                 "mark": ["crate"]},
            ],
        },
        {   # chapter 4, part 4: the mapping to Java
            "part": 3,
            "title": "The same card in two languages, and it means the same",
            "chips": ["`? extends` is out", "`? super` is in", "An array loses the word"],
            "show": ["delia", "crate", "jerome", "basket", "card"],
            "set": {"card": {"word": "extends", "tone": "green"}, "basket": {"goods": ["apple", "apple"]}, "crate": {"goods": ["apple", "apple", "apple"]}},
            "beats": [
                {"say": "The next helper comes from the Java shop, and she has her own words for the cards.",
                 "mark": ["card"]},
                {"say": "Jerome has a small list on the wall. Take only is extends, and put only is super.",
                 "mark": ["jerome", "card"], "notes": [["left", "totalGrams(List<? extends Fruit>)", "mint"]]},
                {"say": "So he reads her card, she reads his, and nobody stops at the door.",
                 "mark": ["jerome"], "set": {"card": {"word": "super", "tone": "blue"}}, "notes": [["right", "restock(List<? super Apple>, int)", "mint"]]},
                {"say": "In the code, the two compilers do this translation for you, in each direction.",
                 "mark": ["crate"]},
                {"say": "One crate gets no card in Java: the array. There, the word is lost, and only Kotlin keeps it.",
                 "mark": ["basket"]},
            ],
        },
        {   # chapter 5, part 5: declare one time, or project at each use
            "part": 4,
            "title": "A word on the crate for good, or a card for one job",
            "chips": ["`class Crate<T>`", "It gives and takes: a card", "out on a class with put"],
            "callout": ["next", "Rule", "Only gives or only takes: write the word on the type. Does the two: write it at the use."],
            "show": ["delia", "crate", "jerome", "basket", "card"],
            "set": {"card": {"word": "take", "tone": "green"}, "basket": {"goods": ["apple", "apple"]}, "crate": {"label": "apples", "tone": "red", "goods": ["apple", "apple", "apple"]}},
            "beats": [
                {"say": "Jerome's hand hurts. Why not paint take only on the crate, for all?",
                 "mark": ["jerome", "crate"]},
                {"say": "Because in the morning, somebody must fill it. A crate with that paint is never filled again.",
                 "mark": ["crate"], "move": [["dc", "kill", 2500]], "notes": [["left", "OutCrate<out T> with put: refused", "danger"]]},
                {"say": "The glass case in the window is different. Nobody puts anything in, so it has the word for good.",
                 "mark": ["jerome"]},
                {"say": "In the code, the word on the class is for types that go one way. For a type that does the two, write it at each use.",
                 "mark": ["card"], "notes": [["right", "topName(Crate<out Fruit>): Gala", "mint"]]},
                {"say": "The hospital box is full, and Delia is in time. Which function of yours only takes?",
                 "mark": ["delia", "basket"], "set": {"basket": {"goods": ["apple", "apple", "apple", "apple"]}}},
            ],
        },
    ],
}
