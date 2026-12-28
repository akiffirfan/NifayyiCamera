"""Waits until plates or tables need a look, prints one line for each, and stops. Used by the skill judge-plates.

  TABLE jobs/t9-1          give this folder to the agent table-look (Haiku)
  FIRST jobs/17-first      give this folder to the agent plate-first-look (Haiku)
  SECOND jobs/17-second    give this folder to the agent plate-second-look (Sonnet)
  LIMIT 20                 today's limit is reached. It keeps waiting: the limit can be raised on the page.
  OFF                      the setup does not say that Claude on this laptop checks the plates
  CLOSED                   the program is not running (START.bat)

Waiting uses no AI. Every job is given out once, also when two of these run at the same time.
  --once   look once and stop, also when there is nothing to do (prints NOTHING)
  --most   how many at a time (4)
"""
import argparse, json, sys, time
from pathlib import Path

JOBS = Path(__file__).resolve().parent.parent / "jobs"
KINDS = {"first": "FIRST", "second": "SECOND"}


def state():
    try: s = json.loads((JOBS / "state.json").read_text())
    except (OSError, ValueError): return None
    return s if time.time() - s["at"] < 30 else None


def take(most):
    """Tables first, because a clock runs there. Then second looks, then the oldest plates."""
    found = []
    for f in JOBS.glob("*-*/question.md"):
        number, _, step = f.parent.name.partition("-")
        if number[:1] == "t" and number[1:].isdigit(): found.append((0, int(number[1:]), "TABLE", f.parent))
        elif step in KINDS and number.isdigit(): found.append((1 + (step == "first"), int(number), KINDS[step], f.parent))
    out = []
    for _, _, kind, folder in sorted(found):
        if len(out) >= most: break
        try: (folder / "taken").open("x").close()       # fails when another one took it already
        except OSError: continue
        out.append(f"{kind} jobs/{folder.name}")
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--once", action="store_true"); ap.add_argument("--most", type=int, default=4)
    a = ap.parse_args(); closed = 0; told = False
    while True:
        s = state(); closed = 0 if s else closed + 1
        if not s and (a.once or closed > 15): print("CLOSED"); return
        if s and s["checker"] != "claude": print("OFF"); return
        if s:
            try: (JOBS / "watching").touch()
            except OSError: pass
            if found := take(a.most): print("\n".join(found)); return
            if s["full"] and not told: print(f"LIMIT {s['limit']}", flush=True); told = True
        if a.once: print("NOTHING"); return
        time.sleep(2)


if __name__ == "__main__":
    main()
