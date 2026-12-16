"""The stage of lesson cap4-02, one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cap4-02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your embassy in a hot country, with a secretary at the door.
  The people      Godfrey, the ambassador; Dina, his secretary; Priya, who needs a visa today.
  The stake       Priya's plane leaves tonight, and the line to the capital is bad.
  The search      who can write down the time and call again, so that Godfrey does only his work?
  The first fix   Dina sits at the door and hears all that comes in. But Godfrey talks to himself inside, and she hears nothing.
  The turn        a coat with a small microphone. Godfrey wears it, and it hears each word, if the coat is not sewn shut.
  The return      Priya has one place on the list and one visa. Which call in your code must not run two times?

What each object is in code: Dina is a JDK proxy, Godfrey is the target, her rules are interceptors, the door sign is the interface, and the coat
is a subclass.
Each number in the text below is a number of the lesson text.

How code is said: `proceed()` is "proceed", `this` is "this", `equals` is "equals", `@Retry` is "retry", `@Timed` is "timed", `final` is "final", `open` is "open".

Dina or the coat is in the middle, Priya is at the upper left, and Godfrey is at the lower right. The clock or the door sign is at the upper right, and the telephone is at the lower left.
"""

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric embassy. A secretary sits at a desk between a woman who waits and an ambassador. A clock stands behind her, and a telephone is on a small table.",
    "legend": [["a question", "req"], ["an answer", "back"], ["no answer", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {"left": {"wide": [-196, -186], "phone": [0, -202]}, "right": {"wide": [196, -186], "phone": [0, -171]}, "low": {"wide": [0, 196], "phone": [0, 206]}},
    "things": {
        "pri": {"kind": "Visitor", "at": [-13, 0], "phone": [-9, 1], "name": "Priya", "tag": "over", "opts": {"shirt": "orange", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "right"}},
        "dina": {"kind": "StampDesk", "at": [0, 0], "phone": [0, 0], "name": "Dina", "opts": {"shirt": "green", "skin": "light", "hair": "#a5632f", "bun": True, "paper": True}},
        "god": {"kind": "WorkTable", "at": [13, 0], "phone": [9, -1], "name": "Godfrey", "opts": {"label": "visas", "item": "papers", "shirt": "blue", "skin": "light", "hair": "#8d8d93", "glasses": True, "face": "left"}},
        "clock": {"kind": "Stopwatch", "at": [0, 13], "phone": [-1, 9], "name": "Dina's clock", "tag": "over", "opts": {"value": 0.3}},
        "sign": {"kind": "RuleCard", "at": [0, 13], "phone": [-1, 9], "name": "Sign at the door", "tag": "over", "opts": {"word": "visa", "tone": "blue", "lines": 2}},
        "tel": {"kind": "Telephone", "at": [0, -13], "phone": [1, -9], "name": "Telephone"},
        "coat": {"kind": "SuitStand", "at": [0, 0], "phone": [0, 0], "name": "The coat", "opts": {"suits": 1}},
    },
    "links": {
        "pd": ["pri", "dina"],
        "dg": ["dina", "god"],
        "dc": ["dina", "clock"],
        "ds": ["dina", "sign"],
        "dt": ["dina", "tel"],
        "pc": ["pri", "coat"],
        "cg": ["coat", "god"],
        "cc": ["coat", "clock"],
        "ct": ["coat", "tel"],
        "cs": ["coat", "sign"],
    },
    "steps": [
        {   # chapter 1, part 1
            "part": 0,
            "title": "Dina writes the time and calls again, and Godfrey only works",
            "chips": ["`invocation.proceed()`", "Work around a call, one time", "The order of two helpers"],
            "show": ["pri", "dina", "god", "clock", "tel"],
            "beats": [
                {"say": "Priya needs a visa, and her plane leaves tonight. Godfrey, the ambassador, must call the capital, and the line is bad.",
                 "mark": ["pri"], "move": [["pd", "req", 1600]]},
                {"say": "He does not write down the time, and he does not call again. Dina, his secretary, does that for each call.",
                 "mark": ["dina"], "move": [["pd", "req", 700], ["dg", "req", 1900], ["dt", "kill", 3600], ["dt", "req", 4700]]},
                {"say": "If her clock is outside, she has one time for all the attempts. If it is inside, she has one for each.",
                 "mark": ["clock"], "notes": [["left", "clock outside: 1 entry, 30 ms", "plain"], ["right", "clock inside: 3 entries, 10 ms", "plain"]]},
                {"say": "In the code, each of her jobs is an interceptor, and `proceed()` passes the call on.",
                 "voice": "In the code, each of her jobs is an interceptor, and proceed passes the call on.",
                 "mark": ["dina"]},
                {"say": "But some questions are for Dina, and not for Godfrey.",
                 "mark": ["pri"]},
            ],
        },
        {   # chapter 2, part 2
            "part": 1,
            "title": "Dina answers for herself when somebody asks who she is",
            "chips": ["`new InvocationHandler { ... }`", "Four kinds of calls", "A proxy that is not itself"],
            "show": ["pri", "dina", "god", "clock", "tel"],
            "beats": [
                {"say": "The guard comes with his list and asks: are you Dina? The first Dina passes on each question, so Godfrey says no.",
                 "mark": ["dina"], "move": [["dg", "req", 2900], ["dg", "kill", 4700, "back"]], "notes": [["left", "forward all: p.equals(p) = false", "danger"]]},
                {"say": "So the guard cannot take her off his list, and nobody sees an error.",
                 "mark": ["dina"]},
                {"say": "Now she says yes herself, and passes on only the real work.",
                 "mark": ["dina"], "notes": [["right", "answer it: p.equals(p) = true", "mint"]]},
                {"say": "And when Godfrey has bad news, she gives his own words, and not an envelope. In the code, she is a JDK proxy.",
                 "voice": "And when Godfrey has bad news, she gives his own words, and not an envelope. In the code, she is a J D K proxy.",
                 "mark": ["god"], "move": [["dg", "kill", 900, "back"], ["pd", "kill", 2400, "back"]]},
                {"say": "What does the sign at the door say?",
                 "mark": ["pri"]},
            ],
        },
        {   # chapter 3, part 3
            "part": 2,
            "title": "Priya asks for the sign at the door, and not for Godfrey",
            "chips": ["`get(BookingClient.class)`", "The interface is all they share", "A label on the wrong side"],
            "show": ["pri", "dina", "god", "sign", "tel"],
            "beats": [
                {"say": "At the door sits Dina, and she is not Godfrey. Who asks for him by name does not find him.",
                 "mark": ["pri"], "move": [["pd", "kill", 2500]], "notes": [["left", "ask for the class: refused", "danger"]]},
                {"say": "On the door is a sign: visas. Dina and Godfrey both do what it says, and that is all they share.",
                 "mark": ["sign"]},
                {"say": "And a note on Godfrey's own desk, please write the time, does not help. Dina never sees it.",
                 "mark": ["god"], "notes": [["right", "a label on the class: refused", "sand"]]},
                {"say": "So write it on the sign. In the code, the sign is the interface, and the note is an annotation.",
                 "mark": ["sign"], "move": [["ds", "req", 1000]]},
                {"say": "Then Godfrey talks to himself.",
                 "mark": ["god"]},
            ],
        },
        {   # chapter 4, part 4
            "part": 3,
            "title": "The coat hears Godfrey when he talks to himself",
            "chips": ["`class ... extends ShowCloser`", "A call on `this` goes to the subclass", "Two retries that multiply"],
            "show": ["pri", "coat", "god", "clock", "tel"],
            "beats": [
                {"say": "He says: now check the passport, Godfrey. Dina sits at the door, so she hears nothing and writes nothing.",
                 "mark": ["god"], "notes": [["left", "JDK proxy: timed [close]", "danger"]]},
                {"say": "So you give him a coat with a small microphone. He wears it, and it hears each word that he says.",
                 "mark": ["coat"], "move": [["cg", "req", 1800]], "notes": [["right", "subclass: timed [verify, close]", "mint"]]},
                {"say": "In the code, the coat is a subclass. Coat and man are one object, and `this` is the coat.",
                 "voice": "In the code, the coat is a subclass. Coat and man are one object, and this is the coat.",
                 "mark": ["coat"]},
                {"say": "But be careful. If each of three attempts starts three attempts of the next job, that is nine calls.",
                 "mark": ["tel"], "move": [["ct", "kill", 900], ["ct", "kill", 1700], ["ct", "kill", 2500]]},
                {"say": "And what if the coat does not fit?",
                 "mark": ["god"]},
            ],
        },
        {   # chapter 5, part 5
            "part": 4,
            "title": "The coat with a sewn pocket hears nothing, and says nothing",
            "chips": ["`open fun feeCents(...)`", "Kotlin closes by default", "A subclass with no override"],
            "callout": ["next", "Rule", "Refuse a final method at the start."],
            "show": ["pri", "coat", "god", "clock", "tel"],
            "beats": [
                {"say": "One jacket is sewn shut, so no coat goes over it. That is good, because you see it at once.",
                 "mark": ["coat"], "notes": [["left", "a final class: an error", "sand"]]},
                {"say": "The next one is worse. The coat goes on, but the pocket for the microphone is sewn shut.",
                 "mark": ["coat"]},
                {"say": "Godfrey works, the answers are correct, and the book of the times is empty. Nobody gets an error.",
                 "mark": ["clock"], "notes": [["right", "a final method: timed calls []", "danger"]]},
                {"say": "In the code, that is a `final` method, and in Kotlin each method is final. So check all coats in the morning, or write `open`.",
                 "voice": "In the code, that is a final method, and in Kotlin each method is final. So check all coats in the morning, or write open.",
                 "mark": ["god"]},
                {"say": "All is ready now. Priya waits for her visa.",
                 "mark": ["pri"]},
            ],
        },
        {   # chapter 6, part 6
            "part": 5,
            "title": "Only the last call goes out again, so Priya has one place",
            "chips": ["`@Retry` on `confirm`", "The smallest call that is safe", "A full repeat of two steps"],
            "show": ["pri", "dina", "god", "clock", "tel"],
            "beats": [
                {"say": "A visa needs two calls: hold a place, and then confirm it. The second call gets no answer.",
                 "mark": ["tel"], "move": [["dt", "req", 2200], ["dt", "kill", 4400]]},
                {"say": "The first Dina starts again from the top. Now Priya has two places, and another person has none.",
                 "mark": ["pri"], "notes": [["left", "retry all: reserve runs 2 times", "danger"]]},
                {"say": "The new Dina repeats only the second call. And she says the same number again, so the capital does the work one time.",
                 "mark": ["dina"], "move": [["dt", "req", 1300]], "notes": [["right", "retry confirm: 1 reserve", "mint"]]},
                {"say": "In the code, put `@Retry` on the smallest call that is safe. Priya has her visa, and she runs to the airport.",
                 "voice": "In the code, put retry on the smallest call that is safe. Priya has her visa, and she runs to the airport.",
                 "mark": ["pri"], "move": [["pd", "back", 2700, "back"]]},
                {"say": "In your code, which call must not run two times?",
                 "mark": ["tel"]},
            ],
        },
    ],
}
