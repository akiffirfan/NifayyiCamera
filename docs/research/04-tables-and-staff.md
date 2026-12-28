# Tables and staff: how long guests wait, and how many staff are seen

> One photo of each table every 15 seconds is enough to time tables, and drawn areas are enough to count staff at the counter and in the kitchen. The two weak spots are "food has landed" and "staff or guest on the dining floor", so both need a second source and a hand check before anyone trusts them.

**Checked:** 23 December 2026

## In short

- **Knowing that a table is taken is the easy part.** A 2026 study in one Indonesian restaurant sorted 18 tables into empty, occupied and dirty with about 95% precision and recall, after training on 300 pictures of that same room. Most mix-ups were between empty and dirty ([preprint, Kurniawan](https://archive.umsida.ac.id/index.php/archive/preprint/download/12347/89309/98542)). It was one room and one webcam, so it is not proof for ours.
- **Nobody has published how accurately a camera times "guest sits, then food lands".** The closest system, also in one Indonesian restaurant, reports 85% for customers and 83% for food, and warns after 10 minutes. It gives no timing error ([Amanullah, 2025](https://ejournal.itn.ac.id/jati/article/download/15453/8746)).
- **Guests may order before they sit.** In the current plan a guest queues at the ticket window first and sits down afterwards. "Sit until food" then leaves out part of the wait. The fair number is "paid at the till until food on the table", and that needs a table number on the bill.
- **A uniform checker looks better in the lab than in the shop.** One store system scored 98.15% on its own check pictures. On another day it reached 0.88 precision and 0.85 recall, although it had learned from about 253,000 pictures ([Nguyen Dinh, 2023](https://arxiv.org/pdf/2309.03232)).
- **So the place should decide first, not the clothes.** Whoever stays in an area where guests never go is staff, with or without a uniform or headscarf. Uniform is only extra evidence, and "unknown" must be an allowed answer.
- **The staff number means "seen at the counter and kitchen", not "on duty".** Cameras cannot see the store room, the toilet or a break. One camera maker says the same of its own feature: a hidden person looks like an empty post ([ACTi](https://www.acti.com/zh-cn/technologies/absence-detection)).
- **100 hand-checked examples are the least for a claim like "90% right".** With 96 right out of 100, the true figure can still be as low as 90%. With 19 right out of 20 it can be as low as 76% (our calculation, below).

## What this means for our project

**Do:**
- **Tables:** take one full-size photo per dining camera every 15 seconds, cut out each table, and keep the timer on the table, never on a person.
- **Food:** let the box notice that something new is on the table, then let Claude confirm with one yes/no question about two pictures (when the guests sat, and now). Join with the till if the bill carries a table number.
- **Staff or guest:** use the place rule in week 1. Add a uniform checker only if staff walking the dining floor must be counted too.
- **Staff count:** per 15 minutes, report the usual number seen at each post and the longest time the post was empty. Put the roster number beside it, without calling the difference "absent".
- Report how often the answer was "unknown" or "view blocked". A number without that is misleading.

**Do not:**
- Do not start with a tracker that follows every person all day. It needs more than ten times as many checks as table photos, and trackers lose people behind passers-by.
- Do not count "staff in the whole outlet" by adding up cameras.
- Do not use age, face, headscarf or body shape to decide the role.
- Do not use these numbers for one person's pay, warning or attendance.

**Decide later:**
- Whether "table wait" starts at sitting or at paying. Decided by looking at one till bill: does it show a table number, and what time does it print?
- Whether a uniform checker is worth it. Decided by how many minutes a day staff are "unknown" after two weeks of the place rule.
- Whether far tables can have a food timer at all. Decided by the pixel check below, on one free snapshot per dining camera.

## The three recommendations

| Job | Do this | Why this and not the other ways |
|---|---|---|
| Table taken, free, dirty | Person detector on each table's cut-out, every 15 s, with slow switching between states | Sitting lasts minutes. Following people adds load and errors, not accuracy |
| Food landed, table wait | Box spots a change on the table top, Claude confirms, till gives the order time if possible | General detectors are poor on small crockery. A yes/no question on two pictures is a simpler task than counting or judging |
| Staff or guest, staff count | Drawn staff-only areas, one owner camera per area, middle value per 15 minutes | Needs no training pictures, works without uniform, and needs no identity |

## Tables: how systems decide

All systems we found use the same base: detect people, then test whether they are inside a drawn table area. They differ in how they avoid flicker.

| System | How it decides | Measured result and conditions |
|---|---|---|
| [Güler, 2025](https://dergipark.org.tr/en/download/article-file/4495676) (test restaurant, Türkiye) | One camera per table, table box widened by 30 pixels, people counted inside, run on a schedule, for example every 5 minutes | Table finding 0.985 mAP. The people count was compared by hand for only about 1.5 hours and 2 tables, mostly empty. All matched. Far too small to be proof |
| [Kurniawan, 2026](https://archive.umsida.ac.id/index.php/archive/preprint/download/12347/89309/98542) (real restaurant, Indonesia) | One model learns three looks: empty, occupied, dirty | 104 test pictures with 1,872 tables from separate recording sessions. Small YOLOv8n: precision 94.7%, recall 92.9%. Largest of the three tested, YOLOv8m: 95.8% and 95.0% |
| [Anggraini, 2026](https://journal.ipm2kpe.or.id/index.php/INTECOM/article/download/18569/12275/161611) (real cafe, Indonesia) | Follows people (YOLOv11 + BoT-SORT). Under 30 s does not count as a visit | Detector precision and recall 93.4%. 103 of 120 tracks lasted 30 s. The visit length itself was not checked against a stopwatch |
| [Mulyana, 2025](https://journal.ipm2kpe.or.id/index.php/INTECOM/article/view/16465) (cafe, Indonesia) | Follows people (YOLOv8 + Deep SORT), links them to tables | Tracking "over 85%" in good light and at a good angle. 5 videos of 10 to 20 minutes |
| [restaurant-table-monitor](https://github.com/ashfaknawshad/restaurant-table-monitor) (code, MIT) | Sitting = in the zone 20 s, nearly still, squat body box. Empty = nobody seated for 60 s | Only one 59-second clip. No accuracy figure yet |

**A warning about "accuracy".** In a 2026 laboratory test with 20,722 hand-labelled frames, a detector with a tracker was right about "someone is here or not" in 81.9% of frames ([Qaisar, 2026](https://arxiv.org/pdf/2603.26081)). The room was occupied in 17,761 of those frames. Always answering "occupied" would have scored 85.7% (our calculation). So never accept one accuracy figure. Ask for the errors in each state.

### Following people, or one photo every 10 to 30 seconds?

Take photos. Reasons:

1. **Load.** 12 tables every 15 s is about 0.8 checks a second. Following people at 5 pictures a second on two dining cameras is 10 checks a second, or more if the picture must be cut into parts. The box manages about 40 to 60 a second on small 320-pixel pictures, and about 25 to 45 on whole views, for everything together (estimate, not measured; see [02-software-for-the-box.md](02-software-for-the-box.md)).
2. **Detail.** Photos can come from the full picture, the live stream uses the small copy. The author of the repo above tested one frame with about 25 people: a small model at 640 pixels found 5, a larger one at 1280 found 19 to 21. The larger one took 0.5 s per frame on a laptop processor.
3. **Errors do not pile up.** A lost track restarts a personal timer. A table timer does not care who sits there. The same repo keeps its timers on tables for this reason.

What the photo interval costs in timing (our simulation: waits of 5 to 20 minutes, two "yes" out of the last three looks needed, time taken from the first "yes"; misses assumed random):

| Photo every | Food seen in 95% of looks | in 83% | in 60% | in 40% |
|---|---|---|---|---|
| 10 s | within 1 min: 100% | 100% | 96% | 75% |
| **15 s** | **100%** | **99%** | **89%** | **64%** |
| 30 s | 99% | 95% | 75% | 46% |
| 60 s | 94% | 85% | 60% | 33% |

So the interval hardly matters if the camera sees the table top well, and nothing saves a table that is badly seen. In real life misses are not random: an arm or a menu can hide a plate for minutes. Real figures will be worse.

### Hard cases

| Case | What the system does |
|---|---|
| Waiter stands at the table | Stands there for seconds, not minutes. "Seated" needs a person in 4 of 6 looks (90 s) |
| Passer-by | Same rule. Draw the area around table and chairs, not the walkway |
| Guest hidden behind another | Do not count heads per table. One visible person is enough for "occupied" |
| Everyone at the counter or toilet | Table stays occupied for 3 minutes while bags, drinks or plates remain |
| Bag on a chair, nobody there | State "held". Not occupied, not free, no timer. A [library study](https://arxiv.org/pdf/2306.16080) needed a separate second model for this case |
| Child or baby chair | A child may be missed. An adult at the table is enough |
| Shared or joined tables | Join both areas into one table for that day part. If two parties share one table, only the first wait is measured, and the visit is marked "shared" |
| Guests sit at a dirty table | Old plates would stop the timer at once. So compare with the picture taken when they sat, never with a clean table |
| Drinks come first | Count "first drink" separately. It does not stop the food timer |
| Someone blocks the camera | "View blocked". The visit gets a wait of "not measured" |

## Has the food landed?

**Can a normal detector see a plate or cup?** Sometimes. The free general models know "bowl" and "cup" but have no class for "plate" or "food". On the standard test pictures a common model scored about 40 out of 100 for bowl and 41 for cup, against 54 for person. The same model scored 24 for small objects and 44 for medium ones ([Detectron2 result file](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_50_FPN_3x/137849458/metrics.json)). "Small" there means under 32 by 32 pixels.

**Pixels.** These figures scale our earlier calculation (a 26 cm plate is about 90 to 125 pixels wide at 4 m with the camera type known from another outlet). They are estimates and not measured on site.

| Distance from camera | Plate 26 cm, full 4 MP picture | Same plate, small copy (704 wide) | Cup 8 cm, full picture |
|---|---|---|---|
| 3 m | 120 to 167 px | 33 to 46 px | 37 to 51 px |
| 4 m | 90 to 125 px | 25 to 34 px | 28 to 38 px |
| 6 m | 60 to 83 px | 17 to 23 px | 18 to 26 px |
| 8 m | 45 to 63 px | 12 to 17 px | 14 to 19 px |

Working rule (estimate, to be tested): the food timer needs the plate at least 60 pixels wide in the full picture, so tables within about 6 m. Farther tables get "taken or free" only. Never look for food in the small copy.

**Detector or Claude?** We found no test of any vision model on "is there food on this restaurant table". Two related results:

- Store pictures are hard. On a benchmark of food-service and shop pictures the best model listed (Seed 1.8) scored 69.0 out of 100, and Gemini 3 Pro 63.6. No Claude model is in that table ([ShopBench, Shen, 2026](https://arxiv.org/pdf/2601.21342)).
- Counting is a weak point. Claude Sonnet 4.5 gave the exact number in 21% of real pictures in one counting test, with up to 40 objects ([Hou, 2025](https://arxiv.org/pdf/2512.15254)). That is an older model and a harder task than ours. The lesson: ask yes/no, not "how many".

Costs and picture sizes for Claude are in [06-claude-photo-checks.md](06-claude-photo-checks.md).

**What the question looks like:**

```
Picture A: this table when the guests sat down. Picture B: the same table now.
Answer only from what you can see. If hands, menus or people cover the table top, say cannot_see.
{ "new_food": "yes|no|cannot_see",      // a plate, bowl or tray with food that is not in A
  "new_drink": "yes|no|cannot_see",
  "old_dishes_from_A_still_there": "yes|no|cannot_see" }
```

### Can the till replace the hard part?

Half of it. The till knows when the order was made. It does not know when the food arrived.

- **What restaurants do:** kitchen screens start a clock when the order is sent and stop it when the kitchen marks it done ([Toast](https://doc.toasttab.com/doc/platformguide/adminInterpretingTicketTimes.html)). That measures the kitchen, not the walk to the table, and the kitchen usually has to tap the screen. Our rule says no extra steps for the kitchen.
- **The till clock is not the table clock.** A Cornell case study timed 100 parties by hand. The visits lasted 53 min 15 s on average, longer than the till records suggested (dinner average 50 minutes), because a bill is not opened when guests sit or closed when they leave ([Kimes, 2004](https://ecommons.cornell.edu/server/api/core/bitstreams/2baf3e15-cfd5-403d-9397-793aec70f8cc/content)).
- **How long is normal?** In that restaurant, order to main dish took 11 min 31 s on average, with a spread (standard deviation) of 5 min 6 s. It is old (2001), American and has table service, so do not copy it as a target.

| What the bill shows | What we can measure |
|---|---|
| Table number and time | Order to food per table. The best version: till time in, camera time out |
| Order number only, guests carry a number stand | Sit to food per table. The till only checks the totals for the hour |
| Nothing usable | Sit to food only. Say clearly that ordering time is not in it |

Also possible: one friend holds the table while another queues. Then "sit to food" includes the queue. With the till time this shows up. Without it, it looks like a slow kitchen.

## The table state machine

"State machine" means a table is always in exactly one state, and only fixed events move it on. Starting values are estimates unless a source is named. Put them all in a settings file.

```
LOOK_EVERY      = 15 s      # one full-size photo per dining camera
SEAT_LOOKS      = 4 of 6    # person in table area -> seated (90 s; rejects waiters, passers-by)
EMPTY_AFTER     = 180 s     # nobody seen for this long, and view not blocked
                            # (a public repo uses 60 s; longer here because looks are rarer)
FOOD_LOOKS      = 2 of 3    # two "food" answers
CHANGE_MIN      = 0.08      # share of table-top pixels changed since sitting (tune on site)
CLAUDE_GAP      = 60 s      # at least this long between two questions on one table
CLAUDE_MAX      = 6         # questions per visit, then "not measured"
FALLBACK_ASK    = 10, 15, 20 min after sitting, if the box noticed nothing
BLOCKED_MAX     = 5 min     # longer blocked during the wait -> wait is "not measured"
WAIT_ALERT      = 20 min    # only after the hand check has passed
DIRTY_ALERT     = 10 min

states: FREE, SEATED, ORDERED, SERVED, LEAVING, DIRTY
flags:  held, shared, blocked, wait_quality = ok | approx | not_measured

every LOOK_EVERY, for each table:
  crop    = table area from the full-size photo (table + chairs, 15% margin)
  persons = people whose seat point is inside the area
            (seat point = 70% down the box, near the chair; same trick as the public repo)
            (photos give no roles: staff who sit down to eat count as guests, a known error)
  if table top is covered or the picture is bad: blocked = true, keep state, next table

  FREE or DIRTY:
    if persons seen in SEAT_LOOKS:
        sat_at    = time of the FIRST of those looks     # back-dated, so no 90 s delay
        picture_A = crop at that look
        state     = SEATED
        old_dishes = was DIRTY

  SEATED:
    if till bill with this table number, not older than 45 min and not used before:
        ordered_at = bill time; state = ORDERED          # may be BEFORE sat_at. That is normal
    fall through to the food check                       # works with no till at all

  SEATED or ORDERED:
    candidate = table top differs from picture_A by more than CHANGE_MIN
                and stays so for 2 looks and nobody is standing at the table now
    if candidate or FALLBACK_ASK reached:
        ask Claude(picture_A, crop)    # respects CLAUDE_GAP and CLAUDE_MAX
        "new_drink" only -> drink_at = this look; refresh picture_A for drinks
        "new_food" twice, FOOD_LOOKS -> state = SERVED
            served_at = first look of the change that Claude confirmed    # not the time of the answer
            found only by FALLBACK_ASK -> served_at = that look, wait_quality = approx
    if CLAUDE_MAX used up or blocked > BLOCKED_MAX: wait_quality = not_measured
    if nobody for EMPTY_AFTER: visit "left without food seen"; state = LEAVING

  SERVED:
    if nobody for EMPTY_AFTER: left_at = last look with a person; state = LEAVING

  LEAVING:
    if a person returns within 3 min: go back to the state before, same visit
    if dishes or rubbish on table (classifier or Claude): state = DIRTY, dirty_at = left_at
    if bag or jacket only: held = true, stay (max 30 min)
    else: state = FREE

  DIRTY:
    if table top clean in 2 looks: state = FREE; cleaned_at = first clean look

per visit, save:
  sat_at, ordered_at?, drink_at?, served_at?, left_at, cleaned_at?, flags, wait_quality
  wait_from_sitting = served_at - sat_at
  wait_from_order   = served_at - ordered_at      # preferred when it exists
```

Rules for the report:

- Show the middle value (median) and the slowest tenth, not the average. One wrong visit of 90 minutes ruins an average.
- Always show the share measured: "42 visits, 33 waits measured, 9 not seen well enough".
- A visit without food seen is not a guest without food. It may be a hidden table.
- "ORDERED" needs the till. Without it, leave the state out. Do not let the camera guess that somebody ordered.

**The "clean, dirty or in use" part can learn from few pictures.** Frigate, a free camera program, does this with a small model on a fixed cut-out. It accepts a new state after 3 equal answers in a row, wants a score of 0.8, and warns that different pictures matter more than many pictures ([Frigate docs](https://docs.frigate.video/configuration/custom_classification/state_classification)). Whether Frigate itself fits our box is in [02-software-for-the-box.md](02-software-for-the-box.md). The method can be copied without it.

## Staff or guest

### What has been measured

| Method | Study | Result | Conditions |
|---|---|---|---|
| Uniform, trained picture model | [Nguyen Dinh, 2023](https://arxiv.org/pdf/2309.03232) | 98.15% on its own check set. **On another day: precision 0.88, recall 0.85** | One store, depth camera, 253,480 pictures |
| One fixed uniform, small model | [Koshkina, 2021](https://arxiv.org/pdf/2104.10068) | 98% accuracy, precision 93%, recall 96% for referees | Ice hockey, 4K camera, 2,000 referee examples from 9 games, tested on 4 other games |
| Clothing colour only | same study | Two teams told apart in 87% of cases after 1 frame, 97% after 512 frames | Teams choose clearly different colours. Guests do not |
| Walking pattern | [Musaev, 2020](https://arxiv.org/pdf/2005.08009) | 98% in training, 93% in the test | Supermarket, 24 hours, one camera. Short tracks were thrown away first. Before that, 31% of tracks were plain errors |
| Hospital roles from the picture | [Gabriel, 2024](https://arxiv.org/pdf/2412.13152) | Patient F1 0.98. **The staff figure is not given** | Over 40,000 labelled pictures. Patients lie in bed, so they are easy |
| Hospital staff in blurred video | [Emberger, 2023](https://arxiv.org/pdf/2306.14620) | **Staff 58.1**, bed 99.5, patient 99.4 (mAP) | Heavily blurred on purpose, 640 x 400 |
| Hospital roles, clothes plus what people do | [Torres, 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6175513/) | 84% over 8 roles. **79% when the clothes were hidden** under isolation clothing | Two real hospital rooms, several cameras. Repeated tests on the same rooms, so no proof for a new room |
| Surgical staff grouped by looks and place, no labels | [Yokoyama, 2025](https://doi.org/10.1007/s10489-025-06917-0) (abstract only) | 0.83 on the learning videos, **0.71 on the test videos** | 29 operating room clips, 145 seconds in total. Everybody dresses alike |
| Patient uniform or normal clothes | [Korean nursing hospitals, 2020](https://koreascience.kr/article/JAKO202003440879090.page?lang=en) (abstract only) | "Appropriate accuracy", no figure in the abstract | CCTV and web pictures |
| Place (line between staff and guest side) | [Hansen, 2024](https://arxiv.org/pdf/2411.03724) | Customer count 68% accurate, 89% recall. Role itself not scored | Bakery, 640 x 480, 73 minutes. Assumes one employee behind the counter |
| Text prompts, no training (CLIP) | [Radford, 2021](https://arxiv.org/pdf/2103.00020) | CCTV: 91.8% on easy choices, 51.1% when a close wrong answer was offered. Small details "near random" | 515 pictures, outdoor. Not about uniforms |
| Sellers of people counters | [FootfallCam](https://www.footfallcam.com/blog/2024/07/comparing-the-staff-exclusion-methods/) | Uniform: 4 stars of 5, only if clearly different from guests' clothes. [94 to 97% precision](https://www.footfallcam.com/blog/2025/07/staff-exclusion-methodology/) for its newer method (vendor claims) | The newer method recognises returning people by body and walk, which breaks our "count only" rule |

What this tells us:

- **Figures shrink on new days, and staff are often the hard class.** The store system had 98% accuracy on its own pictures but 0.88 precision and 0.85 recall on another day (different measures, same direction). The surgical one went from 0.83 to 0.71, and the hospital system left its staff figure out. Plan for 85 to 95% per person on the dining floor (estimate), not 98%.
- **Hidden uniforms cost less when place and actions help.** The 2018 hospital study lost only 5 points. That supports "place first, clothes second".
- **A small error rate still ruins a floor count.** Example (our calculation): 4 staff and 30 guests, and the model is right 97% of the time for both. It then calls 4.8 people "staff", of whom 0.9 are guests. With 30 guests and nobody working, it would still see one staff member.
- **Behind the counter this problem disappears,** because no guests are there.
- We found no study with headscarves, aprons or plain-clothes staff in a restaurant. That gap is ours to test.

### Headscarves, aprons and missing uniforms

- **The scarf must not matter.** Cut the head off before the uniform check. Use the body from 30% to 70% of the box height, and the middle half of the width. A long scarf can cover the chest, so the lower chest, waist and apron area counts most. This also keeps faces out of the training pictures.
- **Teach it with scarves on both sides.** The "guest" examples need as many people with a headscarf as the "staff" examples. Otherwise the model learns "scarf means staff".
- **Test both groups.** On the hand-checked pictures, compare the error rate for people with and without a scarf. If they differ by more than about 5 points, do not use the uniform checker. Note only the totals. Never store "wears a headscarf" for a person, because it can point to religion. The legal side is in [09-real-cases-testing-and-law.md](09-real-cases-testing-and-law.md).
- **No uniform is not proof of a guest.** Uniform seen is evidence for staff. Uniform not seen is evidence for nothing.
- **An apron is a different signal from a shirt.** It comes off. Teach "apron" and "uniform shirt" as separate marks, and accept either one.
- **Plain black or white shirts:** if guests often wear the same colour, a colour rule is useless. Check first: photograph the dining room at lunch (or use one snapshot) and count guests in that colour. More than 1 in 20 means no colour rule.
- **New uniform, or festival clothes in Raya week:** switch the uniform checker off, keep the place rule, and collect new examples.

### The decision, as pseudo-code

A "track" is one person followed for a short time by one camera. It has a number, no name, and is deleted afterwards.

```
STAFF_AREA_TIME   = 10 s     # total time in a staff-only area (a public repo uses 4 s)
SEATED_TIME       = 60 s
MIN_CROPS         = 5        # usable pictures of this person, at least 1 s apart
MIN_CROP_WIDTH    = 80 px    # from the full picture. 100+ is better
UNIFORM_SCORE     = 0.80     # per picture (Frigate's default)
UNIFORM_SHARE     = 0.60     # share of pictures that must agree (Frigate's default)
TABLES_VISITED    = 3 different tables in 5 min, never seated     # weak hint only

decide(track):
  # 1. PLACE: strongest, needs no clothes
  if track.time_in(staff_only_areas) >= STAFF_AREA_TIME:
      return STAFF, reason = "place"

  # 2. UNIFORM: only if the checker passed the site test and is switched on
  votes = [ checker(body_crop) for body_crop in track.crops
            if width >= MIN_CROP_WIDTH and not blurred and less than 40% hidden ]
  usable = votes with score >= UNIFORM_SCORE          # classes: uniform | not_uniform | cannot_tell
  if len(votes) >= MIN_CROPS and count(usable == uniform) / len(votes) >= UNIFORM_SHARE:
      return STAFF, reason = "uniform"

  # 3. SITTING
  if track.seated_at_a_table >= SEATED_TIME:
      return GUEST, reason = "seated"                 # staff on a break is caught by 1 or 2,
                                                      # otherwise counted as a guest: known error
  # 4. BEHAVIOUR: never enough alone
  if visited TABLES_VISITED:
      return UNKNOWN, hint = "maybe staff"            # may be a guest greeting friends

  return UNKNOWN

rules:
  STAFF by place or uniform stays for this track. A new track starts again at UNKNOWN.
  Never carry the role to another camera or another day. That would need recognising people.
  Guests who stray behind the counter: a guest path (toilet door, collection point) is not staff-only.
  Suppliers and riders: show up as staff for a few minutes. The 15-minute middle value removes most.
  UNKNOWN is counted and shown, never shared out over staff and guests.
```

**Asking Claude once per person** instead of training a model works on paper: send the body crop and one photo of the empty uniform and ask "same uniform: yes, no, cannot tell". We found no accuracy figure. It costs one question per person, so use it to help label the first pictures, not as the daily method.

**How many pictures to teach the uniform checker?** No source gives a number for this case. The evidence points to variety, not volume: 253,000 pictures did not save the store system from a drop on another day, and Frigate warns against many near-equal pictures. Start with (estimate):

- 200 staff and 200 guest crops, from at least 5 different days, all shifts, all staff-floor cameras, no more than 3 crops from one track.
- 50 "cannot tell" crops: half hidden, from behind, blurred.
- Two later days kept apart for the test only. Never split one day's pictures between learning and testing. The blurred hospital study above split its video frame by frame, which tends to flatter a result.
- Labelling time for 450 crops: roughly 1 hour (estimate). It must be somebody who knows the staff by sight, and staff must have seen the notice first.

## Staff seen, per 15 minutes

**No double counting, without knowing anybody:** give every square metre of a post to one camera only. A second camera may see it too, but its people there are ignored. An industry guide says the same: areas must not overlap ([Ultralytics](https://www.ultralytics.com/blog/people-counting-occupancy-analytics)). Then compare only pictures taken in the same second.

```
posts: serving_counter -> camera 3, kitchen_hot -> camera 5, kitchen_prep -> camera 6, till -> camera 3
       (areas do not overlap; guests cannot stand there)
LOOK_EVERY = 10 s      SLOT = 15 min  (90 looks)      MIN_GOOD = 70% of looks usable
GRACE      = 60 s      # an empty post is only "empty" after this long

every 10 s, all post cameras within the same 2 seconds:
    seen[post] = people whose feet or hip point is in the post area
    total_seen = sum over posts          # simultaneous, so nobody is in two posts

per slot:
    if fewer than MIN_GOOD looks usable: value = "not measured"
    usual[post]    = median(seen[post])          # middle value: ignores a supplier or a dropped look
    usual_total    = median(total_seen)          # NOT the sum of the medians
    highest_steady = highest number seen in 6 looks in a row (1 minute)
    empty_longest  = longest time the post had nobody, if longer than GRACE
    roster_planned = people planned in this slot  # a number, no names

hint to the head on duty, only during opening hours:
    if usual_total <= normal_for_this_slot - 2 for 2 slots in a row: "fewer people seen than usual"
    normal_for_this_slot = median of the last 4 same weekdays and times
```

Compare with "normal for this time", not directly with the roster. If the roster says 6 and the cameras usually see 4, then 4 is normal. Without this step the system cries wolf every day.

**Missed people stay missed.** The kitchen has steam, shelves and people behind each other. In the first week, count by eye how many are there and how many the camera could see at all. That gap is a fact of the camera position, not a mistake that software can repair.

### What the numbers can and cannot say about staff

**They can say:**
- "Between 12:00 and 12:15 we usually saw 3 people at the counter and kitchen. The roster had 5."
- "The serving counter had nobody for 4 minutes at 12:40."
- "Lunch on Tuesdays usually shows one person fewer than on Mondays."

**They cannot say:**
- Who was there, who was late, or who was missing.
- That 2 of 5 people were absent. They may have been in the store room, at a table, on a break, in the toilet, or behind a shelf.
- That somebody worked hard or badly. Standing at a post is not work done, and carrying plates to tables looks like an empty post.
- That the roster was broken. Only the clock-in system or the head on duty can say that.

A sentence for every report: "Seen by the cameras at the counter and kitchen. Not the number of people on duty."

The plan calls this feature "staff on duty against the roster". A more honest name is **"staff seen at the posts, next to the roster"**.

## Hand checks before anyone trusts a number

How sure can a small test make us? The range where the true figure lies, 95% confidence (Wilson method, our calculation):

| Right / checked | Score | True figure is between |
|---|---|---|
| 19 / 20 | 95% | 76% and 99% |
| 48 / 50 | 96% | 87% and 99% |
| 96 / 100 | 96% | 90% and 98% |
| 190 / 200 | 95% | 91% and 97% |
| 285 / 300 | 95% | 92% and 97% |

These ranges assume independent examples. The pass marks in the next table are our proposal, not a standard. Twenty looks at the same table in five minutes are one example, not twenty. Pick at random over days, hours and tables.

| Number | What to check by hand | How many | Good enough to show | If not |
|---|---|---|---|---|
| Table taken or free | Random moments, person writes the real state | 200 table-looks over 5 days, at least 50 taken, 50 free, 50 dirty | 95% right for taken and free, 85% for dirty | Redraw areas, drop bad tables |
| Food landed | Real visits, watched live or on the recording | 100 visits over 5 days, 5 to 10 per table | In 90%, the time is within 2 minutes. At least 75% of waits measured | Food timer only for tables that pass |
| Alert "waiting too long" | Every alert in the trial, plus 30 long waits found by hand | 50 alerts | 8 of 10 alerts are true | Report only, no alert |
| Staff or guest by place | Random people at the posts | 100 people over 5 days | 97% right | Redraw the area |
| Staff or guest by uniform | New days only, never used for learning | 150 staff and 150 guests, both with and without headscarf | 95% right in each group, gap between scarf groups under 5 points | Keep it switched off |
| Staff seen per 15 min | One person counts what is visible in the picture, and separately who is really there | 40 slots over 5 days, quiet and busy | Off by at most 1 in 90% of slots | Move the area or the camera's owner |

- **Order of work:** 20 examples first, to find silly mistakes. Fix. Then the full test on fresh days. If anything is changed after that, test again on new days.
- **Who:** the project lead, from the recorder's playback after the rush. Not kitchen staff, and nothing during their work. Watching 100 visits takes about 5 to 8 hours at fast playback (estimate).
- **After that:** 10 random checks a week per number. Again a full test when a camera is moved, tables are moved or the uniform changes.

## Repos, papers and products worth knowing

Stars, licences and last commit read on 23 December 2026 on the repo pages.

| Name | What it gives us | Licence | Last update | Fit for us |
|---|---|---|---|---|
| [ashfaknawshad/restaurant-table-monitor](https://github.com/ashfaknawshad/restaurant-table-monitor) | The closest design: table timers, seated rule, staff by colour, area and visits, zone editor, tests | MIT, 0 stars, 9 commits. It uses Ultralytics YOLO, which has its own licence | 24 Nov 2026 | Maybe. Copy the logic, not the detector. Tested on 59 seconds of video |
| [blakeblackshear/frigate](https://github.com/blakeblackshear/frigate) | State and object classification with voting | MIT, about 38,900 stars | 22 Dec 2026 | Yes as a pattern. See file 02 for the product itself |
| [anuj1611/ai-restaurant-cctv-monitoring](https://github.com/anuj1611/ai-restaurant-cctv-monitoring) | Waiter = 3 tables in 2 minutes | **No licence stated**, 14 stars, 2 commits | 28 Jun 2026 | No. Read only, no right to copy |
| [sahidirfan884/RestoMan-Ai](https://github.com/sahidirfan884/RestoMan-Ai) | Sitting by knee angle under 140 degrees | **No licence stated**, 1 star | 2 Nov 2026 | No. Knees are hidden under tables from a high camera |
| [aaryan-kamdar/CafeVision](https://github.com/aaryan-kamdar/CafeVision-RealTimeTableOccupancy) | "91% on continuous video", no test details | **No licence stated**, 0 stars | 19 Dec 2024 | No |
| [swapnil3104/YOLO26 tracker](https://github.com/swapnil3104/YOLO26-Restaurant-Table-Occupancy-Service-Tracker) | Good idea: camera findings are only "candidates" until confirmed | README says MIT, and also "please do not clone", 1 star | 26 Oct 2026 | No |
| [roboflow/supervision](https://github.com/roboflow/supervision) | Ready tools for areas, tracking, smoothing | MIT, about 52,300 stars | 22 Dec 2026 | Yes |
| [roboflow/sports](https://github.com/roboflow/sports) | Groups people by clothing without labels (SigLIP) | MIT, about 5,600 stars | 11 Dec 2026 | No. Works for two teams, not for "one uniform against everything" |
| [openvinotoolkit/open_model_zoo](https://github.com/openvinotoolkit/open_model_zoo) | [Clothing attribute model](https://docs.openvino.ai/2023.3/omz_models_model_person_attributes_recognition_crossroad_0230.html): hat, bag, colour point. Needs people 80 px wide, under 20% hidden | Apache-2.0, about 4,500 stars | 16 Dec 2026 | Maybe for colour points. No figure for colour accuracy |
| [Ostrakon-VL](https://github.com/Ostrakon-VL/Ostrakon-VL) | Food-shop vision model, 8 billion settings | Apache-2.0, 22 stars | 19 Mar 2026 | No. Too heavy for the box |
| [Café dataset](https://arxiv.org/pdf/2312.02878) | 10,297 clips, 6 cafes, 4 cameras each, groups of guests (Kim, ECCV 2024) | Not verified | 2024 | Maybe for a first people-detection test. Acted scenes, no staff or food labels |
| [DiningBench](https://aclanthology.org/2026.acl-long.1630.pdf) | Food picture test for vision models (Jin, ACL 2026) | Not verified | 2026 | No. Close-up dishes, not tables on CCTV |

Detector choice and its licence are decided in [02-software-for-the-box.md](02-software-for-the-box.md). Walk-in counting uses the same staff rule at the door: [03-walk-ins-and-queue.md](03-walk-ins-and-queue.md).

## What goes wrong in real life

- **People do not like being timed.** In October 2019 an Outback Steakhouse franchise in the United States announced a trial on its existing cameras. It measured how often servers came to tables and how long food took. After anger on social media the company dropped it in the same week ([report, 24 October 2019](https://www.customermanagementpractice.com/channels/outback-steakhouse-nixes-employee-surveillance-program-following-customer-backlash/)). Our table wait measures nearly the same thing. Tell staff first, and report per table and hour, never per server.
- **Success stories without a test.** One supplier reports waiter response falling from over 5 minutes to under 2, but gives no accuracy figure or method ([SciForce](https://dev.to/sciforce/optimizing-multi-zone-restaurant-service-with-computer-vision-for-hospitality-1ha8)). It does show the standard answer to blind corners: another camera.
- **Tables move.** Drawn areas then point at the floor. Compare each area with a saved picture of the empty room every morning before opening, and warn if it shifted.
- **Short tracks are mostly rubbish.** In the supermarket study 31% of all tracks were errors, and 2% after short ones were removed.
- **Food that does not look like food:** closed takeaway boxes, clay pots with lids, a cup of soup. Claude's "cannot see" must be allowed, and it must not stop the timer.
- **Table paper, menus, phones and tissue boxes** change the table top. They wake the food check but should not pass it.

## Not verified and open questions

- **Site:** which cameras see the dining tables, how far away the tables are, whether guests order before sitting, whether bills carry a table number, what the uniform looks like and who wears it.
- **All starting values marked as estimates.** They are for the first week, not proven.
- **Food and drink check by Claude** on our own pictures: never tested.
- **Headscarves:** no study found on how they affect people detection or uniform checks.
- **Two role studies** (surgical, Korean) were read as abstracts only.
- **The 85% and 83%** in the Indonesian food study: the paper does not say clearly how they were measured.
- **Dahua's own "people stay" and "number of people" functions** might do part of the staff count, but we could not open the manual page. See [07-dahua-cameras-and-items.md](07-dahua-cameras-and-items.md).
- **Roboflow table data sets** (occupied, clean, dirty) exist, but their pages refused to open, so size and licence are not verified.

## Sources

1. [Kurniawan, 2026, preprint on table states](https://archive.umsida.ac.id/index.php/archive/preprint/download/12347/89309/98542)
2. [Amanullah, 2025](https://ejournal.itn.ac.id/jati/article/download/15453/8746)
3. [Nguyen Dinh, 2023](https://arxiv.org/pdf/2309.03232)
4. [ACTi, absence detection](https://www.acti.com/zh-cn/technologies/absence-detection)
5. [Güler, 2025](https://dergipark.org.tr/en/download/article-file/4495676)
6. [Anggraini, 2026](https://journal.ipm2kpe.or.id/index.php/INTECOM/article/download/18569/12275/161611)
7. [Mulyana, 2025](https://journal.ipm2kpe.or.id/index.php/INTECOM/article/view/16465)
8. [restaurant-table-monitor](https://github.com/ashfaknawshad/restaurant-table-monitor)
9. [Qaisar, 2026](https://arxiv.org/pdf/2603.26081)
10. [Library seat study, 2023](https://arxiv.org/pdf/2306.16080)
11. [Detectron2 result file](https://dl.fbaipublicfiles.com/detectron2/COCO-Detection/faster_rcnn_R_50_FPN_3x/137849458/metrics.json)
12. [ShopBench, Shen, 2026](https://arxiv.org/pdf/2601.21342)
13. [Hou, 2025](https://arxiv.org/pdf/2512.15254)
14. [Toast, ticket times](https://doc.toasttab.com/doc/platformguide/adminInterpretingTicketTimes.html)
15. [Kimes, 2004](https://ecommons.cornell.edu/server/api/core/bitstreams/2baf3e15-cfd5-403d-9397-793aec70f8cc/content)
16. [Frigate docs, state classification](https://docs.frigate.video/configuration/custom_classification/state_classification)
17. [Koshkina, 2021](https://arxiv.org/pdf/2104.10068)
18. [Musaev, 2020](https://arxiv.org/pdf/2005.08009)
19. [Gabriel, 2024](https://arxiv.org/pdf/2412.13152)
20. [Emberger, 2023](https://arxiv.org/pdf/2306.14620)
21. [Torres, 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6175513/)
22. [Yokoyama, 2025](https://doi.org/10.1007/s10489-025-06917-0)
23. [Korean nursing hospitals, 2020](https://koreascience.kr/article/JAKO202003440879090.page?lang=en)
24. [Hansen, 2024](https://arxiv.org/pdf/2411.03724)
25. [Radford, 2021](https://arxiv.org/pdf/2103.00020)
26. [FootfallCam, comparison of methods, 2024](https://www.footfallcam.com/blog/2024/07/comparing-the-staff-exclusion-methods/)
27. [FootfallCam, staff exclusion method, 2025](https://www.footfallcam.com/blog/2025/07/staff-exclusion-methodology/)
28. [Ultralytics, people counting guide](https://www.ultralytics.com/blog/people-counting-occupancy-analytics)
29. [blakeblackshear/frigate](https://github.com/blakeblackshear/frigate)
30. [anuj1611/ai-restaurant-cctv-monitoring](https://github.com/anuj1611/ai-restaurant-cctv-monitoring)
31. [sahidirfan884/RestoMan-Ai](https://github.com/sahidirfan884/RestoMan-Ai)
32. [aaryan-kamdar/CafeVision](https://github.com/aaryan-kamdar/CafeVision-RealTimeTableOccupancy)
33. [swapnil3104/YOLO26 tracker](https://github.com/swapnil3104/YOLO26-Restaurant-Table-Occupancy-Service-Tracker)
34. [roboflow/supervision](https://github.com/roboflow/supervision)
35. [roboflow/sports](https://github.com/roboflow/sports)
36. [openvinotoolkit/open_model_zoo](https://github.com/openvinotoolkit/open_model_zoo)
37. [Clothing attribute model](https://docs.openvino.ai/2023.3/omz_models_model_person_attributes_recognition_crossroad_0230.html)
38. [Ostrakon-VL](https://github.com/Ostrakon-VL/Ostrakon-VL)
39. [Café dataset](https://arxiv.org/pdf/2312.02878)
40. [DiningBench](https://aclanthology.org/2026.acl-long.1630.pdf)
41. [Customer Management Practice, report on Outback, 24 October 2019](https://www.customermanagementpractice.com/channels/outback-steakhouse-nixes-employee-surveillance-program-following-customer-backlash/)
42. [SciForce](https://dev.to/sciforce/optimizing-multi-zone-restaurant-service-with-computer-vision-for-hospitality-1ha8)
