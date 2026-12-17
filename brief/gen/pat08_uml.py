"""UML class diagrams of lesson pat-08 (brief/gen/flat.py), for the lesson page (brief/gen/pat08.py), the "In the code"
beats of its lesson diagram (brief/gen/pat08_stage.py) and the UML steps of its story (brief/gen/pat08_story.py).
wide: the wide drawing (700 wide; a larger w or h centres it, for the 800 x 470 story picture); else the phone drawing."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from flat import uml


def _place(classes, w0, h0, w, h):
    """Centre a drawing of w0 x h0 in a picture of w x h."""
    dx, dy = (w - w0) / 2, (h - h0) / 2
    return [dict(c, x=c["x"] + dx, y=c["y"] + dy) for c in classes]


def observer(wide, w=None, h=None, mark=("subj",)):
    if wide:
        w0, h0 = 700, 330
        cl = [{"id": "subj", "name": "EventBus<E>", "st": "subject", "x": 135, "y": 80,
               "fields": ["- listeners: List"], "methods": ["subscribe(l): AutoCloseable", "publish(event)"]},
              {"id": "lis", "name": "Consumer<E>", "st": "interface", "x": 480, "y": 80, "methods": ["accept(event)"]},
              {"id": "a", "name": "stock view", "st": "lambda", "x": 330, "y": 265, "methods": ["accept(e)"]},
              {"id": "b", "name": "sales chart", "st": "lambda", "x": 480, "y": 265, "methods": ["accept(e)"]},
              {"id": "c", "name": "email sender", "st": "lambda", "x": 630, "y": 265, "methods": ["accept(e)"]}]
        ln = [{"id": "has", "from": "subj", "to": "lis", "kind": "holds", "label": "0 or more"},
              {"id": "ia", "from": "a", "to": "lis", "kind": "implements"},
              {"id": "ib", "from": "b", "to": "lis", "kind": "implements"},
              {"id": "ic", "from": "c", "to": "lis", "kind": "implements"}]
    else:
        w0, h0 = 340, 455
        cl = [{"id": "subj", "name": "EventBus<E>", "st": "subject", "x": 170, "y": 76,
               "fields": ["- listeners: List"], "methods": ["subscribe(l)", "publish(event)"]},
              {"id": "lis", "name": "Consumer<E>", "st": "interface", "x": 170, "y": 252, "methods": ["accept(event)"]},
              {"id": "a", "name": "stock view", "st": "lambda", "x": 85, "y": 405, "methods": ["accept(e)"]},
              {"id": "c", "name": "email sender", "st": "lambda", "x": 255, "y": 405, "methods": ["accept(e)"]}]
        ln = [{"id": "has", "from": "subj", "to": "lis", "kind": "holds", "label": "0 or more"},
              {"id": "ia", "from": "a", "to": "lis", "kind": "implements"},
              {"id": "ic", "from": "c", "to": "lis", "kind": "implements"}]
    return uml(_place(cl, w0, h0, w or w0, h or h0), ln,
               label="UML class diagram of Observer: EventBus holds a list of Consumer listeners. The stock view, the sales "
                     "chart and the email sender are lambdas that implement Consumer.", w=w or w0, h=h or h0, mark=mark)


def command(wide, w=None, h=None, mark=("cmd",)):
    if wide:
        w0, h0 = 700, 340
        at = {"inv": (130, 80), "cmd": (450, 80), "shelf": (120, 265), "sell": (360, 265), "rest": (540, 265)}
        inv = {"fields": ["history: Deque<Command>"], "methods": ["run(c, s)", "undoLast(s)"]}
    else:
        w0, h0 = 340, 570
        at = {"inv": (170, 64), "cmd": (170, 225), "sell": (85, 375), "rest": (255, 375), "shelf": (85, 520)}
        inv = {"fields": ["history: Deque"], "methods": ["run(c, s)"]}
    cl = [{"id": "inv", "name": "CommandLog", "st": "invoker", **inv},
          {"id": "cmd", "name": "Command", "st": "sealed interface", "methods": ["apply(s)", "undo(s)"]},
          {"id": "sell", "name": "Sell", "st": "record", "fields": ["units: int"] if wide else [], "methods": ["apply(s)", "undo(s)"]},
          {"id": "rest", "name": "Restock", "st": "record", "fields": ["units: int"] if wide else [], "methods": ["apply(s)", "undo(s)"]},
          {"id": "shelf", "name": "Shelf", "st": "receiver", "fields": ["units: int"]}]
    cl = _place([dict(c, x=at[c["id"]][0], y=at[c["id"]][1]) for c in cl], w0, h0, w or w0, h or h0)
    return uml(cl, [{"id": "h", "from": "inv", "to": "cmd", "kind": "holds", "label": "the pin"},
                    {"id": "i1", "from": "sell", "to": "cmd", "kind": "implements"},
                    {"id": "i2", "from": "rest", "to": "cmd", "kind": "implements"},
                    {"id": "u", "from": "sell", "to": "shelf", "kind": "uses", "label": "changes"}],
               label="UML class diagram of Command: CommandLog holds a history of Command objects. Sell and Restock "
                     "implement apply and undo, and change the Shelf.", w=w or w0, h=h or h0, mark=mark)
