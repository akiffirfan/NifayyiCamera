"""Speed test for the smart camera box (GMKtec G3 Plus, Intel N150).

On the box:     START-SPEED-TEST.bat          about 30 minutes, real graphics chip
On a laptop:    TRY-ON-LAPTOP.bat             processor slowed to an N150, graphics chip replaced by a wait
Code check:     speed_test.py --quick --device GPU.1     any graphics chip, short, numbers mean nothing for the box

It uses sample videos in this folder. It never touches a camera, a recorder or the network.
The plan and the limits come from research/02-software-for-the-box.md ("Day one").
"""
import argparse, ctypes, datetime, html, json, multiprocessing as mp, os, platform, random, subprocess, sys
import threading, time
from pathlib import Path

import av, cv2, numpy as np, openvino as ov, psutil
from av.codec.hwaccel import HWAccel

HERE = Path(__file__).resolve().parent.parent            # the smart-camera folder
LIGHT = [str(HERE / "videos" / f"light-{x}.mp4") for x in "abc"]      # 704 x 576, 15 pictures a second
FULL = str(HERE / "videos" / "full.mp4")                              # 2560 x 1440
CAMERAS = 19                                                          # Fair Park
LADDER = [6, 8, 10, 12, 15, 19]                                       # how many of the 19 are watched live
PHOTO_EVERY = 10                                                      # seconds, for all the other cameras

# Published speeds for this chip family, in seconds per check (research/02)
PRETEND_MS = {"normal": {320: .016, 640: .039}, "slow": {320: .0274, 640: .0667}}
# PassMark, December 2026: N150 1,890 one core / 5,312 all. Ryzen 5 5600H 2,865 / 16,421.
N150_ONE_CORE, N150_ALL = 1890 / 2865, 5312 / 16421
LAPTOP_CHIP = "5600H"
BEAT = .012                                                           # seconds per freeze-and-release cycle

cv2.setNumThreads(1)


# ---------------------------------------------------------------- slowing the laptop down to an N150
def brake(pid, share, stop):
    """Runs in its own process. Freezes and releases the test about 80 times a second, so all of it runs slower."""
    psutil.Process().cpu_affinity([psutil.cpu_count() - 1])
    psutil.Process().nice(psutil.HIGH_PRIORITY_CLASS)
    nt, k32 = ctypes.WinDLL("ntdll"), ctypes.WinDLL("kernel32")
    k32.OpenProcess.restype = ctypes.c_void_p
    h = ctypes.c_void_p(k32.OpenProcess(0x0800, False, pid))
    tick = time.perf_counter
    try:
        while not stop.is_set() and psutil.pid_exists(pid):
            for _ in range(100):
                t = tick(); nt.NtSuspendProcess(h)
                while tick() - t < BEAT * (1 - share.value): pass
                t = tick(); nt.NtResumeProcess(h)
                while tick() - t < BEAT * share.value: pass
    finally:
        nt.NtResumeProcess(h)


def work_rate(threads, secs=1.5):
    """Pictures blurred per second: ordinary picture work for the processor."""
    pic = np.random.default_rng(1).integers(0, 255, (720, 1280, 3), np.uint8)
    count, end = [0] * threads, time.perf_counter() + secs
    def run(i):
        while time.perf_counter() < end:
            cv2.GaussianBlur(pic, (15, 15), 3); count[i] += 1
    ts = [threading.Thread(target=run, args=(i,)) for i in range(threads)]
    [t.start() for t in ts]; [t.join() for t in ts]
    return sum(count) / secs


class SmallProcessor:
    """Holds this program to 4 cores at N150 speed, and measures that it worked."""
    def __enter__(self):
        me = psutil.Process()
        if LAPTOP_CHIP not in platform_cpu():
            sys.exit(f"The pretend mode is set up for the {LAPTOP_CHIP} laptop only.")
        one, everything = work_rate(1), work_rate(psutil.cpu_count())
        me.cpu_affinity(list(range(8)))                               # 4 real cores (8 half-cores), an N150 has 4
        four = work_rate(4)
        ctx = mp.get_context("spawn")
        self.share = ctx.Value("d", min(N150_ONE_CORE, N150_ALL * everything / four))
        self.stop = ctx.Event()
        self.proc = ctx.Process(target=brake, args=(os.getpid(), self.share, self.stop), daemon=True)
        self.proc.start(); time.sleep(1.5)
        for _ in range(3):                                            # correct from what we measure
            s1, s4 = work_rate(1) / one, work_rate(4) / everything
            over = max(s1 / N150_ONE_CORE, s4 / N150_ALL)
            if .95 < over <= 1.02: break
            self.share.value = min(.95, max(.1, self.share.value / over))
        s1, s4 = work_rate(1) / one, work_rate(4) / everything
        self.info = dict(one_core=s1, one_core_wanted=N150_ONE_CORE, all_cores=s4, all_cores_wanted=N150_ALL,
                         share=self.share.value)
        say(f"  One core now runs at {s1:.0%} of the laptop's speed (an N150: {N150_ONE_CORE:.0%})")
        say(f"  All cores now run at {s4:.0%} of the laptop's speed (an N150: {N150_ALL:.0%})")
        return self

    def __exit__(self, *_):
        self.stop.set(); self.proc.join(5)


# ---------------------------------------------------------------- the machine
def powershell(cmd):
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True, timeout=60)
        return r.stdout.strip()
    except Exception:
        return ""


_cpu = None
def platform_cpu():
    global _cpu
    if _cpu is None:
        _cpu = powershell("(Get-CimInstance Win32_Processor).Name") or platform.processor()
    return _cpu


def machine():
    gpu = powershell("Get-CimInstance Win32_VideoController | % { $_.Name + ', driver ' + $_.DriverVersion }")
    lic = powershell("(Get-CimInstance SoftwareLicensingProduct -Filter \"PartialProductKey IS NOT NULL AND "
                     "ApplicationID='55c92734-d682-4d71-983e-d6ec3f16059f'\").LicenseStatus")
    disk = powershell("(Get-Partition -DriveLetter C | Get-Disk).Size")
    return {"Processor": platform_cpu(), "Memory (GB)": round(psutil.virtual_memory().total / 2**30, 1),
            "Drive (GB)": round(int(disk) / 1e9) if disk.isdigit() else "not read",
            "Windows": powershell("(Get-CimInstance Win32_OperatingSystem | % { $_.Caption + ' ' + $_.Version })"),
            "Windows activated": {"": "not read"}.get(lic, "yes" if "1" in lic.split() else "NO"),
            "Graphics": " | ".join(gpu.splitlines()), "Computer name": platform.node()}


def bought_check(m):
    drive = m["Drive (GB)"]
    return [("Processor is an Intel N150", "N150" in m["Processor"], m["Processor"]),
            ("Memory is 16 GB", 14.5 < m["Memory (GB)"] < 17, f"{m['Memory (GB)']} GB usable"),
            ("Drive is 256 GB", isinstance(drive, int) and 230 < drive < 280, f"{drive} GB"),
            ("Windows is activated", m["Windows activated"] == "yes", m["Windows activated"])]


# ---------------------------------------------------------------- finding people
def boxes(out, limit=.4):
    """The model gives left, top, right, bottom in rows 0-3 and the person score in row 4. So does this, best score first."""
    o = out[0]; keep = []
    idx = np.flatnonzero(o[4] > limit)
    for i in idx[np.argsort(-o[4, idx])][:300]:
        b = o[:5, i]
        for q in keep:
            iw, ih = min(b[2], q[2]) - max(b[0], q[0]), min(b[3], q[3]) - max(b[1], q[1])
            if iw > 0 and ih > 0:
                inter = iw * ih
                if inter / ((b[2]-b[0])*(b[3]-b[1]) + (q[2]-q[0])*(q[3]-q[1]) - inter) > .5: break
        else:
            keep.append(b)
    return keep


class Engine:
    """The real thing: OpenVINO on the named device."""
    def __init__(self, device):
        self.device, self.req, core = device, {}, ov.Core()
        core.set_property({"CACHE_DIR": str(HERE / "results" / "cache")})
        opt = {"PERFORMANCE_HINT": "LATENCY"}
        if device.startswith("GPU"): opt["GPU_QUEUE_THROTTLE"] = "LOW"
        for s in (320, 640):
            net = core.compile_model(str(HERE / "models" / f"yolo9t_{s}.xml"), device, opt)
            self.req[s] = net.create_infer_request()
            for _ in range(5): self.run(s, np.zeros((1, 3, s, s), np.float32))

    def run(self, size, x):
        t = time.perf_counter()
        out = self.req[size].infer({0: x})[0]
        return out, time.perf_counter() - t


class Pretend:
    """Stand-in for the N150's graphics chip: waits as long as one check should take, gives back a real answer."""
    def __init__(self, speed):
        self.device, self.wait, self.answer = f"stand-in ({speed})", PRETEND_MS[speed], {}
        cpu = Engine("CPU")
        pic = next(f for i, f in enumerate(av.open(LIGHT[1]).decode(video=0)) if i == 200)
        for s in (320, 640): self.answer[s] = cpu.run(s, prepare(pic, s))[0].copy()

    def run(self, size, x):
        t = time.perf_counter(); time.sleep(self.wait[size])
        return self.answer[size], time.perf_counter() - t


def prepare(frame, size):
    if size == 320:                                                   # door and queue: cut out one square
        a = frame.to_ndarray(format="rgb24"); h, w = a.shape[:2]
        a = cv2.resize(a[h-448:h, (w-448)//2:(w+448)//2], (320, 320))
    else:                                                             # everything else: the whole view
        a = frame.reformat(640, 640, format="rgb24").to_ndarray()
    return a.transpose(2, 0, 1)[None].astype(np.float32) / 255


# ---------------------------------------------------------------- reading video
class Reader(threading.Thread):
    """One camera. Plays a file at real speed and keeps only the newest picture."""
    def __init__(self, path, hardware):
        super().__init__(daemon=True)
        self.path, self.hardware = path, hardware
        self.latest = self.error = None; self.count = 0; self.halt = False

    def run(self):
        time.sleep(random.random() * .5)
        try:
            hw = HWAccel(device_type="d3d11va", allow_software_fallback=False) if self.hardware else None
            with av.open(self.path, hwaccel=hw) as c:
                st = c.streams.video[0]
                if not self.hardware: st.codec_context.thread_type = "NONE"
                due = time.perf_counter()
                while not self.halt:
                    for f in c.decode(st):
                        if self.halt: return
                        now = time.perf_counter(); self.latest = (f, now); self.count += 1
                        due = max(due + 1/15, now - .5)               # may catch up half a second, not more
                        if due > now: time.sleep(due - now)
                    c.seek(0)
        except Exception as e:
            self.error = f"{type(e).__name__}: {e}"


class Counters:
    """Windows' own counters for this program: graphics (AI part and video part) and processor clock."""
    def __init__(self):
        q = [rf"\GPU Engine(pid_{os.getpid()}_*)\Utilization Percentage",
             r"\Processor Information(_Total)\% Processor Performance"]
        self.lines = []
        try:
            self.p = subprocess.Popen(["typeperf", *q, "-si", "2"], stdout=subprocess.PIPE,
                                      stderr=subprocess.DEVNULL, text=True, errors="ignore")
            threading.Thread(target=lambda: self.lines.extend(self.p.stdout), daemon=True).start()
        except OSError:
            self.p = None

    def stop(self):
        if self.p: self.p.terminate(); self.p.wait()
        rows = [[c.strip('"') for c in l.strip().split('","')] for l in self.lines if l.startswith('"')]
        if len(rows) < 3: return dict(ai=None, video=None, clock=None)
        head, ai, video, clock = rows[0], [], [], []
        for r in rows[2:]:                                            # the first reading is not complete
            if len(r) != len(head): continue
            a = v = 0.0
            for name, val in zip(head[1:], r[1:]):
                try: val = float(val)
                except ValueError: continue
                low = name.lower()
                if "engtype_" in low:
                    kind = low.split("engtype_")[1]
                    if kind.startswith(("videodecode", "video decode", "video codec")): v += val
                    elif kind.startswith(("3d", "compute", "high priority compute")): a += val
                elif "processor performance" in low: clock.append(val)
            ai.append(a); video.append(v)
        mean = lambda x: round(float(np.mean(x)), 1) if x else None
        return dict(ai=mean(ai), video=mean(video), clock=mean(clock))


# ---------------------------------------------------------------- the tests
def model_speed(engine, size, secs):
    x = np.random.default_rng(0).random((1, 3, size, size), np.float32); ms = []; end = time.perf_counter() + secs
    while time.perf_counter() < end: ms.append(engine.run(size, x)[1] * 1000)
    return dict(ms=round(float(np.median(ms)), 1), slow_ms=round(float(np.percentile(ms, 95)), 1), checks=len(ms))


def video_only(n, path, hardware, secs):
    rs = [Reader(path or LIGHT[i % 3], hardware) for i in range(n)]
    [r.start() for r in rs]; time.sleep(3)
    c0, t0, cnt = [r.count for r in rs], time.perf_counter(), Counters(); psutil.cpu_percent()
    time.sleep(secs)
    cpu, el = psutil.cpu_percent(), time.perf_counter() - t0
    fps = [(r.count - c) / el for r, c in zip(rs, c0)]; load = cnt.stop()
    for r in rs: r.halt = True
    [r.join(5) for r in rs]
    return dict(pictures=round(min(fps), 1), cpu=round(cpu), video=load["video"],
                error=next((r.error for r in rs if r.error), None))


def together(live, engine, hardware, secs, brake_share=None):
    """19 cameras: 2 door cut-outs 5 times a second, the other live ones once a second, the rest one photo per 10 s."""
    random.seed(1)
    jobs = [(1/5, 320, k) for k in range(2)] + [(1.0, 640, k) for k in range(2, live)]
    jobs += [(PHOTO_EVERY, 640, None)] * (CAMERAS - live)
    cams = [Reader(LIGHT[k % 3], hardware) for k in range(live)]; [c.start() for c in cams]
    tmp = HERE / "results" / "tmp"; tmp.mkdir(parents=True, exist_ok=True)
    photo, asked = {}, set()

    def fetch(i):                                                     # full picture: read, save, keep for the check
        with av.open(FULL) as c: f = next(c.decode(video=0))
        ok, jpg = cv2.imencode(".jpg", f.to_ndarray(format="bgr24"), [cv2.IMWRITE_JPEG_QUALITY, 90])
        (tmp / f"camera-{i}.jpg").write_bytes(jpg.tobytes()); photo[i] = f

    limit = time.perf_counter() + 20
    while any(c.latest is None and c.error is None for c in cams) and time.perf_counter() < limit: time.sleep(.05)
    if any(c.latest is None for c in cams):
        return dict(live=live, error=next((c.error for c in cams if c.error), "a video did not start"))
    me = psutil.Process(); cnt = Counters(); psutil.cpu_percent(); own0 = sum(me.cpu_times()[:2]); start = time.perf_counter()
    c0 = [c.count for c in cams]
    due = [random.random() * j[0] for j in jobs]; done = planned = stale = people = 0; busy = 0.0; ages = []; lost = {}
    while (now := time.perf_counter() - start) < secs:
        for i, (_, _, k) in enumerate(jobs):
            if k is None and i not in asked and due[i] - now < 1:
                asked.add(i); threading.Thread(target=fetch, args=(i,), daemon=True).start()
        ready = [i for i in range(len(jobs)) if due[i] <= now and (jobs[i][2] is not None or i in photo)]
        if not ready: time.sleep(.002); continue
        i = max(ready, key=lambda q: (jobs[q][1] == 320, (now - due[q]) / jobs[q][0]))      # door and queue first
        every, size, k = jobs[i]
        missed = int((now - due[i]) // every)
        planned += 1 + missed; due[i] += every * (1 + missed); lost[size] = lost.get(size, 0) + missed
        if k is None: f, ts = photo.pop(i), None; asked.discard(i)
        else:
            f, ts = cams[k].latest
            if time.perf_counter() - ts > 1: stale += 1; continue
        out, took = engine.run(size, prepare(f, size))
        busy += took; people += len(boxes(out)); done += 1
        if size == 320: ages.append((time.perf_counter() - ts) * 1000)
    # checks that never got their turn before the end also count as missed
    planned += sum(int(max(0, secs - d) // j[0]) for d, j in zip(due, jobs))
    el, cpu = time.perf_counter() - start, psutil.cpu_percent()
    if brake_share: cpu = (sum(me.cpu_times()[:2]) - own0) / (el * 4 * brake_share) * 100
    load = cnt.stop(); fps = min((c.count - c1) / el for c, c1 in zip(cams, c0))
    err = next((c.error for c in cams if c.error), None)
    for c in cams: c.halt = True
    [c.join(5) for c in cams]
    return dict(live=live, photo=CAMERAS - live, planned=planned, done=round(done / planned * 100, 1), stale=stale,
                door_age=round(float(np.percentile(ages, 95))) if ages else None, gpu=round(busy / el * 100, 1),
                gpu_windows=load["ai"], video=load["video"], clock=load["clock"], cpu=round(cpu, 1),
                free_gb=round(psutil.virtual_memory().available / 2**30, 1), people=people, missed=lost,
                pictures=round(fps, 1), error=err)


# ---------------------------------------------------------------- judging (table in research/02)
GOOD, CAREFUL, BAD = "good", "careful", "too much"
def level(v, good, bad, more_is_better=False):
    if v is None: return None
    if more_is_better: return GOOD if v >= good else CAREFUL if v >= bad else BAD
    return GOOD if v < good else CAREFUL if v <= bad else BAD


def judge(r, pretend):
    if r.get("error"): return {"error": BAD}
    j = {"done": level(r["done"], 99, 95, True), "door_age": level(r["door_age"], 400, 1000) or BAD,
         "gpu": level(r["gpu"], 60, 80), "video": level(r["video"], 50, 75), "cpu": level(r["cpu"], 50, 70)}
    if not pretend: j["free_gb"] = GOOD if r["free_gb"] > 4 else CAREFUL if r["free_gb"] >= 2 else BAD
    return j


def verdict(j):
    v = [x for x in j.values() if x]
    return BAD if BAD in v else CAREFUL if CAREFUL in v else GOOD


def answer(steps):
    """Highest number of live cameras before anything went over a limit."""
    good = [s["live"] for s in steps if s["verdict"] == GOOD]
    ok = [s["live"] for s in steps if s["verdict"] != BAD]
    return max(good, default=0), max(ok, default=0)


# ---------------------------------------------------------------- report
_log = []
def say(t=""):
    print(t, flush=True); _log.append(t)


def report(res, folder):
    pretend, e = res["pretend"], lambda x: html.escape(str(x))
    col = {GOOD: "#1b7f4b", CAREFUL: "#a86400", BAD: "#b3261e", None: "#666"}
    cell = lambda v, l, unit="": f'<td style="color:{col[l]};font-weight:600">{"not read" if v is None else e(v) + unit}</td>'
    h = [f"<!doctype html><meta charset=utf-8><title>Mini PC speed test</title><style>body{{font:16px/1.5 Segoe UI,sans-serif;"
         "max-width:900px;margin:32px auto;padding:0 20px;color:#1c1c1c}}table{{border-collapse:collapse;width:100%;margin:12px 0 28px}}"
         "td,th{{border-bottom:1px solid #ddd;padding:8px 10px;text-align:left;vertical-align:top}}th{{background:#f4f4f2}}"
         ".big{{font-size:21px;border-left:5px solid #333;padding:8px 16px;background:#f7f7f5}}"
         ".note{{color:#555}}</style>".replace("{{", "{").replace("}}", "}"),
         f"<h1>Mini PC speed test</h1><p>{e(res['date'])}</p>", f'<p class="big">{e(res["answer"])}</p>']
    if pretend:
        p = res["brake"]
        h.append(f"<p><b>This is a trial on a laptop, not a measurement of the mini PC.</b> The processor was slowed to {p['one_core']:.0%} "
                 f"per core and {p['all_cores']:.0%} in total (an N150 is {p['one_core_wanted']:.0%} and {p['all_cores_wanted']:.0%} of this laptop). "
                 f"The graphics chip was replaced by a wait of {PRETEND_MS[pretend][320]*1000:.0f} ms for a small picture and "
                 f"{PRETEND_MS[pretend][640]*1000:.0f} ms for a whole one, taken from published tests.</p>")
    if res.get("bought"):
        h.append("<h2>Is it the box we ordered?</h2><table>" + "".join(
            f"<tr><td>{e(n)}</td>{cell('Yes' if ok else 'NO', GOOD if ok else BAD)}<td>{e(d)}</td></tr>" for n, ok, d in res["bought"]) + "</table>")
    if res.get("speed"):
        h.append("<h2>Time for one check</h2><table><tr><th>Test<th>Usual<th>Slowest 5%</tr>" + "".join(
            f"<tr><td>{e(n)}</td><td>{r['ms']} ms</td><td>{r['slow_ms']} ms</td></tr>" for n, r in res["speed"].items()) + f"</table><p>{e(res.get('speed_note',''))}</p>")
    if res.get("video"):
        h.append("<h2>Reading video only</h2><p class=note>Every camera should reach about 15 pictures a second.</p><table><tr><th>Test<th>Pictures a second, slowest camera<th>Processor<th>Graphics, video part</tr>" + "".join(
            f"<tr><td>{e(n)}</td>" + (f"<td colspan=3 style='color:{col[BAD]}'>{e(r['error'])}</td>" if r["error"] else
            cell(r["pictures"], GOOD if r["pictures"] >= 14 else BAD) + f"<td>{r['cpu']}%</td><td>{'not read' if r['video'] is None else str(r['video']) + '%'}</td>") + "</tr>" for n, r in res["video"].items()) + "</table>")
    if res.get("steps"):
        h.append(f"<h2>All {CAMERAS} cameras together</h2><p class=note>Two live cameras are the door and the queue, checked 5 times a second. The other live ones are checked "
                 f"once a second. The rest send one photo every {PHOTO_EVERY} seconds.</p><table><tr><th>Live<th>Photo<th>Checks done in time<th>Age of door picture<th>Graphics busy<th>Processor busy<th>Result</tr>")
        for s in res["steps"]:
            if s.get("error"): h.append(f"<tr><td>{s['live']}</td><td colspan=6 style='color:{col[BAD]}'>{e(s['error'])}</td></tr>"); continue
            j = s["judged"]
            h.append(f"<tr><td>{s['live']}</td><td>{s['photo']}</td>" + cell(s["done"], j["done"], "%") + cell(s["door_age"], j["door_age"], " ms") +
                     cell(s["gpu"], j["gpu"], "%") + cell(s["cpu"], j["cpu"], "%") + cell(s["verdict"], s["verdict"]) + "</tr>")
        h.append("</table><p class=note>Good means: 99% of checks done in time, door picture under 400 ms old, graphics under 60%, processor under 50%.</p>")
    if res.get("heat"): h.append(f"<h2>Heat</h2><p>{e(res['heat'])}</p>")
    h.append("<h2>Not covered by this test</h2><p>The real cameras, the recorder and the network, heat inside the closed rack, a full day of running, and whether people are counted correctly.</p>")
    h.append("<h2>Machine</h2><table>" + "".join(f"<tr><td>{e(k)}</td><td>{e(v)}</td></tr>" for k, v in res["machine"].items()) + "</table>")
    (folder / "report.html").write_text("\n".join(h), encoding="utf-8")
    (folder / "numbers.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    (folder / "log.txt").write_text("\n".join(_log), encoding="utf-8")


def pick_device(wanted):
    core = ov.Core()
    names = {d: core.get_property(d, "FULL_DEVICE_NAME") for d in core.available_devices if d.startswith("GPU")}
    if wanted:
        if wanted not in names: sys.exit(f"{wanted} was not found. Found: {names}")
        return wanted, names[wanted]
    intel = [d for d, n in names.items() if "intel" in n.lower()]
    if not intel:
        sys.exit("\nSTOPPED: no Intel graphics chip was found, so the numbers would be wrong.\n"
                 f"Found: {names or 'no graphics chip at all'}\n"
                 "On the mini PC: install the Intel graphics driver (Windows Update, or intel.com), restart, and try again.\n"
                 "On a laptop: use TRY-ON-LAPTOP.bat instead.")
    return intel[0], names[intel[0]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pretend", choices=["normal", "slow"], help="act like an N150 on the laptop")
    ap.add_argument("--quick", action="store_true", help="short run, only to see that everything works")
    ap.add_argument("--device", help="use this graphics chip even if it is not Intel, for example GPU.1")
    ap.add_argument("--live", type=int, nargs="+", help="which numbers of live cameras to try")
    ap.add_argument("--no-open", action="store_true", help="do not open the report at the end")
    a = ap.parse_args()
    device = name = None
    if not a.pretend: device, name = pick_device(a.device)            # stops here if there is no Intel graphics chip
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)        # do not fall asleep during the test
    kind = f"pretend-{a.pretend}" if a.pretend else "quick" if a.quick else "box"
    folder = HERE / "results" / f"{datetime.datetime.now():%Y-%m-%d_%H-%M-%S}_{kind}"; folder.mkdir(parents=True)
    model_s, video_s, step_s = (8, 8, 20) if (a.quick or a.pretend) else (45, 30, 120)
    res = dict(date=f"{datetime.datetime.now():%d %B %Y, %H:%M}", pretend=a.pretend, answer="The test did not finish.",
               machine=machine(), steps=[])
    say("SPEED TEST FOR THE CAMERA BOX"); say("Please close other programs and leave the computer alone until it is finished.\n")
    for k, v in res["machine"].items(): say(f"  {k}: {v}")
    if not a.pretend:
        res["bought"] = bought_check(res["machine"])
        say("\nIs it the box we ordered?")
        for n, ok, d in res["bought"]: say(f"  {'OK ' if ok else 'NO '} {n} ({d})")
    slow = SmallProcessor() if a.pretend else None
    try:
        hardware = False
        if a.pretend:
            engine = Pretend(a.pretend)
            say("\nSlowing this laptop down to an N150"); slow.__enter__(); res["brake"] = slow.info
        else:
            say(f"\nPreparing the person finder for {name}"); engine = Engine(device); cpu = Engine("CPU")
            res["machine"]["Graphics used"] = name
            say("\n1. Time for one check"); res["speed"] = {}
            for label, eng, s in (("Small picture (320), graphics", engine, 320), ("Whole picture (640), graphics", engine, 640),
                                  ("Whole picture (640), processor only", cpu, 640)):
                r = res["speed"][label] = model_speed(eng, s, model_s); say(f"  {label}: {r['ms']} ms (slowest 5%: {r['slow_ms']} ms)")
            g3, g6, c6 = (r["ms"] for r in res["speed"].values()); del cpu
            res["speed_note"] = ("Something is wrong: the graphics chip is too slow or no faster than the processor. Check the driver first." if g3 > 35 or g6 >= c6
                                 else "As planned." if g3 <= 20 and g6 <= 45 else "Slower than planned, but it works. Send fewer photos from the photo cameras.")
            say("  " + res["speed_note"]); report(res, folder)
            say("\n2. Reading video only"); res["video"] = {}
            for label, n, path, hw in ((f"{CAMERAS} light copies, graphics", CAMERAS, None, True), (f"{CAMERAS} light copies, processor", CAMERAS, None, False),
                                       ("6 full pictures, graphics", 6, FULL, True)):
                r = res["video"][label] = video_only(n, path, hw, video_s)
                say(f"  {label}: " + (f"FAILED, {r['error']}" if r["error"] else f"{r['pictures']} pictures a second, processor {r['cpu']}%, video part {r['video']}%"))
            hardware = not res["video"][f"{CAMERAS} light copies, graphics"]["error"]
            if not hardware: say("  Graphics video reading failed, so the next part reads video with the processor.")
        report(res, folder)
        say(f"\n{'' if a.pretend else '3. '}All {CAMERAS} cameras together")
        share = slow.share.value if slow else None
        todo = a.live or ([6, 19] if a.quick else LADDER)
        while todo:
            n = todo.pop(0)
            for attempt in (1, 2):                                    # a red result is tried twice before we believe it
                r = together(n, engine, hardware, step_s, share); r["judged"] = judge(r, a.pretend); r["verdict"] = verdict(r["judged"])
                if r["verdict"] != BAD: break
            r["tries"] = attempt; res["steps"].append(r)
            say(f"  {n:2} live + {CAMERAS-n:2} photo: " + (r["error"] if r.get("error") else
                f"{r['done']}% of checks done, door picture {r['door_age']} ms old, graphics {r['gpu']}%, processor {r['cpu']}%  ->  {r['verdict'].upper()}"))
            report(res, folder)
            if r["verdict"] == BAD:
                if n == 6 and not a.live: todo = [3]; continue        # does the smallest useful set work?
                if not a.quick: break
        if not a.pretend:
            before, after = res["speed"]["Whole picture (640), graphics"]["ms"], model_speed(engine, 640, model_s)["ms"]
            d = (after / before - 1) * 100
            res["heat"] = (f"One check took {before} ms at the start and {after} ms at the end ({d:+.0f}%). " +
                           ("Good, heat is not slowing it down." if d < 10 else "It is getting slower, watch the heat." if d <= 20 else "Too much. That is heat, not the number of cameras."))
            say("\n4. Heat\n  " + res["heat"])
        good, ok = answer(res["steps"])
        who = "A mini PC like ours should be able to" if a.pretend else "This mini PC can"
        res["answer"] = (f"{who} watch {good} cameras live and take photos from the other {CAMERAS - good}." if good else
                         f"{who} keep up with {ok} live cameras and photos from the other {CAMERAS - ok}, but with less spare room than we want." if ok else "Even the smallest setup was too much.")
        if good and ok > good: res["answer"] += f" Up to {ok} live cameras still worked, but without enough spare room."
        if ok: res["answer"] += " The plan needs 6 live cameras."
        if a.quick: res["answer"] = "Short code check only. Do not use these numbers for the mini PC."
        say("\nRESULT: " + res["answer"])
    finally:
        if slow and hasattr(slow, "stop"): slow.__exit__()
        for f in (HERE / "results" / "tmp").glob("camera-*.jpg"): f.unlink()
        report(res, folder)
    say(f"\nReport: {folder / 'report.html'}")
    if not a.no_open: os.startfile(folder / "report.html")


if __name__ == "__main__":
    main()
