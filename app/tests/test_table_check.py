"""Checks the way of a table question through jobs/, and what is kept about visits.  python\\python.exe app\\tests\\test_table_check.py"""
import datetime, json, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np
import plates, smart_camera, table_check, wait_for_plates

done = 0
def check(name, ok, seen=""):
    global done
    print(("ok    " if ok else "WRONG ") + name + (f": {seen}" if seen != "" else ""), flush=True); done += 1
    if not ok: print("SOMETHING FAILED"); sys.exit(1)


GOOD = dict(visible="a plate of rice", new_food="yes", new_drink="no", table_visible="yes")
for name, a in {"a word": "yes", "a key missing": {k: v for k, v in GOOD.items() if k != "new_food"}, "another word": {**GOOD, "new_food": "maybe"}}.items():
    try: table_check.read(a); ok = False
    except plates.Wrong: ok = True
    check("refused: " + name, ok)

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp); plates.JOBS = table_check.JOBS = wait_for_plates.JOBS = tmp / "jobs"; plates.rel = table_check.rel = lambda p: "/".join(p.parts[-2:])
    noon = datetime.datetime.combine(datetime.date.today(), datetime.time(12)).timestamp(); today = datetime.date.today()
    book = smart_camera.Book(tmp / "numbers.db"); desk = plates.Desk(book, "Practice", "theater-source", "claude", 3, {}, tmp, True)
    t = desk.tables = table_check.TableCheck(desk); pic = np.zeros((90, 120, 3), np.uint8); got = []
    def until(test, seconds=6):
        end = time.time() + seconds
        while time.time() < end and not test(): time.sleep(.1)
        return test()
    check("nobody looks: the camera decides alone", not t.can_ask() and "/judge-plates" in t.says())
    (plates.JOBS / "watching").touch(); check("Claude looks: it may be asked", t.can_ask())
    for k in (1, 2, 3): t.ask(9, k, pic, pic, lambda a, k=k: got.append((k, a)))
    check("three questions waiting, limit 3: no more", not t.can_ask() and t.used() == 0)
    desk.offer(b"photo", time.time()); lines = wait_for_plates.take(4)
    check("tables go out before plates", lines == ["TABLE jobs/t9-1", "TABLE jobs/t9-2", "TABLE jobs/t9-3", "FIRST jobs/1-first"], lines)
    text = (plates.JOBS / "t9-1" / "question.md").read_text(encoding="utf-8")
    check("the question names both pictures and the answer file", all(f"t9-1/{n}" in text for n in ("before.jpg", "now.jpg", "answer.json")) and "never" in text.lower())
    (plates.JOBS / "t9-1" / "answer.json").write_text(json.dumps(GOOD)); (plates.JOBS / "t9-2" / "answer.json").write_text(json.dumps({**GOOD, "new_food": "perhaps"}))
    check("the answers come back, an unusable one as None", until(lambda: len(got) == 2) and dict(got) == {1: {k: GOOD[k] for k in table_check.KEYS}, 2: None}, got)
    check("their folders are gone", not (plates.JOBS / "t9-1").exists() and not (plates.JOBS / "t9-2").exists())
    t.open[9, 3]["at"] -= plates.ANSWER_WITHIN + 1
    check("no answer in time: None", until(lambda: (3, None) in got))
    check("tables and plates are counted apart", until(lambda: t.used() == 3 and desk.used() == 1), (t.used(), desk.used()))
    check("limit reached: the camera decides alone", not t.can_ask() and "limit of 3" in t.says())

    a = book.sat("Practice", 2, 0, "Table 1", noon); book.visit(a, food_at=noon + 600, sure="ai"); book.visit(a, left_at=noon + 2400)
    b = book.sat("Practice", 2, 1, "Table 2", noon + 60); book.visit(b, food_at=noon + 60 + 1500, sure="camera")
    c = book.sat("Practice", 2, 2, "Table 3", noon + 90); book.visit(c, left_at=noon + 500)
    d = book.sat("Practice", 2, 0, "Table 1", noon + 3000)
    book.add([("Practice", "tables", 2, int(noon // 60) * 60, 1800, 0, 3)]); book.mark_visit("Practice", a, "right"); book.mark_visit("Practice", c, "right")
    r = book.report("Practice", today, today, 20); g = r["days"][0]["tables"]
    check("the report: 4 visits, 2 measured, one too long", g == dict(minutes=30.0, visits=4, measured=2, middle=17.5, slowest=25.0, late=1, unseen=2), g)
    check("only a measured visit can be marked", r["visits_checked"] == dict(marked=1, right=1), r["visits_checked"])
    check("the sentence", "about 18 minutes" in r["summary"] and "25 minutes at most (2 of 4 visits measured)" in r["summary"], r["summary"])
    v = {x["id"]: x for x in book.visits("Practice", noon - 1, noon + 9999)}
    check("left without food, and still waiting", "left before" in v[c]["why"] and v[c]["waited"] is None and v[d]["why"] is None)
    desk.halt = True; desk.join(); book.db.close(); book = smart_camera.Book(tmp / "numbers.db")
    v = {x["id"]: x for x in book.visits("Practice", noon - 1, noon + 9999)}
    check("closed and opened: the one who still waited is not measured, the others stay", "stopped" in v[d]["why"] and v[a]["waited"] == 10 and v[b]["waited"] == 25)
    n = book.plate("Practice", time.time(), "claude", "waiting"); book.db.close(); book = smart_camera.Book(tmp / "numbers.db")
    check("a plate nobody looked at gives its check back", book.used("Practice") == 1 and book.plates("Practice", 0, 9e12)[0]["verdict"] == "not_checked", n)
    book.db.close()
print(f"ALL PASS ({done} checks)")
