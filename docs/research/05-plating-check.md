# Checking plated food by camera

> It can work as a check afterwards that finds missing items and wrong dishes, if a camera sees the plate large enough and the system asks short yes/no questions about each dish. No independent test of any restaurant plate camera was found, so our own two-week silent trial has to be the proof.

**Checked:** 23 December 2026

## In short

- **Real systems put a camera directly above one fixed spot.** Two pizza systems look straight down at the cutting bench ([Domino's](https://www.qsrweb.com/news/dominos-ai-pizza-checker-boosts-customer-quality-scores-15-a-month-in/), [a pizza-scoring patent](https://patents.google.com/patent/US11775908B2/en)). None was found that judges plates from an ordinary room camera with published results.
- **Nobody independent has measured them.** Domino's 15% better quality score is the company's own figure, with no error rate ([source](https://www.qsrweb.com/news/dominos-ai-pizza-checker-boosts-customer-quality-scores-15-a-month-in/)).
- **The best measured study still gave 5.3% false alarms.** It checked only two lunch boxes, in a laboratory, with a ring light, and it caught 97.8% of the faulty ones ([Lin 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13568288/)). At our 300 plates a day, 5% means about 15 wrong alarms every day.
- **Ask "is the egg there?", not "how good is this plate?".** AI that looks at pictures can put pictures in order but gives unreliable scores ([Kumar 2026](https://arxiv.org/abs/2604.25235)). A method that asks yes/no questions and lets five versions of each question vote reached 87.6 out of 100 on missing-part tests, using three good photos per product ([Kwon 2025](https://arxiv.org/abs/2503.20252)).
- **The till must help name the dish.** With eight look-alike dishes from the same menu to choose from, the best AI was right 81.8% of the time and Claude Sonnet 4.5 only 54.4% ([DiningBench 2026](https://arxiv.org/html/2604.10425)).
- **Finding plates does not need a fast model.** Our "something new has been still for 1 second" rule takes about 400 photos a day. The box then needs to search only those photos for plates, not live video.
- **Below 200 pixels Claude's own guide warns of mistakes** ([limitations](https://platform.claude.com/docs/en/build-with-claude/vision)). Today's plates are probably 90 to 200 pixels wide, so the close camera is likely to be needed.

## What this means for our project

**Do:**
- Photograph the whole counter with the tested rule, cut out each plate, and match it to the last till orders.
- Write 3 to 6 yes/no questions per dish. Start with the 10 dishes that sell most.
- Let Haiku ask first. Let Sonnet look again, without being told Haiku's answer, before any alert goes out.
- Run two weeks silently: record everything, alert nobody, and compare with people.
- Alert only when a main item is missing. Put small faults in the daily report, and "wrong dish" too until the till match has proved itself.
- Count the plates that were **not** checked and show that number.

**Do not:**
- Do not alert on a score out of 10.
- Do not ask staff to place the plate under a camera, press a button or wait for a light. Intel's dine-in version and the Roboflow example need this, and it breaks our rule.
- Do not train an "is this plate odd?" model as the main judge. Food changes too much from plate to plate, and these models fail when the light changes.
- Do not use YOLO-World, YOLOE or Ultralytics YOLO in the product without a licence decision. They are GPL or AGPL: free to use, but the licence can force you to publish your own code.
- Do not let results count against one cook.

**Decide later:**
- *Close camera or not.* Decided by one free measurement: the plate's width in pixels on a full-size lunch photo. Under 200: buy the close camera or drop the feature. 200 to 300: try big faults only. Over 300: go on.
- *More questions or dishes.* Decided by the silent trial. A question that often cries wolf is switched off.

## Who already does this, and what happened

| System | Where the camera is | How it works | Result, and who says so | Status |
|---|---|---|---|---|
| Domino's DOM Pizza Checker, Australia and New Zealand, 2019 | Above the cut bench, one fixed spot | Compares type, toppings and spread with many correct pizzas. A failed pizza is remade ([New Atlas](https://newatlas.com/dominos-pizza-scanner-ai/59882/)) | Quality score up 15% over the first 13 million pizzas (company claim, no error rate) after two years of development ([QSRweb](https://www.qsrweb.com/news/dominos-ai-pizza-checker-boosts-customer-quality-scores-15-a-month-in/)) | About 850 stores ([student case study](https://d3.harvard.edu/platform-digit/submission/the-secret-surveillance-sauce-to-dominos-success/)). The manager can overrule the camera. The camera maker was bought by the owner of Pizza Hut in 2021 ([trade press](https://restauranttechnologynews.com/2026/11/papa-johns-tests-ai-pizza-quality-checks-using-customer-photos/)). No sign found that it ended, and no current figure |
| Pizza scoring patent, Florent Technologies | Ceiling, IP camera, at least about 1 m from the pizza | Finds the best frame, names the pizza, colours in crust, cheese and toppings, takes points off a 10 | No measured end result in the part read ([patent](https://patents.google.com/patent/US11775908B2/en)) | Patent only |
| Papa Johns, newest example, Nov 2026 | In the kitchen, exact spot not published | Checks burnt cheese, clean pepperoni slices and the shape of the crust. Built in-house on Google Cloud ([Reuters](https://www.thestar.com.my/tech/tech-news/2026/11/16/papa-john039s-turns-to-ai-to-check-pizzas-from-customers039-photos)) | No accuracy figure. The boss says photos taken by customers are less accurate than the kitchen cameras | Cameras in a few hundred of 6,000 shops. To reach the rest it tried free pizza for customer photos, 9 to 20 November |
| Rebel Foods, India, 2021 | Quality station at the end of the kitchen | Checks size, weight, looks and temperature, and raises an alarm | No figures ([YourStory](https://yourstory.com/2021/04/rebel-foods-tapping-iot-kitchens-automate-cooking-processes), snippet only) | Not known if still used |
| Agot AI | Ceiling cameras over the kitchen | Follows hands and items, compares with the till order. Staff can mark an alarm as wrong ([patent](https://patents.google.com/patent/US11544923B2/en)) | "Over 85% of errors" (company claim, 2021, snippet only) | Patent now with HME. The product HME sells today follows drive-thru cars and does not check food ([HME](https://hme.com/nitro-vision-ai/)) |
| McDonald's Accuracy Scales | No camera: weighs the bag | Compares real with expected weight | Crew correct about 10% of orders before handover (company claim, Sept 2026, [Restaurant Dive](https://www.restaurantdive.com/news/mcdonalds-archiq-drive-thru-artificial-intelligence-next-strategy/831256/)) | Growing. Good for bags, says nothing about looks |
| PreciTaste | Over the line and over the serving counter | Checks components, portion and build against the recipe | No accuracy given ([product page](https://precitaste.com/vision-ai/)). Customers are under secrecy agreements ([Restaurant Business 2025](https://www.restaurantbusinessonline.com/technology/restaurants-take-closer-look-computer-vision)) | Sold |
| MyChefVision | Existing cameras, over RTSP | Compares each plate with a reference photo using a picture-similarity model (CLIP) | "85% average consistency", not explained. Customer list is a placeholder ([site](https://mychef.vision/)) | Closest to our idea, weakest proof |
| Roboflow example, May 2026 | Fixed, overhead, plate placed under it | No training: a cloud AI gets a five-item list and answers READY or ALERT | No accuracy given ([post](https://roboflow.com/blog/automate-food-service)) | Tutorial |
| Intel Order Accuracy | Dine-in: plate put at a station and a button pressed. Take-away: live video | AI lists the items, software compares with the order | No accuracy given ([repo](https://github.com/intel-retail/order-accuracy)) | Active, details below |
| apetito tray meals, factory | Over the line | One small model per missing component, 30 models built | One model reached 100% in its test (vendor story, [2021](https://www.automationworld.com/control/article/21965030/applying-artificial-intelligence-to-food-tray-production)) | Replaced weighing, because a heavier item could hide a missing one |
| Winnow food waste | Above the bin | Names thrown-away food, staff can correct it | About 80% right (company claim, snippet only). Kitchens cut waste by a further 30% in the year after moving to the camera version ([Cornell study](https://yunu.me/files/SSRN_Empirical_Winnow.pdf)) | Sold, proof that about 80% can still be useful for **reports** |

**China.** Canteen checkouts that recognise dishes from above are common there. Sellers claim 99% and more; one review gives an average of about 95 to 97.5% and says steam, grease and covered dishes make it clearly worse in a real canteen ([review](https://zhuanlan.zhihu.com/p/2039643268477146021), snippet only). They name and price dishes, they do not judge them. The best-known hotpot chain's "smart" kitchen uses robot arms, and people still check the dishes ([report](http://www.shout.sg/first-look-at-haidilaos-first-ever-smart-outlet-at-northshore-plaza-with-fully-robotic-kitchen/), snippet only).

**What was stopped.** No report was found of a chain ending a plate camera because of false alarms. That is not proof that it never happened, because customers sign secrecy agreements. What is documented is that Presto dropped its drive-thru camera product to focus on voice ([Restaurant Business](https://www.restaurantbusinessonline.com/technology/restaurants-take-closer-look-computer-vision)), and that Agot's work moved from food to cars. The lesson from both: checking food by camera has been hard to turn into a business. Domino's and Papa Johns do it with one round product. Even so, Papa Johns has cameras in only a small part of its shops.

**A number not to misread.** The Winnow study contains a "90% accuracy". That 90% belongs to a model that spots ordering habits in waste data, not to the camera.

## Step 1: spotting the plate

| Method | Works on a busy counter? | Load on our box | Licence |
|---|---|---|---|
| Compare with an empty counter (our old code) | No. 0 to 3 of 36 plates in our simulation | Very low | Ours |
| **New and still for 1 s, photograph the whole counter** | Yes. 36 of 36 in our simulation, at all four sizes | Very low | Ours |
| Ready-made detector with 80 everyday objects (COCO) | Weak. It knows "bowl", "cup" and "dining table" but has no "plate" ([list](https://raw.githubusercontent.com/ultralytics/ultralytics/main/ultralytics/cfg/datasets/coco.yaml)) | 16 to 24 ms per look on the N150 with a small YOLOv9 at 320 pixels ([Frigate](https://docs.frigate.video/frigate/hardware/)) | Depends on model |
| Detector you describe in words | Uneven. One robot project got 0.69 for "plate" and 0.03 for the food with YOLO-World, and 0.92 and 0.87 after training on its own pictures ([repo](https://github.com/hsjy/yolo_detect), one project, the measure is not explained) | Seconds per photo (estimate) | Grounding DINO and OWLv2: Apache. YOLO-World: GPL. YOLOE: AGPL. SAM 3: own licence and a graphics card with CUDA |
| **Small detector trained on our plates** | Best choice once we have photos | Tens of ms to about 0.3 s per photo (estimate) | D-FINE, RF-DETR (Nano to Large) and YOLOX: Apache |

**Why speed hardly matters.** Our rule took 45 to 48 photos for 36 plates ([our tests](10-our-own-tests.md)). At 300 plates that is about 375 to 400 photos a day. Even a detector that needs a full second per photo works less than 7 minutes a day. So pick the plate finder by accuracy and licence, not by speed.

**Settings that gave 36 of 36** (simulated video, 6 pictures a second, light copy shrunk to 640 pixels wide, grey, blur 3 x 3):

- a pixel counts as changed when it differs by more than 25 of 255
- small specks are removed with a 3 x 3 "open" step
- movement: one changed patch larger than 10% of a plate's area restarts the timer
- something new: one changed patch larger than 15% of a plate's area against the last photographed picture

**Where this rule will probably fail:** the timer covers the whole counter, so hands that never stop will block it. In the simulation a hand reached in every 2 to 4 seconds. A real lunch rush may be worse. The fix, not tested yet: if something new has waited 3 seconds without a still moment, take the photo in the quietest picture of those 3 seconds. Steam, a flickering screen and sunlight can also restart the timer.

**Not the same plate twice.** Three simple checks, in this order:

1. Same place: the centre moved less than half a plate width since the last photo, and the cut-out still looks the same. Skip it.
2. Same dish within 60 seconds, and the till shows only one of it. Treat it as the same plate that was pushed along.
3. Otherwise it is a new plate.

**Training our own finder.** Take 300 whole-counter photos over at least 5 days, morning and evening. Let Claude or Grounding DINO draw the first boxes on a laptop, and correct them by hand. Classes: `plate`, `bowl`, `drink`, `hand`, `other`. Keep two full days apart for the test, never random photos from the same day, because neighbouring photos are nearly equal. The number 300 is a starting guess: no study was found that says how many are needed. The robot project used 1,824.

## Step 2: choosing the best photo

What others do:

- The pizza patent throws away blurred frames, keeps the 5 to 10 best, and stops if the pizza finder is less than 95% sure ([patent](https://patents.google.com/patent/US11775908B2/en)).
- Intel's take-away version sends the best 3 frames per order. Its guide says it scores blur and brightness, but the code we read contains no such step. It ranks by: expected items seen, then no person in the picture, then number of items, then newest ([code](https://github.com/intel-retail/order-accuracy/blob/main/take-away/frame-selector-service/app/frame_selector.py)). It first dropped every frame with a person in it and had to undo that, because the packer is always in the picture.

For us: take 3 full-size photos, 0.3 seconds apart. For each plate keep the photo in which no `hand` box overlaps the plate by more than 5%, the plate is not cut by the picture edge, and the sharpness is highest. Sharpness is the variance of the Laplacian (how strongly fine edges change). Compare it only between the 3 photos of one plate, never with a fixed limit for all dishes: soup is always "less sharp" than fried rice.

## Step 3: which dish is it?

| Way | Measured | Conditions |
|---|---|---|
| AI chooses between 8 look-alikes from the same menu | Gemini 3 Flash 81.8%, GPT-5 70.2%, Claude Sonnet 4.5 54.4% | 2,884 delivery-style photos, no till, older models than ours ([DiningBench](https://arxiv.org/html/2604.10425)) |
| Knowing which restaurant | 15.7% without, 63.3% with | 600 phone photos, 10 restaurants, 2015 methods ([Bettadapura](https://arxiv.org/abs/1510.02078)). The gain matters, not the level |
| Similarity to 3 example photos per item, about 50 items per meal | Precision 0.88, recall 0.59 | Real buffet in Japan, 195 trays ([Anzawa 2019](https://arxiv.org/abs/1903.00858)) |
| Similarity with DINOv2, about 10 photos per dish | F1 58.6 (nearest photo), 73.5 (small trained layer) | 101 very different dishes ([DIET-CP](https://arxiv.org/abs/2509.06990)) |
| Classifier trained on 7,556 photos | 96% | Only 8 very different classes, one of them nasi lemak, web photos ([Malaysian study 2026](https://jcrinn.com/index.php/jcrinn/article/download/612/428/3788)) |
| Our own bench | All menus 0 of 3, own menu 3 of 3, till orders 3 of 3 | One look-alike dish, 3 tries |

Two lessons. First, make the list short before the AI looks. Second, 96% on eight unlike dishes says nothing about 56 dishes where several are nasi lemak.

**Order to use:**
1. Till orders of the last 15 minutes that have no plate yet.
2. If the till gives nothing: the outlet's own menu.
3. Allow the answer "not sure". A plate that is "not sure" is saved and counted, never judged.

A picture-similarity model is useful later for "same plate again" and for finding wrong till matches. SigLIP 2 base is Apache ([card](https://huggingface.co/google/siglip2-base-patch16-224)), DINOv2 is Apache. DINOv3 has Meta's own licence, which does not mention commercial use either way ([licence](https://raw.githubusercontent.com/facebookresearch/dinov3/main/LICENSE.md)).

## Step 4: judging the plate

| Way | Needs per dish | Measured | For 56 to 260 dishes with 1 to 5 photos |
|---|---|---|---|
| **(a) AI with yes/no questions and the official photo** | 1 to 3 photos and a short list | LogicQA: 87.6 AUROC on missing or misplaced parts; 91.6 F1 on its "breakfast box" product. 3 good photos ([Kwon 2025](https://arxiv.org/abs/2503.20252)) | **Yes.** A new dish is a new list, not new training |
| (b) Learns "normal" from good photos only | 1 to 200 photos, same camera and light | AnomalyDINO: 96.6 with 1 photo on scratches and dents ([repo](https://github.com/dammsi/AnomalyDINO)). On missing parts with 4 photos: ObjectCore 80.8 ([WACV 2026](https://vicos.si/publications/fucka2026objectcore/)) | Later, as a second opinion for a few best sellers |
| (c) Colours in every ingredient | Many hand-drawn masks | 52.3% overlap on FoodSeg103, the common test (snippet only) | No. Too inexact, and no Malaysian garnishes |
| (d) Trained beauty score | Thousands of rated photos | 24,000 photos rated good or bad ([GPD](https://link.springer.com/doi/10.1007/s41095-020-0193-5), snippet only). It learns nice **photos**, not our standard | No |

AUROC is a score from 50 (guessing) to 100 (perfect) for telling good from bad.

**Why (b) is risky for us.** When test pictures were made darker or zoomed out, methods that compare with normal pictures lost 9.7 to 34.1 points. One fell from 97.7 to 68.1 ([Efe 2026](https://arxiv.org/abs/2610.18295)). A cafe has daylight, lamps and hand-placed plates. The public tests also use rigid factory parts. A sauce that runs differently each time looks "odd" to such a model (our judgement; no test on restaurant plates was found).

**What current AI is good and bad at.** VLM-SubtleBench asks about small differences between two pictures. People got 95.5%, the best AI 77.8%. For Claude Sonnet 4, an older model than ours, it matters a lot what you ask ([table 2](https://arxiv.org/html/2603.07888)):

| Question type | Claude Sonnet 4 | People |
|---|---|---|
| Is something there or not? | **87.5%** | 97% |
| Quality of the picture | 70.8% | 99% |
| How many or how much? | 63.1% | 97% |
| Colour, size, shape | 48.9% | 92% |
| Where is it? | 48.7% | 95% |

So start with "is it there?" questions. Leave portion size and exact position out of the alerts.

More settings from the same paper, tested on GPT-5: thinking before answering helped (71.3 to 73.1). Gluing the two pictures side by side **hurt** (68.2). Send two separate pictures, each with a label, as [Claude's guide](https://platform.claude.com/docs/en/build-with-claude/vision) also advises.

**The typical mistake is a false "missing".** In a study of AI judges on 3D models, about 78% of the wrong answers on "missing part" were false alarms ([Zhao 2026](https://arxiv.org/html/2607.10826)). Expect the same with herbs under a sauce. That is why the answer "cannot see" must exist.

### How to write the questions

LogicQA's recipe fits us well:

1. Give the AI 3 good photos of the dish. Let it describe each and list what they share.
2. Turn that into yes/no questions. The chef corrects the list. This is the only work for the chef: about 5 minutes per dish (estimate).
3. Ask every question on good plates. LogicQA threw out questions that were wrong on more than 20% of good pictures. We must be far stricter: out at more than 1 wrong in 50.
4. In the second look, ask each doubtful question in 5 wordings. The majority wins.

Example for a nasi lemak with chicken:

```
big:   rice?  chicken piece?  egg?  sambal?                      -> may alert
small: cucumber?  peanuts and anchovies?  rim free of drips?     -> report only
never: "Is the portion right?"  "Does it look nice?"  "Is it hot?"
```

Things hidden under other food, oil and temperature cannot be judged from a photo. Do not ask.

## Step 5: the whole chain in pseudo-code

Starting values are marked `[tested]` (our simulation), `[source]` (from a paper or product above) or `[guess]`.

```
# --- on the box, all the time ---
watch light copy of the counter camera at 6 pictures/s [tested], 640 px wide [tested]
only inside the counter area; grey; blur 3x3
for each picture:
    if biggest_patch(diff(picture, previous) > 25) > 0.10 * plate_area:  still_since = now     [tested]
    new = biggest_patch(diff(picture, last_photographed) > 25) > 0.15 * plate_area             [tested]
    if new and (now - still_since >= 1.0 s                                                     [tested]
                or waiting_since(new) >= 3.0 s):      # quietest picture, busy counter         [guess]
        burst = 3 full-size photos, 0.3 s apart                                                [guess]
        last_photographed = picture
        queue(burst)
if counter view dark, blocked or unchanged for 30 min in opening hours: report "camera blind"  [guess]

# --- on the box, per burst (about 400 a day) ---
for plate in plate_finder(burst), certainty >= 0.5:                                            [guess]
    skip if cut by picture edge or same_plate_as_last_photo(plate)
    best = sharpest of the 3 where hand overlap <= 5%                                          [guess]
    if none: save, status = "blocked"; continue
    cut = square around plate + 15% space, full camera detail                                  [our bench]
    width = plate width in px
    send(cut, width, time, camera, unique_id)      # saved first, judged later

# --- on the server, per plate ---
save photo and row                                 # status = "waiting"
if width < 200: status = "too small"; stop         # keep for tests, never alert               [source]
list = till lines of last 15 min without a plate, else outlet menu (56 dishes)                 [guess]
dish = Haiku(cut, list with small photos) -> name | "not sure" | "not a plate"
if "not sure" or no official photo or no questions: status = "not checked"; stop
a = Haiku("Image 1: official", "Image 2: this plate", questions)
        -> per question: yes | no | cannot see, one short reason
if every big question is yes or cannot see: status = "fine"; small faults to report; stop

# second look: does NOT get Haiku's name or answers                                            [our bench]
b = Sonnet(cut, same list) -> name
if b.name != dish: status = "not checked (name unclear)"; stop
c = Sonnet(two images, each doubtful big question in 5 wordings) -> majority                   [source]
if majority "no" on a big question and "cannot see" <= 1 of 5:
    status = "problem"
    if outlet_alerts_this_shift < 3 and same dish+fault not alerted in 20 min: alert head on duty          [guess]
    else: into the daily report
head may tap "right" or "wrong" on the alert (optional, never required)

# --- every night ---
report: till dishes, plates photographed, checked, not checked by reason, alerts, taps
switch off a question that was wrong 2 times in its last 50 answers                            [guess]
```

If the wrong-dish alert is wanted ("till says A, plate is B"), keep it in the report until the till match is right 98 times in 100. A late or cancelled till line looks exactly like a wrong dish.

**Cost (estimate, not measured).** Haiku 5.5 costs US$0.10 per million tokens in and US$0.50 out; Sonnet 5.6 US$2 and US$10, the same as Sonnet 5.5 ([prices](https://platform.claude.com/docs/en/about-claude/pricing)). If no till order is found and all 56 menu photos are sent, send them small (200 x 200 pixels is 64 tokens each). With about 3,500 tokens in and 500 out per plate over both Haiku calls, 9,000 plates a month cost about US$5.40. One second look with about 5,000 in and 1,000 out costs US$0.02. If 10% of the plates get one, that is US$18 a month. Together about US$23, roughly RM100 at RM4.4 per dollar. That is above the guide's RM40 to 80. The second look is the expensive part: at 5% the total is about RM63. Prompt details belong to [06-claude-photo-checks.md](06-claude-photo-checks.md).

**No local AI judge on our box.** Intel's own project needs about 12 GB of graphics memory, and a note in its settings says a 7B model took about 300 seconds per answer on built-in graphics ([settings](https://github.com/intel-retail/order-accuracy/blob/main/take-away/config/application.yaml)). Its guide says 8 to 15 seconds for built-in graphics, without naming the chip. The N150 is among the weakest Intel chips, so plan for Claude.

## What picture is needed

A 26 cm plate in a picture 2,560 pixels wide (calculated):

| Plate width | The picture may show at most | A 1 cm mark is | Use |
|---|---|---|---|
| 90 px | 7.4 m of counter | 3.5 px | Counting plates only |
| 200 px | 3.3 m | 8 px | Lowest limit for Claude; big faults |
| 300 px | 2.2 m | 12 px | Good start for big faults |
| 500 px | 1.3 m | 19 px | Aim of a close camera; small faults too |

In our test a stronger Claude found 1 cm marks at 90 pixels in every picture, but those pictures were clean and the marks dark on white. It is not a reason to skip the close camera.

- **Angle:** straight down to about 30 degrees off is the aim (estimate). Domino's, the pizza patent and the Roboflow example all look down. From the side, tall food hides what is behind it.
- **Height:** the pizza patent gives at least about 1 m. High enough that heads and arms are not in the way.
- **Light:** the same all day. The laboratory study used a ring light and a black background. We need at least one fixed lamp and no direct sun on the counter.
- **Exposure time:** the photo is taken when the plate is still, so 1/100 second is a safe start with 50 Hz lamps (estimate). If hands cause smear, go to 1/250 and add light.
- **Picture quality:** full-size stream, not the light copy, for the cut-out. Heavy compression removes herbs and sesame first.
- **Official photo:** ideally taken by the same camera at the same place. A menu photo is from another angle, with styling. Replace the menu photo with a chef-approved picture from our own camera as soon as we have one. This is probably the cheapest improvement of all (our judgement).

## The false alarm sum at 300 plates a day

Say 3% of plates really have a big fault, so 9 bad and 291 good. The system catches 80% of the bad ones, about 7.

| Good plates wrongly flagged | False alarms a day | Real ones found | Alerts a day | Share of alerts that are right | False alarms a month |
|---|---|---|---|---|---|
| 10% | 29 | 7 | 36 | 20% | 873 |
| **5%** | **15** | 7 | 22 | **33%** | **437** |
| 2% | 6 | 7 | 13 | 55% | 175 |
| **1%** | **3** | 7 | 10 | **71%** | 87 |
| 0.5% | 1.5 | 7 | 9 | 83% | 44 |

**How 5% feels:** over a 10-hour day the phone rings every 27 minutes, more often at lunch, and two of three alerts are wrong. People will stop looking (our judgement). "95% right" sounds good and is useless here. The aim is 1% or less.

**Questions add up.** If each question is wrong only 1% of the time, a plate with 6 questions is wrongly flagged 5.9% of the time. With 8 questions it is 7.7%. That is why only the few big questions may alert, and why a second look is needed. If Haiku wrongly flags 6% and Sonnet confirms one in six of those, 1% is left. That only works if the two make different mistakes, which we have to measure.

If bad plates are rarer (2%), even 1% false alarms means 5 right and 3 wrong each day.

## First real test

**Step A: one lunch, free.** One full-size photo of the counter. Measure the plate width. Decide with the table above.

**Step B: photo test, about 3 days, no alerts.**
- 10 best-selling dishes, 20 good plates each: 200 photos, collected by themselves.
- Faulty plates without waste or extra work in service: outside the rush, take 12 finished plates (staff meals). Photograph each one complete, then take items away one by one and add a drip on the rim. 12 plates give about 60 faulty photos.
- Free extra test for wrong dish: judge good plates against another dish's list.
- Go on if: at most 4 of 200 good plates are flagged after the second look, and at least 48 of 60 faulty ones are found.

**Step C: two silent weeks, about 4,200 plates.** The system runs fully but alerts nobody.
- *Who labels:* the person who owns the plating rules and the head on duty, each alone, without seeing the AI's answer. The project lead prepares the pictures. A third person decides when they differ.
- *What they label:* every plate the system flagged, plus 40 random unflagged plates a day (560 in total). The random part is the only way to find what it **missed**. At 5 seconds a photo that is about 5 minutes a day.
- *First check the people:* if the two labellers agree on fewer than 90% of the answers to a question, the question is unclear. Rewrite or drop it. No AI can beat an unclear rule.
- *Use week 1 to tune and week 2 to judge.* Do not tune on week 2.

**What counts as good enough (week 2):**

| Part | Measure | Good enough | Stop and rethink |
|---|---|---|---|
| Spotting | Plates photographed / dishes on the till | 95% or more | under 85% |
| Doubles | Same plate judged twice | 3% or less | over 10% |
| Naming | Right when it gives a name | 97% or more, "not sure" at most 15% | under 90% |
| False alarms | Good plates that would have alerted | **1% or less** | over 3% |
| Finding big faults | Of the faults people found | 80% or more | under 50% |
| Alerts | Right alerts of all alerts | 70% or more | under 50% |
| Load | Alerts a day | 10 or fewer | over 20 |

**How far to trust small numbers.** 4 wrong in 200 looks like 2%, but the true rate can be anywhere from 0.8% to 5%. Zero wrong in 200 can still be up to 1.9%. 48 of 60 found is 80%, but really 68% to 88%. So step B can only say "no" for sure. Only the thousands of plates in step C can show 1%.

**Step D: alerts on for one big question type, one shift,** then widen. Keep the 40 random plates a day for the first month, then 10 a day for ever. Menus, plates and lamps change.

## Repos, papers and products worth knowing

### Software (figures from GitHub, 23 December 2026)

| Name | What it gives us | Licence | Stars, last push | Fit |
|---|---|---|---|---|
| [intel-retail/order-accuracy](https://github.com/intel-retail/order-accuracy) | Working example: video, best 3 frames, AI item list, compare with order, retry rules | Apache-2.0 | 4 stars, 15 Dec 2026, version 2026.3.0 | Maybe: read, do not install. Needs Ubuntu, Docker, a big Intel graphics card and an order number visible on a slip |
| [D-FINE](https://github.com/Peterande/D-FINE) | Small object finder to train on our plates | Apache-2.0 | 3,450, Dec 2026 | Yes |
| [RF-DETR](https://github.com/roboflow/rf-detr) | The same, very active | Apache-2.0 (Nano to Large; check the larger ones) | 10,408, Dec 2026 | Yes |
| [YOLOX](https://github.com/Megvii-BaseDetection/YOLOX) | The same, older, light | Apache-2.0 | 10,762, June 2025 | Maybe |
| [Grounding DINO](https://github.com/IDEA-Research/GroundingDINO) | Draws first boxes from the word "plate", on a laptop | Apache-2.0 | 10,808, Aug 2024 | Yes, for labelling only |
| [YOLO-World](https://github.com/AILab-CVC/YOLO-World), [YOLOE](https://github.com/THU-MIG/yoloe), [Ultralytics](https://github.com/ultralytics/ultralytics) | Fast finders | **GPL-3.0, AGPL-3.0, AGPL-3.0** | 6,635 / 2,358 / 64,477 | No, unless a licence is bought |
| [SAM 3](https://github.com/facebookresearch/sam3) | Cuts out anything you name, 848 million parameters | Meta's SAM License | 12,599, Dec 2026 | No on the box: needs CUDA |
| [Anomalib](https://github.com/open-edge-platform/anomalib) | All "learn normal" methods, runs on Intel through OpenVINO | Apache-2.0 | 6,509, version 2.9.1 of 11 Dec 2026 ([PyPI](https://pypi.org/project/anomalib/)) | Later, as a second opinion |
| [AnomalyDINO](https://github.com/dammsi/AnomalyDINO) | "Learn normal" from 1 to 4 photos | Apache-2.0 | 283, Nov 2026 | Later |
| [PlatePerfect](https://github.com/sh3r4zhassan/PlatePerfect) | Student project with our exact idea | MIT | 1 star, 4 commits | No: no results, stopped by lack of good photos |

### Papers

| Paper | Main result | Conditions |
|---|---|---|
| [Lin 2026, Sensors 26(17):5636](https://pmc.ncbi.nlm.nih.gov/articles/PMC13568288/) | 97.8% of faulty boxes found, 5.3% false alarms | Laboratory, 2 lunch boxes, 667 photos, 1.3 MP camera, ring light. Limits must be set again when the menu changes |
| [Kwon 2025, LogicQA, ACL Industry](https://arxiv.org/abs/2503.20252) | 87.6 AUROC with yes/no questions | Factory-style products, GPT-4o, 3 good photos, background removed first |
| [Kim 2026, VLM-SubtleBench, ICLR](https://arxiv.org/html/2603.07888) | People 95.5%, best AI 77.8% | 13,000 picture pairs, not food |
| [Jin 2026, DiningBench, ACL](https://arxiv.org/html/2604.10425) | Best 81.8% on look-alikes | 8 choices, same menu |
| [Kumar 2026](https://arxiv.org/abs/2604.25235) | AI judges order well, score badly | 3 judges, 14 task types |
| [Zhao 2026, 3D-DefectBench](https://arxiv.org/html/2607.10826) | "Missing part" is called too often | 3D models, not food |
| [Efe 2026](https://arxiv.org/abs/2610.18295) | 9.7 to 34.1 points lost with darker or zoomed pictures | Factory test pictures |
| [Mikhailava 2020, ICACT](https://icact.org/upload/2020/0251/20200251_finalpaper.pdf) | A small network can copy people's 1-to-5 beauty votes; no accuracy figure given | 3,497 plate photos |
| [Sheng 2020, Gourmet Photography Dataset](https://link.springer.com/doi/10.1007/s41095-020-0193-5) | Close to experts on "nice photo or not" (snippet only) | 24,000 food photos |
| [Motoki 2026, Foods 15(17):3081](https://www.mdpi.com/2304-8158/15/17/3081) | Changing the sauce pattern did not reliably change how much 57 guests liked the dish | One dish, one restaurant in Tokyo |

The last one is worth remembering: a small change in the sauce may matter less to guests than to us. Missing food matters more.

No paper was found that compares a machine's plating score with chefs' scores in a working restaurant.

### Data

| Data | Size | Licence | Use for us |
|---|---|---|---|
| **Our own counter photos** | Grows by about 400 a day | Ours | The only data that really counts. Keep faulty plates and every "wrong alert" tap |
| [UECFoodPix Complete](https://mm.cs.uec.ac.jp/uecfoodpix/) | About 10,000 photos, ingredient masks, mostly Japanese food | Non-commercial research only (snippet only) | No |
| [FoodSeg103](https://arxiv.org/abs/2105.05409v1) | 7,118 photos (snippet only) | Unclear: copies say Apache-2.0, the official page says ask the authors (snippet only) | No |
| [Gourmet Photography](https://www.github.com/Openning07/GPA) | 24,000 | Ask permission (snippet only) | No |
| [DiningBench](https://github.com/meituan/DiningBench) | 3,021 dishes, about 5 photos each | CC BY-NC-ND: non-commercial | No |
| [MVTec LOCO](https://www.mvtec.com/research-teaching/datasets/mvtec-loco-ad) | 3,644 photos of factory goods | CC BY-NC-SA: not commercial | No, only to understand test results |
| Malaysian sets on Roboflow ([1](https://universe.roboflow.com/malaysian-dishes-classification/malaysian-food-recognition), [2](https://universe.roboflow.com/malaysian-dishes-classification/nasi-lemak-food-recognition-bloeh)) | One has 60 labels with rice, sambal, boiled egg | One shows CC BY 4.0, the other not seen (snippet only) | Maybe, to help a first ingredient finder. Quality not checked |

## What goes wrong in real life

- **Counter too busy, hands never leave.** Handled by the 3-second fallback and the "blocked" count.
- **Till order late, changed or cancelled.** The plate gets matched to the wrong dish and every question fails. Handled by the blind second naming.
- **Two of the same dish side by side.** The finder sees one plate. Check doubles against the till count.
- **Allowed changes.** "No egg", "less sambal", a sold-out garnish. If the till has remarks, read them before judging. If not, expect false alarms here first.
- **Sharing plates, takeaway boxes, drinks, dirty plates coming back.** The finder needs an `other` class, and these are not judged.
- **Light changes** by daylight or a dead lamp. Watch the average brightness of the counter; report a jump.
- **Camera bumped or lens greasy.** Compare the counter's fixed edges each morning. A slow fall in sharpness over days means: clean the lens.
- **Staff feel watched.** Domino's checker was called surveillance in the press, although the company said there was no penalty for not using it (snippet only). Show results per dish and shift, never per person. See [09-real-cases-testing-and-law.md](09-real-cases-testing-and-law.md).
- **The system goes quiet and everyone thinks all is well.** Always show the number of plates checked next to the number of problems.

## Not verified and open questions

- **Nothing in the chain after step 1 has been tested by us on a real plate.** The 3-second fallback, the 5% hand limit and all values marked `[guess]` need the trial.
- **How wide a plate really is** in the pictures of the test outlet's camera.
- **Can the server read the till live,** with order time, table and remarks? Without it, naming falls back to the menu, and the numbers above say that is the weak spot. This is the most important open question after the pixel width.
- **Haiku 5.5 and Sonnet 5.6 on food.** The published tests used older Claude models. Ours may be better; nobody has measured it on plates.
- **Domino's today.** No source from 2025 or 2026 gives current results. Papa Johns gives no accuracy, no exact camera place and no price.
- **Two patents were read only in part** (the first 100,000 characters of each).
- **Marked "snippet only":** seen in a search result, page not opened, because it was blocked or not needed.
- **Plate finder speed on the N150** for D-FINE and RF-DETR: no measurement was found.
- **The plan's timeline.** The guide gives plating one week (week 3) and a decision in week 4. The trial here needs about three weeks.

## Sources

1. [QSRweb, July 2019: Domino's pizza checker, 15% claim](https://www.qsrweb.com/news/dominos-ai-pizza-checker-boosts-customer-quality-scores-15-a-month-in/)
2. [US patent 11775908, Florent Technologies: scoring pizza from pictures](https://patents.google.com/patent/US11775908B2/en)
3. [Lin 2026, Sensors: checking box meals](https://pmc.ncbi.nlm.nih.gov/articles/PMC13568288/)
4. [Kumar 2026: VLM Judges Can Rank but Cannot Score](https://arxiv.org/abs/2604.25235)
5. [Kwon 2025: LogicQA (full PDF read)](https://arxiv.org/abs/2503.20252)
6. [Jin 2026: DiningBench](https://arxiv.org/html/2604.10425)
7. [Claude guide: Vision](https://platform.claude.com/docs/en/build-with-claude/vision)
8. [New Atlas 2019: Domino's pizza scanners](https://newatlas.com/dominos-pizza-scanner-ai/59882/)
9. [Harvard student case study on Domino's](https://d3.harvard.edu/platform-digit/submission/the-secret-surveillance-sauce-to-dominos-success/)
10. [Restaurant Technology News, Nov 2026: Papa Johns photo checks](https://restauranttechnologynews.com/2026/11/papa-johns-tests-ai-pizza-quality-checks-using-customer-photos/)
11. [Reuters in The Star, 16 Nov 2026: Papa Johns in-store cameras](https://www.thestar.com.my/tech/tech-news/2026/11/16/papa-john039s-turns-to-ai-to-check-pizzas-from-customers039-photos)
12. [YourStory 2021: Rebel Foods (snippet only)](https://yourstory.com/2021/04/rebel-foods-tapping-iot-kitchens-automate-cooking-processes)
13. [US patent 11544923, Agot: kitchen tracking](https://patents.google.com/patent/US11544923B2/en)
14. [HME Nitro Vision AI](https://hme.com/nitro-vision-ai/)
15. [Restaurant Dive, Sept 2026: McDonald's scales](https://www.restaurantdive.com/news/mcdonalds-archiq-drive-thru-artificial-intelligence-next-strategy/831256/)
16. [PreciTaste product page](https://precitaste.com/vision-ai/)
17. [Restaurant Business 2025](https://www.restaurantbusinessonline.com/technology/restaurants-take-closer-look-computer-vision)
18. [MyChefVision](https://mychef.vision/)
19. [Roboflow, May 2026: plating check tutorial](https://roboflow.com/blog/automate-food-service)
20. [intel-retail/order-accuracy](https://github.com/intel-retail/order-accuracy)
21. [Automation World 2021: apetito trays](https://www.automationworld.com/control/article/21965030/applying-artificial-intelligence-to-food-tray-production)
22. [Nu, Belavina, Girotra: Using Artificial Intelligence to Reduce Food Waste (PDF read)](https://yunu.me/files/SSRN_Empirical_Winnow.pdf)
23. [Chinese review of canteen checkouts (snippet only)](https://zhuanlan.zhihu.com/p/2039643268477146021)
24. [Report on a robot hotpot kitchen (snippet only)](http://www.shout.sg/first-look-at-haidilaos-first-ever-smart-outlet-at-northshore-plaza-with-fully-robotic-kitchen/)
25. [The 80 COCO object names](https://raw.githubusercontent.com/ultralytics/ultralytics/main/ultralytics/cfg/datasets/coco.yaml)
26. [Frigate hardware page](https://docs.frigate.video/frigate/hardware/)
27. [hsjy/yolo_detect, plate and food finder](https://github.com/hsjy/yolo_detect)
28. [Intel frame selector source code](https://github.com/intel-retail/order-accuracy/blob/main/take-away/frame-selector-service/app/frame_selector.py)
29. [Bettadapura 2015: food recognition with restaurant context (PDF read)](https://arxiv.org/abs/1510.02078)
30. [Anzawa 2019: buffet restaurant food recognition (PDF read)](https://arxiv.org/abs/1903.00858)
31. [Rodas 2025: DIET-CP (PDF read)](https://arxiv.org/abs/2509.06990)
32. [Tajul Ariffin 2026: mobile food classifier with allergens (PDF read)](https://jcrinn.com/index.php/jcrinn/article/download/612/428/3788)
33. [SigLIP 2 model card](https://huggingface.co/google/siglip2-base-patch16-224)
34. [DINOv3 licence](https://raw.githubusercontent.com/facebookresearch/dinov3/main/LICENSE.md)
35. [AnomalyDINO](https://github.com/dammsi/AnomalyDINO)
36. [Fucka 2026: ObjectCore](https://vicos.si/publications/fucka2026objectcore/)
37. [Sheng 2020: visual aesthetics of food images (snippet only)](https://link.springer.com/doi/10.1007/s41095-020-0193-5)
38. [Efe 2026: robust logical anomaly detection](https://arxiv.org/abs/2610.18295)
39. [Kim 2026: VLM-SubtleBench](https://arxiv.org/html/2603.07888)
40. [Zhao 2026: 3D-DefectBench](https://arxiv.org/html/2607.10826)
41. [Claude prices](https://platform.claude.com/docs/en/about-claude/pricing)
42. [Intel take-away settings file](https://github.com/intel-retail/order-accuracy/blob/main/take-away/config/application.yaml)
43. [D-FINE](https://github.com/Peterande/D-FINE)
44. [RF-DETR](https://github.com/roboflow/rf-detr)
45. [YOLOX](https://github.com/Megvii-BaseDetection/YOLOX)
46. [Grounding DINO](https://github.com/IDEA-Research/GroundingDINO)
47. [YOLO-World](https://github.com/AILab-CVC/YOLO-World)
48. [YOLOE](https://github.com/THU-MIG/yoloe)
49. [Ultralytics](https://github.com/ultralytics/ultralytics)
50. [SAM 3](https://github.com/facebookresearch/sam3)
51. [Anomalib](https://github.com/open-edge-platform/anomalib)
52. [Anomalib on PyPI](https://pypi.org/project/anomalib/)
53. [PlatePerfect](https://github.com/sh3r4zhassan/PlatePerfect)
54. [Mikhailava 2020, ICACT](https://icact.org/upload/2020/0251/20200251_finalpaper.pdf)
55. [Motoki 2026, Foods 15(17):3081](https://www.mdpi.com/2304-8158/15/17/3081)
56. [UECFoodPix Complete](https://mm.cs.uec.ac.jp/uecfoodpix/)
57. [FoodSeg103](https://arxiv.org/abs/2105.05409v1)
58. [Gourmet Photography](https://www.github.com/Openning07/GPA)
59. [DiningBench](https://github.com/meituan/DiningBench)
60. [MVTec LOCO](https://www.mvtec.com/research-teaching/datasets/mvtec-loco-ad)
61. [Malaysian food set, Roboflow (snippet only)](https://universe.roboflow.com/malaysian-dishes-classification/malaysian-food-recognition)
62. [Nasi lemak set, Roboflow (snippet only)](https://universe.roboflow.com/malaysian-dishes-classification/nasi-lemak-food-recognition-bloeh)

Our own material: [10-our-own-tests.md](10-our-own-tests.md), the simulation code of 23 December, and older notes of 17 December (`research_notes/.../vercel_and_plating_options.md`, now inside the zip in the project's archive folder).
