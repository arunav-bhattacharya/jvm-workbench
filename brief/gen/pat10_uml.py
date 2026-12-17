"""UML class diagrams of lesson pat-10 (brief/gen/flat.py), for the lesson page (brief/gen/pat10.py), the "In the code"
beats of its lesson diagram (brief/gen/pat10_stage.py) and the UML steps of its story (brief/gen/pat10_story.py).
wide: the wide drawing (700 wide; the story gives w=800, h=470, and the boxes spread out); else the phone drawing.
The classes are the ones of the lab: VisitorVsSwitch, PagingDemoJava, MementoDemo and DispatcherDemo."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from flat import uml


def _fit(at, w, h, w0, h0):
    """The centres of a w0 x h0 drawing, spread over w x h (the story picture is larger than the page picture)."""
    return {k: (w / 2 + (x - w0 / 2) * w / w0, h / 2 + (y - h0 / 2) * h / h0) for k, (x, y) in at.items()}


def _place(cl, at):
    for c in cl:
        c["x"], c["y"] = at[c["id"]]
    return cl


def visitor(wide, w=None, h=None, mark=("v",)):
    w0, h0 = (700, 370) if wide else (340, 330)
    w, h = w or w0, h or h0
    if wide:
        at = _fit({"g": (220, 85), "v": (575, 85), "item": (75, 285), "fresh": (220, 285), "box": (365, 285), "price": (575, 285)}, w, h, w0, h0)
        cl = [{"id": "g", "name": "Goods", "st": "sealed interface", "methods": ["accept(v): R"]},
              {"id": "v", "name": "GoodsVisitor<R>", "st": "interface", "methods": ["visitItem(i): R", "visitFresh(f): R", "visitBox(b): R"]},
              {"id": "item", "name": "Item", "st": "record", "methods": ["accept(v)"]},
              {"id": "fresh", "name": "Fresh", "st": "record", "fields": ["daysLeft"], "methods": ["accept(v)"]},
              {"id": "box", "name": "Box", "st": "record", "fields": ["contents"], "methods": ["accept(v)"]},
              {"id": "price", "name": "Price", "st": "concrete visitor", "methods": ["visitItem(i): Long", "visitFresh(f): Long", "visitBox(b): Long"]}]
        ln = [{"id": "acc", "from": "g", "to": "v", "kind": "depends", "label": "accept(v)"},
              {"id": "i1", "from": "item", "to": "g", "kind": "implements"},
              {"id": "i2", "from": "fresh", "to": "g", "kind": "implements"},
              {"id": "i3", "from": "box", "to": "g", "kind": "implements"},
              {"id": "ip", "from": "price", "to": "v", "kind": "implements"}]
    else:
        at = {"g": (85, 75), "v": (250, 75), "fresh": (85, 250), "price": (250, 250)}
        cl = [{"id": "g", "name": "Goods", "st": "sealed interface", "methods": ["accept(v)"]},
              {"id": "v", "name": "GoodsVisitor<R>", "st": "interface", "methods": ["visitItem", "visitFresh", "visitBox"]},
              {"id": "fresh", "name": "Fresh", "st": "record", "methods": ["accept(v)"]},
              {"id": "price", "name": "Price", "st": "visitor", "methods": ["visitItem", "visitFresh", "visitBox"]}]
        ln = [{"id": "acc", "from": "g", "to": "v", "kind": "depends"},
              {"id": "i2", "from": "fresh", "to": "g", "kind": "implements"},
              {"id": "ip", "from": "price", "to": "v", "kind": "implements"}]
    return uml(_place(cl, at), ln, label="UML class diagram of Visitor: the goods Item, Fresh and Box implement accept(v). The visitor Price implements GoodsVisitor, with one method for each kind of goods.",
               w=w, h=h, mark=mark)


def iterator(wide, w=None, h=None, mark=("it",)):
    w0, h0 = (700, 350) if wide else (340, 330)
    w, h = w or w0, h or h0
    if wide:
        at = _fit({"reader": (95, 75), "it": (330, 75), "ible": (600, 75), "pi": (330, 255), "page": (600, 255)}, w, h, w0, h0)
        cl = [{"id": "reader", "name": "reader", "st": "client", "methods": ["take(it, n)"]},
              {"id": "it", "name": "Iterator<String>", "st": "interface", "methods": ["hasNext(): boolean", "next(): String"]},
              {"id": "ible", "name": "Iterable<String>", "st": "interface", "methods": ["iterator()"]},
              {"id": "pi", "name": "stock(fetch)", "st": "anonymous iterator", "fields": ["- current: Iterator", "- cursor: Integer"],
               "methods": ["hasNext(): while ...", "next()"]},
              {"id": "page", "name": "StockPage", "st": "record", "fields": ["items: List<String>", "next: Integer"]}]
        ln = [{"id": "use", "from": "reader", "to": "it", "kind": "uses"},
              {"id": "mk", "from": "ible", "to": "it", "kind": "depends", "label": "a new one"},
              {"id": "ipi", "from": "pi", "to": "it", "kind": "implements"},
              {"id": "fetch", "from": "pi", "to": "page", "kind": "uses", "label": "fetch"}]
    else:
        at = {"it": (88, 65), "reader": (258, 65), "pi": (88, 250), "page": (258, 250)}
        cl = [{"id": "it", "name": "Iterator<String>", "st": "interface", "methods": ["hasNext()", "next()"]},
              {"id": "reader", "name": "reader", "st": "client", "methods": ["take(it, n)"]},
              {"id": "pi", "name": "stock(fetch)", "st": "iterator", "fields": ["- current", "- cursor"], "methods": ["hasNext()", "next()"]},
              {"id": "page", "name": "StockPage", "st": "record", "fields": ["items", "next"]}]
        ln = [{"id": "use", "from": "reader", "to": "it", "kind": "uses"},
              {"id": "ipi", "from": "pi", "to": "it", "kind": "implements"},
              {"id": "fetch", "from": "pi", "to": "page", "kind": "uses"}]
    return uml(_place(cl, at), ln, label="UML class diagram of Iterator: the reader uses Iterator. The iterator of stock(fetch) implements it, and it fetches a StockPage by its cursor. Iterable gives a new iterator.",
               w=w, h=h, mark=mark)


def memento(wide, w=None, h=None, mark=("m",)):
    w0, h0 = (700, 330) if wide else (340, 340)
    w, h = w or w0, h or h0
    if wide:
        at = _fit({"shelf": (200, 100), "m": (520, 100), "caller": (200, 270), "photo": (520, 270)}, w, h, w0, h0)
        cl = [{"id": "shelf", "name": "Shelf", "st": "originator", "fields": ["- items: List<String>", "- sign: String"],
               "methods": ["save(): Memento", "restore(m)"]},
              {"id": "m", "name": "Memento", "st": "interface"},
              {"id": "caller", "name": "main", "st": "caretaker", "role": "client", "fields": ["before: Memento"]},
              {"id": "photo", "name": "Photo", "st": "private record", "fields": ["items: List<String>", "sign: String"]}]
        ln = [{"id": "mk", "from": "shelf", "to": "m", "kind": "depends", "label": "makes, reads"},
              {"id": "keep", "from": "caller", "to": "m", "kind": "holds", "label": "keeps only"},
              {"id": "ip", "from": "photo", "to": "m", "kind": "implements"}]
    else:
        at = {"shelf": (85, 85), "m": (255, 85), "caller": (85, 265), "photo": (255, 265)}
        cl = [{"id": "shelf", "name": "Shelf", "st": "originator", "fields": ["- items", "- sign"], "methods": ["save()", "restore(m)"]},
              {"id": "m", "name": "Memento", "st": "interface"},
              {"id": "caller", "name": "main", "st": "caretaker", "role": "client", "fields": ["before"]},
              {"id": "photo", "name": "Photo", "st": "private record", "fields": ["items", "sign"]}]
        ln = [{"id": "mk", "from": "shelf", "to": "m", "kind": "depends"},
              {"id": "keep", "from": "caller", "to": "m", "kind": "holds"},
              {"id": "ip", "from": "photo", "to": "m", "kind": "implements"}]
    return uml(_place(cl, at), ln, label="UML class diagram of Memento: the Shelf makes and reads a Memento. The private record Photo implements it, and the caller only keeps it.",
               w=w, h=h, mark=mark)


def mediator(wide, w=None, h=None, mark=("d",)):
    w0, h0 = (700, 330) if wide else (340, 330)
    w, h = w or w0, h or h0
    if wide:
        at = _fit({"d": (215, 80), "col": (540, 80), "stock": (90, 260), "bike": (270, 260), "van": (450, 260), "counter": (610, 260)}, w, h, w0, h0)
        cl = [{"id": "d", "name": "Dispatcher", "st": "mediator", "fields": ["- routes: Map"],
               "methods": ["on(message, c)", "send(from, message)"]},
              {"id": "col", "name": "Colleague", "st": "interface", "methods": ["receive(message)"]},
              {"id": "stock", "name": "stock room", "st": "caller", "methods": ["send(\"packed\")"]},
              {"id": "bike", "name": "Bike", "st": "record", "fields": ["parcelKg"], "methods": ["receive(m)"]},
              {"id": "van", "name": "van", "st": "lambda", "methods": ["receive(m)"]},
              {"id": "counter", "name": "counter", "st": "lambda", "methods": ["receive(m)"]}]
        ln = [{"id": "rt", "from": "d", "to": "col", "kind": "holds", "label": "routes"},
              {"id": "l1", "from": "stock", "to": "d", "kind": "uses"},
              {"id": "l2", "from": "bike", "to": "d", "kind": "uses"},
              {"id": "j1", "from": "bike", "to": "col", "kind": "implements"},
              {"id": "j2", "from": "van", "to": "col", "kind": "implements"},
              {"id": "j3", "from": "counter", "to": "col", "kind": "implements"}]
    else:
        at = {"d": (88, 80), "col": (258, 80), "bike": (88, 255), "van": (258, 255)}
        cl = [{"id": "d", "name": "Dispatcher", "st": "mediator", "fields": ["- routes"], "methods": ["on(m, c)", "send(m)"]},
              {"id": "col", "name": "Colleague", "st": "interface", "methods": ["receive(m)"]},
              {"id": "bike", "name": "Bike", "st": "record", "methods": ["receive(m)"]},
              {"id": "van", "name": "van", "st": "lambda", "methods": ["receive(m)"]}]
        ln = [{"id": "rt", "from": "d", "to": "col", "kind": "holds"},
              {"id": "l2", "from": "bike", "to": "d", "kind": "uses"},
              {"id": "j1", "from": "bike", "to": "col", "kind": "implements"},
              {"id": "j2", "from": "van", "to": "col", "kind": "implements"}]
    return uml(_place(cl, at), ln, label="UML class diagram of Mediator: the parts know only the Dispatcher. It keeps the routes, who hears which message, and each part implements Colleague.",
               w=w, h=h, mark=mark)
