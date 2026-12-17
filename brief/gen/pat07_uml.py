"""UML class diagrams of lesson pat-07 (brief/gen/flat.py), for the lesson page (brief/gen/pat07.py) and for the "In the code"
beats of its lesson diagram (brief/gen/pat07_stage.py). wide: the wide drawing; else the phone drawing."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from flat import uml

# UML class diagrams of the two patterns (brief/gen/flat.py): the roles, before the figure of the part. A phone drawing has
# the same classes, stacked, with short rows.
def strategy(wide, w=None, h=None, mark=("str",)):
    rows = (["comparingLong(priceCents)"], ["comparingLong(minutes)"]) if wide else (["by priceCents"], ["by minutes"])
    at = ({"ctx": (120, 60), "str": (470, 60), "c1": (300, 240), "c2": (570, 240)} if wide
          else {"ctx": (170, 50), "str": (170, 175), "c1": (85, 290), "c2": (255, 290)})
    return uml([
        {"id": "ctx", "name": "Stream<Quote>", "st": "context", "x": at["ctx"][0], "y": at["ctx"][1], "methods": ["sorted(order)"]},
        {"id": "str", "name": "Comparator<Quote>", "st": "interface", "x": at["str"][0], "y": at["str"][1], "methods": ["compare(a, b): int"]},
        {"id": "c1", "name": "cheapest", "st": "lambda", "x": at["c1"][0], "y": at["c1"][1], "methods": rows[0]},
        {"id": "c2", "name": "fastest", "st": "lambda", "x": at["c2"][0], "y": at["c2"][1], "methods": rows[1]}],
        [{"id": "ask", "from": "ctx", "to": "str", "kind": "uses", "label": "asks one question" if wide else "asks"},
         {"id": "i1", "from": "c1", "to": "str", "kind": "implements"},
         {"id": "i2", "from": "c2", "to": "str", "kind": "implements"}],
        label="UML class diagram of Strategy: sorted() uses the interface Comparator; the lambdas cheapest and fastest implement it.",
        w=w or (700 if wide else 340), h=h or (310 if wide else 345), mark=mark)

def template(wide, w=None, h=None, mark=("base.execute",)):
    if wide:
        cl = [{"id": "base", "name": "CourierCall<T>", "st": "abstract", "x": 190, "y": 80,
               "methods": ["+ execute(): T   {final}", "# name(): String", "# doCall(): T"]},
              {"id": "book", "name": "Book", "x": 105, "y": 260, "methods": ["name() = \"book\"", "doCall() = \"PP-1250\""]},
              {"id": "cancel", "name": "Cancel", "x": 320, "y": 260, "methods": ["name() = \"cancel\"", "doCall(): throws"]},
              {"id": "al", "name": "AbstractList<E>", "st": "abstract", "x": 585, "y": 80, "methods": ["indexOf(o)", "reversed()", "# get(i), size()"]},
              {"id": "list", "name": "Couriers", "x": 585, "y": 260, "methods": ["get(i)", "size()"]}]
        ln = [{"id": "e1", "from": "book", "to": "base", "kind": "extends"}, {"id": "e2", "from": "cancel", "to": "base", "kind": "extends"},
              {"id": "e3", "from": "list", "to": "al", "kind": "extends"}]
    else:
        cl = [{"id": "base", "name": "CourierCall<T>", "st": "abstract", "x": 170, "y": 75,
               "methods": ["+ execute(): T   {final}", "# name(): String", "# doCall(): T"]},
              {"id": "book", "name": "Book", "x": 85, "y": 250, "methods": ["doCall()"]},
              {"id": "cancel", "name": "Cancel", "x": 255, "y": 250, "methods": ["doCall()"]}]
        ln = [{"id": "e1", "from": "book", "to": "base", "kind": "extends"}, {"id": "e2", "from": "cancel", "to": "base", "kind": "extends"}]
    return uml(cl, ln, label="UML class diagram of Template Method: the abstract class CourierCall has the final method execute and two hooks; Book and Cancel extend it. Couriers extends AbstractList the same way.",
               w=w or (700 if wide else 340), h=h or (320 if wide else 300), mark=mark)
