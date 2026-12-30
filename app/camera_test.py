"""Camera test: counts the people one camera sees, and shows whether a counter camera is good enough for plates.

START-CAMERA-TEST.bat opens a page in the browser of this computer. It has two ways to start:
  Practice       sample videos in this folder. No cable, no recorder, no password.
  Real cameras   reads a Dahua recorder over the network cable with a view-only login.

What it never does:
  - It saves no picture and no video. Only the hand-count numbers go into results/.
  - It changes nothing on the recorder. It only asks for video, like a phone app.
  - It keeps the password in memory only, and stops after two refused logins, because five lock the recorder
    for 30 minutes (research/07).
  - The page can be opened on this computer only.

The plate rule ("something new has been still for 1 second") comes from research/10, the limits for the
plate width from research/05. Finder, Feed, Plates and the login rules are also used by smart_camera.py.
"""
import argparse, collections, csv, datetime, ipaddress, json, os, socket, sys, threading, time, webbrowser
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse
from urllib.request import urlopen

import av, cv2, numpy as np, openvino as ov, psutil

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
sys.path.insert(0, str(HERE))                       # the Python in this folder does not look here by itself
from speed_test import boxes

RESULTS = ROOT / "results"
REFUSED = RESULTS / "refused-logins.json"            # times only, so a restart can't get around the limit
MAX_REFUSED, REFUSED_WAIT = 2, 35 * 60
MAX_CAMERAS = 32                                     # cameras asked for on one recorder. The second recorder has 101 to 132
LOOK_EVERY = .2                                      # five looks a second
STILL_SECS = 1.0
YELLOW = (0, 220, 255)                                # blue, green, red: the box around a person
SQUEEZED = {(704, 576), (704, 480), (352, 288), (352, 240)}      # light copies of a wide picture, pressed together
PRACTICE = {int(k): c for k, c in json.loads((ROOT / "videos" / "practice.json").read_text(encoding="utf-8")).items()}

av.logging.set_level(av.logging.PANIC)               # the video library would print addresses with the password
cv2.setNumThreads(2)


class Problem(Exception):
    """Something the person at the screen can read and act on."""


# ---------------------------------------------------------------- the two-wrong-passwords rule
class Guard:
    lock, door = threading.Lock(), threading.Lock()

    @staticmethod
    def recent():
        try: times = json.loads(REFUSED.read_text())
        except (OSError, ValueError): return []
        return [t for t in times if time.time() - t < REFUSED_WAIT]

    @classmethod
    def check(cls):
        times = cls.recent()
        if len(times) >= MAX_REFUSED:
            left = int((REFUSED_WAIT - (time.time() - times[-1])) / 60) + 1
            raise Problem(f"Stopped for {left} more minutes. The recorder refused the login twice, and five times locks "
                          "it. Check the user name and password with the person who made the login.")

    @classmethod
    def refused(cls):
        with cls.lock:
            RESULTS.mkdir(exist_ok=True); REFUSED.write_text(json.dumps(cls.recent() + [time.time()]))


def is_refusal(e):
    return isinstance(e, (av.error.HTTPUnauthorizedError, av.error.HTTPForbiddenError))


def open_in_turn(url):
    """One login at a time, so a changed password can't be refused by many cameras at once."""
    if not url.startswith("rtsp:"): return open_video(url)
    with Guard.door:
        Guard.check()
        try: return open_video(url)
        except Exception as e:
            if is_refusal(e): Guard.refused()
            raise


def open_video(url):
    if url.startswith("rtsp:"):
        return av.open(url, options={"rtsp_transport": "tcp", "timeout": "8000000"}, timeout=(10, 10))
    return av.open(url)


# ---------------------------------------------------------------- one video
class Feed(threading.Thread):
    """Reads one video in its own thread and keeps only the newest picture."""
    def __init__(self, url, sharp=False, started=None, once=False):
        super().__init__(daemon=True)
        self.url, self.sharp, self.started = url, sharp, started or time.time(); self.once, self.ended = once, False
        self.latest = None; self.halt = self.refused = False; self.state = "connecting"; self.gaps = collections.deque(maxlen=8)
        self.past = None; self.shift = None
        self.start()

    def run(self):
        live = self.url.startswith("rtsp:")
        while not self.halt:
            try:
                self.read(live)
                if self.ended: return
                self.state = "the video stopped, connecting again"
            except Problem as e:
                self.state = str(e); self.refused = True; return
            except Exception as e:                    # never show the raw text: it holds the password
                if is_refusal(e):
                    self.state = "the recorder refused the login"; self.refused = True; return
                self.state = "no picture, trying again"
            for _ in range(50):
                if self.halt: return
                time.sleep(.1)

    def read(self, live):
        with open_in_turn(self.url) as c:
            st = c.streams.video[0]; st.codec_context.thread_type = "AUTO"
            if self.sharp: st.codec_context.skip_frame = "NONKEY"      # only the complete pictures, saves work
            if live:
                for f in c.decode(st):
                    if self.halt: return
                    self.keep(f)
                return
            if self.once: return self.play_once(c, st)
            length = float(st.duration * st.time_base); lap = 0; behind = False
            while not self.halt:                      # a file: play at real speed, again and again
                begin = 0
                for f in c.decode(st):
                    wait = self.started + lap * length + float(f.time) - time.time()
                    if wait < -5 and not behind or abs(wait) > length:      # the laptop slept: go to where the video would be now
                        gone = time.time() - self.started; lap, begin, behind = int(gone // length), gone % length, True; break
                    if wait < -1: continue
                    behind = False
                    while wait > 0 and not self.halt: time.sleep(min(wait, .2)); wait -= .2
                    if self.halt: return
                    self.keep(f)
                else: lap += 1
                c.seek(int(begin * 1e6))

    def play_once(self, c, st):
        """A recorded clip: at real speed and only once. A second time would count the same people again."""
        start = None if st.start_time is None else float(st.start_time * st.time_base); n = 0; kept = False
        for packet in c.demux(st):
            try: frames = packet.decode()
            except av.error.InvalidDataError: continue     # a broken piece: go on after it, like a video player
            for f in frames:
                at = float(f.time) if f.time is not None else n / 25; n += 1
                if start is None: start = at
                wait = self.started + at - start - time.time()
                if abs(wait) > 5: self.started -= wait; wait = 0      # a gap in the recording, or the laptop slept: go on from here
                if wait < -1: continue
                while wait > 0 and not self.halt: time.sleep(min(wait, .2)); wait -= .2
                if self.halt: return
                self.keep(f); kept = True
            if self.halt: return
        self.ended, self.state = True, "the clip has ended" if kept else "this clip can't be played"

    def keep(self, f):
        now = time.time()
        if self.latest: self.gaps.append(now - self.latest[1])
        self.latest = (f, now); self.state = "ok"
        if self.past is not None: self.past.append((f, self.taken(f, now)))

    def follow(self, pictures=40):
        """Keep the last pictures too, for a job that may miss none of them (the door)."""
        if self.past is None: self.past = collections.deque(maxlen=pictures)

    def taken(self, f, now):
        """When the camera took this picture. The network brings pictures in bursts, but each one carries its own time."""
        if f.time is None: return now
        late = now - float(f.time)
        if self.shift is None or abs(late - self.shift) > 2: self.shift = late      # a new start of the video
        self.shift = min(late, self.shift + .0005)     # the quickest arrival is the truest; the rest follows slow clocks
        return float(f.time) + self.shift

    def fresh(self, age=3.0):
        got = self.latest
        return got if got and time.time() - got[1] < age else None


def ratio(f):
    return 16 / 9 if (f.width, f.height) in SQUEEZED else f.width / f.height


def picture(f, width=None):
    """A normal colour picture, with a pressed-together light copy pulled back to its real shape."""
    w = min(width or f.width, max(f.width, round(f.height * ratio(f))))
    return f.reformat(w, round(w / ratio(f)), format="bgr24").to_ndarray()


def jpeg(img, quality=85):
    return cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, quality])[1].tobytes()


# ---------------------------------------------------------------- finding people
FOOD = [41, 45, 50, 53, 55]                           # what the model calls cup, bowl, broccoli, pizza, cake. Not hot dog or banana: it takes hands for those
class Finder:
    """Finds people. The 640 size looks at a whole picture, the 320 size at a cut-out: a door or a queue."""
    def __init__(self, processor=False):
        core = ov.Core(); RESULTS.mkdir(exist_ok=True)
        core.set_property({"CACHE_DIR": str(RESULTS / "cache")})
        names = {d: core.get_property(d, "FULL_DEVICE_NAME") for d in core.available_devices}
        intel = [d for d, n in names.items() if d.startswith("GPU") and "intel" in n.lower()]
        self.requests, self.lock = {}, threading.Lock()
        for device in ([] if processor else intel) + ["CPU"]:
            try:
                for size in (640, 320):
                    net = core.compile_model(str(ROOT / "models" / f"yolo9t_{size}.xml"), device, {"PERFORMANCE_HINT": "LATENCY"})
                    self.requests[size] = net.create_infer_request()
                    took = []
                    for _ in range(8):
                        t = time.perf_counter(); self.requests[size].infer({0: np.zeros((1, 3, size, size), np.float32)}); took.append(time.perf_counter() - t)
                self.quick = float(np.median(took[3:])) < .03        # the 320 size: enough time for 10 looks a second at the door
                self.name = names.get(device, device).strip(); self.graphics = device != "CPU"
                break
            except RuntimeError:
                self.requests = {}
        if not self.requests: raise SystemExit("The person finder could not start on this computer.")

    def look(self, f, size=640, cut=(0, 0, 1, 1), limit=.4):
        """People as shares of the whole picture: left, top, right, bottom, score."""
        r = ratio(f); a, b, c, d = cut; W, H = (c - a) * r, d - b; k = size / max(W, H)
        full_w, full_h = max(8, round(r * k)), max(8, round(k))
        rgb = f.reformat(full_w, full_h, format="rgb24").to_ndarray() if full_w * full_h < 4e6 else picture(f)[:, :, ::-1]
        h, w = rgb.shape[:2]; part = rgb[int(b*h):max(int(b*h)+8, int(d*h)), int(a*w):max(int(a*w)+8, int(c*w))]
        if max(part.shape[:2]) > size:
            q = size / max(part.shape[:2]); part = cv2.resize(part, (max(1, int(part.shape[1]*q)), max(1, int(part.shape[0]*q))), interpolation=cv2.INTER_AREA)
        h, w = part.shape[:2]; x0, y0 = (size - w) // 2, (size - h) // 2
        x = np.full((size, size, 3), 114, np.uint8); x[y0:y0+h, x0:x0+w] = part
        with self.lock:                               # an old and a new test may overlap for a moment
            found = boxes(self.requests[size].infer({0: x.transpose(2, 0, 1)[None].astype(np.float32) / 255})[0], limit)
        return [(a + (q[0]-x0)/w*(c-a), b + (q[1]-y0)/h*(d-b), a + (q[2]-x0)/w*(c-a), b + (q[3]-y0)/h*(d-b), float(q[4])) for q in found]

    def food(self, img):
        """How sure it is that a photo shows a cup, a bowl or food, 0 to 1. The same model that finds people knows these too."""
        size = 320; k = size / max(img.shape[:2]); part = cv2.resize(img, (max(1, round(img.shape[1]*k)), max(1, round(img.shape[0]*k))), interpolation=cv2.INTER_AREA)
        h, w = part.shape[:2]; x0, y0 = (size - w) // 2, (size - h) // 2
        x = np.full((size, size, 3), 114, np.uint8); x[y0:y0+h, x0:x0+w] = part[:, :, ::-1]
        with self.lock: return float(self.requests[size].infer({0: x.transpose(2, 0, 1)[None].astype(np.float32) / 255})[0][0][[4 + c for c in FOOD]].max())


def person_box(img, b):
    """A yellow box around one person. Nothing is covered."""
    h, w = img.shape[:2]; cv2.rectangle(img, (int(b[0]*w), int(b[1]*h)), (int(b[2]*w), int(b[3]*h)), YELLOW, 2)


class People(threading.Thread):
    def __init__(self, feed, finder):
        super().__init__(daemon=True)
        self.feed, self.finder, self.halt = feed, finder, False
        self.seen = None; self.counts = collections.deque(maxlen=5); self.most = 0
        self.took = collections.deque(maxlen=25); self.at = collections.deque(maxlen=25)
        self.start()

    def run(self):
        last = None
        while not self.halt:
            t = time.time(); got = self.feed.fresh()
            if not got: self.counts.clear(); self.seen = None
            elif got[1] != last:
                last = got[1]; found = self.finder.look(got[0])
                self.took.append(time.time() - t); self.at.append(time.time())
                self.counts.append(len(found)); self.seen = (got[0], found); self.most = max(self.most, self.now())
            time.sleep(max(.02, LOOK_EVERY - (time.time() - t), (time.time() - t) * .5))

    def now(self):
        """The middle of the last five looks, so one bad look does not make the number jump. None = not measured."""
        c = list(self.counts)
        return int(np.median(c)) if c else None

    def view(self):
        if not self.seen: return None
        img = picture(self.seen[0], 960); h, w = img.shape[:2]
        for b in self.seen[1]: person_box(img, b)
        return img

    def numbers(self):
        at = list(self.at); took = list(self.took)
        return dict(now=self.now(), most=self.most, state=self.feed.state,
                    looks=round((len(at)-1) / (at[-1]-at[0]), 1) if len(at) > 2 else None,
                    ms=round(float(np.median(took))*1000) if took else None,
                    size=f"{self.seen[0].width} x {self.seen[0].height}" if self.seen else None)


# ---------------------------------------------------------------- noticing plates
class Plates(threading.Thread):
    """Something new on the counter that has been still for one second = one photo of that spot.

    Every spot is judged on its own, so a plate is also seen while somebody is busy at the other end. What was there
    before is remembered: a hand that covers a plate for a moment, or a plate that is taken away, is not a new plate.
    """
    def __init__(self, light, full):
        super().__init__(daemon=True)
        self.light, self.full, self.halt, self.on = light, full, False, True
        self.area = None; self.photos = 0; self.photo = None; self.doing = "mark the counter first"; self.waited = None
        self.start()

    def small(self, f):
        g = cv2.cvtColor(picture(f, 960), cv2.COLOR_BGR2GRAY); h, w = g.shape; a, b, c, d = self.area
        g = g[int(b*h):int(d*h), int(a*w):int(c*w)]
        k = min(1, 480 / max(g.shape))
        return cv2.GaussianBlur(cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), (5, 5), 0)

    @staticmethod
    def changed(a, b, limit):
        return cv2.morphologyEx((cv2.absdiff(a, b) > limit).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))

    @staticmethod
    def spots(m):
        """The changed spots as boxes. Pieces of one plate that lie in each other's box become one."""
        n, _, stats, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((9, 9), np.uint8)))
        found = [[x, y, x + w, y + h] for x, y, w, h, _ in stats[1:].tolist()]; i = 0
        while i < len(found):
            for j in range(i + 1, len(found)):
                p, q = found[i], found[j]
                if min(p[2], q[2]) > max(p[0], q[0]) and min(p[3], q[3]) > max(p[1], q[1]):
                    found[i] = [min(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), max(p[3], q[3])]; del found[j]; i = -1; break
            i += 1
        return [(x, y, u, v) for x, y, u, v in found if m[y:v, x:u].sum() > .003 * m.size]

    def back_to_before(self, now, x, y, u, v):
        """True when this spot looks again as it did before the last new thing came."""
        for i in range(len(self.earlier) - 1, -1, -1):
            old, (a, b, c, d) = self.earlier[i]
            l, t, r, z = max(a, x), max(b, y), min(c, u), min(d, v)
            if r <= l or z <= t or (r-l) * (z-t) < .6 * max((c-a) * (d-b), (u-x) * (v-y)): continue
            if self.changed(now[t:z, l:r], old[t:z, l:r], 22).mean() < .12: del self.earlier[i]; return True
        return False

    def run(self):
        before = known = area = moved = None; drift = 0
        while not self.halt:
            time.sleep(LOOK_EVERY); got = self.light.fresh()
            if not self.area: continue
            if not self.on: self.doing = "switched off"; area = None; continue
            if not got: self.doing = "no picture"; before = None; continue
            now, t = self.small(got[0]), got[1]
            if area != self.area or known.shape != now.shape:                       # what is there at the start is not new
                area, known, self.earlier = self.area, now, collections.deque(maxlen=40); before = None
            if before is None: before, moved = now, np.full(now.shape, t); continue
            moved[cv2.dilate(self.changed(now, before, 12), np.ones((5, 5), np.uint8)) > 0] = t; before = now
            new = self.changed(now, known, 22); found = self.spots(new); fresh = []
            if new.mean() > .7: known = now; self.earlier.clear(); self.doing = "the light changed"; continue
            for x, y, u, v in found:
                if (t - moved[y:v, x:u] < STILL_SECS).mean() > .03: continue
                part, old = now[y:v, x:u], known[y:v, x:u]
                if not self.back_to_before(now, x, y, u, v) and part.std() >= .5 * old.std():
                    self.earlier.append((known, (x, y, u, v))); fresh.append((x, y, u, v))
                known = known.copy(); known[y:v, x:u] = part
            self.doing = "something new, waiting until it is still" if len(found) > len(fresh) else "nothing new"
            if t - drift > 5:                         # follow daylight slowly, one step every 5 seconds
                known, drift = np.where(new, known, known + np.sign(now.astype(np.int16) - known)).astype(np.uint8), t
            if fresh: self.take(fresh, now.shape)

    def take(self, spots, shape):
        """Wait for the next sharp picture, so the photo shows the counter now and not a moment ago."""
        asked = time.time()
        while time.time() - asked < 6 and not self.halt:
            got = self.full.latest
            if got and got[1] >= asked:
                img = picture(got[0]); h, w = img.shape[:2]; a, b, c, d = self.area
                img = img[int(b*h):int(d*h), int(a*w):int(c*w)]; h, w = img.shape[:2]; H, W = shape
                self.waited = round(time.time() - asked, 1); self.photo = img.copy()
                for x, y, u, v in spots:
                    pad = .15 * max(u - x, v - y)
                    self.photos += 1; self.plate(img[int(max(0, y - pad) / H * h):int(min(H, v + pad) / H * h),
                                                     int(max(0, x - pad) / W * w):int(min(W, u + pad) / W * w)].copy())
                return
            time.sleep(.05)
        self.doing = "something new, but no sharp picture came within 6 seconds"

    def plate(self, img): pass                        # the main program does something with it

    def numbers(self):
        got, gaps = self.full.latest, list(self.full.gaps)
        return dict(photos=self.photos, doing=self.doing if self.area else "mark the counter first", state=self.full.state,
                    size=f"{got[0].width} x {got[0].height}" if got else None, waited=self.waited,
                    every=round(float(np.median(gaps)), 1) if gaps else None)


# ---------------------------------------------------------------- everything together
class Test:
    def __init__(self):
        self.lock = threading.RLock(); self.finder = None; self.addresses = []; self.compared = []
        self.cpu = None; threading.Thread(target=self.measure_cpu, daemon=True).start()
        self.clear()

    def measure_cpu(self):
        while True: self.cpu = round(psutil.cpu_percent(2))

    def clear(self):
        for t in getattr(self, "running", []): t.halt = True
        self.mode = None; self.wall = {}; self.names = {}; self.login = None; self.scan = "idle"
        self.running = []; self.people = self.plates = None; self.chosen = {}

    def url(self, cam, full):
        if self.mode == "practice":
            c = PRACTICE[cam]; return str(ROOT / "videos" / (full and c["full"] or c["light"]))
        user, password = self.login
        return (f"rtsp://{quote(user, safe='')}:{quote(password, safe='')}@{self.addresses[cam // 100]}:554"
                f"/cam/realmonitor?channel={cam % 100}&subtype={0 if full else 1}")

    def one_picture(self, cam):
        with open_video(self.url(cam, False)) as c: return next(c.decode(video=0))

    # step 1
    def practice(self):
        with self.lock:
            self.clear(); self.mode = "practice"
            for cam, c in PRACTICE.items():
                self.wall[cam] = jpeg(picture(self.one_picture(cam), 480)); self.names[cam] = c["name"]
            self.scan = "done"

    def connect(self, addresses, user, password):
        """One recorder, or two with the same login. One login at a time, and it stops at the first refusal."""
        addresses, user = [a.strip() for a in addresses if a.strip()], user.strip()
        if not addresses or not user or not password: raise Problem("Fill in the address, the user name and the password.")
        for a in addresses:
            try: ip = ipaddress.IPv4Address(a)
            except ValueError: raise Problem("The recorder address should look like 192.168.1.108.")
            if not ip.is_private: raise Problem("That is an address on the internet. The recorder must be on the cable network.")
        if len(set(addresses)) != len(addresses) or len(addresses) > 2: raise Problem("Fill in one address, or two different ones.")
        Guard.check()
        for a in addresses:
            try: socket.create_connection((a, 554), 4).close()
            except OSError:
                raise Problem(f"Nothing answers at {a}. No password was sent. Check the cable and the address. "
                              "CHECK-CONNECTION.bat finds out more.")
        with self.lock:
            self.clear(); self.mode, self.addresses, self.login = "real", addresses, (user, password); first = []
            for n, a in enumerate(addresses):
                which = "The recorder" if len(addresses) == 1 else f"Recorder {n + 1} ({a})"
                for cam in range(n * 100 + 1, n * 100 + 5):
                    try: pic = self.one_picture(cam)
                    except Exception as e:
                        if not is_refusal(e): continue
                        Guard.refused(); left = MAX_REFUSED - len(Guard.recent()); self.clear()
                        raise Problem(which + " refused this user name or password. " +
                                      ("You have one more try, then the program stops for 35 minutes." if left > 0 else
                                       "That was the second time, so the program stops for 35 minutes."))
                    self.wall[cam] = jpeg(picture(pic, 480)); self.names[cam] = self.camera_name(cam); first.append(cam); break
                else:
                    self.clear(); raise Problem(which + " accepted the login, but its cameras 1 to 4 gave no picture. Tell Claude.")
            self.scan = "looking"
        threading.Thread(target=self.look_at_all, args=(self.login, first), daemon=True).start()

    def camera_name(self, cam):
        return f"Camera {cam}" if len(self.addresses) < 2 else f"Recorder {cam // 100 + 1}, camera {cam % 100}"

    def look_at_all(self, login, done):
        """One small picture per camera, three at a time, then the connection closes again."""
        def one(cam):
            if self.login != login or len(Guard.recent()) >= MAX_REFUSED: return
            try: pic = jpeg(picture(self.one_picture(cam), 480))
            except Exception as e:
                if is_refusal(e): Guard.refused()
                return
            if self.login == login: self.wall[cam] = pic; self.names[cam] = self.camera_name(cam)
        every = [n * 100 + c for c in range(1, MAX_CAMERAS + 1) for n in range(len(self.addresses))]
        with ThreadPoolExecutor(3) as pool: list(pool.map(one, [c for c in every if c not in done]))
        if self.login == login: self.scan = "done"

    # step 2
    def use(self, people, plates):
        if not people and not plates: raise Problem("Choose at least one camera.")
        for cam in (people, plates):
            if cam and cam not in self.wall: raise Problem("Choose cameras from the pictures.")
        if people and not self.finder: self.finder = Finder()
        with self.lock:
            for t in self.running: t.halt = True
            self.running, self.people, self.plates, feeds, t0 = [], None, None, {}, time.time()
            for cam in {c for c in (people, plates) if c}: feeds[cam] = Feed(self.url(cam, False), started=t0)
            if people: self.people = People(feeds[people], self.finder); self.running.append(self.people)
            if plates:
                full = Feed(self.url(plates, True), sharp=True, started=t0)
                self.plates = Plates(feeds[plates], full); self.running += [full, self.plates]
            self.running += feeds.values(); self.chosen = dict(people=people, plates=plates); self.compared = []

    # step 3
    def compare(self, mine):
        now = self.people.now() if self.people else None
        if now is None: raise Problem("There is no count to compare with yet.")
        if not 0 <= mine <= 500: raise Problem("Fill in how many people you see.")
        self.compared.append((now, mine)); new = not (path := RESULTS / f"hand-count-{datetime.date.today()}.csv").exists()
        with path.open("a", newline="") as f:
            w = csv.writer(f)
            if new: w.writerow(["time", "practice or real", "camera", "program", "by eye"])
            w.writerow([datetime.datetime.now().strftime("%H:%M:%S"), self.mode, self.chosen.get("people"), now, mine])

    def status(self):
        c = self.compared
        return dict(mode=self.mode, scan=self.scan, wall=[dict(cam=k, name=self.names[k]) for k in sorted(self.wall)],
                    chosen=self.chosen, people=self.people.numbers() if self.people else None,
                    plates=self.plates.numbers() if self.plates else None, compared=c,
                    cpu=self.cpu, chip=self.finder.name if self.finder else None,
                    graphics=self.finder.graphics if self.finder else None, network=network(), recorder=self.addresses[0] if self.addresses else None)


def network():
    """This computer's own addresses, to see whether the cable works."""
    up = psutil.net_if_stats(); out = []
    for name, addrs in psutil.net_if_addrs().items():
        if not (up.get(name) and up[name].isup) or any(w in name.lower() for w in ("virtual", "vethernet", "loopback", "vpn")): continue
        for a in addrs:
            if a.family == socket.AF_INET and not a.address.startswith(("127.", "169.254.")): out.append(dict(name=name, address=a.address))
    return out


# ---------------------------------------------------------------- the page
class Server(ThreadingHTTPServer):
    daemon_threads, allow_reuse_address = True, False    # Windows would otherwise let a second copy start

    @classmethod
    def at(cls, port, page):
        """None = a copy is already running. Just after closing, Windows can hold the port for a while: then it waits."""
        for attempt in range(150):
            try: return cls(("127.0.0.1", port), page)
            except OSError:
                try: urlopen(f"http://127.0.0.1:{port}/status", timeout=3).close(); return None
                except OSError: pass
            if attempt == 2: print("Waiting for the old window to finish closing. This can take two minutes.", flush=True)
            time.sleep(1)
        sys.exit("The page could not start. Restart the computer and try again.")


class Page(BaseHTTPRequestHandler):
    test, hosts = None, ()
    def log_message(self, *a): pass

    def give(self, body, kind="application/json", code=200):
        if not isinstance(body, bytes): body = json.dumps(body).encode()
        self.send_response(code)
        for k, v in (("Content-Type", kind), ("Content-Length", str(len(body))), ("Cache-Control", "no-store"),
                     ("X-Content-Type-Options", "nosniff"), ("X-Frame-Options", "DENY")): self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)

    def image(self, img, quality=85):
        self.give({"error": "no picture yet"}, code=404) if img is None else self.give(jpeg(img, quality), "image/jpeg")

    def do_GET(self):
        if self.headers.get("Host") not in self.hosts: return self.give({"error": "no"}, code=403)
        u, t = urlparse(self.path), self.test; q = parse_qs(u.query)
        try:
            if u.path == "/": self.give((HERE / "camera_test.html").read_bytes(), "text/html; charset=utf-8")
            elif u.path == "/status": self.give(t.status())
            elif u.path == "/wall":
                pic = t.wall.get(int(q["cam"][0])); self.give(pic, "image/jpeg") if pic else self.image(None)
            elif u.path == "/people": self.image(t.people.view() if t.people else None)
            elif u.path == "/counter":
                got = t.plates.full.latest if t.plates else None; self.image(picture(got[0]) if got else None, 92)
            elif u.path == "/photo": self.image(t.plates.photo if t.plates else None, 92)
            else: self.give({"error": "not found"}, code=404)
        except (ConnectionError, OSError): pass

    def do_POST(self):
        # the extra header can't be sent by another web page, so no other page can drive this program
        if self.headers.get("Host") not in self.hosts or self.headers.get("X-Camera-Test") != "1":
            return self.give({"error": "no"}, code=403)
        try:
            d = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 100000)) or b"{}")
            if self.act(self.test, self.path, d) is False: return self.give({"error": "not found"}, code=404)
            self.give({"ok": True})
        except Problem as e: self.give({"error": str(e)}, code=400)
        except (ValueError, KeyError, TypeError): self.give({"error": "Something in the form is missing or wrong."}, code=400)
        except (ConnectionError, OSError) as e: self.give({"error": f"It did not work ({type(e).__name__})."}, code=500)

    def act(self, t, path, d):
        if path == "/practice": t.practice()
        elif path == "/connect": t.connect([str(d.get("address", ""))], str(d.get("user", "")), str(d.get("password", "")))
        elif path == "/use": t.use(int(d.get("people") or 0) or None, int(d.get("plates") or 0) or None)
        elif path == "/area":
            area = box(d["area"])
            if t.plates: t.plates.area = area
        elif path == "/compare": t.compare(int(d.get("mine", -1)))
        elif path == "/stop": t.clear()
        else: return False


def box(area):
    a, b, c, d = (min(1.0, max(0.0, float(v))) for v in area)
    if not (c - a >= .03 and d - b >= .03): raise Problem("Draw a larger box around the counter.")
    return a, b, c, d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765); ap.add_argument("--no-open", action="store_true")
    a = ap.parse_args()
    server = Server.at(a.port, Page)
    if not server: sys.exit("The camera test is already open. Close the other black window first.")
    Page.test, Page.hosts = Test(), (f"127.0.0.1:{a.port}", f"localhost:{a.port}")
    address = f"http://127.0.0.1:{a.port}"
    print(f"The camera test is open in your browser: {address}\nKeep this window open. Close it to stop the test.")
    if not a.no_open: webbrowser.open(address)
    try: server.serve_forever()
    except KeyboardInterrupt: pass


if __name__ == "__main__":
    main()
