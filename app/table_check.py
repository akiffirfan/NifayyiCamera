"""Asks an AI one question about a table: is there food now that was not there when these guests sat down?

tables.py notices that something new lies still on a table and gives two pictures of the table top: from when the guests
sat down, and now. A yellow line shows which table is meant. Who answers is the choice of the setup:
  claude   Claude on this laptop: a folder in jobs/ for each question, for the agent table-look (Haiku)
  api      the Claude API with the company's key, the same model and question
With nobody, the free AI, no Claude looking or the daily limit reached, nothing is asked: the camera decides alone, by the
size of the new thing, and the page says so. The limit counts apart from the plates, so tables can't use up the plate checks.
Pictures are only in memory, and in jobs/ until the answer is there.
"""
import datetime, json, shutil, time

import cv2

from plates import ANSWERS, ANSWER_WITHIN, JOBS, NAMES, SYSTEM, YES_NO, ClaudeApi, Wrong, rel, shape

TASK = """Both pictures show the same restaurant table, by the same camera. The first is from when the guests sat down, the
second is from now. The yellow line is drawn on purpose: it goes around the table that is meant. People and other tables may
be in the picture too. Judge only what lies on the table inside the yellow line.
Compare the table tops and answer:
- new_food: is there a plate, bowl, basket or tray with food now that was not there before? Plates that were already there
  in the first picture don't count, also when they were moved. A drink, an empty plate, cutlery, a phone, a menu, a bag or
  tissues is not food.
- new_drink: is there a glass, cup, can or bottle now that was not there before?
- table_visible: can enough of the table top be seen now to answer? Hands, arms, menus or people may cover it."""
SHAPE = shape(visible={"type": "string"}, new_food=YES_NO, new_drink=YES_NO, table_visible=YES_NO)
KEYS = ("new_food", "new_drink", "table_visible")


def read(answer):
    if not isinstance(answer, dict) or any(answer.get(k) not in ANSWERS for k in KEYS): raise Wrong("new_food, new_drink and table_visible must be yes, no or cannot_tell")
    return {k: answer[k] for k in KEYS}


def jpg(img): return cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 90])[1].tobytes()


class TableCheck:
    """Belongs to plates.Desk, which runs work() twice a second."""
    def __init__(self, desk):
        self.desk, self.open = desk, {}               # (visit, question) -> what is needed when the answer comes
        for f in JOBS.glob("t*-*"): shutil.rmtree(f, ignore_errors=True)

    def used(self): return self.desk.book.looks(self.desk.place, datetime.date.today())
    def left(self): return self.used() + sum(not q["counted"] for q in list(self.open.values())) < self.desk.limit
    def can_ask(self): return self.left() and (self.desk.checker == "api" or self.desk.checker == "claude" and self.desk.watching())

    def ask(self, visit, k, before, now, give):
        """give(answer) is called later with the answer, or with None when there is no usable one."""
        q = dict(visit=visit, k=k, give=give, at=time.time(), counted=False); pics = jpg(before), jpg(now); self.open[visit, k] = q
        if self.desk.checker == "api": self.count(q); self.desk.pool.submit(self.with_api, q, pics); return
        folder = q["folder"] = JOBS / f"t{visit}-{k}"; shutil.rmtree(folder, ignore_errors=True); folder.mkdir(parents=True)
        for name, data in zip(("before.jpg", "now.jpg"), pics): (folder / name).write_bytes(data)
        text = f"""{SYSTEM}

## Look at one table
Open the first picture, from when the guests sat down: {rel(folder / "before.jpg")}
Open the second picture, from now: {rel(folder / "now.jpg")}
{TASK}

## Your answer
Write {rel(folder / "answer.json")} with exactly this, and nothing else in the file:
{{"visible": "what is new on the table, at most 15 words", "new_food": "yes", "no" or "cannot_tell",
 "new_drink": "yes", "no" or "cannot_tell", "table_visible": "yes", "no" or "cannot_tell"}}
"""
        (folder / "question.new").write_text(text, encoding="utf-8"); (folder / "question.new").replace(folder / "question.md")

    def count(self, q): q["counted"] = True; self.desk.book.looked(self.desk.place, time.time())

    def done(self, q, answer):
        self.open.pop((q["visit"], q["k"]), None); q["give"](answer)
        if "folder" in q: shutil.rmtree(q["folder"], ignore_errors=True)

    def work(self):
        """Reads the answers of the agents."""
        for q in [q for q in list(self.open.values()) if "folder" in q]:
            file, taken = q["folder"] / "answer.json", q["folder"] / "taken"
            if taken.exists() and not q["counted"]: self.count(q)
            if file.exists():
                try: self.done(q, read(json.loads(file.read_text(encoding="utf-8-sig"))))
                except (OSError, ValueError):
                    if time.time() - file.stat().st_mtime > 5: self.done(q, None)      # not just being written
                except Wrong: self.done(q, None)
            elif time.time() - q["at"] > ANSWER_WITHIN: self.done(q, None)

    def with_api(self, q, pics):
        try:
            words = lambda t: {"type": "text", "text": t}
            a = self.desk.api.ask("first", [words("First picture, when the guests sat down:"), ClaudeApi.image(pics[0]), words("Second picture, now:"),
                                            ClaudeApi.image(pics[1]), words(TASK + '\nIn "visible": what is new on the table.')], SHAPE)
            self.done(q, read(a))
        except Exception: self.done(q, None)          # no internet, no credit, no usable answer: tables.py asks again or gives up

    def says(self):
        """One sentence for the page."""
        c = self.desk.checker; alone = "The camera decides alone when food has come, by the size of what is new."
        if c not in ("claude", "api"): return alone
        if self.used() >= self.desk.limit: return f"Today's limit of {self.desk.limit} looks at tables is reached. " + alone
        if c == "claude" and not self.desk.watching(): return "Claude is not looking yet: type /judge-plates in Claude. Until then: " + alone[0].lower() + alone[1:]
        return f"{NAMES['first']} checks whether what is new on a table is food."
