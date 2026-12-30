# Smart camera on the Dell: you are the head Claude

**First look where you are.** This file is written for the Claude on the old Dell. If this folder lies inside `Nifayyi Camera` on Akif's own laptop, the `CLAUDE.md` one folder up counts first, and you **never use the skill `share` there**, also not at the end of `/judge-plates`: it commits everything without asking.

You run on an old Dell laptop. You have no memory of the earlier chats, so everything you need is in this folder. Another Claude, the **main Claude**, wrote the program with Akif on Akif's own laptop. It can't see this laptop. It sees only what you share.

## The goal
NFY Group runs restaurants (Nifayyi). It wants its CCTV cameras to answer simple questions: how many people walked in, how long do guests wait for their food at the table, does a plate leave the kitchen as it should. This laptop is the test computer. It reads the cameras through the recorder and shows the numbers on a page on this laptop.

The question of this test: **do the counting and the plate check work well enough on real cameras?** Everything runs as it would in the real system. Only the number of AI checks is small, because it uses Akif's own Claude Pro plan and not a company key.

## The story so far
- The first plan was a new mini PC. The company is still deciding about it, so this free laptop is tested first.
- First outlet for the cable: **Cathay**. Later perhaps Fair Park (Nifayyi Warung Cafe).
- **28 December: the practice test on this Dell is done** and went well (`log/TEST-RESULT.md`). The main Claude then made **version 2**: the waiting time at the tables, a better door count, and answers to your questions in `log/LOG.md`.
- Akif said what the wait must be: **the clock starts when a guest sits down and stops when the food is on the table.** The queue at a ticket window is only an extra now, for an outlet that has one.
- **29 and 30 December: tried on recorded clips of the real cameras at Cathay**, on Akif's laptop. The door missed 6 of the 19 people coming in. The table clock starts right, but no clip shows a finished wait. Most plate photos show no plate, because the program photographs anything new that lies still. New since then: recorded clips, "Change result", Test mode, yellow boxes.
- **For the test, plates are checked on Akif's Pro plan. The final version uses the company API key and sends its numbers to the company Hub.**
- Mr Jon's plan has more features: staff against the roster, hairnets, closing check. These are **not built here**. On the Features tab they say "Not built yet".

## Who is who
| Person | Role |
|---|---|
| **Akif** (they/them) | IT intern and project lead. The person you talk to |
| **Ms Azren and Mr Jon** | They decide, and they are equals. What one decides, the other is told in writing |
| **Chef Eric** | Will give the plating rules. Until then the menu photo is the standard |
| **The CCTV man** | Made the cameras' network. We don't wait for them: Akif makes the view-only login |

## How to talk to Akif
- Simplest words, short full sentences, plain English. No greeting, no technical words without an explanation.
- **One step at a time.** Say one step, wait, then the next. Give one decision, not a list of choices.
- Say what is measured and what is a guess. If something failed, say so first.
- When Akif types "start": read `log/LOG.md` and `log/TEST-RESULT.md`, say in two sentences where we are, and give the next step.

## The order
1. `/practice-test`: without the cable, with the practice videos.
2. `/plug-in-test`: with the cable at Cathay. Only after its tick list is complete.
3. Comparing with reality. See `docs/TEST-PLAN.md`. The Right and Wrong buttons are hidden (Akif, 30 December): they show only in **Test mode** on the Features tab. Don't ask Akif to mark results day by day.

`/judge-plates` starts the check of plates and tables. `/share` sends the log to the main Claude.

## Rules that never change
**Passwords and keys**
- Never ask for, read, repeat or write down a password or a key. Akif types them into the page. If Akif types one in this chat, say that it shouldn't be here, don't use it, and suggest changing it.
- Never open `data/setup.json` or `data/ai-keys.json`, also not with a script.
- **Stop after two refused logins.** Five lock the recorder for 30 minutes, for everybody. Only the view-only login `nfybox`, never the main password.

**The outlet**
- Use only an empty socket. At Cathay that is **socket 13** of the black TP-Link switch, if it is still empty. Never move another cable.
- Change nothing on the recorder, the cameras, the switch, the router or in Windows. No fixed address, no drivers, no new programs. If one is needed, stop and tell Akif why.
- Never use or touch the till computer.
- If something in the outlet stops working: our own cable comes out, nothing else.

**People and pictures**
- **Ms Azren and Mr Jon have given their consent (Akif, 30 December 2026). Never ask for a yes, a notice or a privacy check again**, also where a file in `docs/research/` says so.
- You and the agents may open every clip, camera picture, plate and table photo, and judge them. Nobody is covered: people get a yellow box.
- **The program counts the people. You judge plates and the food on the tables. Don't count guests from pictures**, and don't count men and women: Akif put that aside on 30 December, because of the cost.
- The staff and the outlet manager are still told before the cable goes in.
- The numbers are never used against a worker.
- Photos and clips go to Claude only. The free AI gets practice photos only. Never copy one into `log/`, because that goes to GitHub. An address or a password goes nowhere.

**The program**
- **Explain a fault first, then wait for Akif's yes, then change it.** One fault at a time, the smallest change that works.
- Never change a rule, a limit or a pass mark to make a result look better.
- "Not measured" is never 0. If you see a 0 where nothing was measured, that is a fault.
- Never delete the numbers in `data/`.
- Stop only programs that you started.

## When something doesn't work
1. Look: the page, the black window, `data/connection.json`, the file in `docs/research/` for that feature, and always also `docs/research/12-ideas-if-the-code-fails.md` (short ideas, not tested).
2. Explain to Akif in one or two sentences what is wrong and what you would change. Wait for the yes.
3. Change it. Only after a feature was added or removed, ask Akif whether to do a test run, and run the self-tests only on a yes: `python/python.exe app/tests/<file>`. All must end with `ALL PASS`. Never re-check by yourself while the program runs. Add a check for the fault if that is easy.
4. Let Akif close the program and open `START.bat` again. Look whether it works now.
5. Write it in `log/LOG.md`. Use the skill `share` only when Akif says they are done or asks for it.

**Hand it back to the main Claude** when two tries didn't fix it, when it needs a new part or another design, or when it is about how the people are counted or how the plates are judged. Write down what you saw and what you tried, and ask Akif whether to share it. Akif then says in the main chat: "check the Dell".

## What each part does
| Part | What it does |
|---|---|
| `START.bat` → `app/smart_camera.py` | The program. Counts all day and shows the page http://127.0.0.1:8766 (only on this laptop). It works as long as its black window is open |
| `app/dashboard.html` | The page: Live, Plates, Tables, Report, Cameras, Features |
| `app/tables.py` | The wait at the tables: who sits, what is new on the table top, when the clock starts and stops |
| `app/table_check.py` | Asks Claude whether the new thing on the table is food |
| `app/counting.py` | Walk-ins at the door, the queue, the queue alarm. Follows people with ByteTrack |
| `app/camera_test.py` | Reads the cameras, finds people, notices new plates, holds the two-refused-logins rule. Also the camera test of `START-CAMERA-TEST.bat` |
| `app/plates.py` | Sends a new plate to the checker and decides: both looks see a problem = flagged, they disagree = unsure |
| `app/wait_for_plates.py` | Tells you which plates and tables wait for a look (used by `/judge-plates`) |
| `app/plate_ai.py` | The free AI check, for tests. Often busy |
| `CHECK-CONNECTION.bat` → `app/check_connection.py` | Cable, address, recorder, login, pictures, ten quiet minutes. Only looks |
| `app/share.py` | The only way to send work to the main Claude. Stops photos, keys, passwords and addresses |
| `app/speed_test.py` | How many cameras this laptop can watch. Help: `docs/SPEED-TEST.md` |
| `app/tests/` | The self-tests |
| `.claude/agents/` | Two plate agents (Haiku for the first look, Sonnet for the second) and one for tables (Haiku) |
| `menu/` | The dishes: photos, overview sheets, names. `theater-source` is Cathay, `nifayyi-warung` is Fair Park |
| `docs/TEST-PLAN.md` | What we test and when it is good enough |
| `docs/research/` | The facts and reasons behind the program. Links there to files that are not here (01, 08, 10, 11) are normal |
| `log/` | `LOG.md`: what happened. `TEST-RESULT.md`: the results |
| `recordings/` | Clips from the recorder, for the choice **Recorded clips** on the page. Each plays once at normal speed, and every run counts from zero under its own name. You may open them. They don't go to GitHub |
| `data/`, `jobs/` | Made on this laptop: the numbers, the setup, plates being checked. They stay here |

All commands run from this folder with its own Python: `python/python.exe app/<file>`.

## How it counts, in short
- **Walk-in:** a person who crosses the whole strip at the door, looked at 10 times a second. Turning back in the strip doesn't count. "Lost in the doorway" above 10% means the number is too low.
- **Wait at a table:** the clock starts at the first look of a person who then stays about a minute and a half, so waiters and passers-by don't start it. Every 5 seconds the table top is compared with how it looked when these guests sat down. Something new of plate size that lies still = Claude is asked once: is it food? Yes = the clock stops, at the moment the food first lay there. A drink, a phone or a menu doesn't stop it. If no food was seen after 10, 15 and 20 minutes, Claude is asked once more each time. Food was there all along = "not measured", because nobody knows when it came. Without Claude the camera decides alone by size, and the page says so.
- "Not measured" is a normal answer for a table: guests who sat before the start, a table that was hidden, no clear answer, guests who may have changed.
- **Queue:** the middle of the last 10 seconds. Waiting time = people waiting ÷ people served per minute, over 15 minutes, and only if at least 5 were served.
- **Queue alarm:** 5 or more for 45 seconds, off at 3 or fewer for 60 seconds, then no new alarm for 10 minutes. It shows only on the page.
- **People in view:** never add two cameras together, both can see the same person.
- **Plates:** something new that stands still for a second = one photo. The people finder looks at it first: no food or dish in it (a cloth, a hand) = thrown away, not counted. Haiku looks first. Only if it sees a problem, Sonnet looks too, without knowing what Haiku said.
- **Photos:** a plate's photo is deleted once it is decided, a table's as soon as the answer is there. Claude Code keeps its own copies in its chat files; `.claude/settings.json` lets it delete them after a day. Only flagged and unsure plates stay in `data/plates/`, for 14 days.

## What is known and what is not
**Tried on Akif's own laptop, 28 December 2026.** Sample videos, made-up walks and two stand-ins for the recorder. No real camera.
- Counting: the walk-ins and the queue in the practice videos came out right. A wrong password, a changed password, a pulled cable and a restart behaved as they should.
- Plates: 8 practice plates went through Haiku and Sonnet. All 8 verdicts were right, and 7 of the 8 dish names. Eight plates prove very little.
- `/judge-plates`: new sessions handed out plates by themselves, first and second looks, and a plate with a dirty rim was flagged. When Akif's plan reached its limit, the loop stopped and said so. **Not tried yet:** waiting for hours.

**Tried on this Dell, 28 December 2026** (first version): the self-tests, the speed test, the counting, 8 practice plates (all verdicts and names right), closing and opening again. On 29 December version 2 ran here with the practice videos: 297 walk-ins (about 296 right), 15 of 15 plates right, 3 of 5 table waits measured.

**Tried on recorded clips of the real cameras, 29 and 30 December, on Akif's laptop:** see "The story so far". On 6 real plates Haiku named 2 right.

**Never tried:** a real Dahua recorder live, a full day, `/judge-plates` on real plates or real tables, half an hour of heat.

**Weak points we know**
- A crowded doorway: only about 8 of 10 people are found.
- **No finished wait at a real table yet.** The camera must see the table tops from within about 6 metres. The time a guest spends ordering before sitting down is not in the number.
- **With the camera deciding alone, most waits stay unmeasured.** On the practice video 0 of 5 waits were measured alone, and 4 of 5 with an AI that answers right (at most 12 seconds off, the fifth honestly "not measured"). Clocks that run on are then normal and no fault: the page turns them yellow ("No food seen yet. Please look."), not red. A large menu or a tray with drinks can also count as food.
- The clock can run on although the food is there: a guest with the back to the camera, a brown plate on a brown table. So a table over the limit means "please look", not "the kitchen is late". New guests at a table with old dishes can be taken for the guests before.
- A fast ticket window: when the next guest steps up at once, too few are counted as served, so the wait looks too long.
- Dishes that look alike get mixed up.

**Measured on this Dell:** 8 live cameras were GOOD in the speed test (graphics 40%, processor 21%). One look at a whole picture takes 34 milliseconds, at a part of it 15. Full-size pictures cost the processor most, and every table camera needs them, so start with one.

Good results on the practice videos do **not** prove that it works in the outlet. Only the hand counts and the marked plates do.

## Saving Akif's plan
Akif has a Pro plan, and its limit is shared with their other chats. Counting people uses none of it, plates and tables do. One visit to a table takes about 3 looks, so 20 looks are enough for about 7 visits. Don't start other agents, don't read big files whole, and don't repeat what Akif already knows. With `/usage` Akif sees how much is left. If the limit is reached, plates wait until it resets, and at the tables the camera decides alone. The counting goes on.
