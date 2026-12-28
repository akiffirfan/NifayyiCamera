"""Measures how long guests wait for food: from sitting down until the food is on the table.

One clock for each table, never for a person. It gets boxes of people from the light copy, and now and then a full-size
picture for the table tops. It does not look at faces or clothes. The rules come from research/04. Change one value at a
time, and run app/tests/test_tables.py after each change.

A guest is somebody who stays in one spot at the table. Food is something new and still on the table top, compared with
the picture from when these guests sat down. If a time can't be known well enough, the wait is "not measured".

All points are shares of the picture. x is multiplied by the picture's shape (`ratio`) before anything is measured.
"""
import collections, math

import cv2, numpy as np

from counting import in_order

# who sits at the table
SCORE = .3                                           # half hidden guests get low scores
DROP, REACH, KEEP = .85, 1.1, .2                     # in shoulder widths: from the top of the head down to table height, how far
                                                     # from the table top somebody may sit, and how much nearer a second table must be
SIT, BLOCKS, OFTEN = 90.0, 3, 1 / 3                  # a guest is seen in a third of the looks in each 30 seconds of 90
SPOT = .8                                            # the same spot, in shoulder widths
HIDDEN, NOBODY = 90.0, 30.0                          # looking back for the first look: a guest hidden this long, nobody at all this long
LEFT, CLEARED = 180.0, 60.0                          # nobody for this long = they left; sooner when the dishes are gone too
AWAY = 50.0                                          # nobody for this long: whoever sits down then may be somebody new
SEEN_IN, SEEN = 30.0, 4                              # looks with somebody in 30 seconds. Fewer is a passer-by
AT_START = 60.0                                      # somebody seen this soon after the start was there before
LONGEST_GAP = 60.0                                   # no picture for longer: the running waits can't be measured
# the table top
PIXELS, FLAT = 9600, 1.7                             # size of the small copy; a camera from above presses the depth together
CHANGED, SAME = 28, 14                               # steps of 255: something else is there; it did not move
STILL, STILL_BOX = 3, 6                              # pictures in a row, on the open table and inside a person's box
COVER_IN, COVERED, ARMS = 20.0, .2, .4               # covered = in a fifth of the looks of 20 seconds behind somebody; arms = in two fifths
# Plate-sized, as a share of the table top. Measured with the largest circle that fits into the new thing, because an arm
# or a phone can have the area of a small plate but is narrow. A table top is .5 m2 (two seats) to 1.35 m2 (six seats). A plate of
# 26 cm fills 11% to 4% of it. A phone, a glass or an arm (7 to 9 cm wide) stays under 1.3%. 2.5% lies between them.
PLATE = .025
TOGETHER = .05                                       # or several small things (bowls, drinks), only when an AI checks them
LIGHT = .75                                          # more than this changed at once: the light or the camera, not food
EARLY, EATEN = 120.0, 15 * 60.0                      # but it may have been: nothing else for this long = not measured
SURE = 60.0                                          # without an AI the thing must lie there for a minute (an arm does not)
QUESTIONS, ASK_GAP = 4, 60.0
LOOK_ANYWAY = 600.0, 900.0, 1200.0                    # still waiting: ask once more, the camera may have missed the food
UNSURE = 120.0                                       # the table was hidden longer than this when the food came
LONGEST = 90 * 60.0                                  # nothing seen for this long: the food was missed
GREY = (128, 128, 128)
TOO_EARLY = "Something was put on the table in the first two minutes. It may have been the food."


class Visit:
    def __init__(self, at, seen, measured=True):
        self.at, self.seen, self.measured = at, seen, measured      # measured = False: this wait can't be known (any more)
        self.ref = self.before = self.question = self.drink = self.food = self.sure = self.dish = None
        self.asked = 0; self.last_ask = -math.inf; self.first = self.early = self.empty = None; self.chairs = []; self.anyway = 0; self.missed = None


class Table:
    def __init__(self, table, ratio):
        self.name = table["name"]; self.area = np.array([(x * ratio, y) for x, y in in_order(table["area"])], np.float32)
        a = self.area; sides = [math.hypot(*(a[i] - a[i - 1])) for i in range(4)]; self.long = max(sides)
        deep = [math.hypot(d[0], d[1] * FLAT) for d in (a[1] - a[0], a[2] - a[1], a[3] - a[2], a[0] - a[3])]
        shape = min(2.5, max(.4, (deep[0] + deep[2]) / max(deep[1] + deep[3], 1e-6)))
        self.w = round(math.sqrt(PIXELS * shape)); self.h = round(PIXELS / self.w)
        self.flat = np.array([(0, 0), (self.w, 0), (self.w, self.h), (0, self.h)], np.float32)
        self.middle = a.mean(0); self.wide = self.middle + (a - self.middle) * 1.1
        self.visit = None; self.free = None; self.looks = collections.deque(); self.k = 0; self.masks = {}; self.forget_top()

    def forget_top(self):
        self.clean = self.last = self.run = self.other = None     # clean = the table top without arms: only what lay still
        self.gain = 1.0; self.hist = collections.deque(maxlen=120)                                 # ten minutes of small copies
        self.cleans = collections.deque(maxlen=20); self.photos = collections.deque(maxlen=20)     # one every 15 s

    def away(self, p):
        """How far a point is from the table top, 0 = on it."""
        return max(0.0, -cv2.pointPolygonTest(self.area, (float(p[0]), float(p[1])), True))

    def small(self, img):
        """The table top seen straight from above, small, in colour."""
        H = img.shape[0]; a = self.area * H; x, y = np.maximum(np.floor(a.min(0)).astype(int) - 2, 0)
        u, v = np.ceil(a.max(0)).astype(int) + 3; part = img[y:v, x:u]; k = min(1, 2 * max(self.w, self.h) / max(part.shape[:2]))
        if k < 1: part = cv2.resize(part, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        m = cv2.getPerspectiveTransform((a - (x, y)).astype(np.float32) * k, self.flat)
        return cv2.GaussianBlur(cv2.warpPerspective(part, m, (self.w, self.h), borderMode=cv2.BORDER_REPLICATE), (3, 3), 0).astype(np.float32)


class Tables:
    def __init__(self, tables, ratio, ask):
        self.ratio, self.ask = ratio, ask             # the main program may switch ask at any time
        self.tables = [Table(t, ratio) for t in tables]
        self.people = collections.deque(); self.last = self.start = None; self.late = []
        # room for the people around every table: a standing guest behind it, chairs at the sides and in front
        a = min(t.area[:, 0].min() - .9 * t.long for t in self.tables); b = min(t.area[:, 1].min() - 1.2 * t.long for t in self.tables)
        c = max(t.area[:, 0].max() + .9 * t.long for t in self.tables); d = max(t.area[:, 1].max() + .9 * t.long for t in self.tables)
        a, b, c, d = max(0, a), max(0, b), min(ratio, c), min(1, d)
        if c - a < d - b: w = min(d - b, ratio); a = min(max(0, (a + c - w) / 2), ratio - w); c = a + w      # the finder works on a square
        else: h = min(c - a, 1); b = min(max(0, (b + d - h) / 2), 1 - h); d = b + h
        self.cut = float(a / ratio), float(b), float(c / ratio), float(d)

    # ------------------------------------------------------------ people
    def spot(self, box):
        """Where somebody is at table height, and how wide the shoulders are. Measured down from the head, because the
        head is nearly always seen, while the table hides the legs."""
        w = min((box[2] - box[0]) * self.ratio, .75 * (box[3] - box[1]))
        return (box[0] + box[2]) / 2 * self.ratio, box[1] + DROP * w, w

    def at_tables(self, people):
        here = [[] for _ in self.tables]
        for q in people:
            if q[4] < SCORE: continue
            s = self.spot(q); far = [(t.away(s) - (KEEP * s[2] if t.visit else 0), t.away(s), i) for i, t in enumerate(self.tables)]
            _, d, i = min(far)
            if d <= REACH * s[2]: here[i].append(s)
        return here

    def see(self, people, t):
        if self.last is not None and t <= self.last: return []
        if self.last is not None and t - self.last > LONGEST_GAP: self.gap()
        if self.start is None: self.start = t
        self.last = t; events, self.late = self.late, []
        self.people.append((t, people))
        while self.people[0][0] <= t - COVER_IN: self.people.popleft()
        for i, (table, here) in enumerate(zip(self.tables, self.at_tables(people))):
            table.looks.append((t, here))
            while table.looks[0][0] < t - 300: table.looks.popleft()
            v = table.visit
            if v is None: self.sat(i, table, table.free, t, events); continue
            seen = sum(bool(p) for at, p in table.looks if at > t - SEEN_IN) >= SEEN
            if v.empty is None:
                if seen and here: v.seen, v.chairs = t, [s for at, p in table.looks if at > t - SEEN_IN for s in p]
                elif t - v.seen > AWAY: v.empty = v.seen
            if v.empty is not None: self.back(i, table, v, here, seen, t, events)
            if table.visit is v and v.measured and v.food is None:
                if t - v.at > LONGEST: self.lose(i, v, t, "No food was seen on the table for 90 minutes.", events)
                elif v.early and t - v.early > EATEN: self.lose(i, v, t, TOO_EARLY, events)
        return events

    def back(self, i, table, v, here, seen, t, events):
        """The table was empty for more than a minute. The same guest comes back to things on the table and to the same
        chair, or the food is there. Otherwise these are new guests, so that two waits never become one."""
        if at := self.stays(table, v.empty, t):
            same = any(near(p, c) for p in here for c in v.chairs)
            if v.food is None and not self.things_left(table, v): self.left(i, table, events); self.sat(i, table, table.free, t, events); return
            if not same and v.food is None and v.measured: self.lose(i, v, at, "The guests may have changed.", events)
            v.empty, v.seen = None, t
        elif t - v.empty > LEFT + (SIT if seen else 0): self.left(i, table, events)

    @staticmethod
    def things_left(table, v):
        """Something that these guests brought or got is on the table: a phone, a glass, a bag."""
        if v.first is None: return False
        return any(edges(table.clean)[rim(b)].mean() > edges(v.first)[rim(b)].mean() for b, *_ in things(difference(table.clean, v.first) > CHANGED))

    def stays(self, table, after, t):
        """The first look of somebody who stays in one spot, or None."""
        looks = [q for q in table.looks if after is None or q[0] > after]
        if not looks or not looks[-1][1] or t - looks[0][0] < SIT * .9: return None
        blocks = [[] for _ in range(BLOCKS)]
        for at, here in looks:
            b = int((t - at) / (SIT / BLOCKS))
            if b < BLOCKS: blocks[b].append(here)
        often = lambda hit: all(len(b) >= 4 and sum(map(hit, b)) >= OFTEN * len(b) for b in blocks)
        if not often(bool): return None
        return min((self.first_look(looks, s) for s in looks[-1][1] if often(lambda here: any(near(p, s) for p in here))), default=None)

    def sat(self, i, table, after, t, events):
        """The clock starts at the first look of the person who then stays."""
        if (at := self.stays(table, after, t)) is None: return
        table.visit = v = Visit(at, t, at - self.start > AT_START)
        if v.measured: events.append(dict(kind="sat", table=i, at=at)); self.remember(table, v)

    @staticmethod
    def first_look(looks, s):
        """Back in time to the first look of this person. A waiter may stand in front of them for a while."""
        first, nobody, last = looks[-1][0], 0.0, looks[-1][0]
        for at, here in reversed(looks):
            if any(near(p, s) for p in here): first, nobody = at, 0.0
            elif not here: nobody += last - at
            last = at
            if nobody > NOBODY or first - at > HIDDEN: break
        return first

    def left(self, i, table, events):
        v = table.visit; table.visit, table.free = None, v.seen
        if v.at - self.start <= AT_START: return           # they sat before the start: nobody was told about them
        open_ = v.question and "anyway" not in v.question
        if v.measured and v.food is None and (open_ or v.early):
            self.lose(i, v, v.seen, "The guests left before the food check was answered." if open_ else TOO_EARLY, events)
        events.append(dict(kind="left", table=i, at=v.seen, food=v.food is not None))

    def lose(self, i, v, t, why, events):
        v.measured, v.question = False, None; events.append(dict(kind="lost", table=i, at=t, why=why))

    # ------------------------------------------------------------ the picture is lost
    def blind(self, t):
        if self.last is not None and t - self.last > LONGEST_GAP: self.gap()

    def gap(self):
        """Nobody knows what happened meanwhile, so everything starts again. The next look tells which waits were lost."""
        for i, table in enumerate(self.tables):
            v = table.visit
            if v and v.measured and v.food is None: self.lose(i, v, self.last, "The camera picture was lost for more than a minute.", self.late)
            table.visit = table.free = None; table.looks.clear(); table.forget_top()
        self.people.clear(); self.last = self.start = None

    # ------------------------------------------------------------ the table top
    def top(self, img, people, t):
        if self.last is None or t - self.last > COVER_IN / 2: return []    # without a fresh look an arm can't be told from food
        events, self.late = self.late, []              # `people` is the last look, which see() has already
        for i, table in enumerate(self.tables):
            hard, soft, front = self.covered(table)
            cur = table.small(img); v = table.visit
            if table.clean is None: table.clean, table.last, table.run = cur.copy(), cur, np.zeros(cur.shape[:2], int); table.other = table.run.copy()
            gain = table.gain = same_light(cur, table.clean, ~(hard | soft), table.gain); cur = cur * gain
            table.run = np.where((difference(cur, table.last) < SAME) & ~hard, table.run + 1, 0); before, table.last = table.last, cur
            # still, or something else than at the start all the time: a plate changes while somebody eats from it
            table.other = np.where((difference(cur, v.ref) > CHANGED) & ~hard, table.other + 1, 0) if v and v.ref is not None else table.other * 0
            long = np.where(soft, STILL_BOX, STILL); lay_still = (table.run >= long - 1) | (table.other >= long)
            table.clean = np.where(lay_still[..., None], cur, table.clean)
            if v is None or v.empty or v.measured and v.ref is None:
                if v is None: table.clean, table.last, table.gain = table.clean / gain, cur / gain, 1.0      # nobody waits: keep up with the daylight
                slot = int(t // 15)
                if not table.cleans or table.cleans[-1][0] != slot: table.cleans.append((slot, t, table.clean.copy()))
                if (hard | soft).mean() < .1 and (not table.photos or table.photos[-1][0] != slot):
                    table.photos.append((slot, t, cv2.imencode(".jpg", self.photo(table, img), [cv2.IMWRITE_JPEG_QUALITY, 95])[1]))
                if v and v.measured and v.ref is None: self.remember(table, v)
            table.hist.append((t, table.last.clip(0, 255).astype(np.uint8)))
            if v is None: continue
            if v.food is not None:
                gone = v.dish is not None and (difference(table.clean, v.ref)[v.dish] > CHANGED).mean() < .25
                if gone and t - v.seen > CLEARED: self.left(i, table, events)
            elif v.measured and v.ref is not None: self.look_for_food(i, table, v, img, cur, front | (difference(cur, before) > CHANGED), t, events)
        return events

    def covered(self, table):
        """Where people are over the table top. hard = a head, or somebody between the camera and the table: never judged.
        soft = the arms of somebody behind it: judged after a longer time. The third = hard at this moment."""
        m = cv2.getPerspectiveTransform(table.area, table.flat); masks = {}
        for at, people in self.people:
            if at in table.masks: masks[at] = table.masks[at]; continue
            one = masks[at] = np.zeros((2, table.h, table.w), np.uint8)
            for q in people:
                x, y, w = self.spot(q); a, b, c, d = q[0] * self.ratio, q[1], q[2] * self.ratio, q[3]
                if c < table.area[:, 0].min() or a > table.area[:, 0].max() or d < table.area[:, 1].min() or b > table.area[:, 1].max(): continue
                # in front of the table: the feet are clearly lower than its near edge, or the head is over the near half
                front = y > table.middle[1] or d > table.area[:, 1].max() + .3 * w and abs(x - table.middle[0]) < .4 * np.ptp(table.area[:, 0])
                for k, low in ((0, d if front else head(b, d, w)), (1, d)):
                    c4 = np.array([[(a, b), (c, b), (c, low), (a, low)]], np.float32)
                    cv2.fillConvexPoly(one[k], np.clip(cv2.perspectiveTransform(c4, m)[0], -4000, 4000).astype(np.int32), 1)
        table.masks = masks; hard, soft = np.sum(list(masks.values()), axis=0, dtype=np.uint16)
        return hard >= COVERED * len(masks), soft >= ARMS * len(masks), masks[self.people[-1][0]][0] > 0

    def remember(self, table, v):
        """The table top as it was when these guests sat down."""
        old = [c for c in table.cleans if c[1] <= v.at + 5] or list(table.cleans)[:1]
        if not old: return
        if old[-1][1] > v.at + UNSURE: v.measured = False; self.late.append(dict(kind="lost", table=self.tables.index(table), at=old[-1][1],
                                       why="There was no clear picture of the table when the guests sat down.")); return
        v.ref = old[-1][2] * same_light(old[-1][2], table.clean, np.ones(table.clean.shape[:2], bool), 1.0); v.ref_at = old[-1][1]; v.first = v.ref.copy()
        good = [p for p in table.photos if p[1] <= v.at + 5] or list(table.photos)[:1]
        v.before = cv2.imdecode(good[-1][2], cv2.IMREAD_COLOR) if good else None

    def look_for_food(self, i, table, v, img, cur, hidden, t, events):
        if v.before is None: v.before = self.photo(table, img)
        new = difference(table.clean, v.ref) > CHANGED
        if new.mean() > LIGHT: v.ref = table.clean.copy(); v.first = v.ref.copy(); return
        calm = ~new & (table.run > 0)                 # follow slow changes of the light on the open table, one step each time
        step = np.sign(table.clean - v.ref)[calm]; v.ref[calm] += step; v.first[calm] += step
        if v.missed and t - v.missed > SURE: self.lose(i, v, v.missed, "The food was there, but the camera missed when it came.", events); return
        if v.question or self.ask and t - v.last_ask < ASK_GAP and not v.missed: return
        found = []; there = (difference(cur, table.clean) < CHANGED) & ~hidden
        for blob, area, disc in things(new):
            if edges(table.clean)[rim(blob)].mean() < .6 * edges(v.ref)[rim(blob)].mean():       # something was taken away
                v.ref[blob] = table.clean[blob]; continue
            if there[blob].mean() >= .7: found.append((blob, area, disc))      # not while somebody is over it: the photo would not show it
        plates = [b for b, _, disc in found if disc >= PLATE]
        together = self.ask and not plates and sum(a for _, a, _ in found) >= TOGETHER
        blobs = plates or ([b for b, *_ in found] if together else [])
        if not blobs:
            due = sum(t - v.at >= s for s in LOOK_ANYWAY)
            if self.ask and due > v.anyway and hidden.mean() < .5 and not v.missed and v.empty is None and t - v.seen < SEEN_IN:
                table.k += 1; v.anyway = due; v.last_ask = t; v.question = dict(k=table.k, anyway=t)
                events.append(dict(kind="ask", table=i, k=table.k, before=v.before.copy(), now=self.photo(table, img), at=t))
            return
        whole = np.any(blobs, axis=0); times = [self.since(table, v, b) for b in blobs]; at, known = (min if plates else max)(times)
        if plates and (max(times)[0] - at > UNSURE or not any(self.one_piece(table, v, b, at) for b in blobs)): known = False    # which one is the food?
        if together and t - at > UNSURE: known = False       # a glass from long ago: the AI may see food that the camera did not notice
        if v.missed:                                  # an AI has seen the food already, only the time was missing
            if known and at <= v.missed + SEEN_IN: self.food(i, v, at, "ai", whole, events)
            return
        if not self.ask:
            if at - v.at < EARLY: v.ref[whole] = table.clean[whole]; v.early = at
            elif t - at < SURE: return
            elif known: self.food(i, v, at, "camera", whole, events)
            else: self.lose(i, v, t, "The table was hidden when the food came.", events)
            return
        if v.asked >= QUESTIONS: self.no_answer(i, v, t, events); return
        table.k += 1; v.asked += 1; v.last_ask = t
        v.question = dict(k=table.k, at=at, known=known, clean=table.clean.copy(), whole=whole)
        events.append(dict(kind="ask", table=i, k=table.k, before=v.before.copy(), now=self.photo(table, img), at=at))

    @staticmethod
    def since(table, v, blob):
        """The first picture that shows this thing, and whether the moment is known well enough."""
        now, ref = table.clean[blob], v.ref[blob]; first = table.hist[-1][0]; absent = max(v.ref_at, table.hist[0][0])
        for at, old in reversed(table.hist):
            if at < absent: break
            old = old[blob].astype(np.float32)
            if (np.abs(old - now).max(1) < CHANGED).mean() >= .5:
                if first - at <= SURE: first = at     # an arm that looked alike, long before, is not this thing
            elif (np.abs(old - ref).max(1) < CHANGED).mean() >= .6: absent = at; break
        return first, first - absent <= UNSURE

    @staticmethod
    def one_piece(table, v, blob, first):
        """A plate comes in one piece: just before nothing of it was there, soon after nearly all of it. A glass next to a
        phone, or a plate that covers half of an older glass, only looks like one thing."""
        near_to = lambda what, a, b: any((np.abs(old[blob].astype(np.float32) - what[blob]).max(1) < CHANGED).mean() >= .75 for at, old in table.hist if a <= at < b)
        return near_to(v.ref, first - SURE, first) and near_to(table.clean, first, first + SURE)

    def food(self, i, v, at, sure, whole, events):
        v.sure, v.dish, v.question = sure, whole, None; v.food = max(at, v.at)
        events.append(dict(kind="food", table=i, at=v.food, sure=sure))

    def answered(self, table, k, answer, t):
        v, events = self.tables[table].visit, []; q = v and v.question
        if not q or q["k"] != k: return []            # these guests have left, or the wait was given up
        v.question = None; a = answer or {}; seen = a.get("table_visible") != "no"
        if q.get("anyway"):
            if seen and a.get("new_food") == "yes": v.missed = q["anyway"]     # it may have come just now: a minute to notice it
            return events
        if seen and a.get("new_food") == "yes":
            if q["known"]: self.food(table, v, q["at"], "ai", q["whole"], events)
            else: self.lose(table, v, t, "The table was hidden when the food came.", events)
            return events
        if seen and a.get("new_drink") == "yes" and v.drink is None:
            v.drink = q["at"]; events.append(dict(kind="drink", table=table, at=q["at"]))
        if seen and a.get("new_food") == "no": v.ref[q["whole"]] = q["clean"][q["whole"]]       # known now, only something newer is asked about
        if self.ask and v.asked >= QUESTIONS: self.no_answer(table, v, t, events)       # without an AI the camera decides at the next picture
        return events

    def no_answer(self, i, v, t, events):
        self.lose(i, v, t, f"The food check could not say after {QUESTIONS} looks whether the food was there.", events)

    def photo(self, table, img):
        """Only the table top. Everything around it and every head is grey."""
        H, W = img.shape[:2]; a = table.wide * H; x, y = np.maximum(np.floor(a.min(0)).astype(int), 0); u, v = np.ceil(a.max(0)).astype(int) + 1
        part = img[y:v, x:u].copy(); mask = np.zeros(part.shape[:2], np.uint8)
        cv2.fillConvexPoly(mask, np.round(a - (x, y)).astype(np.int32), 1); part[mask == 0] = GREY
        for at, people in self.people:
            if at <= self.last - 6: continue          # the finder misses somebody now and then, so the last three looks
            for q in people:
                w = self.spot(q)[2]; pad = .1 * w; low = head(q[1], q[3], w)
                l, r = (q[0] * self.ratio - pad) * H - x, (q[2] * self.ratio + pad) * H - x
                part[max(0, int((q[1] - pad) * H - y)):max(0, int(low * H - y)), max(0, int(l)):max(0, int(r))] = GREY
        k = min(2, 800 / max(part.shape[:2]))
        return cv2.resize(part, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)

    # ------------------------------------------------------------ for the page
    def state(self, t):
        out = []; last = self.last; blind = last is None or t - last > LONGEST_GAP
        for i, table in enumerate(self.tables):
            v = table.visit; d = dict(table=i, name=table.name, state="unknown", since=None, waited=None, sure=None); out.append(d)
            if blind: continue
            if v is None: d.update(state="free", since=table.free)
            elif v.food is not None: d.update(state="eating", since=v.food, waited=(v.food - v.at) / 60, sure=v.sure)
            elif v.measured: d.update(state="sitting", since=v.at, waited=(t - v.at) / 60)
        return out


def near(p, s): return math.hypot(p[0] - s[0], p[1] - s[1]) <= SPOT * max(p[2], s[2])


def head(top, bottom, w): return top + min(max(.65 * w, .2 * (bottom - top)), bottom - top)


def difference(a, b): d = cv2.absdiff(a, b); return cv2.max(cv2.max(d[..., 0], d[..., 1]), d[..., 2])


def same_light(cur, like, open_table, otherwise):
    """How much brighter or darker the light is, for each colour. The middle value ignores a new plate."""
    cur, like, open_table = cur[::2, ::2], like[::2, ::2], open_table[::2, ::2]      # every second pixel is enough
    ok = open_table & (cur.min(2) > 15) & (like.min(2) > 15)
    if ok.mean() < .15: return otherwise
    return np.clip(np.median(like[ok] / cur[ok], axis=0), .3, 3).astype(np.float32)


def edges(img):
    g = img.mean(2); return np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1)) + 1


def rim(blob): return cv2.morphologyEx(blob.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0


def things(new):
    """Every new thing: where it is, its share of the table top, and the share of the largest circle that fits into it."""
    m = cv2.morphologyEx(new.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    full = np.zeros_like(m); cv2.drawContours(full, cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], -1, 1, -1)
    n, names = cv2.connectedComponents(full); out = []
    for k in range(1, n):
        blob = names == k; r = cv2.distanceTransform(np.pad(blob.astype(np.uint8), 1), cv2.DIST_L2, 5).max()
        if blob.mean() > .003: out.append((blob, blob.mean(), math.pi * r * r / m.size))
    return out
