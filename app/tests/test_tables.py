"""Checks the rules for the food wait on made-up guests, without video.  python\\python.exe app\\tests\\test_tables.py

A room with eight tables is drawn in small pictures, and the clock is a pretend one. The person finder is pretended
too: it misses somebody in 15 to 40% of the looks. This checks the rules, not the finder or the AI: that needs a
stopwatch at real tables.
"""
import random, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent), str(HERE)]
import cv2, numpy as np
from tables import Tables
from test_counting import RATIO, Camera

cv2.setNumThreads(1)
W, H = 960, 540
CAMERA = Camera((3, -3.4, 3.3), (3, 1, .7), .62)
WIDE, DEEP, HIGH = 1.2, .75, .75                      # a table for four, in metres
PLACES = [(x, y) for y in (0, 2.3) for x in (0, 2, 4, 6)]                      # tables 0-3 in front, 4-7 behind them
SEATS = {"far": (-.3, .6), "far2": (.3, .6), "near": (-.3, -.65), "near2": (.3, -.65), "left": (-.85, 0), "right": (.85, 0)}
PLATE = {"far": (-.3, .18), "far2": (.3, .18), "near": (-.3, -.18), "near2": (.3, -.18), "left": (-.4, 0), "right": (.4, 0)}
YES, NO = (dict(new_food=f, new_drink="no", table_visible="yes") for f in ("yes", "no"))
results = []


def check(what, ok, seen=""):
    results.append((bool(ok), ("PASS  " if ok else "FAIL  ") + what + (f": {seen}" if seen != "" else "")))


def dot(x, y, z=0): u, v = CAMERA.point(x, y, z); return u * W, v * H


def shape(points): return np.round([dot(*p) for p in points]).astype(np.int32)


def circle(x, y, z, r): return [(x + r * np.cos(a), y + r * np.sin(a), z) for a in np.linspace(0, 6.28, 20)]


class Room:
    """guests: who, where and when. things: what lies on the tables, and when."""
    def __init__(self, seed=1, tables=1, ask=True, answer=None, delay=20, miss=.2):
        self.rng = random.Random(seed); self.t0 = 1000.0; self.guests, self.things = [], []; self.light = lambda t: 1
        self.areas = [[[CAMERA.point(x + i * WIDE / 2, y + j * DEEP / 2, HIGH)[k] for k in (0, 1)] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, y in PLACES[:tables]]
        self.t = Tables([dict(name=f"Table {i + 1}", area=a) for i, a in enumerate(self.areas)], RATIO, ask)
        self.answer, self.delay, self.miss = answer or self.right, delay, miss; self.events = []; self.asked = []; self.off = []
        noise = np.random.default_rng(seed); self.empty = np.full((H, W, 3), (105, 112, 118), np.uint8); 
        rows = [q[1] * H for a in self.areas for q in a]; self.rows = slice(int(min(rows)) - 30, int(max(rows)) + 30)      # light and noise only there
        self.noise = [noise.normal(0, 3, (self.rows.stop - self.rows.start, W, 1)).astype(np.float32) for _ in range(5)]
        for x, y in PLACES[:tables]:
            cv2.fillPoly(self.empty, [shape([(x + i * WIDE / 2, y + j * DEEP / 2, HIGH) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])], (70, 110, 160))

    def guest(self, table, seat, a, b, gone=(), stand=False, still=False):
        """Sits (or stands) from a to b. gone = times away from the table."""
        x, y = SEATS[seat] if isinstance(seat, str) else seat; X, Y = PLACES[table]
        self.guests.append(dict(x=X + x, y=Y + y, table=table, a=a, b=b, gone=gone, stand=stand, colour=[self.rng.randint(20, 220) for _ in range(3)],
                                plate=None if stand else (X + PLATE[seat][0], Y + PLATE[seat][1]), arm=None, until=0, still=still)); return self

    def put(self, table, what, place, a, b=1e9):
        x, y = PLATE[place] if isinstance(place, str) else place; X, Y = PLACES[table]; self.things.append(dict(table=table, what=what, x=X + x, y=Y + y, a=a, b=b)); return self

    def here(self, t): return [g for g in self.guests if g["a"] <= t < g["b"] and not any(p <= t < q for p, q in g["gone"])]

    def body(self, g, t):
        """The box a finder would draw, and what the camera sees of this person."""
        r = self.rng
        if t >= g["until"]:                          # now and then an arm on the table, for 3 to 40 seconds
            g["until"] = t + r.uniform(3, 40); g["arm"] = None if g["stand"] or r.random() < .5 else (g["plate"][0] + r.uniform(-.15, .15), g["plate"][1] + r.uniform(-.1, .1))
            g["lean"] = [r.gauss(0, .04), r.gauss(0, .04)]
        x, y = g["x"] + g["lean"][0] + r.gauss(0, .01), g["y"] + g["lean"][1] + r.gauss(0, .01); top = 1.68 if g["stand"] else 1.25
        behind = y > PLACES[g["table"]][1] + DEEP / 2; low = HIGH if behind else .1
        body = [(x + i, y, z) for i, z in ((-.23, low), (.23, low), (.2, top - .28), (-.2, top - .28))]; skull = (x, y, top - .13)
        all_ = [dot(*p) for p in body] + [dot(x + i, y, top - .13 + j) for i in (-.1, .1) for j in (-.13, .13)] + ([dot(*g["arm"], HIGH)] if g["arm"] else [])
        a, b = np.min(all_, 0); c, d = np.max(all_, 0); s = r.gauss(0, 2)
        return body, skull, (max(0, a + s) / W, max(0, b + s) / H, min(W, c + s) / W, min(H, d + s) / H, r.uniform(.4, .9))

    def picture(self, t):
        img = self.empty.copy()
        for o in self.things:
            if not o["a"] <= t < o["b"]: continue
            x, y = o["x"], o["y"]
            if o["what"] == "plate":
                cv2.fillPoly(img, [shape(circle(x, y, HIGH, .13))], (225, 228, 230)); cv2.fillPoly(img, [shape(circle(x, y, HIGH + .02, .085))], (40, 90, 190))
            elif o["what"] == "old": cv2.fillPoly(img, [shape(circle(x, y, HIGH, .13))], (215, 220, 222)); cv2.fillPoly(img, [shape(circle(x + .03, y, HIGH, .05))], (60, 80, 110))
            elif o["what"] == "drink":
                cv2.fillPoly(img, [shape([(x - .035, y, HIGH), (x + .035, y, HIGH), (x + .035, y, HIGH + .13), (x - .035, y, HIGH + .13)])], (60, 60, 200))
            elif o["what"] == "phone": cv2.fillPoly(img, [shape([(x + i, y + j, HIGH) for i, j in ((-.04, -.08), (.04, -.08), (.04, .08), (-.04, .08))])], (25, 25, 25))
            elif o["what"] == "menu": cv2.fillPoly(img, [shape([(x + i, y + j, HIGH) for i, j in ((-.11, -.15), (.11, -.15), (.11, .15), (-.11, .15))])], (60, 170, 80))
        for g, (body, skull, _) in sorted(self.shown, key=lambda p: -p[0]["y"]):
            cv2.fillPoly(img, [shape(body)], g["colour"]); cx, cy = dot(*skull); r = .13 * (dot(skull[0] + 1, *skull[1:])[0] - cx)
            cv2.circle(img, (round(cx), round(cy)), round(r), (40, 40, 45), -1)
            if g["arm"]: cv2.line(img, *(tuple(int(v) for v in dot(*p)) for p in ((g["x"], g["y"], HIGH + .15), (*g["arm"], HIGH + .03))), (110, 140, 190), max(2, round(.55 * r)))
        img[self.rows] = np.clip(img[self.rows] * np.float32(self.light(t)) + self.noise[int(t) % 5], 0, 255); return img

    def right(self, room, table, at, before_at, k):
        """An AI that is always right: is there food now that was not there when they sat down?"""
        new = [o["what"] for o in self.things if o["table"] == table and o["a"] <= at < o["b"] and o["a"] > before_at]
        return dict(new_food="yes" if "plate" in new else "no", new_drink="yes" if "drink" in new else "no", table_visible="yes")

    def run(self, end, step=2.0):
        """Times are seconds after the start."""
        t = 0; pending = []; next_top = 0
        while t < end:
            if any(a <= t < b for a, b in self.off): self.t.blind(self.t0 + t); t += step; continue
            for p in [p for p in pending if p[0] <= t]: pending.remove(p); self.note(self.t.answered(p[1], p[2], p[3], self.t0 + t), pending, t)
            self.shown = [(g, self.body(g, t)) for g in self.here(t)]
            people = [b for _, (*_, b) in self.shown if self.rng.random() >= self.miss]
            self.note(self.t.see(people, self.t0 + t), pending, t)
            if t >= next_top: next_top = t + 5; self.note(self.t.top(self.picture(t), people, self.t0 + t), pending, t)
            t += step
        self.end = self.t0 + t; return self

    def note(self, events, pending, t):
        for e in events:
            e = dict(e, at=e["at"] - self.t0, told=t); self.events.append(e)
            if e["kind"] == "ask":
                self.asked.append(e); sat = [q["at"] for q in self.events if q["kind"] == "sat" and q["table"] == e["table"]][-1]
                pending.append((t + self.delay, e["table"], e["k"], self.answer(self, e["table"], t, sat, len(self.asked))))

    def got(self, kind, table=0): return [e for e in self.events if e["kind"] == kind and e["table"] == table]
    def kinds(self, table=0): return [e["kind"] for e in self.events if e["table"] == table]
    def times(self, table=0): return [(e["kind"], round(e["at"])) for e in self.events if e["table"] == table]
    def state(self, table=0): return self.t.state(self.end)[table]


def close(events, *times, slack=20): return len(events) == len(times) and all(abs(e["at"] - t) <= slack for e, t in zip(events, times))


def visits():
    r = Room().guest(0, "far", 100, 1500).put(0, "plate", "far", 700).run(1800)
    check("a normal visit", close(r.got("sat"), 100) and close(r.got("food"), 700) and close(r.got("left"), 1500) and r.got("left")[0]["food"] and r.got("food")[0]["sure"] == "ai", r.times())
    check("free again after the visit", r.state()["state"] == "free")
    e = r.asked[0]; check("the pictures: at most 800 px, a yellow line around the table, nothing covered in grey", max(e["now"].shape) <= 800 and e["before"].shape == e["now"].shape and all((np.abs(e[p].astype(int) - (0, 220, 255)).max(2) < 60).sum() > 200 and not (e[p] == 128).all(2).any() for p in ("before", "now")), e["now"].shape)
    r = Room().guest(0, "far", 100, 1500).put(0, "plate", "far", 700).run(500); s = r.state()
    check("the clock runs while they wait", s["state"] == "sitting" and abs(s["waited"] - 400 / 60) < .3, s)


def seats():
    for seat in SEATS:
        r = Room(seed=5, tables=6).guest(5, seat, 100, 1400).put(5, "plate", seat, 600).run(690)
        check(f"guest on the {seat} side, table in the back row", close(r.got("sat", 5), 100) and not r.got("sat", 1) and (close(r.got("food", 5), 600, slack=40) or "near" in seat and not r.got("food", 5)), r.times(5) + r.times(1))
    r = Room().guest(0, "far", 100, 1500).guest(0, "near2", 110, 1500).put(0, "drink", (0, .1), 300).put(0, "drink", (.12, .0), 300).put(0, "plate", "far", 800).run(1000)
    check("drinks first, food later", close(r.got("food"), 800), r.times())
    r = Room().guest(0, "far", 100, 1500).put(0, "drink", (-.1, .1), 300).put(0, "drink", (0, .1), 300).put(0, "drink", (-.1, .0), 300).put(0, "drink", (0, 0), 300).put(0, "drink", (.1, 0), 300).put(0, "plate", "far2", 800).run(1000)
    check("a tray of drinks is noted, the clock goes on", close(r.got("drink"), 300) and close(r.got("food"), 800), r.times())


def passing():
    r = Room(miss=0, tables=2).guest(0, (0, -.8), 100, 140, stand=True).guest(1, (0, -.8), 300, 340, stand=True).guest(0, (0, -.8), 500, 520, stand=True).run(700)
    check("a waiter at an empty table for 40 seconds", not r.events, r.events)
    r = Room(miss=0)
    for i in range(60): r.guest(0, (-1 + i % 9 * .25, 1.0), 60 + 10 * i, 64 + 10 * i, stand=True)
    check("passers-by, one every 10 seconds", not r.run(700).events, r.events)
    r = Room().guest(0, "far", 100, 1500, gone=[(130, 170), (400, 440)]).guest(0, (-.3, -.75), 128, 172, stand=True).guest(0, (-.3, -.75), 398, 442, stand=True).put(0, "plate", "far", 700).run(900)
    check("a waiter hides the guest", close(r.got("sat"), 100) and close(r.got("food"), 700), r.times())
    r = Room().guest(0, "far", 100, 1500, gone=[(300, 420)]).put(0, "phone", (.1, 0), 150).put(0, "plate", "far", 700).run(900)
    check("the guest is away for 2 minutes, the phone stays", close(r.got("sat"), 100) and close(r.got("food"), 700) and not r.got("left"), r.times())
    r = Room().guest(0, "far", 100, 1500, gone=[(300, 420)]).put(0, "plate", "far", 700).run(900)
    check("away for 2 minutes, nothing left on the table: a new visit, never one long wait", [k for k in r.kinds() if k != "ask"] == ["sat", "left", "sat", "food"] and close(r.got("sat"), 100, 420) and not r.got("left")[0]["food"], r.times())
    r = Room().guest(0, "far", 100, 300).guest(0, "left", 410, 1500).put(0, "drink", (.1, 0), 200).put(0, "plate", "left", 700).run(900)
    check("another chair, a glass still there: the guests may have changed", r.kinds() == ["sat", "lost"], r.times())
    r = Room().guest(0, "far", 100, 1500, gone=[(300, 440)]).put(0, "plate", "far", 360).run(900)
    check("the food comes while the guest is away", close(r.got("food"), 360), r.times())


def next_guests():
    for ask in (True, False):
        r = Room(ask=ask).put(0, "old", "far2", 0, 220).put(0, "old", "near", 0, 220).guest(0, "far", 100, 1500).put(0, "plate", "far", 600).run(690)
        check(f"new guests at a table with old dishes, ask={ask}", close(r.got("food"), 600) and len(r.asked) <= 1, r.times())
    r = Room().put(0, "plate", "far", 0, 400).guest(0, "far", 100, 300).guest(0, "far2", 600, 1700).put(0, "plate", "far2", 1100).run(1300)
    check("two parties one after the other", close(r.got("sat"), 100, 600) and close(r.got("food"), 1100), r.times())


def neighbours():
    r = Room(tables=6).guest(1, "near", 100, 1500).guest(5, "near", 200, 1500).guest(1, "far", 300, 1500).put(5, "plate", "far2", 700).put(1, "plate", "far", 900).guest(2, "left", 400, 1500).run(1100)
    check("neighbours: each table has its own clock", close(r.got("sat", 1), 100) and close(r.got("sat", 5), 200) and close(r.got("sat", 2), 400) and close(r.got("food", 5), 700, slack=40) and close(r.got("food", 1), 900) and not r.got("food", 2), [r.times(i) for i in (1, 5, 2)])
    r = Room(tables=6).guest(5, "near", 100, 800).guest(1, "far", 120, 800).run(700)
    check("back to back: both tables are taken", close(r.got("sat", 1), 120) and close(r.got("sat", 5), 100), r.times(1) + r.times(5))


def not_food():
    r = Room(ask=False, seed=3).guest(0, "far", 100, 1500).guest(0, "near2", 100, 1500).guest(0, "right", 100, 1500).run(1400)
    check("arms on the table for 20 minutes are not food", r.kinds() == ["sat"], r.times())
    for ask in (True, False):
        r = Room(ask=ask).guest(0, "far", 100, 1500).put(0, "phone", (0, .1), 260).put(0, "menu", (.3, 0), 130, 500).put(0, "drink", (.0, -.2), 400).put(0, "plate", "far", 800).run(1000)
        check(f"phone, menu and a drink, ask={ask}", close(r.got("food"), 800), r.times())


def lights():
    for name, light in (("slow", lambda t: 1 - .5 * min(1, t / 900)), ("sudden", lambda t: 1 if t < 450 else .6), ("yellow", lambda t: 1 if t < 450 else np.array([.6, .8, .95])), ("on and off", lambda t: 1 if t // 100 % 2 else .7)):
        r = Room(ask=False); r.light = light; r.guest(0, "far", 100, 1500).put(0, "plate", "far", 1000).run(1200)
        check(f"light change, {name}", close(r.got("food"), 1000), r.times())


def no_picture():
    r = Room().guest(0, "far", 100, 1500).put(0, "plate", "far", 700); r.off = [(400, 420)]; r.run(900)
    check("camera lost for 20 seconds: the clock goes on", close(r.got("sat"), 100) and close(r.got("food"), 700), r.times())
    r = Room(tables=2).guest(0, "far", 100, 1500).put(0, "plate", "far", 1000).guest(1, "far", 900, 2500).put(1, "plate", "far", 1900); r.off = [(400, 700)]; r.run(2100)
    check("camera lost for 5 minutes: not measured", r.kinds() == ["sat", "lost"], r.times())
    check("and new guests afterwards are measured", close(r.got("sat", 1), 900) and close(r.got("food", 1), 1900), r.times(1))
    r = Room().guest(0, "far", -300, 700).put(0, "plate", "far", 400).guest(0, "near", 1000, 2500).put(0, "plate", "far2", 1600).run(500); s = r.state()
    check("people who sat before the start: not measured", not r.events and s["state"] == "unknown" and s["waited"] is None, s)
    r = Room().guest(0, "far", -300, 700).put(0, "plate", "far", 400).guest(0, "near", 1000, 2500).put(0, "plate", "far2", 1600).run(1800)
    check("and the next guests there are measured", close(r.got("sat"), 1000) and close(r.got("food"), 1600), r.times())


def answers():
    r = Room(answer=lambda *a: None).guest(0, "far", 100, 1500).put(0, "plate", "far", 500).run(1800)
    gaps = np.diff([e["told"] for e in r.asked]); s = [e for e in r.events if e["kind"] == "lost"]
    check("no answer from the AI: 4 questions, then not measured", r.kinds() == ["sat"] + ["ask"] * 4 + ["lost", "left"] and gaps.min() >= 60, (r.times(), s[0]["why"] if s else ""))
    r = Room(answer=lambda room, table, at, sat, n: YES if n == 3 else None).guest(0, "far", 100, 1500).put(0, "plate", "far", 500).run(1000)
    check("the answer comes late: the time is still the first look", close(r.got("food"), 500), r.times())
    r = Room(answer=lambda room, table, at, sat, n: YES if n == 2 else NO).guest(0, "far", 100, 1500).put(0, "menu", (.3, 0), 300).put(0, "plate", "far", 600).run(690)
    check("first no, then yes", close(r.got("food"), 600) and len(r.asked) == 2, r.times())
    r = Room(answer=lambda room, table, at, sat, n: YES if n == 2 else NO).guest(0, "far", 100, 2000).run(1300)
    check("nothing noticed: asked after 10 and 15 minutes, then not measured", r.kinds() == ["sat", "ask", "ask", "lost"] and close(r.asked, 700, 1000), r.times())
    r = Room().guest(0, "far", 100, 2000).put(0, "plate", "far", 1450).run(1600)
    check("asked anyway three times, the clock goes on", close(r.asked, 700, 1000, 1300, 1450) and close(r.got("food"), 1450), r.times())
    r = Room(answer=lambda *a: NO).guest(0, "far", 100, 2000)
    for i, p in enumerate(("far", "far2", "near", "near2", "right")): r.put(0, "plate", p, 300 + 95 * i)
    r.run(1500); check("four times no: not measured", len(r.asked) == 4 and len(r.got("lost")) == 1 and not r.got("food") and r.state()["state"] == "unknown", r.times())


def leaving():
    r = Room().guest(0, "far", 100, 600).run(900)
    check("they leave without food", r.kinds() == ["sat", "left"] and not r.got("left")[0]["food"] and close(r.got("left"), 600), r.times())
    r = Room(delay=400).guest(0, "far", 100, 600).put(0, "plate", "far", 550).run(1100)
    check("they leave before the answer comes: not measured", r.kinds() == ["sat", "ask", "lost", "left"], r.times())


def without_ai():
    r = Room(ask=False).guest(0, "far", 100, 1500).put(0, "drink", (0, .1), 300).put(0, "plate", "far", 700).run(900)
    check("without an AI", close(r.got("food"), 700) and r.got("food")[0]["sure"] == "camera" and not r.asked, r.times())
    def off(room, *a): room.t.ask = False             # nobody looks any more, and this question gets no answer
    r = Room(answer=off).guest(0, "far", 100, 1500).put(0, "plate", "far", 700).run(1000)
    check("the AI is switched off with a question open: the camera decides", r.kinds() == ["sat", "ask", "food"] and close(r.got("food"), 700) and r.got("food")[0]["sure"] == "camera", r.times())
    r = Room(answer=lambda room, *a: setattr(room.t, "ask", False) or YES).guest(0, "far", 100, 1500).put(0, "plate", "far", 700).run(1000)
    check("switched off, but the open question is still answered", close(r.got("food"), 700) and r.got("food")[0]["sure"] == "ai", r.times())
    r = Room(ask=False).guest(0, "far", 100, 1500).put(0, "menu", (.3, 0), 130).run(300); r.t.ask = True
    check("switched on later: nothing was decided meanwhile", r.kinds() == ["sat"] and r.state()["state"] == "sitting", r.times())
    r = Room(ask=False).guest(0, "far", 100, 900).put(0, "plate", "far", 180, 900).run(1200)
    check("alone, food in the first 2 minutes: not measured", r.kinds() == ["sat", "lost", "left"], r.times())
    r = Room(ask=False).guest(0, "near", 100, 900).put(0, "plate", (-.3, -.3), 500, 900).run(1200)
    check("alone, food behind the guest's back: no number", not r.got("food") and r.kinds()[-1] == "left" and not r.got("left")[0]["food"], r.times())
    r = Room(ask=False).guest(0, "far", 100, 2500).put(0, "plate", "far", 180).run(1300)
    check("and not sitting for ever", r.kinds() == ["sat", "lost"] and r.state()["state"] == "unknown", r.times())
    r = Room(ask=False, tables=1).guest(0, "far", 100, 1500).guest(0, (0, .75), 300, 900, stand=True).guest(0, (.35, -.62), 300, 900, stand=True).guest(0, (-.35, -.62), 300, 900, stand=True).guest(0, (0, -.6), 300, 900, stand=True).put(0, "plate", "far", 500).run(1300)
    check("people stand in front when the food comes: no made-up time", not r.got("food") or close(r.got("food"), 500, slack=30), r.times())


def simulate(job):
    """Eight tables, three visits each: random waits of 3 to 25 minutes."""
    seed, ask = job; rng = random.Random(seed); r = Room(seed, 8, ask=ask, miss=rng.uniform(.15, .4), delay=rng.uniform(10, 90)); truth = []; end = 0
    if ask: r.answer = lambda room, table, at, sat, n: None if rng.random() < .1 else r.right(room, table, at, sat, n)
    for table in range(8):
        t = rng.uniform(80, 300)
        for _ in range(3):
            wait = rng.uniform(180, 1500); eat = rng.uniform(150, 300); seats = rng.sample(list(SEATS), rng.randint(1, 4))
            for i, seat in enumerate(seats):
                away = [(a, a + rng.uniform(20, 120)) for a in [t + rng.uniform(100, wait)] if rng.random() < .3]
                r.guest(table, seat, t + i * rng.uniform(0, 5), t + wait + eat, gone=away); r.put(table, "plate", seat, t + wait + i * rng.uniform(0, 60), t + wait + eat + rng.uniform(-30, 60))
            for _ in range(rng.randint(0, 3)):       # waiters, 5 to 40 seconds
                a = t + rng.uniform(0, wait); r.guest(table, (rng.uniform(-.5, .5), -.8), a, a + rng.uniform(5, 40), stand=True)
            r.guest(table, (rng.uniform(-.5, .5), -.8), t + wait - 8, t + wait + 6, stand=True)
            if rng.random() < .6: r.put(table, "drink", (0, rng.uniform(-.2, .2)), t + rng.uniform(100, wait), t + wait + eat)
            if rng.random() < .4: r.put(table, "phone", (rng.uniform(-.1, .1), .0), t + rng.uniform(5, 100), t + wait + eat)
            truth.append((table, t, t + wait)); t += wait + eat + rng.uniform(240, 300); end = max(end, t)
    r.run(end); out = []
    for table, sat, food in truth:
        s = [e["at"] for e in r.got("sat", table) if abs(e["at"] - sat) < 600]; f = [e["at"] for e in r.got("food", table) if sat - 60 < e["at"] < food + 800]
        out.append((s[0] - sat if s else None, f[0] - food if f else None))
    extra = sum(len(r.got("sat", i)) for i in range(8)) - sum(s is not None for s, _ in out)
    return ask, out, extra, len(r.asked)


def many(got):
    for ask in (True, False):
        rows = [q for a, out, *_ in got if a == ask for q in out]; n = len(rows); name = "with an AI" if ask else "without an AI"
        starts, ends = ([q[i] for q in rows if q[i] is not None] for i in (0, 1)); waits = [f - s for s, f in rows if s is not None and f is not None]
        part = lambda v, limit: sum(abs(x) <= limit for x in v)
        print(f"      {name}, {n} visits: starts found {len(starts)}, within 30 s {part(starts, 30)}, within 2 min {part(starts, 120)} | "
              f"ends found {len(ends)}, within 30 s {part(ends, 30)}, within 2 min {part(ends, 120)} | "
              f"waits measured {len(waits)}, within 2 min {part(waits, 120)} | visits that never were {sum(g[2] for g in got if g[0] == ask)}, questions {sum(g[3] for g in got if g[0] == ask)}")
        check(f"{name}: 9 of 10 starts within 30 seconds", part(starts, 30) >= .9 * n)
        # too long happens when guests hide the first plate and a later one is seen. Too short would be made up
        early, late = sum(x < -120 for x in waits), sum(x > 120 for x in waits)
        check(f"{name}: at most 2 in 100 waits more than 2 minutes too short", early <= .02 * len(waits), early)
        check(f"{name}: at most 8 in 100 waits more than 2 minutes too long", late <= .08 * len(waits), late)
        # was 7 of 10. The rules against wrong numbers cost a few waits: better none than a wrong one
        check(f"{name}: at least 6 of 10 waits measured", len(waits) >= .6 * n, f"{len(waits)} of {n}")


def part(name): results.clear(); globals()[name](); return list(results)


PARTS = ["visits", "seats", "passing", "next_guests", "neighbours", "not_food", "lights", "no_picture", "answers", "leaving", "without_ai"]
JOBS = [(s, True) for s in range(7)] + [(s, False) for s in (100, 101)]           # 24 visits each
if "all" in sys.argv: JOBS += [(s, True) for s in (7, 8)] + [(s, False) for s in range(102, 106)]       # takes about 2 minutes

if __name__ == "__main__":
    with ProcessPoolExecutor() as pool:
        simulated = pool.map(simulate, JOBS); done = [q for rows in pool.map(part, PARTS) for q in rows]; many(list(simulated))
    done += results
    for _, line in done: print(line)
    ok = all(q for q, _ in done); print(f"ALL PASS ({len(done)} checks)" if ok else "SOMETHING FAILED"); sys.exit(not ok)
