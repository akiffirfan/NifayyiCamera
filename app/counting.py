"""Counts walk-ins at a door, and the people waiting in a queue. It gets boxes of people, never pictures.

It follows people by where they are only. It does not look at faces or clothes, and it forgets a person 2 seconds
after losing them. The rules and starting values come from research/03. Change one value at a time, and test each
change on the same recorded clip (app/tests/test_counting.py).

All points are shares of the picture. x is multiplied by the picture's shape (`ratio`) before anything is measured,
so a step to the side counts the same as a step up.
"""
import collections, math, statistics

import numpy as np, supervision as sv
from trackers import ByteTrackTracker

# following people
STRONG, WEAK = .5, .2                                # score to start a new person, score to keep one that is half hidden
REMEMBER, SAME_PLACE = 1.5, 2.0                      # seconds a lost person is looked for; seconds a new one there is the same
# the door
FIRST_SIDE, NEW_SIDE, SHORTEST = 2, 3, 4             # looks in a row on the first side, on the new side, looks in total
CAME_BACK = 3.0                                      # back through the door within this time: the first count is undone
REACH, BESIDE, POST = 1.5, .75, .15                  # how far the sides reach and stick out, in door widths; slack at the posts
# the queue
STAY, SMOOTH = 5.0, 10.0                             # seconds before somebody counts as waiting; the middle of the last 10 s
SERVED, GONE = 8.0, 3.0                              # seconds at the window, seconds away from it
ON_FOR, OFF_FOR, GAP, QUIET = 45.0, 60.0, 2, 600.0   # the alarm: on after, off after, fewer people to go off, no new alarm within
BLOCK, FEWEST, CLOSED, ENOUGH = 900.0, 5, 300.0, 300.0   # the wait: last 15 min, 5 served, 5 min nobody served, 5 min measured
LONGEST_GAP = 3.0                                    # no look for longer than this = that time was not measured
BODY = .45                                           # room above the floor area for the whole person, in picture heights


class Tracks:
    """Gives every person a number that stays the same from look to look.
    ByteTrack (by Roboflow) follows the boxes. When it loses somebody and finds them again as a new person in the same
    place, the old number is kept here: turning around in a doorway would otherwise count wrong."""
    def __init__(self, looks):
        self.tracker = ByteTrackTracker(frame_rate=looks, lost_track_buffer=round(REMEMBER * 30), minimum_consecutive_frames=2,
                                        track_activation_threshold=STRONG, high_conf_det_threshold=STRONG)
        self.names, self.seen, self.last = {}, {}, None     # ByteTrack's number -> ours; ours -> (box, time)

    def update(self, people, t, ratio):
        if self.last is not None and t <= self.last: return []
        self.last = t; p = np.array([q[:5] for q in people if q[4] >= WEAK], np.float32).reshape(-1, 5)
        got = self.tracker.update(sv.Detections(xyxy=p[:, :4] * 1000, confidence=p[:, 4]), timestamp=t)
        found = [(int(n), tuple(float(v) / 1000 for v in b)) for n, b in zip(got.tracker_id, got.xyxy) if n >= 0]
        here = {self.names[n] for n, _ in found if n in self.names}; out = []
        for n, box in found:
            if n not in self.names:
                old = [(apart(box, was, ratio), number) for number, (was, at) in self.seen.items()
                       if number not in here and apart(box, was, ratio) < .15 + .6 * min(t - at, 1)]
                self.names[n] = min(old)[1] if old else n; here.add(self.names[n])
            out.append((self.names[n], box))
        self.seen.update((number, (box, t)) for number, box in out)
        self.seen = {k: v for k, v in self.seen.items() if t - v[1] <= SAME_PLACE}
        self.names = {k: v for k, v in self.names.items() if v in self.seen}
        return out


def apart(a, b, ratio):
    """How far apart two people stand, in body heights. Somebody much smaller or larger is not the same person."""
    h, k = a[3] - a[1], b[3] - b[1]; (x, y), (u, v) = feet(a), feet(b)
    return math.hypot((x - u) * ratio, y - v) / h if .7 < h / max(k, 1e-6) < 1.4 else math.inf


def feet(box): return (box[0] + box[2]) / 2, box[3]


def cut_around(points, ratio):
    """The part of the picture the finder looks at: the floor area, room for the bodies above it, and made square."""
    xs, ys = [p[0] * ratio for p in points], [p[1] for p in points]
    a, b, c, d = max(0, min(xs) - .08), max(0, min(ys) - BODY), min(ratio, max(xs) + .08), min(1, max(ys) + .04)
    if c - a < d - b:                                # the finder works on a square, so extra width costs nothing
        w = min(d - b, ratio); a = min(max(0, (a + c - w) / 2), ratio - w); c = a + w
    else: b = max(0, d - (c - a))
    return a / ratio, b, c / ratio, d


# ---------------------------------------------------------------- walk-ins
class Walk:
    """What is known about one person near the door."""
    def __init__(self, region):
        self.first = self.region = region; self.side = self.before = self.at = None
        self.run = self.looks = 0; self.through = False; self.counted = -math.inf


class Door:
    """A strip of floor in the doorway. Somebody counts when they were clearly on one side, came through, and are clearly
    on the other side. Turning back in the strip counts nothing."""
    def __init__(self, line, inside, depth, ratio, looks=5):
        self.line, self.inside, self.half, self.ratio, self.looks = line, inside, depth / 2, ratio, looks
        (x1, y1), (x2, y2) = line; self.x, self.y, self.dx, self.dy = x1 * ratio, y1, (x2 - x1) * ratio, y2 - y1
        self.length2 = self.dx ** 2 + self.dy ** 2; far = self.half + REACH
        self.cut = cut_around([(max(0, min(1, x)), max(0, min(1, y))) for x, y in (self.point(u, d) for u in (-POST, 1 + POST) for d in (-far, far))], ratio)
        self.blind()

    def point(self, u, d):
        """From door widths along and away from the line, back to a point in the picture."""
        d *= self.inside; return (self.x + u * self.dx - d * self.dy) / self.ratio, self.y + u * self.dy + d * self.dx

    def place(self, p):
        """Where a point is: along the line (0 = first post, 1 = second post) and away from it (+ = inside)."""
        px, py = p[0] * self.ratio - self.x, p[1] - self.y
        return (px * self.dx + py * self.dy) / self.length2, (self.dx * py - self.dy * px) / self.length2 * self.inside

    def region(self, u, d):
        if abs(d) < self.half: return "strip" if -POST <= u <= 1 + POST else None
        return ("in" if d > 0 else "out") if abs(d) <= self.half + REACH and -BESIDE <= u <= 1 + BESIDE else None

    def see(self, people, t):
        events = []; self.people = self.tracks.update(people, t, self.ratio)
        for number, box in self.people:
            u, d = self.place(feet(box)); r = self.region(u, d)
            w = self.known.get(number) or self.known.setdefault(number, Walk(r))
            if w.at and w.at[1] * d < 0:              # stepped over the line since the last look: between the posts?
                (u0, d0) = w.at; w.through |= -POST <= u0 + (u - u0) * d0 / (d0 - d) <= 1 + POST
            w.through |= r == "strip"; w.at, w.seen, w.region = (u, d), t, r; w.looks += 1
            if r not in ("in", "out"): w.run = 0; continue
            w.run = w.run + 1 if r == w.before else 1; w.before = r
            if w.run < (NEW_SIDE if w.side else FIRST_SIDE): continue
            if w.side and r != w.side and w.through and w.looks >= SHORTEST:
                if t - w.counted < CAME_BACK: events.append(("undo", w.counted)); w.counted = -math.inf
                else: events.append(("entry" if r == "in" else "exit", t)); w.counted = t
            w.side, w.through = r, False
        for number, w in list(self.known.items()):
            if t - w.seen > SAME_PLACE:
                del self.known[number]
                if w.looks >= SHORTEST and "strip" in (w.first, w.region): events.append(("broken", t))   # lost or found in the doorway
        return events

    def blind(self): self.tracks = Tracks(self.looks); self.known = {}; self.people = []


# ---------------------------------------------------------------- the queue
class Queue:
    """Counts heads in the queue and people served at the window. The wait = waiting / served per minute."""
    def __init__(self, area, window, ratio, alarm_at=5):
        self.area, self.window, self.ratio, self.alarm_at = in_order(area), in_order(window), ratio, alarm_at
        self.cut = cut_around([*area, *window], ratio)
        self.heads = collections.deque(); self.served = collections.deque(); self.alarmed = None; self.blind()

    def blind(self):
        self.tracks = Tracks(2); self.known = {}; self.spells = {}; self.recent = collections.deque(); self.people = []
        self.waiting = self.alarm_since = self.many = self.few = self.last = self.busy = None

    def see(self, people, t):
        if self.last is not None and t - self.last > LONGEST_GAP: self.blind()
        if self.last is None: self.lost = t
        events, found, at_window = [], self.tracks.update(people, t, self.ratio), []; self.people = []
        for number, box in found:
            p = feet(box); s = self.known.get(number)
            new = s is None; s = s or self.known.setdefault(number, dict(since=None, last=None, born=False)); s["seen"] = t
            what = "passing"
            if within(p, self.window): at_window.append(number); what = "window"
            elif within(p, self.area):
                # somebody who appears in the middle of the queue was there already, if we just started or lost one there
                if s["since"] is None or t - s["last"] > SAME_PLACE: s.update(since=t, born=new and t - self.lost <= SMOOTH)
                s["last"] = t
                if s["born"] or t - s["since"] >= STAY: what = "waiting"
            s["what"] = what; self.people.append((number, box, what))
        for number in [k for k, s in self.known.items() if t - s["seen"] > SAME_PLACE]:
            if self.known.pop(number)["what"] == "waiting": self.lost = t
        n = sum(w == "waiting" for *_, w in self.people)
        self.heads.append((t, n, t - self.last if self.last is not None else 0)); self.last = t
        while self.heads[0][0] <= t - BLOCK: self.heads.popleft()
        self.recent.append((t, n))
        while self.recent[0][0] <= t - SMOOTH: self.recent.popleft()
        self.waiting = statistics.median_low([k for _, k in self.recent]) if len(self.recent) >= 3 else None
        self.at_the_window(at_window, t, events)
        self.watch(t, events)
        return events

    def at_the_window(self, here, t, events):
        """Served = stood in the window spot for 8 seconds, then was gone for 3."""
        for number in here: self.spells.setdefault(number, [t, t])[1] = t
        for number, (start, last) in list(self.spells.items()):
            if t - last < GONE: continue
            del self.spells[number]
            if last - start >= SERVED: self.served.append(last); events.append(("served", last))
        while self.served and self.served[0] <= t - BLOCK: self.served.popleft()

    def watch(self, t, events):
        """The alarm: enough people for 45 seconds. Off again only when it has been clearly shorter for a minute."""
        n = self.waiting
        if n is None: return
        self.many = (self.many if self.many is not None else t) if n >= self.alarm_at else None
        self.few = (self.few if self.few is not None else t) if n <= max(0, self.alarm_at - GAP) else None
        self.busy = (self.busy if self.busy is not None else t) if n else None
        if self.alarm_since is None and self.many is not None and t - self.many >= ON_FOR:
            self.alarm_since = t
            if not self.alarmed or t - self.alarmed[0] >= QUIET or n >= self.alarmed[1] + 3: events.append(("alarm", t)); self.alarmed = (t, n)
        elif self.alarm_since is not None and self.few is not None and t - self.few >= OFF_FOR: self.alarm_since = None

    def wait(self, t):
        block = [h for h in self.heads if h[0] > t - BLOCK]; seconds = sum(h[2] for h in block)
        served = sum(s > t - BLOCK for s in self.served); out = dict(state="none", minutes=None, served=served)
        if self.waiting is None or seconds < ENOUGH: return out
        if self.busy is not None and t - max(self.busy, self.served[-1] if self.served else -math.inf) >= CLOSED: out["state"] = "closed"
        elif served < FEWEST: out["state"] = "few"
        else: out.update(state="ok", minutes=round(sum(n * s for _, n, s in block) / served / 60))
        return out


def in_order(corners):
    """The corners around their middle, so an area never folds over itself when two corners are dragged past each other."""
    x, y = sum(p[0] for p in corners) / len(corners), sum(p[1] for p in corners) / len(corners)
    return sorted(corners, key=lambda p: math.atan2(p[1] - y, p[0] - x))


def within(p, corners):
    odd = False
    for (x1, y1), (x2, y2) in zip(corners, corners[1:] + corners[:1]):
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < x1 + (p[1] - y1) / (y2 - y1) * (x2 - x1): odd = not odd
    return odd
