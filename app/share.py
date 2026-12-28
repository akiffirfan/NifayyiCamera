r"""Shares the work on this laptop with Akif's main Claude, through the private GitHub repository NifayyiCamera.

  python/python.exe app/share.py "fix: keep the door counter on" "The picture was lost when the cable moved."
  python/python.exe app/share.py --get        only fetch what the main Claude changed
  python/python.exe app/share.py --check      only look whether the changed files may go up

This is the only way anything goes up. Before every push it looks at each changed file and stops if it finds a photo, a
video, a database, a key, a password or a recorder address. Only program code, our own notes and log/ can go up.
This laptop writes on the branch "dell". The main Claude writes on "main", and this laptop takes that over first.
"""
import argparse, base64, json, os, re, subprocess, sys, tempfile, textwrap, urllib.error, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path.insert(0, str(HERE))
REMOTE = "https://github.com/akiffirfan/NifayyiCamera.git"
AUTHOR = ("akiffirfan", "175445505+akiffirfan@users.noreply.github.com")
TYPES = "feat fix docs style refactor test chore".split()
FOLDERS = ("app/", "docs/", "log/", ".claude/")
AT_THE_TOP = {".gitignore", ".gitattributes", "CLAUDE.md", "START-HERE.md"}
ENDINGS = {".py", ".html", ".css", ".js", ".md", ".json", ".bat"}
BIGGEST = 1_000_000

KEYS = re.compile(r"sk-(?:ant|or|proj)-[\w-]{16,}|AIza[\w-]{30,}|\bAQ\.[\w-]{20,}|gh[pousr]_\w{20,}|github_pat_\w{20,}|"
                  r"\bAKIA[0-9A-Z]{16}\b|-----BEGIN [A-Z ]*PRIVATE KEY")
LOCKED = re.compile(r"AQAAANCMnd8[\w+/]+=*")         # a password or key locked by Windows starts like this
LOGIN = re.compile(r"\w+://[^\s:@/<{\"']+:(?![<{])([^\s@\"']{3,})@")
WRITTEN = re.compile(r"\b(?:password|passwd|pwd|pw|kata laluan)\b[\"'`*]*\s*(?:is|was|:|=|adalah|ialah)\s*[\"'`*]*([^\s\"'`*]{4,})", re.I)
PICTURE = re.compile(r"data:(?:image|video)/[^,]{0,60}base64,[\w+/=]{400,}|[A-Za-z0-9+/]{4000,}")
ADDRESS = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.]*\d)")
EXAMPLES = {"192.168.1.108", "10.1.1.1", "127.0.0.1", "0.0.0.0", "255.255.255.0", "169.254.0.0"}
KINDS = [(b"\xff\xd8\xff", "a photo"), (b"\x89PNG", "a picture"), (b"GIF8", "a picture"), (b"SQLite format 3", "a database"),
         (b"PK\x03\x04", "a zip file"), (b"MZ", "a program")]


SIGN_IN = ("GitHub did not let this laptop in. Akif has to sign in to GitHub in the window that opens, or the repository "
           "NifayyiCamera does not exist yet. Nothing is lost.")


class Stop(Exception):
    """Why nothing was shared, in words the person can act on."""


# ---------------------------------------------------------------- what may go up
def our_secrets(root):
    """The real passwords and keys saved on this laptop, only to make sure that none of them is in a file. Never printed."""
    from ctypes import wintypes
    import ctypes
    class Blob(ctypes.Structure): _fields_ = [("size", wintypes.DWORD), ("data", ctypes.c_void_p)]
    found = {v for k, v in os.environ.items() if k.endswith("_API_KEY") and len(v) > 12}
    for file in (root / "data").glob("*.json"):
        for locked in LOCKED.findall(file.read_text(encoding="utf-8", errors="replace")):
            try:
                raw = base64.b64decode(locked); inside, out = ctypes.create_string_buffer(raw, len(raw)), Blob()
                if ctypes.windll.crypt32.CryptUnprotectData(ctypes.byref(Blob(len(raw), ctypes.cast(inside, ctypes.c_void_p))),
                                                            None, None, None, None, 1, ctypes.byref(out)):
                    found.add(ctypes.string_at(out.data, out.size).decode()); ctypes.windll.kernel32.LocalFree(ctypes.c_void_p(out.data))
            except (ValueError, OSError): pass
    return {s for s in found if len(s) >= 4}


def in_text(text, secrets=(), log=False):
    """What must not go up in this text: (line, reason). The secret itself is never repeated."""
    bad = []
    def add(at, why): bad.append((text.count("\n", 0, at) + 1, why))
    for m in KEYS.finditer(text): add(m.start(), "a key")
    for m in LOCKED.finditer(text): add(m.start(), "a locked password or key")
    for m in PICTURE.finditer(text): add(m.start(), "a picture written as text")
    for m in LOGIN.finditer(text): add(m.start(), "a login inside a video address")
    for m in WRITTEN.finditer(text):                  # code such as password = self.login[1] has no plain digits and letters
        if re.fullmatch(r"(?=.*\d)(?=.*[A-Za-z])[^()\[\]{}<>]+[.,;]?", m[1]): add(m.start(), "something that looks like a password")
    for s in secrets:
        if (at := text.find(s)) >= 0: add(at, "a password or key that is saved on this laptop")
    for m in ADDRESS.finditer(text):
        parts = [int(p) for p in m[0].split(".")]
        inside = parts[0] == 10 or parts[:2] == [192, 168] or (parts[0] == 172 and 16 <= parts[1] <= 31)
        if m[0] not in EXAMPLES and max(parts) < 256 and (inside or log): add(m.start(), "a network address")
    return sorted(set(bad))


def problems(root, files):
    secrets, bad = our_secrets(root), []
    for name in files:
        path, ending = root / name, os.path.splitext(name)[1].lower()
        if not path.is_file(): continue                # taken away: nothing goes up
        data = path.read_bytes(); kind = next((k for start, k in KINDS if data.startswith(start)), None)
        allowed = name in AT_THE_TOP or ("/" not in name and ending == ".bat") or (name.startswith(FOLDERS) and ending in ENDINGS)
        if kind: bad.append(f"{name}: this is {kind}")
        elif not allowed or name.endswith("settings.local.json"): bad.append(f"{name}: this kind of file, or this folder, stays on the laptop")
        elif len(data) > BIGGEST: bad.append(f"{name}: bigger than 1 MB")
        else:
            try: text = data.decode("utf-8")
            except UnicodeDecodeError: text = None
            if text is None or "\0" in text: bad.append(f"{name}: this is not a text file")
            else: bad += [f"{name}, line {n}: {why}" for n, why in in_text(text, secrets, name.startswith("log/"))]
    return bad


# ---------------------------------------------------------------- git
class Repo:
    def __init__(self, root=ROOT, remote=REMOTE): self.root, self.remote = root, remote

    def git(self, *args, text=None, check=True, wait=60):
        env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"}
        try:
            r = subprocess.run(["git", "-c", f"user.name={AUTHOR[0]}", "-c", f"user.email={AUTHOR[1]}", "-c", "core.autocrlf=false",
                                "-c", "core.quotepath=false", "-c", "core.safecrlf=false", *args], cwd=self.root, env=env, input=text,
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=wait)
        except FileNotFoundError:
            raise Stop("Git is missing on this laptop. Install Git for Windows from https://git-scm.com/downloads/win "
                       "(all standard answers are fine), open a new window, and try again.")
        except subprocess.TimeoutExpired: return subprocess.CompletedProcess(args, 1, "", "timed out")
        if check and r.returncode: raise Stop(f"Git could not do '{args[0]}': {(r.stderr or r.stdout).strip()[:300]}")
        return r

    def known(self, name): return self.git("rev-parse", "-q", "--verify", name, check=False).returncode == 0

    def online(self, *args):
        """A git command that needs internet. Returns None when it worked, otherwise "offline", "sign in" or "behind"."""
        r = self.git(*args, check=False, wait=240); said = (r.stderr + r.stdout).lower()
        if not r.returncode: return None
        if any(w in said for w in ("could not resolve", "failed to connect", "could not connect", "timed out", "unable to access", "network is")) \
                and "403" not in said: return "offline"
        if "rejected" in said or "non-fast-forward" in said: return "behind"
        if any(w in said for w in ("403", "authentication", "could not read username", "not found", "denied", "permission", "terminal prompts")): return "sign in"
        raise Stop(f"Git said: {said.strip()[:300]}")

    def set_up(self):
        """The first time: a repository in this folder, on the branch dell, starting from the version this copy came from."""
        if not (self.root / ".git").exists(): self.git("init", "-q", "-b", "dell")
        if self.git("config", "remote.origin.url", check=False).returncode: self.git("remote", "add", "origin", self.remote)
        if self.git("config", "remote.origin.url").stdout.strip() != self.remote: raise Stop("This folder is connected to another repository. Ask Akif's main Claude.")
        trouble = self.online("fetch", "-q", "origin")
        if not self.known("HEAD"):
            if trouble == "offline": raise Stop("The first time needs internet. Nothing is lost: the files and the log are in this folder.")
            if trouble: raise Stop(SIGN_IN)
            if self.known("origin/dell"): self.git("reset", "-q", "origin/dell")
            elif self.known("origin/main"):           # which version is this copy? The one with the fewest differences
                self.git("add", "-A"); tree = self.git("write-tree").stdout.strip()
                versions = self.git("rev-list", "-n", "50", "origin/main").stdout.split()
                self.git("reset", "-q", min(versions, key=lambda v: len(self.git("diff", "--name-only", v, tree).stdout.split())))
        elif self.git("branch", "--show-current").stdout.strip() != "dell":
            self.git("switch", "-q", *(["dell"] if self.known("dell") else ["-c", "dell"]))
        return trouble

    def changed(self):
        out = self.git("status", "--porcelain", "-z", "--untracked-files=all", "--no-renames").stdout
        return [e[3:] for e in out.split("\0") if e]

    def look(self):
        """The changed files, without internet and without leaving anything behind. Not set up yet = every file that may go up."""
        if (self.root / ".git").exists(): return self.changed()
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            here = f"--git-dir={t}"; self.git(here, "init", "-q")
            return [f for f in self.git(here, f"--work-tree={self.root}", "ls-files", "-z", "--others", "--exclude-standard").stdout.split("\0") if f]

    def take_main(self):
        """Brings the main Claude's newest work into this folder. Returns the names of files changed on both sides."""
        if not self.known("origin/main") or not self.git("rev-list", "HEAD..origin/main").stdout.strip(): return []
        r = self.git("merge", "-q", "--no-edit", "-m", "Merge main into dell", "origin/main", check=False)
        if not r.returncode: return []
        both = self.git("diff", "--name-only", "--diff-filter=U").stdout.split("\n"); both = [b for b in both if b]
        if both: self.git("merge", "--abort"); return both
        raise Stop("There is unshared work here in the same files as the new version. Share it first, then fetch again.")


def open_to_all(remote):
    """True = strangers can read the repository. GitHub answers "not found" to strangers when it is private."""
    if not remote.startswith("https://github.com/"): return False
    try: urllib.request.urlopen(remote.removesuffix(".git"), timeout=15).close(); return True
    except (urllib.error.URLError, OSError): return False


def message(summary, why):
    summary, why = summary.strip(), why.strip()
    if not re.match(rf"({'|'.join(TYPES)})(\([a-z-]+\))?: \S", summary): raise Stop(f"Start the summary with one of these and a colon: {', '.join(TYPES)}.")
    if len(summary) > 72 or summary.endswith(".") or "\n" in summary: raise Stop(f"Keep the summary on one line, at most 72 characters (now {len(summary)}), without a full stop.")
    if not why: raise Stop("Say in a second text why it was changed.")
    if re.search(r"co-authored-by|generated with", why, re.I): raise Stop("Leave out the line that names Claude as an author.")
    body = "\n".join(textwrap.fill(line, 72, subsequent_indent="  " if line.lstrip().startswith("- ") else "") for line in why.splitlines())
    if bad := in_text(f"{summary}\n\n{body}", log=True): raise Stop(f"The message itself holds {bad[0][1]}. Write it without that.")
    return f"{summary}\n\n{body}\n"


def share(summary, why, repo):
    text = message(summary, why); trouble = repo.set_up(); files = repo.changed()
    if files:
        if bad := problems(repo.root, files):
            raise Stop("Nothing was shared, because of this:\n  " + "\n  ".join(bad[:20]) + "\nTake it out, or move the file to data/, and try again.")
        repo.git("add", "-A"); repo.git("commit", "-q", "-F", "-", text=text); print(f"Saved on this laptop: {summary} ({len(files)} files)")
    else: print("Nothing new to save.")
    if not repo.known("HEAD"): raise Stop("There is nothing to share yet.")
    both = [] if trouble else repo.take_main()
    if not trouble and open_to_all(repo.remote): raise Stop("Strangers can read this repository on GitHub. Akif has to set it to Private first. Nothing was sent.")
    trouble = trouble or repo.online("push", "-q", "-u", "origin", "dell")
    if trouble == "offline": print("There is no internet now. The work is saved on this laptop and goes up the next time you share."); return
    if trouble == "sign in": raise Stop(SIGN_IN)
    if trouble == "behind": raise Stop("Somebody else also wrote on the branch dell. Nothing is lost. Tell Akif to ask the main Claude.")
    print("Shared. In the main chat, Akif can now say: check the Dell.")
    if both:
        raise Stop("The main Claude and this laptop changed the same files: " + ", ".join(both) + ".\nBoth versions are safe. Don't solve this "
                   "here. Akif should tell the main Claude: check the Dell, there is a conflict.")


def get(repo):
    trouble = repo.set_up()
    if trouble == "offline": raise Stop("There is no internet now. The program works with the version that is here.")
    if trouble: raise Stop(SIGN_IN)
    before = repo.git("rev-parse", "HEAD", check=False).stdout.strip(); both = repo.take_main()
    if both: raise Stop("The main Claude and this laptop changed the same files: " + ", ".join(both) + ". Share the work here first. The main Claude solves it.")
    new = repo.git("log", "--no-merges", "--format=- %s", f"{before}..HEAD").stdout.strip() if repo.known("HEAD") else ""
    print("New from the main Claude:\n" + new + "\nClose the program and open START.bat again." if new else "This laptop already has the newest version.")


def main(argv=None, repo=None):
    ap = argparse.ArgumentParser(); ap.add_argument("summary", nargs="?"); ap.add_argument("why", nargs="?", default="")
    ap.add_argument("--get", action="store_true"); ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv); repo = repo or Repo()
    try:
        if a.get: get(repo)
        elif a.check:
            files = repo.look(); bad = problems(repo.root, files)
            print(f"{len(files)} changed files. " + ("Not allowed to go up:\n  " + "\n  ".join(bad) if bad else "All of them may go up.")); return int(bool(bad))
        elif a.summary: share(a.summary, a.why, repo)
        else: raise Stop('Say what changed and why: app/share.py "fix: what changed" "why"')
        return 0
    except Stop as e: print(f"STOP. {e}"); return 1


if __name__ == "__main__":
    sys.exit(main())
