"""Does the graphics part of this laptop find the same people as the processor?  python\\python.exe app\\tests\\test_finder.py

Both look at the same 60 pictures from the practice videos. The processor is the measure: it does the same sums on every
computer. Takes about a minute.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import av
from camera_test import ROOT, Finder


def overlap(p, q):
    w, h = min(p[2], q[2]) - max(p[0], q[0]), min(p[3], q[3]) - max(p[1], q[1]); both = max(0, w) * max(0, h)
    return both / ((p[2] - p[0]) * (p[3] - p[1]) + (q[2] - q[0]) * (q[3] - q[1]) - both)


fast, sure = Finder(), Finder(processor=True)
print("Graphics part:", fast.name if fast.graphics else "none that can be used", "| Processor:", sure.name)
if not fast.graphics: print("Nothing to compare: the program uses the processor here.\nALL PASS"); sys.exit()
wrong = 0
for size in (640, 320):
    people = same = extra = 0
    for name in ("door-light.mp4", "light-b.mp4"):
        with av.open(str(ROOT / "videos" / name)) as c:
            for n, f in enumerate(c.decode(video=0)):
                if n % 15 or n >= 450: continue
                a, b = fast.look(f, size), sure.look(f, size); people += len(b); same += sum(any(overlap(p, q) > .8 for p in a) for q in b)
                extra += sum(not any(overlap(p, q) > .5 for q in sure.look(f, size, limit=.3)) for p in a)
    ok = people > 20 and same >= .95 * people and extra <= .05 * people; wrong += not ok
    print(f"{'PASS' if ok else 'FAIL'}  size {size}: the processor found {people} people, the graphics part the same {same} and {extra} others")
print("ALL PASS" if not wrong else "SOMETHING FAILED: the graphics part gives other results. Tell Claude."); sys.exit(bool(wrong))
