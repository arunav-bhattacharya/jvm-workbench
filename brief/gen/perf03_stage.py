"""The stage of lesson perf-03: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/perf-03.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       the soup contest of your village fair. You are the judge, with a stopwatch.
  The people      Maude and Winston, two cooks.
  The stake       the winner cooks for the village school, each day of the winter. The children must eat what you choose.
  The search      who is faster, and how can you know it for sure?
  The first fix   you stop the watch by hand, and nobody eats the bowls. Winston needs no time at all.
  The turn        the test itself is wrong. You eat each bowl, each cook gets a new kitchen, and the order is a surprise.
  The return      the right cook gets the job. Which number in your last report did you not check with an empty bowl?

What each object is in code: a cook is a piece of code that you measure, your table is the benchmark, a bowl is a result,
the kitchen is a JVM, the order is the input, and the rules are JMH.
Each number in the text below is a number of the lesson text.

You are in the middle, between Maude and Winston. The school children are at the upper right, and the thing of the chapter is in front.
"""

# "req" is an order, "back" is a bowl of soup, "kill" is a bowl that nobody made, "mine" is a new kitchen

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric village fair. A judge with a rosette stands behind a table with a stopwatch. Two cooks with white hats, a group of children, and a bowl of soup are around the table.",
    "legend": [["an order", "req"], ["a bowl of soup", "back"], ["a bowl that nobody made", "kill"], ["a new kitchen", "mine"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "maude": {"kind": "HeadCook", "at": [-13, 0], "phone": [-8, 0], "name": "Maude", "tag": "over", "opts": {"shirt": "purple", "skin": "light", "hair": "#8d8790"}},
        "judge": {"kind": "JudgeTable", "at": [0, 0], "phone": [0, 0], "name": "You"},
        "winston": {"kind": "Chef", "at": [13, 0], "phone": [8, 0], "name": "Winston", "opts": {"shirt": "green", "skin": "deep", "hair": "#2a211b"}},
        "kids": {"kind": "Crowd", "at": [0, 13], "phone": [0, 8], "name": "Children", "tag": "over", "opts": {"people": 4}},
        "pot": {"kind": "Burner", "at": [0, -13], "phone": [0, -8], "name": "Winston's pot", "opts": {"state": "off"}},
        "stove": {"kind": "Hob", "at": [0, -13], "phone": [0, -8], "name": "The only kitchen"},
        "rules": {"kind": "RuleCard", "at": [0, -13], "phone": [0, -8], "name": "Contest rules", "opts": {"word": "JMH", "tone": "green", "lines": 3}},
        "bowl": {"kind": "SoupBowl", "at": [0, -13], "phone": [0, -8], "name": "Empty bowl", "opts": {"empty": True}},
        "slip": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "Order", "opts": {"rows": [{}, {}, {}]}},
        "tally": {"kind": "Tally", "at": [0, -13], "phone": [0, -8], "name": "Onions", "opts": {"marks": 0}},
    },
    "links": {
        "mj": ["maude", "judge"],
        "jw": ["judge", "winston"],
        "kj": ["kids", "judge", {"variant": "dashed"}],
        "pj": ["pot", "judge", {"variant": "dashed"}],
        "sj": ["stove", "judge", {"variant": "dashed"}],
        "rj": ["rules", "judge"],
        "bj": ["bowl", "judge"],
        "oj": ["slip", "judge"],
        "tj": ["tally", "judge"],
    },
    "steps": [
        {   # chapter 1, part 1: a nanoTime loop measures the optimizer. The stake
            "part": 0,
            "title": "Nobody eats the test bowls, so Winston stops to cook",
            "chips": ["`System.nanoTime()` twice", "Nobody uses the result", "The JVM deletes the work"],
            "show": ["maude", "judge", "winston", "kids", "pot"],
            "beats": [
                {"say": "The winner of this contest cooks for the school, all winter. You have a stopwatch and two cooks.",
                 "mark": ["kids"]},
                {"say": "You shout go, and Winston is ready at once. The watch shows zero.",
                 "mark": ["winston"], "set": {"judge": {"zero": True}}, "move": [["jw", "req", 500], ["jw", "kill", 1700, "back"]]},
                {"say": "His pot is cold. He saw that nobody eats the test bowls, so he made none.",
                 "mark": ["pot"],
                 "notes": [["left", "round 5, discarded: 0.0000 ns/op", "danger"]]},
                {"say": "In the code, that is dead-code elimination. C2 deletes work with a result that nobody uses.",
                 "voice": "In the code, that is dead code elimination. C two deletes work with a result that nobody uses.",
                 "mark": ["winston"]},
                {"say": "So you eat. Now the soup takes a real time, and you try both cooks.",
                 "mark": ["judge"], "set": {"judge": {"bowls": 1}, "pot": {"state": "on"}}, "move": [["jw", "back", 600, "back"]],
                 "notes": [["right", "round 5, used: 0.9366 ns/op", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: in one JVM, the first test changes the second one
            "part": 1,
            "title": "The second cook gets a kitchen full of pots, and she loses",
            "chips": ["Two tests in one `main`", "They share one JVM", "The second one is slower"],
            "show": ["maude", "judge", "winston", "kids", "stove"],
            "set": {"judge": {"bowls": 2}},
            "beats": [
                {"say": "Winston cooks first, and then Maude. She loses, and she is not happy.",
                 "mark": ["maude"], "move": [["jw", "back", 500, "back"], ["mj", "back", 2300]]},
                {"say": "You let them change places. Now Winston loses, with the same soup.",
                 "mark": ["winston"], "move": [["mj", "back", 500], ["jw", "back", 2400, "back"]],
                 "notes": [["left", "First 4.88 ns, Second 15.59 ns", "plain"]]},
                {"say": "The second cook always finds the kitchen full of pots.",
                 "mark": ["stove"]},
                {"say": "In the code, the kitchen is the JVM. Its notes from the first test stay until the process ends.",
                 "mark": ["stove"],
                 "notes": [["right", "alone: First 4.87 ns, Second 4.89 ns", "mint"]]},
                {"say": "Two cooks with equal soup, and your watch said three times slower. You need better rules than go.",
                 "mark": ["judge"]},
            ],
        },
        {   # chapter 3, part 3: JMH builds the measuring loop for you
            "part": 2,
            "title": "The fair has a book of rules, and you read it at last",
            "chips": ["`@Benchmark`", "Warm-up rounds do not count", "`@Fork(2)`: two new JVMs"],
            "show": ["maude", "judge", "winston", "kids", "rules"],
            "beats": [
                {"say": "The fair has a card with rules, older than you. Nobody reads it.",
                 "mark": ["rules"]},
                {"say": "First, each cook makes some bowls that do not count. The stove must be hot, and the hands too.",
                 "mark": ["maude"], "move": [["rj", "req", 400], ["mj", "back", 2400]],
                 "notes": [["left", "warm-up: 5 rounds that do not count", "sand"]]},
                {"say": "Then come the bowls that count. And each cook gets a new kitchen, with no old pots.",
                 "mark": ["winston"], "move": [["jw", "mine", 800]]},
                {"say": "In the code, this is JMH. You write one method, and it makes the loop, the warm-up and the new JVMs.",
                 "voice": "In the code, this is J M H. You write one method, and it makes the loop, the warm-up and the new JVMs.",
                 "mark": ["rules"],
                 "notes": [["right", "then 5 rounds that count, in 2 JVMs", "mint"]]},
                {"say": "The last rule is strange. It says: also measure an empty bowl.",
                 "mark": ["rules"]},
            ],
        },
        {   # chapter 4, part 4: return every result, and put an empty benchmark next to it
            "part": 3,
            "title": "The empty bowl shows who made soup, and who did not",
            "chips": ["`return` the result", "An empty method shows the cost", "The same score means no work"],
            "show": ["maude", "judge", "winston", "kids", "bowl"],
            "beats": [
                {"say": "A boy carries an empty bowl to your table, and you stop the watch. That is the time of the way alone.",
                 "mark": ["bowl"], "move": [["bj", "back", 700]],
                 "notes": [["left", "baseline: 0.394 ns/op", "plain"]]},
                {"say": "Then Winston sends a bowl, and it takes exactly as long. You look into it: nothing.",
                 "mark": ["judge"], "set": {"judge": {"bowls": 2, "empty": True}}, "move": [["jw", "kill", 700, "back"]],
                 "notes": [["right", "sqrtDiscarded: 0.388 ns/op", "danger"]]},
                {"say": "In the code, a benchmark with the score of an empty method measures nothing. JMH does not tell you.",
                 "voice": "In the code, a benchmark with the score of an empty method measures nothing. J M H does not tell you.",
                 "mark": ["bowl"]},
                {"say": "So return each result, and JMH uses it for you. That is your spoon.",
                 "voice": "So return each result, and J M H uses it for you. That is your spoon.",
                 "mark": ["judge"]},
                {"say": "Winston cooks now. But Maude is too fast.",
                 "mark": ["maude"]},
            ],
        },
        {   # chapter 5, part 5: read inputs from fields that are not final
            "part": 4,
            "title": "Maude knew the order since yesterday",
            "chips": ["`private final long words`", "A known input is no test", "Use a field that can change"],
            "callout": ["next", "Rule", "Use each result, and hide each input."],
            "show": ["maude", "judge", "winston", "kids", "slip"],
            "beats": [
                {"say": "You ordered onion soup, as each year. Maude made it last night.",
                 "mark": ["maude"], "move": [["oj", "req", 500], ["mj", "back", 1700]]},
                {"say": "In the code, the order is a final field. The compiler knows the value, and it calculates the answer before the test.",
                 "mark": ["slip"],
                 "notes": [["left", "final: 0.34 to 0.55 ns, all five", "danger"]]},
                {"say": "Your IDE says that the field can be final. In a benchmark, do not listen to it.",
                 "voice": "Your I D E says that the field can be final. In a benchmark, do not listen to it.",
                 "mark": ["slip"]},
                {"say": "So the order must be a surprise. You write a new one at the table.",
                 "mark": ["judge"], "move": [["oj", "req", 700]],
                 "notes": [["right", "with no final: getfield words", "mint"]]},
                {"say": "Both cook now, for real. And then the wind comes, and blows into the fires.",
                 "mark": ["winston"]},
            ],
        },
        {   # chapter 6, part 6: count bytes with -prof gc. The return
            "part": 5,
            "title": "The wind changes each time, and the onions do not",
            "chips": ["`-prof gc`", "The time moves with each run", "The bytes stay the same"],
            "show": ["maude", "judge", "winston", "kids", "tally"],
            "set": {"judge": {"bowls": 3}},
            "beats": [
                {"say": "With this wind, one bowl takes two times as long as the next. Your watch does not help you.",
                 "mark": ["judge"],
                 "notes": [["left", "wordsBySplit: error larger than the time", "danger"]]},
                {"say": "So you count the onions. That number is the same in each bowl, with wind and with no wind.",
                 "mark": ["tally"], "set": {"tally": {"marks": 10}}, "move": [["tj", "back", 700]],
                 "notes": [["right", "both runs: 54,400 B/op", "mint"]]},
                {"say": "In the code, these are the bytes of new objects. A test on them does not fail on a busy computer.",
                 "mark": ["tally"]},
                {"say": "Maude needs fewer onions, and her soup is good. The children eat it all winter.",
                 "mark": ["maude", "kids"], "move": [["kj", "back", 1500, "back"]]},
                {"say": "Which number in your last report has no empty bowl next to it?",
                 "mark": ["judge"]},
            ],
        },
    ],
}
