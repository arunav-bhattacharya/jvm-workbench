"""The stage of lesson kt-06: one story in six chapters, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/kt-06.py reads STAGE and writes it as the key "stage" of the record.

The story, in seven lines:
  The place       your suitcase factory, where cases go along a line of machines, with paper notes on them.
  The people      Gilbert, who runs the line, and Thelma, who sews a pocket into each case at the end.
  The stake       a hotel waits for cases with a pocket, and Thelma has only locked ones.
  The search      the note "leave open" is on each case. Why does the machine lock them? Nobody told it which note counts.
  The first fix   open the cases by hand. One case stays locked, and nobody sees it.
  The turn        the name of the note goes on the machine, with its full name.
  The return      the hotel gets its cases, with pocket and list. Which note in your code has no machine?

What each object is in code: a case is a class file, a note is an annotation, the machine is a compiler plugin, the sign on the machine is the line
in the build file, Thelma is a library that makes a subclass, the form in a case is an object from the no-arg constructor, and the list in the lid
is the JSON text.
Each number in the text below is a number of the lesson text.

How code is said: KSP is "K S P", `all-open` is "all open".

The machine is in the middle. Gilbert is at the upper left, a case at the lower left, Thelma at the upper right, and her case at the lower right.
"""

# "req" is a case on the line, "kill" is a case that fails, "ping" is a word, "mine" is a new file

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric suitcase factory. A machine with a sign and a lamp stands in the middle. A suitcase with a paper note comes from the left, "
           "and a finished one is at the right. A man runs the line, and a woman sews at a table.",
    "legend": [["a case on the line", "req"], ["a case that fails", "kill"], ["a new paper", "mine"]],
    "view": {"wide": [-350, -206, 700, 424], "phone": [-170, -220, 340, 442]},
    "slots": {
        "left": {"wide": [-196, -186], "phone": [0, -202]},
        "right": {"wide": [196, -186], "phone": [0, -171]},
    },
    "things": {
        "gilbert": {"kind": "Visitor", "at": [0, 13], "phone": [0, 8], "name": "Gilbert", "tag": "over", "opts": {"shirt": "green", "skin": "light", "hair": "#8d8d93", "cap": "#e0762f", "face": "left"}},
        "case": {"kind": "Suitcase", "at": [-13, 0], "phone": [-8, 0], "name": "Case", "opts": {"note": "open"}},
        "machine": {"kind": "CaseMachine", "at": [0, 0], "phone": [0, 0], "name": "Machine", "opts": {"sign": ""}},
        "done": {"kind": "Suitcase", "at": [13, 0], "phone": [8, 0], "name": "Finished case", "opts": {"note": "open"}},
        "thelma": {"kind": "Person", "at": [0, -13], "phone": [0, -9], "name": "Thelma", "opts": {"shirt": "purple", "skin": "deep", "hair": "#2a211b", "bun": True, "face": "right"}},
        "hotel": {"kind": "Hotel", "at": [0, 13], "phone": [0, 8], "name": "Hotel", "tag": "over"},
        "paper": {"kind": "LetterTray", "at": [0, 13], "phone": [0, 8], "name": "New papers", "tag": "over"},
    },
    "links": {
        "cm": ["case", "machine"],
        "md": ["machine", "done"],
        "gm": ["gilbert", "machine"],
        "mp": ["machine", "paper"],
        "hm": ["hotel", "machine"],
    },
    "steps": [
        {   # chapter 1, part 1: an annotation is only a note
            "part": 0,
            "title": "The note says open, and the machine locks the case",
            "chips": ["`allOpen { annotation(...) }`", "The plugin removes final", "A note with no machine"],
            "callout": ["next", "Rule", "An annotation does nothing alone. The build file must have the plugin and the full name of the annotation."],
            "show": ["gilbert", "case", "machine", "thelma"],
            "beats": [
                {"say": "Thelma sews a secret pocket into each case that leaves your factory. But your machine locks each case, so you put a note on it: open.",
                 "mark": ["thelma"], "move": [["cm", "req", 5200]]},
                {"say": "The case comes out, and it is locked. The note is still on it.",
                 "mark": ["done"], "add": ["done"], "set": {"done": {"locked": True}, "machine": {"off": True}}, "move": [["md", "kill", 200]],
                 "notes": [["left", "This type is final", "danger"]]},
                {"say": "Gilbert knows why. The machine does not know which note counts, and he writes it on the sign.",
                 "mark": ["gilbert"], "set": {"machine": {"sign": "open", "off": False, "on": True}}, "move": [["gm", "ping", 3400]]},
                {"say": "In the code, the machine is the plugin all-open, and the sign is a line in the build file. Now `final` is gone.",
                 "voice": "In the code, the machine is the plugin all open, and the sign is a line in the build file. Now the word final is gone.",
                 "mark": ["machine"], "set": {"done": {"locked": False, "pocket": True}}, "notes": [["right", "public class PrintQueue: a proxy can work", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: the full name of the note
            "part": 1,
            "title": "A note from a different factory looks the same",
            "chips": ["`@OpenForProxies`, full name", "Superclass and note count too", "The same short name"],
            "show": ["gilbert", "case", "machine", "thelma", "done"],
            "set": {"machine": {"sign": "open", "on": True}},
            "beats": [
                {"say": "Then one case is locked again. It has the note, and the word on it is correct.",
                 "mark": ["done"], "set": {"done": {"locked": True}}},
                {"say": "Gilbert takes his glasses, and reads the small line below. The note comes from a different factory.",
                 "mark": ["gilbert"], "notes": [["left", "BackDesk: final class", "danger"]]},
                {"say": "In the code, the plugin compares the full name, with the package. A note on the superclass counts too.",
                 "mark": ["machine"], "notes": [["right", "FrontDesk, NightDesk, PackingDesk: open", "mint"]]},
                {"say": "Some plugins come with a list of notes. The list can be older than your framework.",
                 "mark": ["machine"]},
                {"say": "So look at the case, and not at the note. The next customer wants an empty one.",
                 "mark": ["done"]},
            ],
        },
        {   # chapter 3, part 3: no-arg
            "part": 2,
            "title": "A case with an empty form, and nobody filled it",
            "chips": ["`noArg { annotation(...) }`", "An empty constructor", "null in a type String"],
            "show": ["gilbert", "case", "machine", "thelma", "done"],
            "set": {"case": {"note": "form"}, "machine": {"sign": "form", "on": True}, "done": {"note": "form", "open": True, "form": True}},
            "beats": [
                {"say": "It is a moving company. They want the case first, and they fill it later, one thing after the other.",
                 "mark": ["case"], "move": [["cm", "req", 2600]]},
                {"say": "So a second machine puts in an empty form. It has no value, also where your catalogue promises one.",
                 "mark": ["done"], "move": [["md", "req", 600]], "notes": [["left", "status: String = \"NEW\", and it is null", "danger"]]},
                {"say": "Thelma reaches for the name on the form. Her hand comes back empty.", "mark": ["thelma"]},
                {"say": "In the code, the plugin no-arg writes a constructor, and it sets no field.",
                 "voice": "In the code, the plugin no arg writes a constructor, and it sets no field.", "mark": ["machine"]},
                {"say": "If a field can stay empty, write `String?`. And what is in a full case?",
                 "voice": "If a field can stay empty, write a question mark after the type. And what is in a full case?",
                 "mark": ["done"], "notes": [["right", "invokeInitializers = true: not null", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: a serializer
            "part": 3,
            "title": "The third machine writes a list into the lid",
            "chips": ["`@Serializable`", "The plugin writes a second class", "The build is green, the run fails"],
            "show": ["gilbert", "case", "machine", "thelma", "done"],
            "set": {"case": {"note": "list"}, "machine": {"sign": "list", "on": True}, "done": {"note": "list", "open": True, "shirt": True}},
            "beats": [
                {"say": "In a ship, nobody opens it. So the third machine puts a list of all things into the lid.",
                 "mark": ["done"], "set": {"done": {"list": True}}, "move": [["md", "mine", 3800]]},
                {"say": "It does not search in the case. It knows each place, because it saw the plan.",
                 "mark": ["machine"]},
                {"say": "In the code, the plugin writes a class that makes text from your object, and an object from text.",
                 "mark": ["machine"], "notes": [["right", "a new class: Queued$$serializer", "mint"]]},
                {"say": "Forget the note, and the factory is still happy. Only the ship complains, some days later.",
                 "mark": ["case"], "notes": [["left", "at run time: serializer is not found", "danger"]]},
                {"say": "So test one round: pack it, read the list, compare. And do you read that list in ten years?", "mark": ["done"]},
            ],
        },
        {   # chapter 5, part 5: names in the text
            "part": 4,
            "title": "The list is still there when the machine has a new name",
            "chips": ["`@SerialName(\"queued\")`", "A fixed name in the text", "An old reader, a new key"],
            "show": ["gilbert", "case", "machine", "thelma", "done"],
            "set": {"case": {"note": "list"}, "machine": {"sign": "list", "on": True}, "done": {"note": "list", "open": True, "shirt": True, "list": True}},
            "beats": [
                {"say": "Perhaps you do. Old lists lie in many houses, and your factory changes its words each spring.",
                 "mark": ["gilbert"]},
                {"say": "So each kind of case gets one fixed word for the list. The machine can have any name.",
                 "mark": ["done"], "notes": [["right", "\"type\":\"queued\", and not the class name", "mint"]]},
                {"say": "Then the new list has one more line, and an old reader drops it on the floor.",
                 "mark": ["thelma"], "notes": [["left", "Encountered an unknown key 'tray'", "danger"]]},
                {"say": "In the code, let the reader ignore unknown keys. Give each new property a default, and old lists still work.",
                 "mark": ["machine"]},
                {"say": "Machines that change a case are one kind. A different kind never touches it.", "mark": ["gilbert"]},
            ],
        },
        {   # chapter 6, part 6: KSP and kapt, and the return
            "part": 5,
            "title": "One helper never touches the case: it writes a new paper",
            "chips": ["`ksp(...)` or `kapt(...)`", "It writes a new source file", "Your source does not show it"],
            "show": ["case", "machine", "thelma", "done", "paper"],
            "set": {"case": {"note": "copy"}, "machine": {"sign": "read", "on": True}, "done": {"note": "copy"}},
            "beats": [
                {"say": "It reads the notes, and it writes a new paper.",
                 "mark": ["paper"], "move": [["cm", "ping", 300], ["mp", "mine", 2600]]},
                {"say": "In the code, this is KSP. An older tool, kapt, does the same, but first it writes a Java outline of each Kotlin class.",
                 "voice": "In the code, this is K S P. An older tool, K apt, does the same, but first it writes a Java outline of each Kotlin class.",
                 "mark": ["paper"], "notes": [["left", "kapt: the stubs cost build time", "plain"]]},
                {"say": "So take a plugin to change a class, and take KSP for a new file.",
                 "voice": "So take a plugin to change a class, and take K S P for a new file.", "mark": ["machine"], "notes": [["right", "a plugin: the class file. KSP: new files", "mint"]]},
                {"say": "Then the hotel gets its cases. Thelma's pocket is in each one, and no guest finds it.",
                 "mark": ["hotel", "done"], "remove": ["paper"], "add": ["hotel"], "set": {"done": {"note": "open", "pocket": True}}, "move": [["hm", "req", 700, "back"]]},
                {"say": "In your code, take one annotation. Which line in the build file reads it?", "mark": ["case"]},
            ],
        },
    ],
}
