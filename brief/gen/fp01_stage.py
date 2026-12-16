"""The stage of lesson fp-01: one story in five chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/fp-01.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your ice cream parlour, on the last day of March. Tomorrow the season opens.
  The people      Randy and Sylvia, who both work out how much flour you must buy for the cones.
  The stake       a line of children tomorrow, and flour for the cones, not too little and not too much.
  The search      the same question gave two answers. What did Randy look at, that was not on his card?
  The first fix   you fix the calendar and clean the list before each question. It works, until somebody forgets it.
  The turn        all that counts is on the card, and Sylvia looks at nothing else. You do the looking and the writing.
  The return      the season opens, and there are cones for all. What does your own function read, that is not on its card?

What each object is in code: the card is the arguments, the calendar is a hidden input, the shopping list is a side effect, Randy is an
impure function, Sylvia is a pure function, and you are the shell around her.
Each number in the text below is a number of the lesson text.

How code is said: `val` is "val", `var` is "var", `when` is "when" with the word "word" next to it.

Randy or Sylvia is in the middle, the counter at the lower left, the card at the upper left, the calendar at the upper right, the list at the lower right.
"""

# "req" is a question or an answer, "kill" is a look at a thing that is not on the card, "mine" is a line on the list

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric ice cream parlour. A person works at a table in the middle, with a card on a stand at the left side and a calendar at the right. "
           "The counter with the ice cream is in front, and a shopping list hangs on a board.",
    "legend": [["a question or an answer", "req"], ["a hidden look", "kill"], ["a line on the list", "mine"]],
    "view": {"wide": [-350, -206, 700, 440], "phone": [-170, -220, 340, 470]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "card": {"kind": "NoteCard", "at": [-13, 0], "phone": [-9, 0], "name": "The card", "tag": "over", "opts": {"title": "flour", "rows": ["1500 g", "", ""]}},
        "randy": {"kind": "WorkTable", "at": [0, 0], "phone": [0, 0], "name": "Randy", "opts": {"shirt": "orange", "skin": "light", "hair": "#a5632f", "item": "papers", "label": "?"}},
        "sylvia": {"kind": "WorkTable", "at": [0, 0], "phone": [0, 0], "name": "Sylvia", "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True, "item": "papers", "label": "1000"}},
        "shop": {"kind": "IceCounter", "at": [0, -13], "phone": [2, -10], "name": "You", "opts": {"shirt": "blue", "skin": "mid", "hair": "#3b2a20"}},
        "day": {"kind": "DayLeaf", "at": [0, 13], "phone": [0, 9], "name": "Calendar", "tag": "over"},
        "list": {"kind": "WallBoard", "at": [13, 0], "phone": [7, 1], "name": "Shopping list", "opts": {"rows": ["", ""]}},
        "jar": {"kind": "Basket", "at": [13, 0], "phone": [8, 0], "name": "Egg basket"},
    },
    "links": {
        "cr": ["card", "randy"],
        "rd": ["randy", "day"],
        "rl": ["randy", "list"],
        "sr": ["shop", "randy"],
        "cs": ["card", "sylvia"],
        "ss": ["shop", "sylvia"],
        "sj": ["sylvia", "jar"],
    },
    "steps": [
        {   # chapter 1, part 1: hidden inputs
            "part": 0,
            "title": "The same question gets 1,000 today and 2,000 tomorrow",
            "chips": ["`flourToBuy(1500)`", "It reads the calendar too", "A test that fails in April"],
            "show": ["card", "randy", "shop", "day", "list"],
            "beats": [
                {"say": "Tomorrow your ice cream parlour opens for the season. You ask Randy how much flour to buy for the cones.",
                 "mark": ["shop"], "move": [["sr", "req", 4600]]},
                {"say": "He says a thousand grams. The next morning, you ask again, and he says two thousand.",
                 "mark": ["randy"], "set": {"randy": {"label": "1000"}}, "notes": [["left", "on 2026-03-31: 1000", "plain"]]},
                {"say": "Nobody changed the card. So what did he look at?", "mark": ["card"], "set": {"day": {"month": "April", "day": "1"}, "randy": {"label": "2000"}},
                 "notes": [["right", "on 2026-04-01: 2000", "danger"]]},
                {"say": "At the calendar. The old bag is good until March, so for him it is empty now.",
                 "mark": ["day"], "move": [["rd", "kill", 300]]},
                {"say": "In the code, the card is the argument, and the date is a hidden input. And he does one more thing in secret.",
                 "mark": ["card", "day"]},
            ],
        },
        {   # chapter 2, part 2: the two rules
            "part": 1,
            "title": "Sylvia reads the card, and looks at nothing else",
            "chips": ["`gramsToBuy(needed, bag, today)`", "Only arguments in, one value out", "A right number, a side effect"],
            "callout": ["next", "Rule", "A pure function reads only its arguments, and it changes nothing outside."],
            "show": ["card", "randy", "shop", "day", "list"],
            "set": {"day": {"month": "April", "day": "1"}, "randy": {"label": "2000"}},
            "beats": [
                {"say": "He writes a line on the shopping list. You ask three times, and the list has three lines.",
                 "mark": ["list"], "set": {"list": {"rows": ["flour", "flour", "flour"]}}, "move": [["rl", "mine", 300], ["rl", "mine", 2600], ["rl", "mine", 3600]],
                 "notes": [["left", "three calls, three lines", "danger"]]},
                {"say": "Then you ask Sylvia. She wants the bag and the date on the card, and she does not look up.",
                 "mark": ["sylvia"], "remove": ["randy"], "add": ["sylvia"], "set": {"card": {"rows": ["1500 g", "bag 700 g", "April 1"]}, "sylvia": {"label": "2000"}}, "move": [["cs", "req", 2400]]},
                {"say": "Her answer is the same on each day of the year. The list stays as it is.",
                 "mark": ["sylvia"], "set": {"list": {"rows": ["", ""]}}, "notes": [["right", "the same card, the same answer", "mint"]]},
                {"say": "In the code, she is a pure function. Randy is an impure one, and no compiler tells you who is who.",
                 "mark": ["sylvia"]},
                {"say": "What do you get for this?", "mark": ["shop"]},
            ],
        },
        {   # chapter 3, part 3: referential transparency
            "part": 2,
            "title": "Keep her answer, or ask again: it is the same",
            "chips": ["`batterGrams(8)`, `takeEgg()`", "A pure call is its value", "Two calls take two eggs"],
            "show": ["card", "sylvia", "shop", "jar"],
            "set": {"card": {"title": "batter", "rows": ["8 cones", "", ""]}, "sylvia": {"label": "440"}},
            "beats": [
                {"say": "Less work. You can keep her answer on paper, or ask her two times, and nothing is different.",
                 "mark": ["sylvia"], "move": [["ss", "req", 1500, "back"], ["ss", "req", 5200]], "notes": [["left", "batterGrams(8): 880 in the two forms", "mint"]]},
                {"say": "Now ask somebody for an egg, and one egg is gone. Ask again, and two are gone.",
                 "mark": ["jar"], "move": [["sj", "kill", 2400], ["sj", "kill", 4300]], "notes": [["right", "takeEgg() two times: eggs taken: 2", "danger"]]},
                {"say": "In the code, you can replace a pure call with its value. You can keep it, repeat it, or call it from many threads.",
                 "mark": ["sylvia"]},
                {"say": "With an impure one, first count how many times it runs. But how does she write down an answer with no mistake?",
                 "mark": ["jar"]},
            ],
        },
        {   # chapter 4, part 4: expressions
            "part": 3,
            "title": "One box for the answer, and no path leaves it empty",
            "chips": ["`val level = when (stars)`", "Each branch gives a value", "A branch that you forgot"],
            "show": ["card", "sylvia", "shop", "list"],
            "set": {"card": {"title": "recipe", "rows": ["1 star", "2 stars", "3 stars"]}, "sylvia": {"label": ""}, "list": {"name": "Wall chart", "rows": ["easy", "medium", "hard"]}},
            "beats": [
                {"say": "She has a wall chart. One star is an easy recipe, two is medium, and all others are hard.",
                 "mark": ["list"]},
                {"say": "She goes down the chart, and writes one word into one box. Randy writes, crosses out, and writes again.",
                 "mark": ["sylvia"], "set": {"sylvia": {"label": "easy"}}, "move": [["cs", "req", 500]]},
                {"say": "In the code, `if`, `when` and `try` give a value in Kotlin. So take one `val`, and not a `var` that each branch fills.",
                 "voice": "In the code, if, when and try give a value in Kotlin. So take one val, and not a var that each branch fills.",
                 "mark": ["sylvia"], "notes": [["right", "val level = when (stars) { ... }", "mint"]]},
                {"say": "Forget a line of the chart, and the compiler stops you.", "mark": ["list"], "set": {"list": {"rows": ["easy", "", ""]}},
                 "notes": [["left", "'when' expression must be exhaustive", "danger"]]},
                {"say": "But who looks at the calendar now, if Sylvia never looks up?", "mark": ["sylvia"]},
            ],
        },
        {   # chapter 5, part 5: core and shell, and the return
            "part": 4,
            "title": "You look and you write, and Sylvia decides",
            "chips": ["A shell and a pure core", "Read, call, write", "A core that reads the clock"],
            "show": ["card", "sylvia", "shop", "day", "list"],
            "set": {"card": {"title": "flour", "rows": ["1500 g", "", ""]}, "day": {"month": "April", "day": "1"}, "sylvia": {"label": ""}},
            "beats": [
                {"say": "You do. You write the date and the old bag on her card.",
                 "mark": ["day"], "set": {"card": {"rows": ["1500 g", "bag 700 g", "April 1"]}}},
                {"say": "She gives you a number, and you write it on the list. One line, and the right one.",
                 "mark": ["sylvia", "list"], "set": {"sylvia": {"label": "2000"}, "list": {"rows": ["flour", "2000 g"]}}, "move": [["cs", "req", 200], ["ss", "req", 1500, "back"]],
                 "notes": [["left", "core: 800,004 calls, 0 lines", "mint"]]},
                {"say": "In the code, Sylvia is the core, with most of the tests. You are the shell: read, call, write.",
                 "mark": ["sylvia", "shop"], "notes": [["right", "nine tests: six core, three shell", "plain"]]},
                {"say": "The season opens. The children stand in a line, and each of them gets a cone.", "mark": ["shop"]},
                {"say": "In your code, take one short function. What does it read that is not on the card?", "mark": ["card"]},
            ],
        },
    ],
}
