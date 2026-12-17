"""UML class diagrams of lesson pat-03 (brief/gen/flat.py), for the lesson page (brief/gen/pat03.py), the "In the code"
beats of its lesson diagram (brief/gen/pat03_stage.py) and the UML steps of its story (brief/gen/pat03_story.py).
wide: the wide drawing (700 wide); else the phone drawing (340 wide, the same classes, stacked, short rows)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from flat import uml


# Builder of RecordBuilderDemo: main collects the values in DeliveryRequest.Builder, and build() makes the record, whose
# compact constructor has the checks.
def builder(wide, w=None, h=None, mark=("builder",)):
    if wide:
        cl = [{"id": "client", "name": "main()", "st": "client", "x": 140, "y": 130, "methods": ["builder(address)"]},
              {"id": "builder", "name": "DeliveryRequest.Builder", "st": "builder", "x": 450, "y": 130,
               "fields": ["- speed = \"STANDARD\"", "- notes: Map", "- retries = 0"],
               "methods": ["+ speed(s): Builder", "+ note(k, v): Builder", "+ retries(n): Builder", "+ build(): DeliveryRequest"]},
              {"id": "product", "name": "DeliveryRequest", "st": "record", "x": 450, "y": 335,
               "methods": ["DeliveryRequest { checks }", "withWindow(w): DeliveryRequest"]}]
    else:
        cl = [{"id": "client", "name": "main()", "st": "client", "x": 170, "y": 30},
              {"id": "builder", "name": "Builder", "st": "builder", "x": 170, "y": 165,
               "methods": ["speed(s)", "note(k, v)", "build()"]},
              {"id": "product", "name": "DeliveryRequest", "st": "record", "x": 170, "y": 340,
               "methods": ["DeliveryRequest { checks }", "withWindow(w)"]}]
    return uml(cl, [{"id": "use", "from": "client", "to": "builder", "kind": "uses", "label": "collect"},
                    {"id": "build", "from": "builder", "to": "product", "kind": "depends", "label": "build()"}],
               label="UML class diagram of Builder: main uses DeliveryRequest.Builder, which collects the values; build() makes the record DeliveryRequest, which has the checks.",
               w=w or (700 if wide else 340), h=h or (400 if wide else 410), mark=mark)


# Prototype of CopyTrap and SafeCopy: a copy of a Cart shares its MutableList; a SafeBox shares a list that cannot change.
def prototype(wide, w=None, h=None, mark=("hm",)):
    if wide:
        at = {"client": (350, 50), "cart": (150, 205), "box": (550, 205), "mlist": (150, 390), "ilist": (550, 390)}
        rows = {"cart": (["id: String", "items: MutableList"], ["copy(...): Cart"]),
                "box": (["customer: String", "tags: List<String>"], ["forCustomer(name)", "withTag(tag)"])}
    else:
        at = {"client": (170, 30), "cart": (85, 160), "box": (255, 160), "mlist": (85, 345), "ilist": (255, 345)}
        rows = {"cart": (["id", "items"], ["copy()"]), "box": (["customer", "tags"], ["withTag()"])}
    return uml([
        {"id": "client", "name": "main()", "st": "client", "x": at["client"][0], "y": at["client"][1],
         "methods": ["copy(id = \"c2\")"] if wide else []},
        {"id": "cart", "name": "Cart", "st": "data class", "x": at["cart"][0], "y": at["cart"][1],
         "fields": rows["cart"][0], "methods": rows["cart"][1]},
        {"id": "box", "name": "SafeBox", "st": "prototype", "x": at["box"][0], "y": at["box"][1],
         "fields": rows["box"][0], "methods": rows["box"][1]},
        {"id": "mlist", "name": "MutableList", "st": "can change", "x": at["mlist"][0], "y": at["mlist"][1], "methods": ["[bread, milk]"]},
        {"id": "ilist", "name": "List.copyOf", "st": "cannot change", "x": at["ilist"][0], "y": at["ilist"][1], "methods": ["[weekly]"]}],
        [{"id": "c1", "from": "client", "to": "cart", "kind": "uses", **({"label": "copy()"} if wide else {})},
         {"id": "c2", "from": "client", "to": "box", "kind": "uses", **({"label": "forCustomer()"} if wide else {})},
         {"id": "hm", "from": "cart", "to": "mlist", "kind": "holds", "label": "shared"},
         {"id": "hi", "from": "box", "to": "ilist", "kind": "holds", "label": "shared, safe" if wide else "safe"}],
        label="UML class diagram of Prototype: main copies a Cart, which holds a MutableList that the copies share, and a SafeBox, which holds a list that cannot change.",
        w=w or (700 if wide else 340), h=h or (445 if wide else 400), mark=mark)
