"""The stage of lesson kt-02: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/kt-02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your cheese dairy in the hills, with an order desk at the front and a scale in the back room.
  The people      Olive, who reads the orders, and Stan, who cuts the cheese. Jerry comes in through the side door.
  The stake       a school orders five hundred slices for a hike, and gets five hundred grams.
  The search      who reads the unit? Stan cannot: his scale shows only a number.
  The first fix   a box with a label around each cheese. It is safe, and the shelf is full too early.
  The turn        Olive reads the unit at the desk, and then only the number goes to the back room. No box.
  The return      the school orders again, Olive reads the unit, and each child gets a slice. Which two numbers can change places in your code?

What each object is in code: Olive is the compiler, the unit is a value class, Stan and his scale are the JVM, a box is an object on the heap,
the shelf for all things is a type parameter, an interface or a list, Jerry is Java, and the side door is `@JvmName`.
Each number in the text below is a number of the lesson text.

How code is said: JVM is "JVM", `Long` is "long", `@JvmName` is "JVM name", `init` is "init".

Olive is at the left, Stan and the scale are in the middle. The shelf or the door of a chapter is at the upper right. In chapters 4 and 5, Jerry stands in front of the door.
"""

# "req" is an order on its way, "kill" is a wrong order, "heavy" is a cheese in its box, "ping" is a word

OLIVE = {"sign": "orders", "shirt": "orange", "skin": "deep", "hair": "#2a211b"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric cheese dairy. A woman sits at the order desk, and a man cuts a cheese next to a scale in the middle. "
           "School children wait in front. A shelf or a side door stands at the right side.",
    "legend": [["an order", "req"], ["a wrong order", "kill"], ["a cheese in a box", "heavy"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "olive": {"kind": "ServiceDesk", "at": [-13, 0], "phone": [-8, 0], "name": "Olive", "opts": OLIVE},
        "stan": {"kind": "CheeseTable", "at": [0, 0], "phone": [0, 0], "name": "Stan", "opts": {"shirt": "blue", "skin": "light", "hair": "#8d8d93", "value": "0", "cheese": 3}},
        "kids": {"kind": "Crowd", "at": [0, -13], "phone": [0, -9], "name": "School class", "opts": {"people": 6, "from": 2}},
        "shelf": {"kind": "CheeseShelf", "at": [0, 13], "phone": [0, 9], "name": "Shelf", "tag": "over", "opts": {"items": ["c", "c", "c", "c", "c", "c"], "sign": "cheese"}},
        "front": {"kind": "FrontDoor", "at": [0, 10], "phone": [0, 6], "name": "Front door", "tag": "over"},
        "side": {"kind": "FrontDoor", "at": [0, 10], "phone": [0, 6], "name": "Side door", "tag": "over", "opts": {"open": True}},
        "jerry": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Jerry", "opts": {"shirt": "green", "skin": "mid", "hair": "#5b4634", "face": "left", "hold": "book"}},
        "jed": {"kind": "Person", "at": [5, 10], "phone": [4, 6], "name": "Jerry", "opts": {"shirt": "green", "skin": "mid", "hair": "#5b4634", "face": "left", "hold": "book"}},
    },
    "links": {
        "os": ["olive", "stan"],
        "sk": ["stan", "kids"],
        "sh": ["stan", "shelf"],
        "jf": ["jed", "front"],
        "jd": ["jed", "side"],
        "ds": ["side", "stan"],
    },
    "steps": [
        {   # chapter 1, part 1: a value class
            "part": 0,
            "title": "Stan sees 500 and cuts 500 grams, but the order was slices",
            "chips": ["`value class Grams`", "The compiler checks the unit", "Two numbers change places"],
            "callout": ["next", "Rule", "Give each kind of number its own value class."],
            "show": ["stan", "kids", "shelf"],
            "beats": [
                {"say": "A school class orders five hundred slices of cheese for a hike. But the order slip shows only a number.",
                 "mark": ["kids"]},
                {"say": "Stan reads it, and he cuts five hundred grams. The children get a cheese for a mouse.",
                 "mark": ["stan"], "set": {"stan": {"value": "500", "cheese": 1}}, "move": [["sk", "kill", 3400]],
                 "notes": [["left", "two Long values: the mistake compiles", "danger"]]},
                {"say": "So Olive sits at the order desk now. She reads the unit, and only then the number goes to Stan.",
                 "mark": ["olive"], "add": ["olive"], "move": [["os", "req", 3600]],
                 "notes": [["right", "Grams: the wrong unit does not compile", "mint"]]},
                {"say": "In the code, Olive is the compiler, and the unit is a value class. Stan is the JVM, and he sees a plain number.",
                 "mark": ["olive", "stan"]},
                {"say": "What does the unit cost?", "mark": ["stan"]},
            ],
        },
        {   # chapter 2, part 2: the memory
            "part": 1,
            "title": "A box around each cheese fills the shelf",
            "chips": ["`Grams`, `Grams?`, `GramsBox`", "A wrapper is a second object", "A question mark costs memory"],
            "show": ["olive", "stan", "kids", "shelf"],
            "beats": [
                {"say": "Before Olive, you had a different idea: each cheese in its own box, with the unit on the box.",
                 "mark": ["shelf"], "set": {"shelf": {"items": ["b", "b", "b", "b", "b", "b"]}}, "move": [["sh", "heavy", 2000]]},
                {"say": "The shelf was full too early. In the code, the box is an ordinary class: a second object for each number.",
                 "mark": ["shelf"], "notes": [["left", "GramsBox: 40 bytes for each parcel", "danger"]]},
                {"say": "With Olive, the cheese lies loose on the shelf. The unit needs no place at all.",
                 "mark": ["olive"], "set": {"shelf": {"items": ["c", "c", "c", "c", "c", "c"]}}, "notes": [["right", "Grams: 24 bytes, the same as Long", "mint"]]},
                {"say": "One small sign brings the box back: a question mark after the type.",
                 "mark": ["shelf"], "set": {"shelf": {"items": ["b", "b", "b", "b", "b", ""]}}, "notes": [["left", "Grams?: 40 bytes", "danger"]]},
                {"say": "Because a number cannot say: nothing here. Where else does the box come back?",
                 "mark": ["shelf"]},
            ],
        },
        {   # chapter 3, part 3: boxing
            "part": 2,
            "title": "On the shelf for all things, the number goes into a box",
            "chips": ["`List<Sheets>`, `T`, `Any`", "The place decides: box or not", "An object for each element"],
            "show": ["olive", "stan", "kids", "shelf"],
            "set": {"stan": {"value": "1999"}, "shelf": {"items": ["", "", "", "", "", ""], "sign": "all", "name": "Shelf for all"}},
            "beats": [
                {"say": "It comes back on the shelf in your yard, where cheese, honey and eggs stand together.",
                 "mark": ["shelf"], "set": {"shelf": {"items": ["", "b", "", "", "", "b"]}}},
                {"say": "A number alone says nothing there. So each cheese goes into a box with its unit.",
                 "mark": ["stan"], "move": [["sh", "heavy", 1800], ["sh", "heavy", 3200]], "set": {"shelf": {"items": ["b", "b", "", "b", "", "b"]}}},
                {"say": "In the code, such a shelf is a type parameter, an interface, or a list. There, the compiler makes an object.",
                 "mark": ["shelf"], "notes": [["left", "a property: a plain long", "mint"], ["right", "a list: one object for each element", "danger"]]},
                {"say": "Two boxes with the same weight are not the same box. So compare the weights, and never the boxes.",
                 "mark": ["shelf"]},
                {"say": "Then Jerry comes to the dairy, and he cannot get in.", "mark": ["jerry"], "add": ["jerry"]},
            ],
        },
        {   # chapter 4, part 4: name mangling
            "part": 3,
            "title": "The name on the bell has a sign that Jerry cannot type",
            "chips": ["`describe-vsk73mk(String)`", "A hyphen keeps Java out", "A call that finds no function"],
            "show": ["olive", "stan", "kids", "front", "jed"],
            "beats": [
                {"say": "He must type the name on the bell of the front door. But the name has a strange sign in it.",
                 "mark": ["jed"], "move": [["jf", "ping", 3000]]},
                {"say": "Jerry does not have that sign on his keys. He leaves it out, and no bell rings.",
                 "mark": ["front"], "move": [["jf", "kill", 3400]], "notes": [["left", "Java: cannot find symbol", "danger"]]},
                {"say": "In the code, Jerry is Java. The compiler writes a hyphen into the name, and a Java name cannot have one.",
                 "mark": ["jed"], "notes": [["right", "the hyphen keeps two functions apart", "plain"]]},
                {"say": "This is on purpose. For the JVM, the unit is gone, and two functions with one name would look the same.".replace("would look", "look"),
                 "mark": ["front"]},
                {"say": "But Jerry must come in.", "mark": ["jed"]},
            ],
        },
        {   # chapter 5, part 5: a door for Java
            "part": 4,
            "title": "Through the side door, minus five grams reach the scale",
            "chips": ["`@JvmName(\"shipFromJava\")`", "The call goes around init", "A value that cannot exist"],
            "show": ["olive", "stan", "kids", "side", "jed"],
            "beats": [
                {"say": "You give him a side door, with an easy name. It goes directly to Stan, and not past Olive.",
                 "mark": ["side"], "move": [["jd", "req", 1400]]},
                {"say": "One morning, Jerry brings a slip: minus five grams. Stan looks at his scale, and then at Jerry.",
                 "mark": ["stan"], "set": {"stan": {"value": "-5", "cheese": 0}}, "move": [["jd", "kill", 700], ["ds", "kill", 2000]],
                 "notes": [["left", "with @JvmName: -5 g goes through", "danger"]]},
                {"say": "In the code, `@JvmName` gives Java a plain name, and Java gives a plain number. The check in `init` does not run.",
                 "voice": "In the code, JVM name gives Java a plain name, and Java gives a plain number. The check in init does not run.",
                 "mark": ["side"]},
                {"say": "So you put a second check behind this door: the function builds the value again. Now the slip goes back to Jerry.",
                 "mark": ["side"], "set": {"stan": {"value": "0"}}, "move": [["jd", "kill", 4200, "back"]],
                 "notes": [["right", "Grams(weight.value): negative weight", "mint"]]},
                {"say": "Then Olive wants more on her slip.", "mark": ["olive"]},
            ],
        },
        {   # chapter 6, part 6: one value only, and the return
            "part": 5,
            "title": "A scale shows one number, so a value class has one value",
            "chips": ["`value class` with one `val`", "Two values need an object", "Java and reflection"],
            "show": ["olive", "stan", "kids", "shelf"],
            "beats": [
                {"say": "She wants the weight and the age of the cheese, both in one unit. But the scale of Stan shows one number, and not two.",
                 "mark": ["stan"], "set": {"stan": {"value": "? ?"}}},
                {"say": "In the code, a value class has exactly one value. For two parts, take a data class, and pay for the object.",
                 "mark": ["olive"], "set": {"stan": {"value": "0"}}, "notes": [["left", "two values: it does not compile", "danger"]]},
                {"say": "Then the school orders again. Olive asks for the unit, before Stan takes his knife.",
                 "mark": ["olive"], "move": [["os", "req", 4600]], "set": {"stan": {"cheese": 3}}},
                {"say": "Each child gets a slice.", "mark": ["kids"], "move": [["sk", "req", 300], ["sk", "req", 1100]],
                 "notes": [["right", "the unit is checked, and the number is plain", "mint"]]},
                {"say": "In your code, which function takes two numbers of the same type? There, they can change places.", "mark": ["stan"]},
            ],
        },
    ],
}
