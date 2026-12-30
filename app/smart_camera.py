"""The smart camera: set it up once, then it counts by itself and shows everything on one page.

START.bat opens the page in the browser of this computer. After a restart it goes on with the saved setup.
  Walk-ins   people who cross the doorway, in and out          counting.py
  Tables     from sitting down until the food is there         tables.py, table_check.py
  Queue      people waiting, served, the wait, the alarm       counting.py
  In view    people one camera sees at the same time
  Plates     new plates on the counter, checked by an AI       camera_test.py (Plates), plates.py

What it keeps, in the folder data/:
  numbers.db   for every minute how long each part was measured and what it saw, every entry and exit (time only), the
               times of every visit to a table, and the answers about plates
  setup.json   cameras, drawings and choices. The recorder password is in it only in locked form (Windows DPAPI): it
               opens for this Windows user on this computer, and nowhere else.
  ai-keys.json only if a key was typed in, locked in the same way
  plates/      photos of plates with a problem, for 14 days. No other picture and no video is saved.

"Not measured" is never shown as 0. Time counts as measured only while pictures arrive and are looked at (research/01).
People in view of two cameras are never added together, because both can see the same person.
"""
import argparse, base64, collections, csv, ctypes, datetime, io, json, sqlite3, sys, threading, time, webbrowser
from ctypes import wintypes
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
sys.path.insert(0, str(HERE))                       # the Python in this folder does not look here by itself
import cv2, numpy as np
import plate_ai, plates
from camera_test import (PRACTICE, Feed, Finder, Page, Plates, Problem, Server, Test, box, is_refusal, jpeg, network,
                         open_in_turn, open_video, person_box, picture, ratio)
from counting import Door, Queue, in_order
from table_check import TableCheck
from tables import Tables

SAVE_EVERY = 10.0
FEATURES = ("walkins", "tables", "queue", "alarm", "people", "plates")
PLACES = ("Cathay", "Fair Park")
CLIPS, CLIP_KINDS, MAX_CLIPS = "Recorded clips", {".mp4", ".dav", ".mkv", ".avi", ".mov", ".asf"}, 32
MAX_CAMERAS_USED, MAX_TABLE_CAMERAS, MAX_TABLES = 8, 4, 12
BROUGHT = 60.0                                       # food within a minute of sitting down was brought along: staff, or ordered before
PLATE_SHARE, PLATE_PIXELS = .22, 60                  # a plate (26 cm) on a table of 1.2 m; how wide it must be in the picture (research/04)


# ---------------------------------------------------------------- the password, locked by Windows
class Blob(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("data", ctypes.c_void_p)]


def dpapi(name, data):
    inside = ctypes.create_string_buffer(data, len(data)); out = Blob()
    source = Blob(len(data), ctypes.cast(inside, ctypes.c_void_p))
    if not getattr(ctypes.windll.crypt32, name)(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(out)):
        raise OSError("Windows could not lock or open the password")
    try: return ctypes.string_at(out.data, out.size)
    finally: ctypes.windll.kernel32.LocalFree(ctypes.c_void_p(out.data))


def lock_up(text): return base64.b64encode(dpapi("CryptProtectData", text.encode())).decode()
def open_up(text): return dpapi("CryptUnprotectData", base64.b64decode(text)).decode()


# ---------------------------------------------------------------- the numbers
def stamp(date): return datetime.datetime.combine(date, datetime.time()).timestamp()
def clock(hour): return f"{hour % 12 or 12} {'am' if hour % 24 < 12 else 'pm'}"
def many(n, one, more): return f"{n} {one if n == 1 else more}"


class Book:
    def __init__(self, path):
        self.lock = threading.RLock(); self.db = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        self.db.executescript("""PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;
            CREATE TABLE IF NOT EXISTS minutes (place TEXT, job TEXT, camera INTEGER, minute INTEGER, seconds REAL,
                person_seconds REAL, most INTEGER, PRIMARY KEY (place, job, camera, minute));
            CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, place TEXT, camera INTEGER, kind TEXT, at REAL);
            CREATE INDEX IF NOT EXISTS event_time ON events (place, at);
            CREATE TABLE IF NOT EXISTS plates (id INTEGER PRIMARY KEY, place TEXT, at REAL, checker TEXT, asked INTEGER, verdict TEXT,
                dish TEXT, reasons TEXT, first TEXT, second TEXT, truth TEXT, dish_ok INTEGER);
            CREATE INDEX IF NOT EXISTS plate_time ON plates (place, at);
            CREATE TABLE IF NOT EXISTS hands (at REAL, place TEXT, seconds REAL, ins INTEGER, outs INTEGER, program_ins INTEGER, program_outs INTEGER);
            CREATE TABLE IF NOT EXISTS cameras (place TEXT, camera INTEGER, name TEXT, PRIMARY KEY (place, camera));
            CREATE TABLE IF NOT EXISTS visits (id INTEGER PRIMARY KEY, place TEXT, camera INTEGER, number INTEGER, name TEXT, sat_at REAL,
                drink_at REAL, food_at REAL, left_at REAL, sure TEXT, why TEXT, truth TEXT);
            CREATE INDEX IF NOT EXISTS visit_time ON visits (place, sat_at);
            UPDATE plates SET verdict = 'not_checked', reasons = '["The program was closed before it was checked."]' WHERE verdict = 'waiting';""")
        self.end_visits()

    def do(self, sql, *values):
        with self.lock: return self.db.execute(sql, values)
    def all(self, sql, *values):
        with self.lock: return self.db.execute(sql, values).fetchall()

    def name(self, place, camera, name): self.do("INSERT OR REPLACE INTO cameras VALUES (?,?,?)", place, camera, name)

    def add(self, rows):
        """Time measured. New parts are added to the row of that minute, so a restart loses nothing."""
        with self.lock:
            self.db.execute("BEGIN")
            try:
                self.db.executemany("""INSERT INTO minutes VALUES (?,?,?,?,?,?,?) ON CONFLICT DO UPDATE SET
                    seconds = seconds + excluded.seconds, person_seconds = person_seconds + excluded.person_seconds,
                    most = max(most, excluded.most)""", rows)
                self.db.execute("COMMIT")
            except sqlite3.Error: self.db.execute("ROLLBACK"); raise

    def event(self, place, camera, kind, at):
        if kind == "undo":                            # came straight back: the entry or exit did not happen
            self.do("DELETE FROM events WHERE place = ? AND camera = ? AND at = ? AND kind IN ('entry', 'exit')", place, camera, at)
        else: self.do("INSERT INTO events VALUES (NULL,?,?,?,?)", place, camera, kind, at)

    def count(self, place, kind, start, end=9e12):
        return self.all("SELECT count(*) FROM events WHERE place = ? AND kind = ? AND at >= ? AND at < ?", place, kind, start, end)[0][0]

    # plates (used by plates.Desk)
    def plate(self, place, at, checker, verdict):
        return self.do("INSERT INTO plates (place, at, checker, asked, verdict, reasons) VALUES (?,?,?,0,?,'[]')", place, at, checker, verdict).lastrowid
    def asked(self, number): self.do("UPDATE plates SET asked = 1 WHERE id = ?", number)
    @staticmethod
    def alike(place): return CLIPS + "%" if place.startswith(CLIPS) else place      # every run of the clips has its own numbers, but one daily limit
    def used(self, place):
        return self.all("SELECT coalesce(sum(asked), 0) FROM plates WHERE place LIKE ? AND at >= ?", self.alike(place), stamp(datetime.date.today()))[0][0]
    def decided(self, p):
        self.do("UPDATE plates SET verdict = ?, dish = ?, reasons = ?, first = ?, second = ? WHERE id = ?", p["verdict"], *(json.dumps(p[k]) for k in ("dish", "reasons", "first", "second")), p["id"])
    def mark(self, place, number, truth, dish_ok):
        if truth is not ...: self.do("UPDATE plates SET truth = ? WHERE id = ? AND place = ?", truth, number, place)
        if dish_ok is not ...: self.do("UPDATE plates SET dish_ok = ? WHERE id = ? AND place = ?", None if dish_ok is None else int(dish_ok), number, place)

    def plates(self, place, start, end):
        return [dict(id=i, at=at, checker=c, verdict=v, dish=json.loads(d or "null"), reasons=json.loads(r or "[]"), first=json.loads(f or "null"),
                     second=json.loads(s or "null"), truth=t, dish_ok=None if o is None else bool(o)) for i, at, c, v, d, r, f, s, t, o in
                self.all("""SELECT id, at, checker, verdict, dish, reasons, first, second, truth, dish_ok FROM plates
                            WHERE place = ? AND at >= ? AND at < ? ORDER BY id DESC""", place, start, end)]

    # visits to a table
    def end_visits(self):
        """The program starts, or the setup changed: whoever waited then can't be measured any more."""
        self.do("UPDATE visits SET why = 'The counting was stopped while they waited.' WHERE food_at IS NULL AND left_at IS NULL AND why IS NULL")
    def sat(self, place, camera, number, name, at):
        return self.do("INSERT INTO visits (place, camera, number, name, sat_at) VALUES (?,?,?,?,?)", place, camera, number, name, at).lastrowid
    def visit(self, number, **now):
        self.do(f"UPDATE visits SET {', '.join(k + ' = ?' for k in now)} WHERE id = ?", *now.values(), number)
    def mark_visit(self, place, number, truth): self.do("UPDATE visits SET truth = ? WHERE id = ? AND place = ? AND food_at IS NOT NULL", truth, number, place)
    def looked(self, place, at): self.event(place, 0, "look", at)
    def looks(self, place, date):
        return self.all("SELECT count(*) FROM events WHERE place LIKE ? AND kind = 'look' AND at >= ?", self.alike(place), stamp(date))[0][0]

    def visits(self, place, start, end):
        return [dict(id=i, cam=c, table=n, name=name, sat_at=s, drink_at=d, food_at=f, left_at=l, waited=round((f - s) / 60, 1) if f is not None and f - s >= BROUGHT else None, sure=sure,
                     why=(None if f - s >= BROUGHT else "The food came within a minute, so they brought it along or ordered before.") if f is not None else
                     why or (None if l is None else "They left before any food was seen."), truth=t)
                for i, c, n, name, s, d, f, l, sure, why, t in self.all("""SELECT id, camera, number, name, sat_at, drink_at, food_at, left_at, sure, why, truth
                    FROM visits WHERE place = ? AND sat_at >= ? AND sat_at < ? ORDER BY sat_at DESC, id DESC""", place, start, end)]

    def days(self, place):
        rows = self.all("SELECT DISTINCT minute / 3600 FROM minutes WHERE place = ?", place)
        return sorted({datetime.date.fromtimestamp(h * 3600).isoformat() for h, in rows}, reverse=True)

    def report(self, place, first, last, alert=20):
        """Everything the report page shows, for one day or several. alert = minutes a guest should not wait longer than."""
        start, end = stamp(first), stamp(last + datetime.timedelta(days=1)); D = datetime.datetime
        names = dict(self.all("SELECT camera, name FROM cameras WHERE place = ?", place))
        minutes = self.all("SELECT job, camera, minute, seconds, person_seconds, most FROM minutes WHERE place = ? AND minute >= ? AND minute < ?", place, start, end)
        events = self.all("SELECT kind, at FROM events WHERE place = ? AND at >= ? AND at < ?", place, start, end)
        seen, visits = self.plates(place, start, end), self.visits(place, start, end); figures = lambda *what: figures_of(*what, names, alert)
        def group(key):
            out = collections.defaultdict(lambda: ([], [], [], []))
            for m in minutes: out[key(D.fromtimestamp(m[2]))][0].append(m)
            for e in events: out[key(D.fromtimestamp(e[1]))][1].append(e)
            for p in seen: out[key(D.fromtimestamp(p["at"]))][2].append(p)
            for v in visits: out[key(D.fromtimestamp(v["sat_at"]))][3].append(v)
            return out
        by_day, by_hour = group(lambda d: d.date()), group(lambda d: d.hour)
        days = [first + datetime.timedelta(days=n) for n in range((last - first).days + 1)]
        out = dict(place=place, days=[dict(date=d.isoformat(), **figures(*by_day.get(d, ([], [], [], [])))) for d in days],
                   hours=[dict(hour=h, **figures(*by_hour[h])) for h in sorted(by_hour)], scores=scores(seen), changed=changed(seen),
                   visits_checked=dict(marked=sum(v["truth"] is not None for v in visits), right=sum(v["truth"] == "right" for v in visits)),
                   hands=[dict(at=a, minutes=round(s / 60, 1), ins=i, outs=o, program_ins=pi, program_outs=po) for a, s, i, o, pi, po in
                          self.all("SELECT at, seconds, ins, outs, program_ins, program_outs FROM hands WHERE place = ? AND at >= ? AND at < ? ORDER BY at", place, start, end)])
        out["summary"] = summary(figures(minutes, events, seen, visits), out["hours"])
        return out


def result(p):
    """The result that counts: the AI's, or what a person changed it to. The AI's own answer stays in verdict."""
    return {"good": "ok", "bad": "flagged"}.get(p["truth"], p["verdict"]) if p["verdict"] in ("ok", "flagged", "unsure", "unclear", "unknown") else p["verdict"]


def figures_of(minutes, events, seen, visits, names, alert):
    """One day, one hour or everything together. None = that part was not measured."""
    def time_of(job):
        cams = collections.defaultdict(lambda: [0.0, 0.0, 0])
        for j, cam, _, seconds, person_seconds, most in minutes:
            if j == job: c = cams[cam]; c[0] += seconds; c[1] += person_seconds; c[2] = max(c[2], most)
        return {cam: c for cam, c in cams.items() if c[0] >= 1}
    n = collections.Counter(kind for kind, _ in events); out = dict(door=None, tables=None, queue=None, people=[], plates=None)
    if doors := time_of("door"):                      # two doors: the time they were measured on average
        out["door"] = dict(minutes=round(sum(c[0] for c in doors.values()) / len(doors) / 60, 1), entries=n["entry"], exits=n["exit"], broken=n["broken"])
    if (rooms := time_of("tables")) or visits:
        waits = sorted(v["waited"] for v in visits if v["waited"] is not None)
        out["tables"] = dict(minutes=round(sum(c[0] for c in rooms.values()) / max(1, len(rooms)) / 60, 1), visits=len(visits), measured=len(waits),
                             middle=round(float(np.median(waits)), 1) if waits else None, slowest=waits[-1] if waits else None,
                             late=sum(w > alert for w in waits), unseen=len(visits) - len(waits))
    if queues := time_of("queue"):
        s, p, most = (sum(c[0] for c in queues.values()), sum(c[1] for c in queues.values()), max(c[2] for c in queues.values()))
        # average wait = people waiting / people served a minute (research/03). Fewer than 5 served says nothing.
        out["queue"] = dict(minutes=round(s / 60, 1), average=round(p / s, 1), most=most, served=n["served"], alarms=n["alarm"],
                            wait=round((p / s) / (n["served"] / (s / 60))) if n["served"] >= 5 else None)
    out["people"] = [dict(cam=cam, name=names.get(cam, f"Camera {cam}"), minutes=round(c[0] / 60, 1), average=round(c[1] / c[0], 1), most=c[2])
                     for cam, c in sorted(time_of("people").items())]
    if (counter := time_of("plates")) or seen:
        v = collections.Counter(result(p) for p in seen); left = v["not_checked"] + v["waiting"]
        out["plates"] = dict(minutes=round(sum(c[0] for c in counter.values()) / 60, 1), seen=len(seen) - v["no_plate"], checked=len(seen) - left - v["no_plate"],
                             flagged=v["flagged"], unsure=v["unsure"], unchecked=left)
    return out


def changed(seen):
    """How many plates the AI gave a clear result for, and how many of those results a person changed."""
    clear = [p for p in seen if p["verdict"] in ("ok", "flagged")]
    return dict(clear=len(clear), changed=sum(result(p) != p["verdict"] for p in clear))


def scores(seen):
    """How often each AI was right, by the marks of the person at the screen."""
    table = {}
    def note(ai, says_bad, p):
        s = table.setdefault(ai, dict(ai=ai, marked=0, right=0, alarms=0, missed=0, dish_marked=0, dish_right=0))
        if p["truth"] and says_bad is not None:
            really = p["truth"] == "bad"; s["marked"] += 1; s["right"] += says_bad == really
            s["alarms"] += says_bad and not really; s["missed"] += really and not says_bad
        return s
    for p in seen:
        if not p["first"] or p["verdict"] in ("no_plate", "waiting", "not_checked"): continue
        ai = p["first"]["ai"]; alone = bool(plates.bad(p["first"])) if p["verdict"] != "unclear" else None
        s = note(ai + " alone" if p["checker"] in ("claude", "api") else ai, alone, p)
        if p["dish_ok"] is not None: s["dish_marked"] += 1; s["dish_right"] += p["dish_ok"]
        if p["checker"] in ("claude", "api"): note("Both looks together", {"ok": False, "flagged": True}.get(p["verdict"]), p)
    return list(table.values())


def summary(f, hours):
    def long(m): return f"{int(m // 60)} h {int(m % 60)} min" if m >= 60 else many(max(1, round(m)), "minute", "minutes")
    say = []
    if d := f["door"]:
        best = max((h for h in hours if h["door"]), key=lambda h: h["door"]["entries"], default=None)
        say.append(f"{many(d['entries'], 'person', 'people')} walked in" + (f", most of them from {clock(best['hour'])} to {clock(best['hour'] + 1)}" if best and best["door"]["entries"] else "") +
                   f" (door measured for {long(d['minutes'])}).")
    if (g := f["tables"]) and g["visits"]:
        say.append((f"Guests waited about {many(max(1, round(g['middle'])), 'minute', 'minutes')} for their food, {many(max(1, round(g['slowest'])), 'minute', 'minutes')} at most "
                    f"({g['measured']} of {many(g['visits'], 'visit', 'visits')} measured)." if g["measured"] else f"{many(g['visits'], 'visit', 'visits')} at the tables, no wait could be measured yet."))
    if q := f["queue"]:
        say.append(f"On average {q['average']:g} people waited in the queue, {q['most']} at most" + (f", for about {many(max(1, q['wait']), 'minute', 'minutes')}." if q["wait"] is not None else "."))
    if p := f["plates"]:
        say.append(f"{many(p['seen'], 'plate', 'plates')} seen, {p['checked']} checked" + (f", {p['flagged']} with a problem." if p["checked"] else "."))
    return " ".join(say) or "Nothing was measured."


# ---------------------------------------------------------------- the part that runs all day
class Watch:
    """One job of one camera: how often to look, at which part of the picture, and what to do with the people found."""
    job, every, rank, size, limit, longest = "people", 1.0, 2, 640, .3, 5.0      # .4 missed many seated guests (real clips, 30 Dec)
    def __init__(self, cam, name, feed):
        self.cam, self.name, self.feed, self.next, self.cut = cam, name, feed, 0, (0, 0, 1, 1)
        self.at = self.last = self.seen = None; self.gaps = collections.deque(maxlen=40)
        self.counts = collections.deque(maxlen=5)

    def look(self, looker):
        got = self.feed.fresh(1.5 if self.rank < 2 else 3.0)
        if not got:
            if self.at: self.blind()
            self.at = None; return
        if got[1] != self.last: self.one(got, looker)

    def one(self, got, looker):
        self.last = got[1]; found = looker.daily.finder.look(got[0], self.size, self.cut, self.limit); self.seen = (got[0], found)
        if self.at and got[1] - self.at > self.longest: self.blind(); self.at = None
        self.use(found, got[1], looker)
        if self.at:
            gap = got[1] - self.at; self.gaps.append(gap)
            people = self.now()
            if people is not None: looker.note(self.job, self.cam, gap, people)
        self.at = got[1]

    def use(self, found, t, looker): self.counts.append(len(found))
    def blind(self): self.counts.clear(); self.gaps.clear(); self.seen = None
    def working(self): return bool(self.at and time.time() - self.at < max(3.0, 3 * self.every))
    def now(self):
        """The middle of the last five looks. None = not measured, also when the looking itself has stopped."""
        return int(np.median(self.counts)) if self.counts else None
    def pace(self):
        """Seconds between two looks as planned, or as slow as the camera itself sends its pictures."""
        return max(self.every, float(np.median(self.feed.gaps)) if self.feed.gaps else 0)
    def looks(self): return round(1 / max(.01, float(np.mean(self.gaps))), 1) if len(self.gaps) > 5 else None


class DoorWatch(Watch):
    """A fast walker is in the doorway for less than a second, and 5 looks a second missed up to one in six on our practice
    video (28 Dec). So: 10 looks a second, 5 on a slow computer, and pictures that came while it was busy are looked at too."""
    job, every, rank, size, limit, longest = "door", .1, 0, 320, .2, 1.2
    def __init__(self, cam, name, feed, d, quick=True):
        super().__init__(cam, name, feed); self.every = .1 if quick else .2; self.door, self.wanted = None, 0; feed.follow()
        self.make = lambda r: Door(d["line"], d["inside"], d["depth"], r, round(1 / self.every))
    def look(self, looker):
        got = self.feed.fresh(1.5)
        if got and not self.door: self.door = self.make(ratio(got[0])); self.cut = self.door.cut
        if not got:
            if self.at: self.blind()
            self.at = None; return
        if self.wanted > time.time() + 1: self.wanted = 0      # the clock of the laptop was set back
        for f, t in list(self.feed.past)[-round(1.5 / max(.02, self.apart())):]:
            behind = time.time() - t
            if t < self.wanted or behind > 1.5: continue
            step = self.every if behind < .5 else .2     # far behind: fewer looks, so it catches up
            self.wanted = max(self.wanted + step, t + step / 2); self.one((f, t), looker)
    def apart(self): return float(np.median(self.feed.gaps)) if self.feed.gaps else .07
    def use(self, found, t, looker):
        for kind, at in self.door.see(found, t): looker.daily.book.event(looker.place, self.cam, kind, at)
    def blind(self): super().blind(); self.door.blind()
    def now(self): return 0


class QueueWatch(Watch):
    job, every, rank, size, limit, longest = "queue", .5, 1, 320, .2, 3.0
    def __init__(self, cam, name, feed, q, alarm_at):
        super().__init__(cam, name, feed); self.make = lambda r: Queue(q["area"], q["window"], r, alarm_at); self.queue = None
    def look(self, looker):
        if not self.queue:
            got = self.feed.fresh()
            if not got: return
            self.queue = self.make(ratio(got[0])); self.cut = self.queue.cut
        super().look(looker)
    def use(self, found, t, looker):
        for kind, at in self.queue.see(found, t):
            if kind != "alarm" or looker.daily.features["alarm"]: looker.daily.book.event(looker.place, self.cam, kind, at)
    def blind(self): super().blind(); self.queue.blind()
    def now(self): return self.queue.waiting if self.queue else None


class TablesWatch(Watch):
    """Looks every 2 seconds who sits at the tables, and every 5 seconds at the table tops in a full-size picture."""
    job, every, rank, size, limit, longest = "tables", 2.0, 2, 640, .3, 1e9        # tables.py decides itself what a gap means
    def __init__(self, cam, name, feed, tables, full, check):
        super().__init__(cam, name, feed); self.tables, self.full, self.check = tables, full, check
        self.room = None; self.visit = {}; self.answers = collections.deque(); self.top_at = 0; self.shown = None
    def look(self, looker):
        if self.feed.ended and self.visit:            # a recorded clip is over: who still waits can't be measured
            for number in self.visit.values(): looker.daily.book.visit(number, why="The clip ended while they waited.")
            self.visit = {}
        if not self.room:
            got = self.feed.fresh()
            if not got: return
            self.room = Tables(self.tables, ratio(got[0]), False); self.cut = self.room.cut
        super().look(looker)
    def use(self, found, t, looker):
        while self.answers: self.keep(self.room.answered(*self.answers.popleft(), t), looker)
        self.keep(self.room.see(found, t), looker)
        got = self.full.fresh(15)
        if got and got[1] > self.top_at and t - self.top_at >= 5:
            self.top_at = got[1]; self.room.ask = self.check.can_ask(); self.keep(self.room.top(picture(got[0]), found, t), looker)
        self.shown = self.room.state(t)
    def keep(self, events, looker):
        book = looker.daily.book
        for e in events:
            n, kind = e["table"], e["kind"]
            if kind == "sat": self.visit[n] = book.sat(looker.place, self.cam, n, self.tables[n]["name"], e["at"]); continue
            number = self.visit.get(n)
            if not number: continue
            if kind == "ask": self.check.ask(number, e["k"], e["before"], e["now"], lambda answer, n=n, k=e["k"]: self.answers.append((n, k, answer)))
            elif kind == "drink": book.visit(number, drink_at=e["at"])
            elif kind == "food": book.visit(number, food_at=e["at"], sure=e["sure"])
            elif kind == "lost": book.visit(number, why=e["why"])
            elif kind == "left": book.visit(number, left_at=e["at"]); del self.visit[n]
    def blind(self):
        super().blind()
        if self.room: self.room.blind(time.time())
    def working(self): return super().working() and bool(self.full.fresh(15))
    def too_far(self):
        """Tables on which a plate is too small to be seen. The clock would run on although the food is there."""
        f = self.full.latest
        if not f: return []
        W, H = f[0].height * ratio(f[0]), f[0].height; long = lambda a: max(np.hypot((a[i][0] - a[i-1][0]) * W, (a[i][1] - a[i-1][1]) * H) for i in range(4))
        return [t["name"] for t in self.tables if long(t["area"]) * PLATE_SHARE < PLATE_PIXELS]
    def now(self): return sum(s["state"] in ("sitting", "eating") for s in self.shown) if self.shown else None
    def items(self, alert):
        """Every table for the page. No picture = nobody knows, never "free"."""
        ok = self.working() and self.shown; rows = self.room.state(time.time()) if ok else [dict(table=n, name=t["name"], state="unknown", since=None, waited=None, sure=None) for n, t in enumerate(self.tables)]
        for r in rows:
            if r["state"] == "eating" and r["waited"] is not None and r["waited"] * 60 < BROUGHT: r["waited"] = r["sure"] = None
        return [dict(r, cam=self.cam, late=bool(r["waited"] is not None and r["waited"] > alert)) for r in rows]


class Counter(Plates):
    """The plate watcher. Every new plate goes to the desk that has it checked. A photo without food or a dish (a cloth, a hand) is
    thrown away and not counted. The limit was chosen on the counter clip of 28 Dec: 32 of 40 photos with a plate kept, 101 of 105 others thrown away."""
    LIMIT = .1
    def __init__(self, cam, name, light, full, area, desk, food):
        self.cam, self.name, self.desk, self.food, self.skipped = cam, name, desk, food, 0; super().__init__(light, full); self.area = area
    def plate(self, img):
        try: score = self.food(img)
        except RuntimeError: score = 1                # the finder failed: better a photo too many than a plate lost
        if score < self.LIMIT: self.skipped += 1; return
        k = min(1, 1024 / max(img.shape[:2]))
        self.desk.offer(jpeg(cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else img, 90), time.time())
    def working(self): return bool(self.light.fresh() and self.full.fresh(15))
    def state(self): return self.light.state if self.light.state != "ok" else self.full.state


class Looker(threading.Thread):
    """Looks at one camera after the other. When there is too much to do, the door and the queue go first."""
    def __init__(self, daily, place, watches, counter):
        super().__init__(daemon=True)
        self.daily, self.place, self.watches, self.counter = daily, place, watches, counter
        self.halt, self.trouble, self.unsaved = False, None, {}
        self.start()

    def note(self, job, cam, seconds, people=0):
        row = self.unsaved.setdefault((job, cam, int(time.time() // 60) * 60), [0.0, 0.0, 0])
        row[0] += seconds; row[1] += seconds * people; row[2] = max(row[2], people)

    def save(self):
        rows, self.unsaved = self.unsaved, {}
        if not rows: return
        try: self.daily.book.add([(self.place, *key, *row) for key, row in rows.items()]); self.trouble = None
        except sqlite3.Error as e:
            self.unsaved = rows; self.trouble = f"The numbers can't be saved ({type(e).__name__}). Is the disk full?"

    def on(self, w): return self.daily.features[{"door": "walkins"}.get(w.job, w.job)]

    def run(self):
        # asks Windows not to fall asleep while this program counts. It changes no setting and ends with the program.
        ctypes.windll.kernel32.SetThreadExecutionState(ctypes.c_uint(0x80000001))
        saved = counter_at = time.time()
        while not self.halt:
            t = time.time()
            for w in self.watches:
                if not self.on(w) and w.at: w.blind(); w.at = None      # switched off: from here on not measured
            due = [w for w in self.watches if t >= w.next and self.on(w)]
            if due:
                w = min(due, key=lambda w: (w.rank, w.next)); w.next = max(w.next + w.every, t + w.every / 2)
                try: w.look(self)
                except sqlite3.Error as e: self.trouble = f"The numbers can't be saved ({type(e).__name__}). Is the disk full?"
                except Exception as e:                # for example a graphics driver that restarted
                    self.trouble = f"The people counter stopped ({type(e).__name__}) and is starting again."
                    time.sleep(5)
                    try: self.daily.finder = Finder(); self.trouble = None
                    except (Exception, SystemExit): pass
                if not self.daily.finder.graphics: time.sleep((time.time() - t) * .3)      # leave the processor some air
            if t - counter_at >= 1 and (c := self.counter):
                c.on = self.daily.features["plates"]
                if c.on and c.working() and t - counter_at <= 5: self.note("plates", c.cam, t - counter_at)
                counter_at = t
            if t - saved >= SAVE_EVERY: self.save(); saved = t
            if not due: time.sleep(.01)
        self.save()
        ctypes.windll.kernel32.SetThreadExecutionState(ctypes.c_uint(0x80000000))


# ---------------------------------------------------------------- setup once, then run
def points(v, n):
    p = [[min(1.0, max(0.0, float(x))), min(1.0, max(0.0, float(y)))] for x, y in v]
    if len(p) != n: raise ValueError
    return p


def corners(v, what):
    p = in_order(points(v, 4)); area = abs(sum(p[i][0] * p[(i+1) % 4][1] - p[(i+1) % 4][0] * p[i][1] for i in range(4))) / 2
    if area < .001: raise Problem(f"Draw a larger area for {what}.")
    return p


class Daily(Test):
    def __init__(self, folder, clips_at=ROOT / "recordings"):
        folder.mkdir(parents=True, exist_ok=True); self.clips_at, self.clips = clips_at, {}
        self.folder, self.file, self.key_file, self.book = folder, folder / "setup.json", folder / "ai-keys.json", Book(folder / "numbers.db")
        self.looker = self.desk = self.setup = self.note = self.hand = None; self.starting, self.marking = False, {}
        self.features = dict.fromkeys(FEATURES, True)
        super().__init__()
        if self.file.exists():
            self.starting = True; threading.Thread(target=self.resume, daemon=True).start()

    def clear(self):
        super().clear(); self.looker = self.desk = self.hand = None; self.marking = {}

    def resume(self):
        """Go on with the saved setup, for example after a restart."""
        self.starting = True
        try:
            s = json.loads(self.file.read_text(encoding="utf-8"))
            login = (s["user"], open_up(s["password"])) if s["mode"] == "real" else None
            with self.lock:
                self.clear(); self.mode, self.addresses, self.login = s["mode"], s.get("recorders", []), login
                self.clips = {int(cam): name for cam, name in s.get("clips", {}).items()}
                if gone := [self.clips[c["cam"]] for c in s["cameras"] if not Path(self.url(c["cam"], False)).exists()] if self.mode == "clips" else []:
                    self.clear(); self.note = f"This clip is no longer in the folder {self.clips_at.name}: {', '.join(gone)}. Please set it up once more."; return
                self.begin(s)
        except (OSError, ValueError, KeyError, TypeError):
            self.clear(); self.note = "The saved setup can't be opened on this computer. Please set it up once more."
        finally: self.starting = False

    def keys(self):
        """Keys for an AI: typed in here, or (free AI only) already set on this computer."""
        try: typed = {k: open_up(v) for k, v in json.loads(self.key_file.read_text()).items()}
        except (OSError, ValueError, AttributeError, TypeError): typed = {}
        return {**plate_ai.keys_on_this_computer(), **typed}

    def add_key(self, key, claude):
        if claude:
            if not key.startswith("sk-ant-"): raise Problem("This does not look like a key for the Claude API.")
            kind, works, name = "claude", plates.ClaudeApi(key).works(), "Claude"
        else:
            kind = plate_ai.kind_of(key)
            if not kind: raise Problem("This does not look like an OpenRouter key or a Google Gemini key.")
            works, name = plate_ai.check_key(kind, key), plate_ai.NAMES[kind]
        if works is False: raise Problem(f"{name} refused this key. Copy it again.")
        try: kept = json.loads(self.key_file.read_text())
        except (OSError, ValueError): kept = {}
        self.key_file.write_text(json.dumps({**kept, kind: lock_up(key)}))

    def url(self, cam, full):
        return str(self.clips_at / self.clips[cam]) if self.mode == "clips" else super().url(cam, full)

    def recorded(self):
        """Clips from the recorder instead of live cameras. A clip keeps its number, so its drawings stay with it."""
        self.clips_at.mkdir(exist_ok=True); good, bad = {}, []
        for f in sorted(f for f in self.clips_at.iterdir() if f.suffix.lower() in CLIP_KINDS)[:MAX_CLIPS]:
            try:
                with open_video(str(f)) as c: good[f.name] = jpeg(picture(next(c.decode(video=0)), 480))
            except Exception: bad.append(f.name)
        cant = f"This program can't play: {', '.join(bad)}." if bad else ""
        if not good: raise Problem(cant or f"There is no clip yet. Put the video files in this folder: {self.clips_at}")
        numbers = {name: int(cam) for cam, name in ((self.setup or {}).get("clips") or {}).items()}
        free = (n for n in range(1, 1000) if n not in numbers.values())
        with self.lock:
            self.clear(); self.mode, self.scan, self.note = "clips", "done", cant or None
            self.clips = {numbers.get(name) or next(free): name for name in good}
            for cam, name in self.clips.items(): self.wall[cam] = good[name]; self.names[cam] = Path(name).stem[:40]

    def begin(self, s):
        if not self.finder: self.finder = Finder()
        for t in self.running: t.halt = True
        if self.desk: self.desk.join(3)
        self.book.end_visits(); s.setdefault("wait_alert", 20)
        self.features = {f: bool(s.get("features", {}).get(f, True)) for f in FEATURES}; self.hand = None
        t0, light, watches, extra, counter, self.desk = time.time(), {}, [], [], None, None
        if once := s["mode"] == "clips":              # each run counts from zero, and has 3 seconds to open the files
            t0 += 3; s["place"] = f"{CLIPS}, {datetime.datetime.now():%d %b %H:%M:%S}"
        if any(c["plates"] or c.get("tables") for c in s["cameras"]):
            self.desk = plates.Desk(self.book, s["place"], plates.MENUS[s.get("outlet") or s["place"]], s["checker"], s["limit"], self.keys(), self.folder, s["mode"] == "practice")
            self.desk.tables = TableCheck(self.desk); extra.append(self.desk)
        for c in s["cameras"]:                        # one connection, also when a camera has several jobs
            cam, name = c["cam"], c["name"]; feed = light[cam] = Feed(self.url(cam, False), started=t0, once=once)
            if c["door"]: watches.append(DoorWatch(cam, name, feed, c["door"], self.finder.quick))
            if c["queue"]: watches.append(QueueWatch(cam, name, feed, c["queue"], s["alarm"]))
            if c["people"]: watches.append(Watch(cam, name, feed))
            if c["plates"] or c.get("tables"): full = Feed(self.url(cam, True), sharp=True, started=t0, once=once); extra.append(full)
            if c.get("tables"): watches.append(TablesWatch(cam, name, feed, c["tables"], full, self.desk.tables))
            if c["plates"]: counter = Counter(cam, name, feed, full, tuple(c["plates"]["area"]), self.desk, lambda img: self.finder.food(img)); extra.append(counter)
            self.book.name(s["place"], cam, name)
        self.looker = Looker(self, s["place"], watches, counter)
        self.running = [*light.values(), *extra, self.looker]; self.setup, self.note = s, None

    def save(self):
        new = self.file.with_suffix(".new"); new.write_text(json.dumps(self.setup, indent=1), encoding="utf-8"); new.replace(self.file)

    def look_full(self, cam):
        """One full picture of a camera, to draw on."""
        if cam not in self.wall: raise Problem("Choose cameras from the pictures.")
        try:
            with open_in_turn(self.url(cam, True)) as c: self.marking[cam] = jpeg(picture(next(c.decode(video=0)), 1600), 88)
        except Problem: raise
        except Exception as e:
            raise Problem("The recorder refused the login." if is_refusal(e) else "This camera gave no picture. Try again, or choose another one.")

    def save_and_begin(self, d):
        cameras = []
        for c in d.get("cameras") or []:
            cam = int(c["cam"]); door, queue, counter, seats = c.get("door"), c.get("queue"), c.get("plates"), c.get("tables")
            if cam not in self.wall: raise Problem("Choose cameras from the pictures.")
            name = str(c.get("name") or "").strip()[:40] or self.camera_name(cam)
            if door:
                line = points(door["line"], 2)
                if abs(line[0][0] - line[1][0]) + abs(line[0][1] - line[1][1]) < .03: raise Problem(f"Draw a longer door line on {name}.")
                door = dict(line=line, inside=1 if int(door["inside"]) > 0 else -1, depth=min(1.5, max(.03, float(door.get("depth") or .35))))
            if queue: queue = dict(area=corners(queue["area"], "the queue"), window=corners(queue["window"], "the ticket window"))
            if counter: counter = dict(area=list(box(counter["area"])))
            if seats:
                if len(seats) > MAX_TABLES: raise Problem(f"Draw at most {MAX_TABLES} tables on {name}.")
                seats = [dict(name=str(t.get("name") or "").strip()[:30] or f"Table {n}", area=corners(t["area"], f"table {n} on {name}")) for n, t in enumerate(seats, 1)]
            if door or queue or counter or seats or c.get("people"):
                cameras.append(dict(cam=cam, name=name, people=bool(c.get("people")), door=door or None, queue=queue or None, plates=counter or None, tables=seats or None))
        if not cameras: raise Problem("Choose at least one camera and what it should do.")
        if len({c["cam"] for c in cameras}) != len(cameras): raise Problem("A camera is chosen twice.")
        if len(cameras) > MAX_CAMERAS_USED: raise Problem(f"Choose at most {MAX_CAMERAS_USED} cameras.")
        if sum(bool(c["plates"]) for c in cameras) > 1: raise Problem("Choose one camera for the serving counter.")
        if sum(bool(c["queue"]) for c in cameras) > 1: raise Problem("Choose one camera for the queue.")
        if sum(bool(c["tables"]) for c in cameras) > MAX_TABLE_CAMERAS: raise Problem(f"Choose at most {MAX_TABLE_CAMERAS} cameras for the tables.")
        place = "Practice" if self.mode == "practice" else str(d.get("place"))
        if self.mode != "practice" and place not in PLACES: raise Problem("Choose which outlet this is.")
        checker = str(d.get("checker") or "nobody") if any(c["plates"] or c["tables"] for c in cameras) else "nobody"
        if checker not in plates.CHECKERS: raise Problem("Choose who checks the food.")
        if checker in ("free", "api"):
            if key := str(d.get("key") or "").strip(): self.add_key(key, checker == "api")
            have = self.keys()
            if checker == "api" and "claude" not in have: raise Problem("The company's Claude key is missing. Paste it in the box.")
            if checker == "free" and not have.keys() - {"claude"}: raise Problem("The free AI needs a key. Paste it in the box, or choose another way.")
        s = dict(mode=self.mode, place=place, cameras=cameras, checker=checker, limit=self.number(d.get("limit", 20), 0, 1000, "how many checks a day"),
                 alarm=self.number(d.get("alarm", 5), 2, 50, "how many people give an alarm"),
                 wait_alert=self.number(d.get("wait_alert", 20), 5, 90, "after how many minutes a table waits too long"), features=self.features)
        if self.mode == "real": s.update(recorders=self.addresses, user=self.login[0], password=lock_up(self.login[1]))
        if self.mode == "clips": s.update(outlet=place, clips=self.clips)
        with self.lock: self.begin(s); self.save()

    @staticmethod
    def number(v, low, high, what):
        if not low <= int(v) <= high: raise Problem(f"Fill in {what}: a number from {low} to {high}.")
        return int(v)

    def feature(self, name, on):
        if name not in FEATURES or not self.setup: raise Problem("This part is not built yet.")
        self.features[name] = bool(on); self.setup["features"] = self.features; self.save()

    def set_limit(self, limit):
        self.setup["limit"] = self.number(limit, 0, 1000, "how many checks a day"); self.save()
        if self.desk: self.desk.limit = self.setup["limit"]

    def by_hand(self, do):
        """A person counts at the door for a while. Then both counts are written down side by side."""
        h, now = self.hand, time.time()
        if do == "start":
            if not any(w.job == "door" for w in self.looker.watches): raise Problem("Draw the door first.")
            self.hand = dict(started=now, taps=[]); return
        if not h: raise Problem("Press Start first.")
        if do in ("in", "out"): h["taps"].append(do)
        elif do == "undo": h["taps"][-1:] = []
        elif do == "stop":
            self.hand = None; place = self.looker.place; n = [self.book.count(place, k, h["started"], now + 1) for k in ("entry", "exit")]
            if now - h["started"] >= 10: self.book.do("INSERT INTO hands VALUES (?,?,?,?,?,?,?)", h["started"], place, now - h["started"], h["taps"].count("in"), h["taps"].count("out"), *n)

    def live(self, cam):
        """The door as it is now, without boxes, for the person who counts by hand. Only during that count."""
        w = next((w for w in self.looker.watches if w.cam == cam and w.job == "door"), None); got = w and self.hand and w.feed.fresh()
        return jpeg(picture(got[0], 720), 75) if got else None

    def change(self):
        """Back to choosing cameras. The numbers stay. If the recorder doesn't answer, the counting goes on."""
        if self.mode == "practice": self.practice()
        elif self.mode == "clips": self.recorded()
        elif any(getattr(t, "refused", False) for t in self.running): self.clear()      # ask for the login again
        else: self.connect(self.addresses, *self.login)

    def step(self):
        return "starting" if self.starting else "run" if self.looker else "choose" if self.wall else "start"

    def view(self, cam):
        """The newest picture of a camera with the drawings on it, and a yellow box around every person."""
        c = next((c for c in self.setup["cameras"] if c["cam"] == cam), None) if self.setup and self.looker else None
        if not c: return None
        seen = [w for w in self.looker.watches if w.cam == cam and w.seen and w.working()]; feed = next((w.feed for w in seen), None)
        if seen: frame, people = seen[0].seen[0], [b for w in seen for b in w.seen[1]]
        else:
            k = self.looker.counter; got = k.light.fresh() if k and k.cam == cam else None
            if not got: return None
            frame, people = got[0], []
        img = picture(frame, 1280); h, w = img.shape[:2]; at = lambda p: (int(p[0] * w), int(p[1] * h))
        for b in people: person_box(img, b)
        def lines(pts, colour): cv2.polylines(img, [np.array([at(p) for p in pts], np.int32)], len(pts) > 2, colour, 3, cv2.LINE_AA)
        if d := c["door"]:
            lines(d["line"], (0, 160, 230)); (x1, y1), (x2, y2) = [(p[0] * w, p[1] * h) for p in d["line"]]
            dx, dy = x2 - x1, y2 - y1; m = ((x1 + x2) / 2, (y1 + y2) / 2); q = d["inside"] * .4       # towards the inside
            cv2.arrowedLine(img, (int(m[0]), int(m[1])), (int(m[0] - dy * q), int(m[1] + dx * q)), (0, 160, 230), 3, cv2.LINE_AA)
        if q := c["queue"]: lines(q["area"], (224, 125, 37)); lines(q["window"], (200, 60, 160))
        for t in c.get("tables") or []: lines(t["area"], (90, 60, 220))
        if p := c["plates"]: a, b, u, v = p["area"]; lines([(a, b), (u, b), (u, v), (a, v)], (0, 160, 224))
        return jpeg(img)

    def status(self):
        s, k = self.setup, self.looker; today = datetime.date.today()
        out = dict(step=self.step(), mode=self.mode, scan=self.scan, note=self.note, saved=self.file.exists(), today=today.isoformat(),
                   hour=datetime.datetime.now().hour, network=network(), recorders=self.addresses, keys=[],
                   wall=[dict(PRACTICE[c] if self.mode == "practice" else {}, cam=c, name=self.names[c]) for c in sorted(self.wall)],
                   setup=s and {key: s.get(key) for key in ("place", "outlet", "mode", "cameras", "checker", "limit", "alarm", "wait_alert")})
        if not k:
            if out["step"] == "choose": out["keys"] = [plate_ai.NAMES.get(key, "Claude API") for key in self.keys()]
            return out
        now, start, f = time.time(), stamp(today), self.features; day = self.book.report(k.place, today, today, s["wait_alert"])["days"][0]
        door = [w for w in k.watches if w.job == "door"]; queue = next((w for w in k.watches if w.job == "queue"), None); c, desk = k.counter, self.desk
        rooms = [w for w in k.watches if w.job == "tables"]
        live = dict(door=None, tables=None, queue=None, plates=None, people=[dict(cam=w.cam, name=w.name, now=w.now() if w.working() else None) for w in k.watches if w.job == "people"])
        if door:
            d = day["door"] or dict(minutes=0, entries=None, exits=None, broken=0); crossings = (d["entries"] or 0) + (d["exits"] or 0)
            live["door"] = dict(d, working=all(w.working() for w in door), warn=crossings + d["broken"] >= 10 and d["broken"] > .1 * crossings)
        if rooms:
            g = day["tables"] or dict(minutes=0, visits=0, measured=0, middle=None, slowest=None, late=0); check = desk.tables
            live["tables"] = dict(g, working=all(w.working() for w in rooms), alert_at=s["wait_alert"], checker=desk.checker, state=check.says(), limit=desk.limit, alone=not check.can_ask(),
                                  used=check.used(), items=[i for w in rooms for i in w.items(s["wait_alert"])])
        if queue:
            q = day["queue"] or {}; ok = queue.working() and queue.queue
            live["queue"] = dict(working=bool(ok), waiting=queue.now() if ok else None, wait=queue.queue.wait(now) if ok else dict(state="none", minutes=None, served=0),
                                 alarm_since=queue.queue.alarm_since if ok and f["alarm"] else None, alarm_at=s["alarm"], served=q.get("served", 0),
                                 alarms=q.get("alarms", 0), minutes=q.get("minutes", 0))
        if c:
            p = day["plates"] or dict(seen=0, checked=0, flagged=0, unsure=0, unchecked=0)
            live["plates"] = dict(p, working=c.working(), name=c.name, checker=desk.checker, state=desk.says(), limit=desk.limit, used=desk.used(), items=desk.newest())
        jobs = collections.defaultdict(list)
        for w in k.watches: jobs[w.cam].append(w)
        cameras = []
        for cam in s["cameras"]:
            ws = jobs[cam["cam"]]; plate = c if cam["plates"] else None; feed = ws[0].feed if ws else plate.light; state = plate.state() if plate else feed.state
            slow = next((w for w in ws if k.on(w) and (w.looks() or 99) < (.8 if w.job == "door" else .7) / w.pace() and w.working()), None)
            if state == "ok" and slow: state = f"Too slow: {slow.looks()} looks a second instead of {1 / slow.pace():.2g}. Use fewer cameras."
            far = next((w.too_far() for w in ws if w.job == "tables"), [])
            if state == "ok" and far: state = f"Too far away for the food clock: {', '.join(far)}. A plate is too small there. Leave out the table, or use a closer camera."
            idle = not any(k.on(w) for w in ws) and not (plate and f["plates"])
            cameras.append(dict(cam=cam["cam"], name=cam["name"], jobs=[w.job for w in ws] + (["plates"] if plate else []), state="Switched off" if idle and state == "ok" else state,
                                working=all(w.working() for w in ws if k.on(w)) and (not plate or not f["plates"] or plate.working()), looks=ws[0].looks() if ws else None,
                                refused=feed.refused or bool(plate and plate.full.refused)))
        feeds = [w.feed for w in k.watches] + ([c.light] if c else [])
        out.update(ended=all(f.ended for f in feeds), place=k.place, days=self.book.days(k.place), trouble=k.trouble, cpu=self.cpu, chip=self.finder.name, features=f, live=live, cameras=cameras,
                   hand=self.hand and dict(started=self.hand["started"], ins=self.hand["taps"].count("in"), outs=self.hand["taps"].count("out")))
        return out

    def mark(self, d):
        """The person at the screen says what was true."""
        truth, dish_ok = d.get("truth", ...), d.get("dish_ok", ...)
        if truth not in (..., None, "good", "bad") or dish_ok not in (..., None, True, False): raise ValueError
        number = int(d["id"]); self.book.mark(self.looker.place, number, truth, dish_ok)
        if self.desk: self.desk.mark(number, truth, dish_ok)

    def plates_of(self, date):
        rows = self.book.plates(self.looker.place, stamp(date), stamp(date + datetime.timedelta(days=1)))
        return [dict(p, photo=bool(self.desk and (p["id"] in self.desk.plates or (self.desk.folder / f"{p['id']}.jpg").exists()))) for p in rows]

    def visits_of(self, date): return self.book.visits(self.looker.place, stamp(date), stamp(date + datetime.timedelta(days=1)))

    def table(self, first, last):
        """The numbers of every hour as a file for Excel. Empty = not measured."""
        out = io.StringIO(); w = csv.writer(out)
        w.writerow(["Date", "Hour from", "Door minutes measured", "Walked in", "Walked out", "Table minutes measured", "Visits to a table", "Visits with a measured wait",
                    "Wait for food, middle (minutes)", "Wait for food, slowest (minutes)", "Waited too long", "Queue minutes measured", "Waiting on average", "Waiting at most",
                    "Served", "Average wait (minutes)", "Queue alarms", "Counter minutes measured", "Plates seen", "Checked", "With a problem", "Unsure", "Not checked"])
        for n in range((last - first).days + 1):
            day = first + datetime.timedelta(days=n)
            for h in self.book.report(self.looker.place, day, day, self.setup["wait_alert"])["hours"]:
                d, g, q, p = (h[x] or {} for x in ("door", "tables", "queue", "plates"))
                w.writerow([day.isoformat(), clock(h["hour"]), *(d.get(x) for x in ("minutes", "entries", "exits")), *(g.get(x) for x in ("minutes", "visits", "measured", "middle", "slowest", "late")), *(q.get(x) for x in ("minutes", "average", "most", "served", "wait", "alarms")),
                            *(p.get(x) for x in ("minutes", "seen", "checked", "flagged", "unsure", "unchecked"))])
        return out.getvalue().encode("utf-8-sig")


class DailyPage(Page):
    def do_GET(self):
        if self.headers.get("Host") not in self.hosts: return self.give({"error": "no"}, code=403)
        u, t = urlparse(self.path), self.test; q = {k: v[0] for k, v in parse_qs(u.query).items()}
        day = lambda k: datetime.date.fromisoformat(q[k])
        def span():
            a, b = day("from"), day("to")
            if not 0 <= (b - a).days <= 92: raise ValueError
            return a, b
        try:
            if u.path == "/": self.give((HERE / "dashboard.html").read_bytes(), "text/html; charset=utf-8")
            elif u.path == "/status": self.give(t.status())
            elif u.path == "/wall": self.shot(t.wall.get(int(q["cam"])))
            elif u.path == "/marking": self.shot(t.marking.get(int(q["cam"])))
            elif u.path == "/menu":
                if q["menu"] not in plates.MENUS.values(): raise ValueError
                self.shot((ROOT / "menu" / q["menu"] / f"{int(q['n'])}.jpg").read_bytes())
            elif not t.looker: self.give({"error": "it is not counting"}, code=404)
            elif u.path == "/view": self.shot(t.view(int(q["cam"])))
            elif u.path == "/live": self.shot(t.live(int(q["cam"])))
            elif u.path == "/visits": self.give(t.visits_of(day("date")))
            elif u.path == "/plate": self.shot(t.desk.photo(int(q["id"])) if t.desk else None)
            elif u.path == "/plates": self.give(t.plates_of(day("date")))
            elif u.path == "/report": self.give(t.book.report(t.looker.place, *span(), t.setup["wait_alert"]))
            elif u.path == "/csv":
                a, b = span(); data = t.table(a, b); self.send_response(200)
                for k, v in (("Content-Type", "text/csv; charset=utf-8"), ("Content-Length", str(len(data))), ("Cache-Control", "no-store"),
                             ("Content-Disposition", f'attachment; filename="smart-camera-{a}-to-{b}.csv"')): self.send_header(k, v)
                self.end_headers(); self.wfile.write(data)
            else: self.give({"error": "not found"}, code=404)
        except (KeyError, ValueError, FileNotFoundError): self.give({"error": "not found"}, code=404)
        except OSError: pass                          # the browser went away

    def shot(self, data): self.give(data, "image/jpeg") if data else self.give({"error": "no picture"}, code=404)

    def act(self, t, path, d):
        if path in ("/practice", "/clips", "/connect", "/begin") and t.step() == "run": raise Problem("It is already counting.")
        if path in ("/feature", "/limit", "/hand", "/mark", "/visit", "/change") and not t.looker: raise Problem("It is not counting yet.")
        if path == "/connect": t.connect([str(a) for a in d["addresses"]], str(d.get("user", "")), str(d.get("password", "")))
        elif path == "/clips": t.recorded()
        elif path == "/look": t.look_full(int(d["cam"]))
        elif path == "/begin": t.save_and_begin(d)
        elif path == "/mark": t.mark(d)
        elif path == "/visit":
            if d.get("truth") not in (None, "right", "wrong"): raise ValueError
            t.book.mark_visit(t.looker.place, int(d["id"]), d["truth"])
        elif path == "/feature": t.feature(str(d["name"]), d["on"])
        elif path == "/limit": t.set_limit(d["limit"])
        elif path == "/hand": t.by_hand(str(d["do"]))
        elif path == "/change": t.change()
        elif path == "/resume": t.resume()
        elif path in ("/practice", "/stop"): return super().act(t, path, d)
        else: return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8766); ap.add_argument("--no-open", action="store_true")
    ap.add_argument("--data", type=Path, default=ROOT / "data"); ap.add_argument("--clips", type=Path, default=ROOT / "recordings")
    a = ap.parse_args(); address = f"http://127.0.0.1:{a.port}"
    server = Server.at(a.port, DailyPage)             # first, so a second copy can't count the same people twice
    if not server:
        print(f"The smart camera is already running: {address}\nYou can close this window.")
        if not a.no_open: webbrowser.open(address)
        return
    DailyPage.test, DailyPage.hosts = Daily(a.data, a.clips), (f"127.0.0.1:{a.port}", f"localhost:{a.port}")
    print(f"The smart camera is open in your browser: {address}\nKeep this window open. It counts until you close it.")
    if not a.no_open: webbrowser.open(address)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    if DailyPage.test.looker: DailyPage.test.looker.halt = True; DailyPage.test.looker.join(5)


if __name__ == "__main__":
    main()
