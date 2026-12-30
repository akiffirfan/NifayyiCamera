"""Checks the plate rules without any AI: what an answer may look like, what the two looks together mean, and how a plate
travels through jobs/. Run: python\\python.exe app\\tests\\test_plates.py   (about 20 seconds)"""
import datetime, json, sys, tempfile, threading, time
from pathlib import Path

APP = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(APP))
import cv2, numpy as np
import plates, smart_camera, wait_for_plates

menu = plates.Menu("theater-source"); done = 0


def check(name, ok):
    global done
    print(("ok    " if ok else "WRONG ") + name); done += 1
    if not ok: sys.exit(1)


def look(bad=(), blind=(), ids=plates.CHECKS): return [dict(id=i, visible="seen", answer="no" if i in bad else "cannot_tell" if i in blind else "yes") for i in ids]
def first(dish=3, plate="yes", **k): return dict(plate=plate, dish_visible="food", dish=dish, checks=look(**k) if plate == "yes" else [])
def second(same="yes", **k): return dict(dish_visible="food", same_dish=same, checks=look(**k))


def verdict(a, b=None):
    plate, dish, one = plates.read_first(a, menu); r = plates.after_first(plate, dish, one)
    if r: return r[0]
    return "second look" if b is None else plates.after_second(dish, one, plates.read_second(b, dish))[0]


rim = dict(ids=["rim_clean"])
check("a good plate is ok after one look", verdict(first()) == "ok")
check("a problem always gets a second look", verdict(first(bad=["garnish"])) == "second look")
check("both see the same problem: flagged", verdict(first(bad=["garnish", "main"]), second(bad=["garnish"])) == "flagged")
check("they see different problems: unsure", verdict(first(bad=["garnish"]), second(bad=["sauce"])) == "unsure")
check("the second sees nothing: unsure", verdict(first(bad=["garnish"]), second()) == "unsure")
check("the second thinks it is another dish: unsure", verdict(first(bad=["main"]), second("no", bad=["main"])) == "unsure")
check("another dish, but both see a dirty rim: flagged", verdict(first(bad=["rim_clean"]), second("no", bad=["rim_clean", "main"])) == "flagged")
check("no plate, or a hand over it", (verdict(first(0, "no")), verdict(first(0, "blocked"))) == ("no_plate", "unclear"))
check("dish not found, rim clean", verdict(first(0, **rim)) == "unknown")
check("dish not found, rim dirty in both looks: flagged", verdict(first(0, bad=["rim_clean"], **rim), second("cannot_tell", bad=["rim_clean"], **rim)) == "flagged")
check("main item can't be seen: unclear", verdict(first(blind=["main"])) == "unclear")
for name, answer in (("a list", []), ("a number that is not on the menu", first(9999)), ("a check is missing", dict(first(), checks=look()[:-1])),
                     ("a check twice", dict(first(), checks=look() + look()[:1])), ("another word than yes, no, cannot_tell", dict(first(), checks=[dict(c, answer="maybe") for c in look()]))):
    try: plates.read_first(answer, menu); ok = False
    except plates.Wrong: ok = True
    check("refused: " + name, ok)

# the free filter before the check: a photo without food or a dish is thrown away
class Box:                                            # stands in for the desk
    def __init__(self): self.got = 0
    def offer(self, photo, at): self.got += 1
def counter(food): c = smart_camera.Counter.__new__(smart_camera.Counter); c.desk, c.food, c.skipped = Box(), food, 0; return c
def broken(img): raise RuntimeError("the finder failed")
img = np.zeros((300, 400, 3), np.uint8)
for name, food, want in (("food goes to the check", lambda i: .1, (1, 0)), ("no food: thrown away, not counted", lambda i: .09, (0, 1)), ("a failing finder loses no plate", broken, (1, 0))):
    c = counter(food); c.plate(img); check(name, (c.desk.got, c.skipped) == want)
finder = smart_camera.Finder(processor=True); dish = cv2.imread(str(plates.ROOT / "menu" / "theater-source" / "11.jpg"))
check("the real finder knows a dish from an empty counter", finder.food(dish) >= smart_camera.Counter.LIMIT > finder.food(np.full((300, 400, 3), 150, np.uint8)))
check("also a small photo, standing and lying", min(finder.food(cv2.resize(dish, z)) for z in ((120, 90), (90, 120))) >= smart_camera.Counter.LIMIT)

# the way through jobs/
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp); plates.JOBS = wait_for_plates.JOBS = tmp / "jobs"; plates.rel = lambda p: p.name
    book = smart_camera.Book(tmp / "numbers.db"); desk = plates.Desk(book, "Practice", "theater-source", "claude", 3, {}, tmp, True)
    def until(test, seconds=6):
        end = time.time() + seconds
        while time.time() < end and not test(): time.sleep(.1)
        return test()
    def of(n): return desk.plates[n]["verdict"]
    check("the program tells the waiting script that it runs", until(lambda: wait_for_plates.state() is not None))
    for _ in range(4): desk.offer(b"photo", time.time())
    check("above the limit a plate is counted, not checked", [of(i) for i in (1, 2, 3, 4)] == ["waiting"] * 3 + ["not_checked"])
    got = []; check("a waiting plate does not count yet", desk.used() == 0); two = [threading.Thread(target=lambda: got.extend(wait_for_plates.take(2))) for _ in range(2)]; [x.start() for x in two]; [x.join() for x in two]
    check("two waiting scripts never take the same plate", sorted(got) == ["FIRST jobs/1-first", "FIRST jobs/2-first", "FIRST jobs/3-first"])
    def answer(job, a): (plates.JOBS / job / "answer.json").write_text(a if isinstance(a, str) else json.dumps(a))
    answer("1-first", first()); answer("2-first", first(bad=["sauce"])); answer("3-first", "{half an answ")
    check("the good plate is done and its folder is gone", until(lambda: of(1) == "ok") and not (plates.JOBS / "1-first").exists())
    check("the problem gets a second job, without the first answer in it", until(lambda: (plates.JOBS / "2-second" / "question.md").exists()) and "sauce missing" not in (plates.JOBS / "2-second" / "question.md").read_text(encoding="utf-8").lower())
    answer("2-second", second(bad=["sauce"]))
    check("flagged, with a photo for 14 days", until(lambda: of(2) == "flagged") and (tmp / "plates" / "2.jpg").exists() and not (plates.JOBS / "2-second").exists())
    check("a broken answer is asked again once", until(lambda: "could not be used" in (plates.JOBS / "3-first" / "question.md").read_text(encoding="utf-8"), 9) and not (plates.JOBS / "3-first" / "taken").exists())
    answer("3-first", {"plate": "yes"})
    check("after the second broken answer: not checked", until(lambda: of(3) == "not_checked"))
    desk.mark(1, "bad", None); book.mark("Practice", 1, "bad", None); book.mark("Practice", 2, "bad", True)
    s = {x["ai"]: x for x in smart_camera.scores(book.plates("Practice", 0, 9e12))}
    check("the score: one right, one missed", (s["Both looks together"]["marked"], s["Both looks together"]["right"], s["Both looks together"]["missed"]) == (2, 1, 1))
    today = datetime.date.today(); r = book.report("Practice", today, today); d = r["days"][0]["plates"]
    check("a changed result counts, the AI's own answer stays", (d["flagged"], r["changed"]) == (2, dict(clear=2, changed=1)) and [p["verdict"] for p in book.plates("Practice", 0, 9e12) if p["id"] == 1] == ["ok"])
    book.mark("Practice", 1, None, None); book.mark("Practice", 2, "good", None); r = book.report("Practice", today, today)
    check("changed to good: no problem any more", (r["days"][0]["plates"]["flagged"], r["changed"]) == (0, dict(clear=2, changed=1)))
    book.mark("Practice", 2, None, None); book.mark("Practice", 3, "good", None); r = book.report("Practice", today, today)
    check("undone, and a plate that was never checked can't be changed", (r["days"][0]["plates"]["flagged"], r["days"][0]["plates"]["unchecked"], r["changed"]["changed"]) == (1, 2, 0))
    desk.halt = True; desk.join(); book.db.close()
print(f"ALL PASS ({done} checks)")
