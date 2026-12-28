r"""Checks app/share.py with throw-away repositories in a temp folder. Nothing goes to GitHub.
Run: python\python.exe app\tests\test_share.py   (about 40 seconds)
"""
import contextlib, io, os, shutil, sqlite3, subprocess, sys, tempfile, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
APP = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(APP))
import share

TEMP = Path(tempfile.mkdtemp(prefix="share-test-")); results = []
KEY = "sk-" + "ant-" + "api03-abcdefghij0123456789"; PLACE = ".".join(["192", "168", "7", "23"]); WORD = "Kuc" + "ing77"      # joined here, so this file itself may go up


def git(where, *a): return subprocess.run(["git", "-c", "user.name=main", "-c", "user.email=main@example.com", "-c", "core.autocrlf=false", *a],
                                          cwd=where, capture_output=True, text=True, check=True).stdout


class World:
    """A pretend GitHub, the main laptop and the Dell."""
    def __init__(self, name, with_main=True):
        self.hub, self.main, self.dell = (TEMP / name / x for x in ("hub.git", "main", "dell")); self.hub.mkdir(parents=True); git(self.hub, "init", "-q", "--bare")
        self.main.mkdir(); self.fill(self.main)
        if with_main:
            git(self.main, "init", "-q", "-b", "main"); git(self.main, "remote", "add", "origin", str(self.hub)); self.push_main("feat: first version")
        shutil.copytree(self.main, self.dell, ignore=shutil.ignore_patterns(".git")); self.repo = share.Repo(self.dell, str(self.hub))

    def fill(self, at):
        for f in ("app", "log", "docs", "data", "python", "menu"): (at / f).mkdir()
        for f in (".gitignore", ".gitattributes"): shutil.copy(APP.parent / f, at)
        (at / "app/door.py").write_text("LOOKS = 5\nDEPTH = 1\n"); (at / "log/LOG.md").write_text("# Log\n"); (at / "START.bat").write_text("echo hi\n")
        (at / "data/numbers.db").write_text("x"); (at / "python/big.dll").write_text("x"); (at / "menu/1.jpg").write_bytes(b"\xff\xd8\xff")

    def push_main(self, text): git(self.main, "add", "-A"); git(self.main, "commit", "-q", "-m", text); git(self.main, "push", "-q", "origin", "main")

    def share(self, *a):
        out = io.StringIO()
        with contextlib.redirect_stdout(out): code = share.main(list(a) or ["test: try it", "To see what happens."], self.repo)
        return code, out.getvalue()

    def arrived(self): return subprocess.run(["git", "ls-tree", "-r", "--name-only", "dell"], cwd=self.hub, capture_output=True, text=True).stdout.split()


print_lock = threading.Lock(); real_out = sys.stdout
def expect(name, ok, seen=""):
    results.append(bool(ok))
    with print_lock: real_out.write(("PASS " if ok else "FAIL ") + name + "\n" + ("" if ok else str(seen) + "\n"))


def run_checks(checks):
    with ThreadPoolExecutor(4) as pool: list(pool.map(lambda c: c(), checks))


def stopped(name, file, content, reason):
    w = World("stop-" + name.replace(" ", "-")); w.share(); p = w.dell / file; p.parent.mkdir(exist_ok=True); before = w.arrived(), git(w.dell, "rev-parse", "HEAD")
    p.write_bytes(content if isinstance(content, bytes) else content.encode()); code, said = w.share()
    expect(f"stopped: {name}", code == 1 and reason in said and (w.arrived(), git(w.dell, "rev-parse", "HEAD")) == before
           and KEY not in said and PLACE not in said and WORD not in said, said)


def database():
    d = TEMP / "x.db"; c = sqlite3.connect(d); c.execute("create table a (b)"); c.commit(); c.close(); return d.read_bytes()


def flow():
    w = World("flow"); (w.dell / "log/LOG.md").write_text("# Log\n- practice done\n"); (w.dell / "log/new.md").write_text("new\n")
    code, said = w.share("docs: note the practice test", "The practice videos ran for ten minutes without a stop. " * 3)
    got = git(w.hub, "show", "dell:log/LOG.md"); last = git(w.hub, "log", "-1", "--format=%an|%ae|%B", "dell")
    expect("a clean change arrives", code == 0 and "practice done" in got and "log/new.md" in w.arrived() and "check the Dell" in said, said)
    expect("data, python and menu photos never go up", not any(f.startswith(("data/", "python/", "menu/")) for f in w.arrived()), w.arrived())
    expect("author and message follow our rules", last.startswith("akiffirfan|175445505+akiffirfan@users.noreply.github.com|docs: note") and "Co-Authored" not in last
           and max(map(len, last.split("|")[2].splitlines())) <= 72, last)
    (w.main / "app/door.py").write_text("LOOKS = 5\nDEPTH = 2\n"); w.push_main("fix: a deeper door strip")
    code, said = w.share("--get"); expect("the main Claude's change comes in", code == 0 and "deeper door strip" in said and "DEPTH = 2" in (w.dell / "app/door.py").read_text(), said)
    code, said = w.share(); expect("nothing new is fine", code == 0 and "Nothing new" in said, said)
    (w.main / "app/door.py").write_text("LOOKS = 9\nDEPTH = 2\n"); w.push_main("fix: look more often"); (w.dell / "app/door.py").write_text("LOOKS = 7\nDEPTH = 2\n")
    code, said = w.share("fix: look seven times", "Nine was too much.")
    expect("a conflict is explained, both versions safe", code == 1 and "app/door.py" in said and "conflict" in said and "LOOKS = 7" in git(w.hub, "show", "dell:app/door.py")
           and "LOOKS = 7" in (w.dell / "app/door.py").read_text() and "<<<<" not in (w.dell / "app/door.py").read_text(), said)
    code, said = w.share("--get"); expect("fetching with a conflict changes nothing", code == 1 and "LOOKS = 7" in (w.dell / "app/door.py").read_text(), said)


def offline():
    w = World("offline"); w.share(); before = w.arrived(); git(w.dell, "config", "url.http://127.0.0.1:9/.insteadOf", str(w.hub)); (w.dell / "log/a.md").write_text("a\n")
    code, said = w.share(); expect("without internet the work is kept", code == 0 and "no internet" in said and w.arrived() == before and "log/a.md" in git(w.dell, "ls-files"), said)
    git(w.dell, "config", "--unset", "url.http://127.0.0.1:9/.insteadOf"); code, said = w.share(); expect("and goes up the next time", code == 0 and "log/a.md" in w.arrived(), said)


def older_copy():
    w = World("older"); (w.main / "app/door.py").write_text("LOOKS = 5\nDEPTH = 3\n"); (w.main / "app/extra.py").write_text("A = 1\n"); w.push_main("feat: newer than the copy")
    (w.dell / "log/LOG.md").write_text("# Log\n- first day\n"); code, said = w.share()
    expect("an older copy does not undo newer work", code == 0 and "DEPTH = 3" in git(w.hub, "show", "dell:app/door.py") and "app/extra.py" in w.arrived()
           and "first day" in git(w.hub, "show", "dell:log/LOG.md") and "DEPTH = 3" in (w.dell / "app/door.py").read_text(), said)


def empty_hub():
    w = World("empty", with_main=False); code, said = w.share("--check")
    expect("only looking leaves nothing behind", code == 0 and said.startswith("5 changed") and not (w.dell / ".git").exists(), said)
    code, said = w.share(); expect("an empty repository works", code == 0 and "app/door.py" in w.arrived(), said)


def wrong_place():
    w = World("wrong"); w.share(); other = share.Repo(w.dell, "https://example.com/other.git"); w.repo = other; code, said = w.share()
    expect("another repository is refused", code == 1 and "another repository" in said, said)


def messages():
    bad = [("changed things", "x"), ("fix: " + "a" * 70, "x"), ("fix: ends with a stop.", "x"), ("fix: no reason", ""), ("fix: names", "Co-Authored-By: Claude"), ("fix: x", "recorder " + PLACE)]
    def refused(a):
        try: share.message(*a); return False
        except share.Stop: return True
    expect("bad messages are refused", all(map(refused, bad)))
    fine = ['rtsp://nfybox:<password>@<ip>:554/cam', 'password = self.login[1]', '<input type="password" autocomplete="new-password">', "192.168.1.108", "127.0.0.1:8766", "opencv 5.1.0.95",
            'key.startswith("sk-or-")', "Password: type it on the page", "f\"rtsp://{quote(user)}:{quote(password)}@{ip}\"", "password=lock_up(self.login[1])"]
    expect("normal text is not stopped", not any(share.in_text(t) for t in fine), [(t, share.in_text(t)) for t in fine if share.in_text(t)])


def own_files():
    root = APP.parent; files = [p.relative_to(root).as_posix() for d in share.FOLDERS for p in (root / d).rglob("*") if p.is_file() and "__pycache__" not in p.parts
                                and p.name != "settings.local.json"] + [f for f in share.AT_THE_TOP if (root / f).exists()]
    bad = share.problems(root, files); expect(f"our own {len(files)} files may go up", not bad, "\n".join(bad))


def real_password():
    """A password saved in data/ in locked form is recognised when it stands in a note, whatever it looks like."""
    import base64, ctypes; from ctypes import wintypes
    class Blob(ctypes.Structure): _fields_ = [("size", wintypes.DWORD), ("data", ctypes.c_void_p)]
    word = "kucing hijau"; raw = word.encode(); buf, out = ctypes.create_string_buffer(raw, len(raw)), Blob()
    ctypes.windll.crypt32.CryptProtectData(ctypes.byref(Blob(len(raw), ctypes.cast(buf, ctypes.c_void_p))), None, None, None, None, 1, ctypes.byref(out))
    locked = base64.b64encode(ctypes.string_at(out.data, out.size)).decode()
    w = World("saved"); w.share(); (w.dell / "data/setup.json").write_text('{"password": "%s"}' % locked); (w.dell / "log/LOG.md").write_text(f"it works with {word} now\n")
    code, said = w.share(); expect("the saved password is recognised", code == 1 and "saved on this laptop" in said and word not in said, said)


if __name__ == "__main__":
    own = threading.local()                           # the checks run at the same time, so each one gets its own output
    class Out:
        def write(self, s): (getattr(own, "to", None) or real_out).write(s)
        def flush(self): real_out.flush()
    sys.stdout = Out()
    @contextlib.contextmanager
    def redirect(to):
        own.to = to
        try: yield to
        finally: own.to = None
    contextlib.redirect_stdout = redirect
    db = database()
    run_checks([flow, offline, older_copy, empty_hub, wrong_place, messages, real_password, own_files,
        lambda: stopped("a photo", "log/plate.jpg", b"\xff\xd8\xff\xe0" + b"x" * 500, "this is a photo"),
        lambda: stopped("a photo with another name", "log/plate.md", b"\xff\xd8\xff\xe0" + b"x" * 500, "this is a photo"),
        lambda: stopped("a photo as text", "docs/page.html", "<img src='data:image/jpeg;base64," + "Ab9/" * 300 + "'>", "a picture written as text"),
        lambda: stopped("a database", "log/copy.db", db, "this is a database"),
        lambda: stopped("a key", "app/test.py", f'KEY = "{KEY}"\n', "line 1: a key"),
        lambda: stopped("a password", "log/LOG.md", f"# Log\nThe password is {WORD}!\n", "line 2: something that looks like a password"),
        lambda: stopped("a login in a video address", "app/x.py", f"u = 'rtsp://nfybox:{WORD}@recorder/cam'\n", "a login inside a video address"),
        lambda: stopped("a recorder address", "log/LOG.md", f"The recorder is at {PLACE}.\n", "a network address"),
        lambda: stopped("a file that is too big", "docs/big.md", "word " * 250_000, "bigger than 1 MB"),
        lambda: stopped("a wrong kind of file", "app/tool.exe", b"hello", "stays on the laptop")])
    sys.stdout = real_out; shutil.rmtree(TEMP, onexc=lambda f, p, e: (os.chmod(p, 0o700), f(p)))
    print("ALL PASS" if all(results) else f"{results.count(False)} FAILED"); sys.exit(not all(results))
