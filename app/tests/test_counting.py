"""Checks the counting rules on made-up walks, without video.  python\\python.exe app\\tests\\test_counting.py

People walk on a floor in metres, with 8 cm of wobble. A pretend camera turns them into boxes, as the person finder
would. This checks the rules, not the finder: that needs the hand count at the real door.
"""
import math, random, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np
import counting
from counting import Door, Queue

RATIO, DOOR, STRIP = 16 / 9, 1.2, .8                 # the door is 1.2 m wide, the strip 0.8 m deep
WOBBLE, EACH = .08, 200
failed = []


def check(what, ok, seen=""):
    print(("PASS  " if ok else "FAIL  ") + what + (f": {seen}" if seen != "" else ""), flush=True)
    if not ok: failed.append(what)


class Camera:
    """A camera in the room. X runs along the door, Y into the room, Z up."""
    def __init__(self, at, to, zoom=.8):
        self.at = np.array(at, float); f = np.array(to, float) - self.at; f /= np.linalg.norm(f)
        r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); self.axes = np.array([r, np.cross(f, r), f]); self.zoom = zoom

    def point(self, x, y, z=0):
        a, b, c = self.axes @ (np.array([x, y, z], float) - self.at); return .5 + self.zoom * a / c / RATIO, .5 + self.zoom * b / c

    def box(self, x, y, score=.8, tall=1.7):
        p = [self.point(x + i, y + j, k) for i in (-.25, .25) for j in (-.12, .12) for k in (0, tall)]
        xs, ys = zip(*p); return max(0, min(xs)), max(0, min(ys)), min(1, max(xs)), min(1, max(ys)), score


FRONT, SIDE = Camera((.6, 6, 3), (.6, .8, .7)), Camera((-2.6, 4.2, 3), (.6, .6, .8))


def door(camera, looks=5):
    line = [camera.point(0, 0), camera.point(DOOR, 0)]; (x1, y1), (x2, y2) = line; x, y = camera.point(.6, 1)
    inside = 1 if (x2 - x1) * RATIO * (y - y1) - (y2 - y1) * (x - x1) * RATIO > 0 else -1
    flat = Door(line, inside, 1, RATIO)                # how deep 0.8 m of floor looks from this camera
    return Door(line, inside, flat.place(camera.point(.6, STRIP / 2))[1] - flat.place(camera.point(.6, -STRIP / 2))[1], RATIO, looks)


def walk(rng, camera, paths, looks=5):
    """paths: for each person a list of (time, x, y); in between they walk straight. Gives the events."""
    d = door(camera, looks); out = []; end = max(p[-1][0] for p in paths); t = 0
    while t < end + 2:
        people = []
        for p in paths:
            if not p[0][0] <= t <= p[-1][0]: continue
            x, y = (np.interp(t, [q[0] for q in p], [q[i] for q in p]) for i in (1, 2))
            people.append(camera.box(x + rng.gauss(0, WOBBLE), y + rng.gauss(0, WOBBLE), rng.uniform(.3, .9) if t > p[0][0] + .5 else .8))
        out += d.see(people, t); t += 1 / looks * rng.uniform(.9, 1.1)
    return out


def total(events):
    """What stays after the undos: (entries, exits, broken)."""
    undone = [t for e, t in events if e == "undo"]
    return tuple(sum(e == k and t not in undone for e, t in events) for k in ("entry", "exit", "broken"))


def through(rng, a=-1.8, b=2.4, speed=1.2, x=None, start=0.0):
    x = rng.uniform(.3, .9) if x is None else x; return [(start, x, a), (start + abs(b - a) / speed, x + rng.uniform(-.1, .1), b)]


def door_checks():
    for where, camera, looks in [(f"camera {w}, {n} looks a second", c, n) for n in (10, 5) for w, c in (("in front", FRONT), ("at an angle", SIDE))]:
        rng = random.Random(1)
        def many(paths): return [total(walk(rng, camera, paths(), looks)) for _ in range(EACH)]
        def say(got): return f"entries {sum(g[0] for g in got)}, exits {sum(g[1] for g in got)}, broken {sum(g[2] for g in got)}, of {EACH}"
        got = many(lambda: [through(rng)]); check(f"walked in, {where}", sum(g[:2] == (1, 0) for g in got) >= .99 * EACH, say(got))
        got = many(lambda: [through(rng, 2.4, -1.8)]); check(f"walked out, {where}", sum(g[:2] == (0, 1) for g in got) >= .99 * EACH, say(got))
        got = many(lambda: [through(rng, speed=2)]); check(f"walked in fast, {where}", sum(g[:2] == (1, 0) for g in got) >= .97 * EACH, say(got))
        got = many(lambda: [[(0, .6, -1.8), (1.5, .6, 0), (2.5, .6, .1), (4, .6, -1.8)]])
        check(f"turned back in the doorway, {where}", all(g[:2] == (0, 0) for g in got), say(got))
        got = many(lambda: [[(0, .6, -1.8), (1.6, .6, .1), (2.6, .6, 1.3), (4.2, .6, -.6), (5.2, .6, -1.8)]])
        check(f"looked in and left within 3 seconds, {where}", sum(g[:2] == (0, 0) for g in got) >= .97 * EACH, say(got))
        got = many(lambda: [through(rng, x=.3), through(rng, x=.95, start=rng.uniform(0, .3))])
        check(f"two people side by side, {where}", sum(g[:2] == (2, 0) for g in got) >= .97 * EACH, say(got))
        got = many(lambda: [[(0, 2.0, 1.6), (2.2, 1.95, -.9)]])
        check(f"walked past the end of the door line, {where}", sum(g[:2] == (0, 0) for g in got) >= .99 * EACH, say(got))
    rng = random.Random(2)
    got = [total(walk(rng, SIDE, [[(0, .6, -1.5), (1, .6, -STRIP / 2), (61, .6, -STRIP / 2), (62, .6, -1.5)]])) for _ in range(EACH // 4)]
    check("stood 60 seconds on the edge of the strip", all(g[:2] == (0, 0) for g in got), f"{sum(sum(g[:2]) for g in got)} counted, of {len(got)}")
    d = door(FRONT); t = 0
    for y in np.arange(-1.6, -.1, .24): d.see([FRONT.box(.6, y)], t); t += .2
    d.blind(); got = []
    for y in np.arange(-.1, 2.4, .24): got += d.see([FRONT.box(.6, y)], t); t += .2
    for _ in range(10): got += d.see([], t); t += .2
    check("picture lost in the doorway: nothing counted, one broken", total(got) == (0, 0, 1), got)
    for camera in (FRONT, SIDE):
        l, top, r, low = door(camera).cut; whole = [camera.box(x, y) for x in (.1, 1.1) for y in (-1.2, 0, 1.2)]
        check("the finder sees whole people around the door", all(b[0] >= l - .01 and b[1] >= top - .01 and b[2] <= r + .01 and b[3] <= low + .02 for b in whole),
              f"part of the picture {(r - l) * RATIO:.2f} by {low - top:.2f} picture heights")


# ---------------------------------------------------------------- the queue: 3 m long, the window at its end
AREA = [(0, 1), (4.5, 1), (4.5, 2.2), (0, 2.2)]; WINDOW = [(-1.2, 1), (0, 1), (0, 2.2), (-1.2, 2.2)]
HIGH = Camera((1.7, 7.5, 3.2), (1.7, 1.6, .8))


def queue(**how): return Queue([HIGH.point(*p) for p in AREA], [HIGH.point(*p) for p in WINDOW], RATIO, **how)


class Line:
    """Plays a queue: who stands where, twice a second."""
    def __init__(self, seed=3, **how): self.q = queue(**how); self.t = 0.0; self.events = []; self.rng = random.Random(seed)
    def run(self, seconds, waiting=0, window=False, extra=lambda s: []):
        """waiting people stand 70 cm apart; one more at the window if asked for."""
        start = self.t
        while self.t - start < seconds:
            spots = [(.4 + .7 * i, 1.6) for i in range(waiting)] + ([(-.6, 1.6)] if window else []) + extra(self.t - start)
            self.events += self.q.see([HIGH.box(x + self.rng.gauss(0, .04), y + self.rng.gauss(0, .04), self.rng.uniform(.4, .9)) for x, y in spots], self.t)
            self.t += .5
        return self
    def count(self, what): return sum(e == what for e, _ in self.events)


def queue_checks():
    for n in (0, 1, 3, 6):
        s = Line().run(20, n); check(f"{n} people waiting", s.q.waiting == n, s.q.waiting)
    s = Line().run(3); most = 0
    for _ in range(12): s.run(4.6, 0, extra=lambda a: [(6 - 1.3 * a, 1.6)]); s.run(2); most = max(most, s.q.waiting)
    check("12 people walked past, not waiting", most == 0, f"at most {most} waiting")

    s = Line().run(5)
    for _ in range(10): s.run(20, 2, True); s.run(4, 2)
    check("10 people served one after the other", s.count("served") == 10, s.count("served"))
    s = Line().run(5)
    for _ in range(10): s.run(5, 0, True); s.run(4)
    check("10 people only 5 seconds at the window: not served", s.count("served") == 0, s.count("served"))
    s = Line().run(5).run(10, 0, True); s.q.tracks.tracker.tracks = []; s.run(10, 0, True).run(6)
    check("the tracker gives somebody at the window a new number: served once", s.count("served") == 1, s.count("served"))

    s = Line().run(20, 5); early = s.q.alarm_since; s.run(40, 5); on = s.q.alarm_since
    check("alarm goes on after 45 seconds with 5 waiting", early is None and on is not None and 45 <= on <= 55, on)
    s.run(30, 5).run(50, 3); still = s.q.alarm_since; s.run(25, 3)
    check("alarm goes off after 60 seconds with 3 waiting", still is not None and s.q.alarm_since is None, "off")
    s.run(70, 5); check("back within 10 minutes: alarm shows, no second message", s.q.alarm_since is not None and s.count("alarm") == 1, s.count("alarm"))
    s = Line().run(400, 4); check("4 people: no alarm", s.count("alarm") == 0 and s.q.alarm_since is None)

    w = s.q.wait(s.t); check("people wait and nobody is served for 5 minutes: closed", w["state"] == "closed", w)
    s = Line().run(100, 2); check("too early to tell the wait", s.q.wait(s.t)["state"] == "none", s.q.wait(s.t))
    s = Line().run(5)
    for _ in range(3): s.run(60, 2, True); s.run(60, 2)
    check("3 served: too few to time", s.q.wait(s.t)["state"] == "few", s.q.wait(s.t))
    s = Line()                                        # 15 minutes: 21 served, 4 waiting = 21 / 15 = 1.4 a minute, 2.9 minutes
    for _ in range(21): s.run(36, 4, True); s.run(900 / 21 - 36, 4)
    w = s.q.wait(s.t); check("the wait: 4 waiting, 1.4 served a minute = 3 minutes", (w["state"], w["minutes"]) == ("ok", 3) and w["served"] in (20, 21), w)

    s = Line().run(70, 5); s.q.blind()
    check("picture lost: not measured, never 0", s.q.waiting is None and s.q.alarm_since is None and s.q.wait(s.t)["state"] == "none")
    s = Line().run(20, 3); s.t += 30; s.run(.5, 3); check("30 seconds without a look: starts again as not measured", s.q.waiting is None)
    s.run(5, 3); check("picture back: people who were there count at once", s.q.waiting == 3, s.q.waiting)
    bow = Queue([(.1, .5), (.5, .8), (.5, .5), (.1, .8)], [(.6, .5), (.8, .5), (.8, .8), (.6, .8)], RATIO)
    check("corners dragged past each other still make one area", counting.within((.3, .75), bow.area) and counting.within((.12, .65), bow.area))


# ---------------------------------------------------------------- the time of a picture, when the network is not steady
def time_checks():
    from types import SimpleNamespace as Picture
    from camera_test import Feed
    def play(arrivals):
        """arrivals: (the camera's own clock, when it arrived). Gives the times the program works with."""
        feed = Feed.__new__(Feed); feed.shift = None; return [feed.taken(Picture(time=own), now) for own, now in arrivals]
    steady = [(i * .1, 1000 + i * .1) for i in range(100)]; got = play(steady)
    check("steady pictures keep their time", max(abs(g - now) for g, (_, now) in zip(got, steady)) < .06)
    burst = [(own, 1000 + math.ceil(own / .8) * .8) for own, _ in steady]; got = play(burst); steps = np.diff(got[10:])
    check("pictures that come in bundles every 0.8 s are 0.1 s apart again", steps.min() > .05 and steps.max() < .15, f"{steps.min():.2f} to {steps.max():.2f} s")
    got = play(steady + [(10 + i * .1, 1025 + i * .1) for i in range(50)]); check("15 seconds without pictures stay 15 seconds", 14.8 < got[100] - got[99] < 15.3 and got[-1] <= 1029.95, round(got[100] - got[99], 1))
    got = play(steady + [(i * .1, 1012 + i * .1) for i in range(50)]); check("the camera starts again: the clock goes on", 1011.9 < got[100] <= 1012.05 and min(np.diff(got)) > 0, got[100])


def sleep_checks():
    """The laptop slept, or its clock was changed: the practice videos go on at once, at normal speed."""
    import time
    from camera_test import ROOT, Feed
    feeds = [Feed(str(ROOT / "videos" / "door-light.mp4")), Feed(str(ROOT / "videos" / "tables-full.mp4"), True)]
    def goes_on(wait):
        time.sleep(wait); since = time.time(); n = len(seen); time.sleep(3)
        return all(f.latest and f.latest[1] > since - 12 for f in feeds) and 20 < len(seen) - n < 60, len(seen) - n
    seen = []; keep = feeds[0].keep; feeds[0].keep = lambda f: (seen.append(1), keep(f))
    for what, hours in (("at the start", 0), ("after six hours of sleep", 6.2), ("after the clock was set back an hour", -1)):
        for f in feeds: f.started -= hours * 3600; f.latest = None
        ok, n = goes_on(9); check(f"the practice videos play {what}", ok, f"{n} door pictures in 3 s")
    for f in feeds: f.halt = True


if __name__ == "__main__":
    part = sys.argv[1] if len(sys.argv) > 1 else "all"
    if part in ("all", "door"): door_checks()
    if part in ("all", "queue"): queue_checks()
    if part in ("all", "time"): time_checks()
    if part in ("all", "sleep"): sleep_checks()
    print("ALL PASS" if not failed else f"{len(failed)} FAILED"); sys.exit(bool(failed))
