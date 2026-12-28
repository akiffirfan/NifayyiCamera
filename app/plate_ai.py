"""The free AI plate check. For testing only, and off until somebody turns it on in the setup.

It sends one small photo of the new plate and a few yes/no questions to a free AI on the internet. Nothing else is sent:
no outlet name, no camera name, no picture of the dining area. Free AI companies may keep the photos and learn from them.

It asks what research/05 advises: yes/no questions with "cannot see", never a score. It does not know our dishes, so it
can't say that something is missing. The answer changes nothing by itself: a person marks it right or wrong.
plates.py decides when a photo is sent.
"""
import base64, json, os, re, urllib.error, urllib.request

OPENROUTER, GEMINI = "https://openrouter.ai/api/v1", "https://generativelanguage.googleapis.com/v1beta"
# tried from top to bottom, because free AIs are often busy (tried out on 28 December 2026)
SOURCES = [("openrouter", "particle-ai/particle-1:free", "Particle"), ("openrouter", "google/gemma-4-31b-it:free", "Gemma 31B"),
           ("openrouter", "google/gemma-4-26b-a4b-it:free", "Gemma 26B"), ("gemini", "gemini-flash-lite-latest", "Gemini Flash-Lite")]
NAMES = {"openrouter": "OpenRouter", "gemini": "Google Gemini"}
GAP = {True: 15, False: 60}                          # seconds between two photos: practice, real cameras
TRY_AGAIN, TIMEOUT = 30, 30

QUESTION = """This photo shows one spot on a restaurant serving counter. Say only what you can see. Do not guess.
Answer with one JSON object and nothing else:
{"note": what you see, at most 12 words,
 "food": "yes" or "no": is there a plate or bowl with food,
 "blocked": "yes" or "no": does a hand, arm or other object cover part of the plate or bowl,
 "marks_on_rim": "yes", "no" or "cannot see": are there spots, drips or smears of sauce or food on the outer edge of the plate, away from the main food}"""


class BadKey(Exception): pass
class Busy(Exception): pass
class Offline(Exception): pass


def kind_of(key):
    return "openrouter" if key.startswith("sk-or-") else "gemini" if key.startswith(("AIza", "AQ.")) else None


def call(url, headers, body=None, timeout=TIMEOUT):
    data = json.dumps(body).encode() if body is not None else None
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data, {"Content-Type": "application/json", **headers}), timeout=timeout) as r:
            return json.loads(r.read(2_000_000))
    except urllib.error.HTTPError as e:               # never pass the raw text on
        text = e.read(4000).decode(errors="replace")
        raise BadKey() if e.code == 401 or (e.code in (400, 403) and "API key" in text) else Busy()
    except TimeoutError: raise Busy()
    except urllib.error.URLError as e: raise Busy() if isinstance(e.reason, TimeoutError) else Offline()
    except (OSError, ValueError): raise Busy()


def check_key(kind, key):
    """True = works, False = refused, None = could not ask now."""
    try:
        if kind == "openrouter": call(OPENROUTER + "/key", {"Authorization": "Bearer " + key}, timeout=10)
        else: call(GEMINI + "/models?pageSize=1", {"x-goog-api-key": key}, timeout=10)
        return True
    except BadKey: return False
    except (Busy, Offline): return None


def ask(kind, model, key, photo):
    picture = base64.b64encode(photo).decode()
    if kind == "openrouter":
        r = call(OPENROUTER + "/chat/completions", {"Authorization": "Bearer " + key}, {
            "model": model, "max_tokens": 1500, "temperature": 0, "reasoning": {"enabled": False},
            "messages": [{"role": "user", "content": [{"type": "text", "text": QUESTION},
                          {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + picture}}]}]})
        text = lambda: r["choices"][0]["message"]["content"]
    else:
        r = call(f"{GEMINI}/models/{model}:generateContent", {"x-goog-api-key": key}, {
            "contents": [{"role": "user", "parts": [{"inline_data": {"mime_type": "image/jpeg", "data": picture}}, {"text": QUESTION}]}],
            "generationConfig": {"responseMimeType": "application/json", "maxOutputTokens": 600, "temperature": 0,
                                 "thinkingConfig": {"thinkingLevel": "minimal"}}})
        text = lambda: "".join(p.get("text", "") for p in r["candidates"][0]["content"]["parts"])
    try:
        a = json.loads(re.search(r"\{.*\}", text(), re.S).group(0))
        food, blocked, marks = (str(a[k]).strip().lower() for k in ("food", "blocked", "marks_on_rim"))
        if food not in ("yes", "no") or blocked not in ("yes", "no") or marks not in ("yes", "no", "cannot see"): raise ValueError
    except (KeyError, IndexError, TypeError, ValueError, AttributeError): raise Busy()      # no usable answer: ask the next one
    verdict = "blocked" if blocked == "yes" else "no plate" if food == "no" else {"yes": "dirty", "no": "clean"}.get(marks, "unclear")
    return verdict, " ".join(str(a.get("note") or "").split())[:120].rstrip(".")


def answer(keys, photo):
    """Asks one free AI after the other until one gives a usable answer: its name, the verdict, a short note."""
    refused = 0
    for kind, model, name in SOURCES:
        if kind not in keys: continue
        try: return (name, *ask(kind, model, keys[kind], photo))
        except BadKey: refused += 1
        except Busy: pass
    raise BadKey() if refused == sum(kind in keys for kind, _, _ in SOURCES) else Busy()


def keys_on_this_computer():
    found = {"openrouter": os.environ.get("OPENROUTER_API_KEY"), "gemini": os.environ.get("GEMINI_API_KEY")}
    return {k: v for k, v in found.items() if v}
