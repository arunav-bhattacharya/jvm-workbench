"""The stage of lesson cls-02: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cls-02.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your puppet theatre, behind the stage, with a small desk and a thick book of codes.
  The people      Gwen, who reads the codes at the desk, and Sid, who moves the puppets.
  The stake       the moon comes up in full daylight, and the children laugh at the sad scene. The next show is at five.
  The search      who tells the moon to come up so early? The script does not say it.
  The first fix   you read the script again, and it is correct. It is the wrong book.
  The turn        the book of codes shows each step, also the ones that nobody wrote in the script. One value was missing, and a second page filled it in.
  The return      at five, the moon comes up at night. Which line of your own code surprised you, and did you read its bytecode?

What each object is in code: the script is your source, the book of codes is the class file, Gwen is the JVM, the cards on her desk are
the operand stack, the hooks are the local variable slots, the list is the constant pool, and Sid is a method that the code calls.
Each number in the text below is a number of the lesson text.

Gwen is in the middle, between the stage and Sid. The book of codes is at the upper right, and the clue of the chapter is in front.
"""

# "req" is a code that Gwen reads, "back" is a card, "write" is a call for a puppet, "kill" is a thing that goes wrong

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric room behind a puppet theatre. A woman sits at a small desk with a pile of cards. A red puppet stage, an open book and a man with a puppet on strings are around her.",
    "legend": [["a code from the book", "req"], ["a card", "back"], ["a call for a puppet", "write"], ["a thing that goes wrong", "kill"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-190, -186], "phone": [0, -202]},
        "right": {"wide": [190, -186], "phone": [0, -171]},
        "low": {"wide": [0, 196], "phone": [0, 206]},
    },
    "things": {
        "stage": {"kind": "PuppetStage", "at": [-13, 0], "phone": [-8, 0], "name": "Puppet stage", "tag": "over", "opts": {"sun": True, "dragon": True}},
        "gwen": {"kind": "CueDesk", "at": [0, 0], "phone": [0, 0], "name": "Gwen", "opts": {"cards": 1, "shirt": "yellow", "skin": "light", "hair": "#8a4b2a", "bun": True, "face": "left"}},
        "sid": {"kind": "PuppetMan", "at": [13, 0], "phone": [8, 0], "name": "Sid", "opts": {"puppet": "moon", "shirt": "green", "skin": "deep", "hair": "#2a211b", "face": "left"}},
        "book": {"kind": "RecipeBook", "at": [0, 13], "phone": [0, 8], "name": "Book of codes", "tag": "over"},
        "script": {"kind": "Docs", "at": [0, -13], "phone": [0, -8], "name": "Script"},
        "list": {"kind": "NameList", "at": [0, -13], "phone": [0, -8], "name": "List at the back", "opts": {"lines": 6}},
        "letters": {"kind": "RuleCard", "at": [0, -13], "phone": [0, -8], "name": "Letters", "opts": {"word": "(JI)J", "tone": "blue", "lines": 2}},
        "box": {"kind": "BigBox", "at": [1, -12], "phone": [1, -8], "name": "Helper's box", "opts": {"label": 0}},
        "page": {"kind": "Form", "at": [0, -13], "phone": [0, -8], "name": "Second page", "opts": {"rows": [{}, {}]}},
    },
    "links": {
        "gs": ["gwen", "stage"],
        "bg": ["book", "gwen"],
        "gd": ["gwen", "sid"],
        "sg": ["script", "gwen", {"variant": "dashed"}],
        "lg": ["list", "gwen"],
        "tg": ["letters", "gwen"],
        "xg": ["box", "gwen"],
        "pg": ["page", "gwen"],
    },
    "steps": [
        {   # chapter 1, part 1: javap prints the bytecode. The stake
            "part": 0,
            "title": "The moon comes up in daylight, and the script does not say why",
            "chips": ["`stepMillis * steps / 1_000`", "`javap -c -p` on the class file", "The source does not explain it"],
            "show": ["stage", "gwen", "sid", "book", "script"],
            "beats": [
                {"say": "In your puppet theatre, the dragon cries in the sun. Then the moon comes up, and the children laugh.",
                 "mark": ["stage"], "set": {"stage": {"moon": 1}}, "move": [["gd", "write", 900]]},
                {"say": "You read the script again, and it is correct. But nobody works from the script.",
                 "mark": ["script"]},
                {"say": "Gwen works from a book of codes, one short code for each small step. A helper wrote it from the script.",
                 "mark": ["gwen"], "move": [["bg", "req", 1200], ["bg", "req", 2600]]},
                {"say": "In your code, the script is the source, and the book is the bytecode. One line became seven instructions.",
                 "mark": ["book"],
                 "notes": [["left", "seconds(): 1 line, 7 instructions", "plain"]]},
                {"say": "The next show is at five. So you open the book.",
                 "mark": ["book"]},
            ],
        },
        {   # chapter 2, part 2: each instruction works on the operand stack
            "part": 1,
            "title": "Gwen works with a pile of cards, and never with a name",
            "chips": ["`lload_0`, `i2l`, `lmul`", "Take from the pile, put back", "`i` is int, and `l` is long"],
            "show": ["stage", "gwen", "sid", "book"],
            "beats": [
                {"say": "First you check the length of the sunset. Each code tells Gwen one thing, and she does it with a pile of cards.",
                 "mark": ["gwen"], "move": [["bg", "req", 900]]},
                {"say": "She takes a number from a hook, and puts it on the pile. Then a second one.",
                 "mark": ["gwen"], "set": {"gwen": {"cards": 2}},
                 "notes": [["left", "pile: 32, 12,500", "sand"]]},
                {"say": "The next code says: multiply. She takes two cards, and puts one back.",
                 "mark": ["gwen"], "set": {"gwen": {"cards": 1}}, "move": [["bg", "req", 700]]},
                {"say": "In the code, the pile is the operand stack, and the hooks are the local variable slots.",
                 "mark": ["gwen"]},
                {"say": "The sunset is correct to the second. So who calls the moon?",
                 "mark": ["book"], "set": {"gwen": {"cards": 0}},
                 "notes": [["right", "seconds(32, 12_500) = 400", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: the constant pool has the names behind the numbers
            "part": 2,
            "title": "The code says call fifteen, and a list tells who that is",
            "chips": ["`invokestatic #15`", "One table for all names", "`javap -v` prints the table"],
            "show": ["stage", "gwen", "sid", "book", "list"],
            "beats": [
                {"say": "You find the place in the book. It says: call number 15.",
                 "voice": "You find the place in the book. It says: call number fifteen.",
                 "mark": ["book"], "move": [["bg", "req", 1800]]},
                {"say": "Gwen turns to the list at the back. Entry 15 does not have a name too, it only points to more entries.",
                 "voice": "Gwen turns to the list at the back. That entry has no name too, it only points to more entries.",
                 "mark": ["list"], "move": [["lg", "req", 900, "back"], ["lg", "req", 2600]]},
                {"say": "She follows them with her finger, and at the end there are three short texts.",
                 "mark": ["list"],
                 "notes": [["left", "#15: the class, the name, the types", "sand"]]},
                {"say": "In the code, the list is the constant pool. It holds each name and each text one time.",
                 "mark": ["list"],
                 "notes": [["right", "#15 = Methodref #16.#17", "plain"]]},
                {"say": "The first text says moon, and the second says rise. The third one looks like a bad joke.",
                 "mark": ["list"]},
            ],
        },
        {   # chapter 4, part 4: method descriptors
            "part": 3,
            "title": "Three letters tell what goes in, and what comes out",
            "chips": ["`(JI)J`", "Types only, no names", "Two methods with one descriptor"],
            "callout": ["next", "Rule", "Follow the numbers in the bytecode, and you find the names and the types."],
            "show": ["stage", "gwen", "sid", "book", "letters"],
            "beats": [
                {"say": "It has a few letters and two brackets. Sid thinks that it is a spelling mistake.",
                 "mark": ["sid"]},
                {"say": "Read it from the left. The brackets hold what the moon needs, and then comes what it gives back.",
                 "mark": ["letters"], "move": [["tg", "req", 2200]]},
                {"say": "In the code, this is a descriptor. J is a long, because L already starts the name of a class.",
                 "mark": ["letters"],
                 "notes": [["left", "(JI)J: long and int in, long out", "sand"]]},
                {"say": "It has no names. You know that the moon needs a number, but not which one.",
                 "mark": ["gwen"],
                 "notes": [["right", "(Ljava/lang/String;J): a text and a long", "plain"]]},
                {"say": "The number must come from somewhere. But the box of the moon is empty.",
                 "mark": ["sid"]},
            ],
        },
        {   # chapter 5, part 5: what Kotlin wrote for you: getters and the Companion
            "part": 4,
            "title": "The helper put the number into a second box",
            "chips": ["`Actor.Companion`", "One source, two classes", "`javap -p` shows the members"],
            "show": ["stage", "gwen", "sid", "book", "box"],
            "beats": [
                {"say": "The helper who wrote the book likes order. He made a second box, and wrote a label: companion.",
                 "mark": ["box"]},
                {"say": "The number lies in there, and not with the moon. Nobody told you that.",
                 "mark": ["box"], "move": [["xg", "back", 900]]},
                {"say": "In the code, your Kotlin class with a companion object becomes two classes. Java finds the getter in the second one.",
                 "mark": ["box"],
                 "notes": [["left", "class Actor and class Actor$Companion", "sand"]]},
                {"say": "So look at what the compiler wrote, before you call a Kotlin class from Java.",
                 "mark": ["book"],
                 "notes": [["right", "Actor.Companion.guest(\"bo\")", "mint"]]},
                {"say": "The number is the hour of the moon. But it is the usual hour, and tonight has a special one.",
                 "mark": ["gwen"]},
            ],
        },
        {   # chapter 6, part 6: default arguments and the mask. The return
            "part": 5,
            "title": "Nobody gave the hour, so a second page filled in the usual one",
            "chips": ["`greet$default`", "A mask of the missing arguments", "`@JvmOverloads` for Java"],
            "show": ["stage", "gwen", "sid", "book", "page"],
            "beats": [
                {"say": "The book calls a second page, with a small number on it. The number says what is missing.",
                 "mark": ["page"], "move": [["pg", "req", 700]]},
                {"say": "The script did not give the hour. So the page took the usual one, and the moon came too early.",
                 "mark": ["page"], "set": {"page": {"rows": [{"mark": "ok"}, {"mark": "bad"}]}},
                 "notes": [["left", "greet(\"Bo\"): mask 2", "sand"]]},
                {"say": "In the code, each default argument has one bit in that mask. Nobody sees it in the source.",
                 "mark": ["book"],
                 "notes": [["right", "mask 10: Hello Bo!", "mint"]]},
                {"say": "You write the hour into the script. At five, the dragon cries in the dark, the moon comes up, and nobody laughs.",
                 "mark": ["stage"], "set": {"stage": {"sun": False, "moon": 2}, "page": {"rows": [{"mark": "ok"}, {"mark": "ok"}]}}, "move": [["gd", "write", 1900]]},
                {"say": "Which line of your code surprised you? Did you read its bytecode?",
                 "mark": ["gwen"]},
            ],
        },
    ],
}
