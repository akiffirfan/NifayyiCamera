"""Checks the recorded clips: played once, every run from zero, no wrong clip.  python\\python.exe app\\tests\\test_clips.py   (about a minute)"""
import datetime, shutil, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import av
import plates, smart_camera, table_check
from camera_test import ROOT, Feed, Problem

done = 0
def check(name, ok, seen=""):
    global done
    print(("ok    " if ok else "WRONG ") + name + (f": {seen}" if seen != "" else ""), flush=True); done += 1
    if not ok: print("SOMETHING FAILED"); sys.exit(1)

def refused(work):
    try: work()
    except Problem as e: return str(e)

def until(test, seconds):
    end = time.time() + seconds
    while time.time() < end and not test(): time.sleep(.1)
    return test()

def short(source, target, seconds, first=0.0, gap=0.0):
    """The first seconds of a video, with a clock that starts somewhere else, as recorders do it. A gap comes at the half."""
    with av.open(str(source)) as a, av.open(str(target), "w") as b:
        s = a.streams.video[0]; o = b.add_stream_from_template(s)
        for p in a.demux(s):
            if p.dts is None or float(p.pts * p.time_base) > seconds: continue
            more = round((first + gap * (float(p.dts * p.time_base) > seconds / 2)) / p.time_base); p.pts += more; p.dts += more; p.stream = o; b.mux(p)


tmp = Path(tempfile.mkdtemp()); clips = tmp / "clips"; plates.JOBS = table_check.JOBS = tmp / "jobs"; d = None
try:
    d = smart_camera.Daily(tmp / "data", clips); door = smart_camera.PRACTICE[1]["door"]
    said = refused(d.recorded); check("no clip yet: it says where to put one", said and str(clips) in said and d.step() == "start")
    (clips / "notes.txt").write_text("x"); (clips / "broken.mp4").write_bytes(b"no video"); said = refused(d.recorded)
    check("a broken file is named", said and "broken.mp4" in said and "notes" not in said, said)

    # a clip with another clock, played once
    short(ROOT / "videos" / "light-b.mp4", clips / "late clock.mkv", 4, first=5000)
    begin = time.time(); f = Feed(str(clips / "late clock.mkv"), started=begin + 1, once=True); n = []; keep = f.keep; f.keep = lambda x: (n.append(1), keep(x))
    check("a clip plays at normal speed and then stops", until(lambda: f.ended, 9) and 4 < time.time() - begin < 7 and 40 < len(n) < 70 and f.state == "the clip has ended", f"{len(n)} pictures in {time.time() - begin:.1f} s")
    short(ROOT / "videos" / "light-b.mp4", tmp / "gap.mkv", 4, gap=3600)      # recorders that save only movement leave gaps
    begin = time.time(); f = Feed(str(tmp / "gap.mkv"), started=begin + 1, once=True); m = []; hold = f.keep; f.keep = lambda x: (m.append(1), hold(x))
    check("a gap of an hour in the recording doesn't stop the clip", until(lambda: f.ended, 9) and len(m) >= len(n) - 3, f"{len(m)} pictures in {time.time() - begin:.1f} s")
    f = Feed(str(clips / "broken.mp4"), once=True); time.sleep(.5); check("a broken clip never looks as if it worked", f.state != "ok" and not f.latest); f.halt = True

    # the door clip through the whole program
    (clips / "broken.mp4").unlink(); shutil.copy(ROOT / "videos" / "door-light.mp4", clips / "m door.mp4"); d.recorded()
    cam = {name: c for c, name in d.clips.items()}["m door.mp4"]
    check("both clips can be chosen", len(d.wall) == 2 and d.names[cam] == "m door" and d.status()["wall"][0].get("door") is None)
    setup = dict(cameras=[dict(cam=cam, name="Door", door=door)], checker="nobody")
    check("the outlet is needed for the menu", "outlet" in (refused(lambda: d.save_and_begin(dict(setup, place="Practice"))) or ""))
    d.save_and_begin(dict(setup, place="Fair Park")); first = d.looker.place
    check("it counts under its own name", first.startswith("Recorded clips, ") and d.setup["outlet"] == "Fair Park" and not d.status()["ended"], first)
    check("the clip ends", until(lambda: d.status()["ended"], 75)); time.sleep(4); s = d.status(); at_end = s["live"]["door"]
    check("the 6 walk-ins of the video, each once", at_end["entries"] == 6 and not at_end["working"], f"{at_end['entries']} in, {at_end['exits']} out, {at_end['minutes']} minutes")
    check("the measured time is not longer than the clip", .6 <= at_end["minutes"] <= .8, at_end["minutes"])

    # another clip comes into the folder, the program is closed and opened again
    shutil.copy(clips / "late clock.mkv", clips / "a new one.mkv"); d.change()
    check("a new clip does not take over the number of an old one", d.clips[cam] == "m door.mp4" and len(d.clips) == 3, d.clips)
    d.clear(); time.sleep(.3); d.book.db.close(); d = smart_camera.Daily(tmp / "data", clips)
    check("opened again: it starts by itself, from zero", until(lambda: d.step() == "run", 60) and d.looker.place != first and not (d.status()["live"]["door"]["entries"] or 0), d.looker and d.looker.place)
    check("the numbers of the run before are still there", d.book.count(first, "entry", 0) == 6)
    def deleted():                                    # Windows lets go of a playing file a moment later
        try: (clips / "m door.mp4").unlink(missing_ok=True); return True
        except PermissionError: return False
    d.clear(); until(deleted, 10); d.resume()
    check("the clip was deleted: it says so and counts nothing", d.step() == "start" and "m door.mp4" in (d.note or ""), d.note)

    # one limit a day for all runs, and a wait that the end of the clip cuts off
    day, book = datetime.date.today(), d.book; now = time.time()
    for place in ("Recorded clips, A", "Recorded clips, B", "Cathay"): book.asked(book.plate(place, now, "claude", "ok")); book.looked(place, now)
    check("the daily limit counts all runs together, and no other place", [book.used("Recorded clips, B"), book.looks("Recorded clips, B", day), book.used("Cathay"), book.looks("Cathay", day)] == [2, 2, 1, 1])
    w = smart_camera.TablesWatch(1, "Tables", type("F", (), dict(ended=True, fresh=lambda *a: None))(), [], None, None); w.visit = {0: book.sat("Recorded clips, B", 1, 0, "Table 1", now)}
    w.look(type("L", (), dict(daily=d))()); v = book.visits("Recorded clips, B", now - 1, now + 1)[0]
    check("still waiting when the clip ends: not measured", v["waited"] is None and "clip ended" in v["why"], v["why"])
finally:
    if d: d.clear(); time.sleep(.5); d.book.db.close()
    shutil.rmtree(tmp, ignore_errors=True)
print(f"ALL PASS ({done} checks)")
