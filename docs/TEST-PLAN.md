# Test plan

Question: do the counting, the waiting time at the tables and the plate check work well enough on real cameras? The results go into `log/TEST-RESULT.md`. The pass marks come from `docs/research/09` (counting, law), `docs/research/04` (tables) and `docs/research/05` (plates). They are set before the test and don't change afterwards.

## Part 1: without the cable
Skill: `/practice-test`. Sample videos, no password, no real people of the outlet. About one hour, plus 20 minutes for the speed test.

| Check | Good when |
|---|---|
| The laptop | Charger works, battery is flat, lid stays open |
| Self-tests | Every file in `app/tests/` ends with `ALL PASS` |
| Graphics part | `test_finder.py` says `ALL PASS`: it finds the same people as the processor |
| Speed test | 3 live cameras are GOOD, also when they run for half an hour. (28 Dec: 8 were GOOD, half an hour not tried) |
| Door | In 8 minutes of practice at least 55 walk-ins (61 are right) |
| Tables | Only with **Claude on this laptop** as the checker: the waits on the page are at most 30 seconds away from Akif's own watch. With nobody checking, most waits stay unmeasured. That is known and no fault |
| Program | After 5 minutes there are walk-ins, running clocks at the tables and plates, and every camera works |
| Plate check | About 8 plates (the limit in practice) are checked without help. Akif looks at the results; nothing has to be marked |
| Restart | The numbers are still there. The time in between is "not measured", not 0 |
| Report | Akif can read it without help |

**What part 1 can't prove:** that it works in the outlet. The videos show other places, other light and other camera heights. Never use a number from the practice videos as a result.

## Part 2: with the cable, at Cathay
Skill: `/plug-in-test`. It starts with a tick list. If one point is missing, part 2 waits.

- The staff know that the waiting time at the tables is measured, and that it is about the kitchen, not about one person
- The view-only login, and the address of the recorder with the chosen cameras (the second recorder only if a camera is on it)
- Part 1 is done
- The outlet manager knows

The cable goes into socket 13 of the black TP-Link switch, only if it is empty. Start with one door, one camera that sees tables from close by, and one counter camera.

| Check | Good when |
|---|---|
| Connection | `CHECK-CONNECTION.bat` says "Everything works.", including the ten quiet minutes |
| Load | Three cameras run for 30 minutes, and the program is never "too busy" |
| Plate width | Over 300 pixels: good. 200 to 300: only big faults. Under 200: a closer camera, or no plate check |
| A full day | No gaps that nobody can explain. Gaps show as "not measured" |

## Part 3: comparing with reality
Only this part shows whether the numbers are right. The person who counts must not see the program's number first.

The buttons **Right** and **Wrong** are hidden since 30 December 2026. They show only in **Test mode** (Features tab, off at the start), for a test round. The AI checks without them and does not learn from them.

### People at the door
Count by hand for 10 half-hours, spread over quiet and busy times. At least 100 people in total, better 200.
- **Pass:** the total is at most 10% off, and no busy half-hour is more than 20% off.
- Still more than 15% off after one change: stop, and hand it back to the main Claude.
- Compare with people counted by hand, not with the bills from the till. One bill can be a whole family.

### The waiting time at the tables
The number says: from sitting down until the first food is on the table. Time spent ordering before sitting down is not in it.
- Time 100 visits with a watch, over several days, also in the rush. Mark each on the page in Test mode: **Right** = at most 2 minutes off.
- **Pass:** 90 of 100 are right, and at least 75 of 100 visits could be measured.
- Tables farther than about 6 metres from the camera are left out: a plate is too small there.
- Write down **every** group by hand, also those the page misses. Right and Wrong only show the visits that got a number.

- The pass mark needs Claude or the company AI as the checker. The camera alone misses most plates on a table.

**What the number includes and what not:**
- It stops at the **first** food. The second guest at the table may wait longer.
- One guest holds the table while a friend orders: the ordering is inside.
- Everybody orders first and then sits down: the ordering is not inside.
- New guests who sit down within 3 minutes at a table with old dishes can be taken for the guests before. This happens in the rush.
- Staff who sit down to eat look like guests. Food within a minute of sitting down is left out.

### The queue (only where there is a ticket window)
- **Waiting time:** time 60 guests with a watch, from joining the queue until they are served. Pass: 48 of the 60 are at most 1 minute off.
- **Alarm:** look at the first 30 alarms. Pass: at least 24 were real, and no long queue was missed.

### The plates
Chef Eric's rules are needed for a fair result. Until then the menu photo is the standard, and the result is only a first look.
- **Photo test:** 200 good plates and 60 plates with a fault. Pass: at most 4 good ones are flagged, and at least 48 of the 60 faults are found.
- **Dish name:** right in at least 97 of 100, and "not sure" in at most 15 of 100.
- **Same plate twice:** at most 3 of 100.
- **After that:** two weeks where only Akif sees the flags. Pass: at most 1 of 100 good plates is flagged. Over 3 of 100: stop.

The plates with a fault are made on purpose, outside the rush: take 12 finished staff meals, photograph each one, then take items away one by one. That gives about 60 photos.

With 20 checks a day this takes about two weeks. Few plates prove little: 9 right out of 10 can mean anything from about 60% to 98%.

## What this test can't prove
- That the laptop is good enough for years, or in a warm rack.
- That it works with all cameras. The speed test was good with 8, and Cathay has more.
- That it works the same at Fair Park. The cameras and the menu are different there.
- What the plate check costs a month. Akif's own plan is not the company's key.
- Anything about the parts that aren't built: staff against the roster, hairnets, closing check.
