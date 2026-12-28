# Counting walk-ins and timing the queue

> Count walk-ins with a "doorway strip" that a person must cross completely, and measure the queue by counting heads and dividing by how fast people are served. Do not try to recognise returning guests. Our estimate is that the door count finds 85 to 95% of people in quiet hours and fewer in a rush. Only a hand count on site will tell us our real number.

**Checked:** 23 December 2026

## In short

- **Our cameras look at an angle, and that is the main weakness.** People hide behind each other. A vendor of counting software says a reused security camera at a shallow angle is "the most common reason a vision count disappoints" ([Ultralytics](https://www.ultralytics.com/blog/people-counting-occupancy-analytics), vendor opinion).
- **Real results from ordinary CCTV range from very good to poor.** On buses with their existing cameras, a system found 40 of 42 people in calm, bright footage but missed about 40% in the rush ([arXiv 2512.00424](https://arxiv.org/abs/2512.00424), 2025). In a small bakery, the customer count was right 68% of the time over 73 minutes of video ([arXiv 2411.03724](https://arxiv.org/abs/2411.03724), 2024).
- **Even special counting devices miss their promises.** A bus counter sold as 98% accurate reached 53% for boarding in one city and 78% in another ([Sensors, 2023](https://www.mdpi.com/1424-8220/23/18/7719/htm)).
- **Settings change the count as much as the camera does.** On one test video, the same detections gave a total of 16, 22 or 18 crossings, only by changing two settings ([supervision guide](https://github.com/roboflow/supervision/blob/0.34.2/docs/how_to/count_line_crossings.md)).
- **For the queue, count heads instead of following each person.** Following breaks when the computer loses someone and gives them a new number. In our own simulation, one such break per person every 2 minutes made a real wait of 190 seconds look like about 62 seconds. The head-count method stayed within about 5 seconds on average.
- **Do not count a guest "only once" by matching clothes or body.** On cameras it was not trained on, a common matching model puts the right person first only 60 to 67% of the time, even in its best listed setup ([model list](https://github.com/KaiyangZhou/deep-person-reid/blob/master/docs/MODEL_ZOO.md)). It may also count as biometric data under Malaysian law, which needs each guest's explicit consent.
- **30 minutes of hand counting is too short.** With 30 people and 27 right, the true score could be anywhere from 74 to 97%. Count at least 100 entries, better 200.

## What this means for our project

**Do:**
- Use the camera that sees the floor on both sides of the door. Aim for at least 1 metre of clear floor on each side of the doorway strip. If the camera cannot see outside, place the strip about 1.5 metres inside, so there is floor on both sides of it.
- Call the number "entries", not "customers". Show it with its measured error, for example "about 180 entries (checked: 5% low)".
- Report the queue as people waiting and minutes of wait, once every minute, from the head count.
- Let the queue alarm use the head count only. It is the simplest number, so it fails least.
- Run the alarm silently for one week first, then choose the limit.
- Do the hand check below before anybody uses the numbers for decisions.

**Do not:**
- Do not switch on re-identification ("ReID") in any tracker.
- Do not add up people "in the building" as entries minus exits all day. Small mistakes pile up.
- Do not judge staff by these numbers, and do not compare entries directly with till bills. One bill is often a table of four.

**Decide later:**
- *Whether to remove staff by their uniform.* Decide after the first hand check shows how many crossings are staff.
- *Whether the door needs a better camera view.* If the hand check finds more than 15% missed in a rush, and lines and settings are already tuned, the view is the problem.
- *Whether the till can give the serving speed.* If each ticket has a time, use it to check the camera's speed.

## Part 1: Walk-ins

### How it works, step by step

1. The box takes 5 pictures a second from the door camera. The Frigate project says 5 is right for most cameras; more helps only when a person crosses the whole picture in under 2 seconds ([Frigate](https://docs.frigate.video/frigate/camera_setup/)).
2. A detector draws a box around each person.
3. A tracker gives each box a temporary number and keeps it from picture to picture. The number means nothing outside this video and is thrown away.
4. The box takes one point of the person, normally the middle of the bottom edge (the feet).
5. It checks where that point is: outside, in the doorway strip, or inside.
6. Outside then inside is one entry. Inside then outside is one exit. Turning back in the strip counts as nothing.

**Why a strip and not one line.** A box wobbles by a pixel or two. On one line, one person was counted down, up and down again within 6 frames ([supervision guide](https://github.com/roboflow/supervision/blob/0.34.2/docs/how_to/count_line_crossings.md)). A doorway study used three regions (outside, critical, inside) for exactly this reason ([arXiv 2411.10072](https://arxiv.org/abs/2411.10072)). A thermal door counter compares the first and the last crossing, and counts nothing if they disagree ([arXiv 2004.05685](https://arxiv.org/abs/2004.05685)).

### What accuracy others really got

| Setup | Result | Conditions |
|---|---|---|
| **Angled or existing cameras** | | |
| Bus CCTV, YOLOv12 + BoT-SORT ([2512.00424](https://arxiv.org/abs/2512.00424), Kyatha, 2025 workshop paper) | Entry 88.9%, exit 57.6%, total 74.2%. With "count only while the door is open": total 92.4% | 11 real clips of 3 to 8 minutes. Rush: about 40% missed. Black-and-white picture: 17 points fewer found |
| Bakery CCTV, YOLOv8 + DeepSORT ([2411.03724](https://arxiv.org/abs/2411.03724), Hansen, 2024) | Customers 68% accurate, 89% found. Visit length 29% wrong on average (7 to 58%), too short | 5 clips, 73 minutes, 640 x 480 pixels, ceiling camera, few people |
| **Looking straight down** | | |
| Room door, Intel mini PC without a graphics card ([2411.10072](https://arxiv.org/abs/2411.10072), Ahamed, 2024) | Headline 97%. Two-day test: 92%, 4 errors in 50 passages | Laboratory door, very few people |
| Bus doors with a depth camera ([1804.04339](https://arxiv.org/abs/1804.04339), Sun, 2018) | Entering 75 to 85%, leaving 91 to 94% | 4,689 real videos; worst when crowded and noisy |
| Low-cost camera over bus doors ([Sensors 2023](https://www.mdpi.com/1424-8220/23/18/7719/htm), Pronello) | Boarding 72%, alighting 75%. Quiet line: 84% and 95% | 6 real days |
| **Special devices** | | |
| Door between a cafe room and a corridor, 36 days ([Energies 2014](https://www.mdpi.com/1996-1073/7/3/1685), Kuutti) | Stereo camera 3.3% and 7.2% error per direction. All cameras together 8.4% and 11.1%. A simple light-beam sensor: 4.6% and 5.2% | Door 156 cm wide, mostly single file. Old, but the closest place to ours |
| Commercial stereo camera on buses ([Sensors 2023](https://www.mdpi.com/1424-8220/23/18/7719/htm)) | 53 to 78% boarding, sold as 98% | Real buses; the authors use a stricter formula than the industry |
| Research and commercial 3D sensors ([2108.11719](https://arxiv.org/abs/2108.11719), Pouw, 2021) | Line count 95% at about 100 people a minute; 100% at about 30 a minute | Volunteers walking in a circle |
| Axis counter, straight down ([manual](https://help.axis.com/en/axis-people-counter)) | "95% or higher" expected | Vendor claim |

**No fair side-by-side test of an angled camera against a straight-down camera was found.** The papers use different doors, people and formulas, so only the direction is clear: straight down is better when people come in groups, and rush hour is the hard case for everybody.

**Our estimate, not a measurement:** 85 to 95% of entries found in quiet hours, 60 to 85% in a rush.

### Why an angled camera loses people

The [CrowdVision study group](https://miis.maths.ox.ac.uk/755/1/esgi-crowdvision-draft-v1.pdf) gives a simple rule. A person behind another stays visible only up to this distance from the camera:

`distance = gap between the two people x (camera height - person height) / smallest visible part needed`

Example with our own numbers: camera at 3.0 m, people 1.7 m tall, and 0.3 m of the head and shoulders must show.
- People 1.0 m apart: visible up to about 4.3 m from the camera.
- People 0.6 m apart, close behind each other: only up to about 2.6 m.

So put the doorway strip near the camera if there is a choice, and never at the far end of a long view. Axis adds that the line belongs where the camera sees people clearly both before and after it ([Axis white paper](https://whitepapers.axis.com/en-us/axis-counting-solutions)), and that a person should be at least 4% of the picture height, better 8% ([Axis](https://help.axis.com/en-us/axis-object-analytics)).

### What causes mistakes, and the fix

| Cause | What happens | Fix |
|---|---|---|
| Groups side by side or in a row | Two people become one: too low | Strip near the camera; run the door camera on the full picture if heads are small; keep weak detections alive (ByteTrack does this) |
| Tracker gives a new number in the doorway | The crossing is lost. The library itself says there is no fix on the counting side | 5 pictures a second or more, longer memory for lost people, and count the broken tracks (see code) |
| Turning back in the doorway | Counted in and out | The strip: no full crossing, no count |
| Standing and talking on the line | Many false counts | The strip, and 3 pictures in a row on the new side |
| Children | Smaller, hidden behind parents. Some counters are made for adults only ([Axis](https://help.axis.com/en/axis-people-counter)) | Decide whether children count. Note them separately in the hand count |
| Staff going in and out | Often the largest difference from a hand count ([Ultralytics](https://www.ultralytics.com/blog/people-counting-occupancy-analytics)) | See "Staff and riders" |
| Glass door | People behind the glass are detected; reflections look like people | Draw the "outside" area only where people really walk; mask the glass and mirrors |
| Moving door leaf | Hides people for a moment | Put the strip inside the room, not on the door itself |
| Camera cannot see outside | People first appear in the doorway, so there is no "outside" to come from | "Outside" becomes the first metre of floor inside the door, then the strip, then "inside" |
| Backlight from outside | Dark shapes, missed people | Switch on WDR (a camera setting that balances bright and dark); test at the worst hour |
| Night, black-and-white picture | Fewer people found (17 points in the bus study) | Keep a light on at the door; test after dark |
| Person in a poster, a jacket on a chair | A "person" who never moves | Must have crossed the strip; mask fixed objects |

### Pseudo-code and starting values: the door

All starting values are our choice, except where a source is named. Change one at a time, and test each change on the same recorded clip.

| Setting | Start with | Why |
|---|---|---|
| Pictures a second | 5 (try 8 if people run through) | At a walking speed of 1.2 m/s ([used here](https://arxiv.org/abs/2004.05685)), a person moves 0.24 m between pictures |
| Detection score, new person | 0.5 | The tracker's default is 0.7, made for clear video |
| Detection score, keep a person | 0.2 | ByteTrack uses weak detections to hold on to half-hidden people |
| Tracker memory for a lost person | 1.5 s (`lost_track_buffer=45`) | Default is 1 s. The number counts frames at 30 a second, whatever our real speed ([guide](https://github.com/roboflow/trackers/blob/develop/docs/guides/dynamic-frame-rate.md)) |
| Minimum track length | 4 pictures | Removes flicker |
| Pictures needed on a side | 2 in a row for the first side, 3 in a row (0.6 s) for the new side | Three stopped the wobble in the supervision example. A person walks 0.7 m in that time, so 1 m of floor is needed |
| Strip width | 0.6 to 1.0 m on the floor | Wider than the wobble, narrower than the room |
| Cooldown, same track | 3 s: crossing back within it cancels the first count | Somebody who looks in and leaves is not a walk-in |
| Point used | bottom centre (feet) | Use the head or the centre if a counter or crowd hides the feet |
| Reset | at closing time, when the shop is known to be empty | Stops small mistakes from adding up |

```python
# regions are polygons drawn on the FLOOR: OUT, STRIP, IN
tracker = ByteTrackTracker(frame_rate=5, lost_track_buffer=45,
        track_activation_threshold=0.5, high_conf_det_threshold=0.5,
        minimum_consecutive_frames=2)            # keep ReID off
state = {}                                       # forgotten when a track dies
# new state: side=None, last=None, run=0, frames=0, counted_at=-infinity, event=None

for frame, t in door_camera(fps=5):              # t = time of CAPTURE, never going back
    people = detect_persons(frame, score >= 0.2)
    people = remove_masked(people)               # posters, mirrors, glass
    for p in tracker.update(people, timestamp=t):
        if p.id < 0: continue                    # not confirmed yet
        s = state.setdefault(p.id, new_state(first_region=region_of(feet(p))))
        s.frames += 1
        r = region_of(feet(p))                   # OUT, STRIP, IN or NONE
        s.last_region = r
        if r not in (OUT, IN):
            s.run = 0
            continue
        s.run  = s.run + 1 if r == s.last else 1
        s.last = r
        need = 2 if s.side is None else 3
        if s.run < need or r == s.side: continue
        if s.side is not None and s.frames >= 4: # a full crossing
            if t - s.counted_at < 3:
                cancel(s.event)                  # came straight back
                s.counted_at = -infinity
            else:
                s.event = save("entry" if r == IN else "exit", t, tag=staff_tag(p))
                s.counted_at = t
        s.side = r                               # the first side is only remembered

    for s in tracks_that_just_died():
        if STRIP in (s.first_region, s.last_region):
            broken += 1                          # lost or born in the doorway

every 15 min: send(entries, exits, broken, picture_ok)
at closing:   send(day totals, 200 * (entries - exits) / (entries + exits)); reset()
```

We ran this logic on made-up walking paths with 8 cm of wobble (200 of each kind). It counted 200 of 200 walking in, 200 of 200 walking out and 200 of 200 at a fast 2 m/s. It counted none of 200 who turned back in the strip and none of 200 who stood 60 seconds on its edge. It also counted **none** of the 200 whose number changed inside the strip. That last case is the real risk, and it shows only in `broken`. This tests the logic, not the camera.

**Watch `broken`.** If many tracks start or end inside the strip, the count is too low even when it looks normal. Start with a warning above 10% of all crossings (our choice). The idea comes from a tracking test that looks for paths that start or end where nobody can appear; even good ceiling sensors kept only 79% of paths whole on a real day ([2108.11719](https://arxiv.org/abs/2108.11719)).

**Shorter way:** `sv.LineZone` in the `supervision` library does the same with one line. Use version 0.34.2 or newer (22 December 2026). Older versions counted a person who only touched the line as one in and one out ([release notes](https://github.com/roboflow/supervision/releases/tag/0.34.2)). Set `triggering_anchors=[sv.Position.BOTTOM_CENTER]`, `minimum_crossing_threshold=3`, and `max_absent_frames` at least as long as the tracker's memory. Direction follows the order of the two end points: swap them if in and out are reversed.

### Staff and riders

No method found is clean. In order of effort:

1. **Measure it first.** During the hand check, mark each crossing as guest, staff or rider. If staff are 12% of entries every time, subtract 12% and say so.
2. **Use place.** Draw the strip so that a staff door or the way behind the counter is outside it. The bakery study split the picture into a staff side and a customer side.
3. **Use clothes as a group, not a person.** Look at one crop at the crossing: uniform or not, rider jacket or helmet or not. A shop study that taught its model to leave out uniformed staff got an average error of 0.22 people per picture ([arXiv 2004.09672](https://arxiv.org/abs/2004.09672), 2020; heads in a room, not door crossings). It only works if the uniform is clearly different.
4. **Use movement.** A supermarket model told staff from customers with 93% accuracy on a day of video ([arXiv 2005.08009](https://arxiv.org/abs/2005.08009), 2020). It needs long, unbroken tracks, so it does not suit a door.

Some vendors sell tags for staff to wear. That adds a step for staff, so leave it.

### A guest who steps out and comes back: decision

**Decision: count them twice, measure how often it happens, and do not re-identify anyone.**

*Is it accurate enough? No.* The well-known OSNet model finds the right person first in 94% of cases on the photo collection it was trained for. Moved to a new collection, the same family reaches 60 to 67% in its best listed setup, and 49 to 61% in others ([model list](https://github.com/KaiyangZhou/deep-person-reid/blob/master/docs/MODEL_ZOO.md)). Those tests always contain the right answer. Ours would not: most people walking in are new, so a wrong match would delete a real guest. Similar clothes and uniforms make it worse, as the bus study saw with school uniforms.

*Is it a privacy risk? Yes, more than the counting itself.*
- Malaysia's amended law calls biometric data "any personal data resulting from technical processing relating to the physical, physiological or behavioural characteristics of a person" (snippet only: seen in search results that quote the law, not in the law's own text). It is sensitive data and may need express consent. Privacy lawyers note that the definition does **not** require that the data can confirm who somebody is, so it may reach further than European law ([FPF](https://fpf.org/blog/malaysia-charts-its-digital-course-a-guide-to-the-new-frameworks-for-data-protection-and-ai-ethics/)). A number string describing a body and clothes could fall under it.
- The European data protection board says a system that uses physical characteristics to detect people "coming back in the range of the camera" is biometric identification ([Guidelines 3/2019, point 82](https://www.edpb.europa.eu/sites/default/files/files/file1/edpb_guidelines_201903_video_devices_en_0.pdf)). This is not Malaysian law, but it is the clearest official text on exactly our question. Sorting people into groups without identifying them is treated differently (point 80).
- One law firm wrote in its 2026 guide that the Malaysian commissioner had given no guidance on what counts as biometric ([Chambers](https://chambers.com/practice-guides/guides/data-protection-privacy-2026/malaysia/trends-and-developments)). That was before the April 2026 guidelines; the summaries of those that we read do not settle it either.
- Under those guidelines, a formal risk assessment is due above 10,000 people for sensitive data, against 20,000 for ordinary personal data ([Hogan Lovells](https://www.hlc.com/en/publications/malaysia-issues-three-data-protection-risk-management-guides)). A cafe with 100 guests a day passes 10,000 in about 100 days (our sum).
- Nobody can promise it is allowed, and we cannot ask every walk-in guest for consent.

This is our reading, not legal advice. More in [09-real-cases-testing-and-law.md](09-real-cases-testing-and-law.md).

*What to do instead:*
- If somebody steps out and straight back within 3 seconds, the cooldown cancels both. It uses only position, inside one video.
- In each hand check, write down people who come back. If 6 of 100 entries are returns, report "about 6% are returns".
- The trend stays right as long as the share of returns stays about the same.

## Part 2: The queue

### The three methods compared

| | (a) Follow each person | (b) Count heads, divide by serving speed | (c) Simple rule |
|---|---|---|---|
| How | Start a clock when a person joins, stop it at the window | Average wait = average number waiting / people served per minute (Little's law) | "More than 5 people for 45 seconds" |
| Needs | An unbroken track for minutes | A head count every second or so, and a count of people leaving the window | A head count |
| When a number is swapped or lost | One long wait becomes two short ones. Always too short | Head count unaffected. Only the exit count can suffer | Unaffected |
| When people are hidden | Track breaks | Wait too short by about the same share as heads missed | Alarm comes late |
| Few customers | Good | Jumpy: show "fewer than 5 served" instead | Good |
| Gives each person's wait | Yes | No, only an average | No |
| Measured by others | Bakery: visits 29% wrong on average, too short. 3D ceiling sensors: 79% of paths whole | No independent error figure found. An airport system counts the queue and the exit flow this way, but publishes no error ([Axis story](https://www.axis.com/en-us/customer-story/passenger-experience-airport-toronto)) | None found |
| **Use it for** | A check in quiet hours | **The wait we report** | **The alarm** |

**Recommendation: (b), heads divided by serving speed.** It gives the wait, and its head count also drives the alarm. The bakery and sensor results show that tracks break; the head count does not care. Little himself uses people in a cafeteria line as an example, and proves that the formula is exact for a period that starts and ends with an empty queue ([Little, 2011](https://people.cs.umass.edu/~emery/classes/cmpsci691st/readings/OS/Littles-Law-50-Years-Later.pdf)). A full day, from opening to closing, is such a period.

### Our own simulation

We made 60 invented days of 4 hours, with one window, about 45 seconds per customer and a rush in the middle. The true average wait was 190 seconds. We compared every 15-minute block with at least 5 customers (958 blocks). This is a computer model, not video.

| What goes wrong | (a) all tracks | (b) heads / speed | (c) heads x fixed 45 s |
|---|---|---|---|
| Nothing | +16 s | +5 s | -13 s |
| Tracks break once per 4 minutes | -103 s | +5 s | -13 s |
| Tracks break once per 2 minutes | -128 s | +5 s | -13 s |
| Once per 2 minutes, 10% of heads hidden, 5% of exits missed | -128 s | -5 s | -31 s |
| Once per minute, 20% of heads hidden, 5% of exits missed | -148 s | -26 s | -49 s |

Numbers are the average mistake. Keeping only the tracks that were never broken does not help (-120 s at one break per 2 minutes), because only short waits survive unbroken.

**The honest weak point of (b):** a single 15-minute block was still off by about 47 seconds, up or down, even with perfect counting, because people who join in one block are served in the next. So show the wait rounded to whole minutes, and use the hour or the day for reports.

### Three traps with this formula

1. **Count the same thing on top and below.** If you count heads in the queue, count heads leaving. With till tickets instead, first find how many people stand there per ticket. Example: 6 people waiting, 1 ticket a minute, 2 people per ticket. The wait is 6 / (1 x 2) = 3 minutes, not 6.
2. **"Served" means leaving the window, not leaving the area.** People who give up also leave. Count the exit only through the small "window spot".
3. **If nobody is served, the formula divides by zero.** Show "window not serving" when people wait and nobody left for 5 minutes. That is worth an alert by itself.

### Pseudo-code and starting values: the queue

| Setting | Start with | Why |
|---|---|---|
| Pictures a second | 2 | People stand still; tracking is needed only at the window |
| Queue area | Floor polygon, with a margin from the picture edge | Fewer mistakes when people enter the picture ([TP-Link](https://www.tp-link.com/us/support/faq/4833)) |
| Window spot | Small polygon, room for 1 or 2 people | Tells "being served" from "waiting" |
| Minimum stay before counted as waiting | 5 s in the area | Drops people walking past |
| Smoothing | middle value of the last 10 s | One bad picture changes nothing |
| Served | stood at least 8 s in the window spot, then left it for 3 s | Ignores people walking through. A new number in the same place within 2 s is the same person |
| Block for the wait | last 15 minutes, updated each minute | Balance between speed and noise |
| Fewest served to show a wait | 5 | Below that the number jumps |
| Alarm on | 5 or more waiting for 45 s | See below |
| Alarm off | 3 or fewer waiting for 60 s | The gap of 2 stops on-off-on |
| Next message | not within 10 minutes, unless the queue has grown by 3 | Fewer messages |

```python
for frame, t in queue_camera(fps=2):
    people  = tracker.update(detect_persons(frame, 0.2), timestamp=t)
    for p in people:
        update_time_inside(p, QUEUE); update_time_inside(p, WINDOW)
    # raw heads: a new track number that appears INSIDE the queue is
    # probably an old person re-numbered, so it counts at once
    waiting = [p for p in people if in_area(feet(p), QUEUE)
               and not in_area(feet(p), WINDOW)
               and (p.seconds_in_queue >= 5 or p.born_inside_queue)
               and not staff_side(p)]
    heads.add(t, len(waiting))
    n = median(heads.last(10 seconds))

    # served: each person who held the window spot for 8 s and then left it
    for p in people_who_left(WINDOW, held >= 8 s, gone >= 3 s):
        if not new_number_same_place(p, within=2 s): served.add(t)

    # ALARM: simple rule only
    if not alarm and n >= 5 for 45 s:
        alarm = True
        if minutes_since_sent >= 10: notify(n)
    elif alarm and n <= 3 for 60 s: alarm = False
    elif alarm and n >= last_sent_n + 3 for 45 s: notify(n)

every minute:
    N = mean(heads.last(15 min));  S = served.count(last 15 min)
    if picture_bad:            show("camera problem")
    elif S == 0 and n >= 1 for 5 min: show("window not serving"); notify_once()
    elif S < 5:                show(f"{n} waiting, too few served to time")
    else:
        average_wait = N / (S / 15)      # minutes, over the block
        wait_if_you_join_now = n / (S / 15)
```

**Worked number.** In 15 minutes an average of 4.2 people wait and 21 are served. Speed is 21 / 15 = 1.4 a minute. Average wait is 4.2 / 1.4 = 3.0 minutes. If 7 people stand there now, a new guest waits about 5 minutes.

### Making the alarm useful

- **Choose the limit from the wait, not from a feeling.** Longest wait you accept x serving speed = number of people. If 5 minutes is the limit and the window serves 1 a minute, the limit is 5. If it serves 1.4 a minute, the limit is 7. One trade article quotes seven people or several minutes, "as indicative" ([Fora Soft](https://www.forasoft.com/learn/video-surveillance/articles-vms/retail-analytics-people-counting-heatmaps)).
- **Always ask for a time as well as a number.** Axis has this as a normal setting, "trigger action after set time" ([Axis](https://help.axis.com/en-us/axis-object-analytics)).
- **A delay to switch off matters too.** An article from the industrial automation society says an off-delay of 60 seconds turned a whole cluster of flickering alarms into one ([ISA](https://www.automation.com/article/solve-common-problems-industrial-automation-alarm-systems), snippet only).
- **One week in silence.** Save when the alarm would have gone off. Then choose the lowest limit that gives no more than about 3 messages a day (our choice). Ask the head on duty after each real message: useful or not?
- **Send one message, to one person, with the number and the time.** "6 people waiting at the window since 12:41". No siren. Sending is described in [11-sending-results-and-alerts.md](11-sending-results-and-alerts.md).

### Load on the box

One door camera at 5 pictures a second plus one queue camera at 2 is 7 checks a second, out of the 40 to 60 the box can do on small 320-pixel cut-outs ([02-software-for-the-box.md](02-software-for-the-box.md)). Two doors and one queue make 12. Trackers and zone rules cost very little next to detection (estimate).

## Part 3: Checking the numbers by hand

### The plan

1. **Record the exact times** and use the video for the check. A study group found that people counting live on the spot can be far off, and that short sessions give fewer mistakes ([CrowdVision report](https://miis.maths.ox.ac.uk/755/1/esgi-crowdvision-draft-v1.pdf)).
2. **Four sessions of 30 minutes:** a lunch rush, a quiet hour, a strong-sun or backlight hour, and after dark. Do not mix them into one number.
3. **Two people count the same video separately** and do not talk. Where they differ, watch again together.
4. **Write each crossing with its time,** in or out, and guest, staff, rider or child. Mark returning guests.
5. **At least 100 entries in total.** Axis asks for 100 or more in its manual and for 200 in its white paper ([manual](https://help.axis.com/en/axis-people-counter), [white paper](https://whitepapers.axis.com/en-us/axis-counting-solutions)). Count longer if there are too few.
6. **Hide the computer's number** until the hand count is finished.
7. Repeat after any camera move, new line or new software. Delete the check video afterwards.

### How many people make a trustworthy result

| Right / counted | Score | True score is probably between |
|---|---|---|
| 27 / 30 | 90% | 74 and 97% |
| 90 / 100 | 90% | 83 and 94% |
| 180 / 200 | 90% | 85 and 93% |
| 360 / 400 | 90% | 87 and 93% |

(95% range, Wilson formula, own calculation. People in a group are not independent, so the real range is a little wider. Professional bus counters must prove an error of at most 1%, which takes samples in the thousands: [arXiv 1802.03341](https://arxiv.org/abs/1802.03341), [2104.09697](https://arxiv.org/abs/2104.09697). We do not need that.)

### Worked example: the door (invented numbers)

By hand: **120 entries**. The box: **117**. That looks like 97.5% right. Now compare each crossing by time, within 3 seconds:

- matched: 108
- missed by the box: 120 - 108 = 12
- counted but not real: 117 - 108 = 9

| Measure | Sum | Result | What it says |
|---|---|---|---|
| Total error | (117 - 120) / 120 | -2.5% | Good enough for a day total |
| Found | 108 / 120 | 90% (range 83 to 94%) | 1 in 10 missed |
| Real | 108 / 117 | 92% | 1 in 13 is false |
| All mistakes | (12 + 9) / 120 | 17.5% | The honest number |

**The lesson:** misses and false counts cancel out. The total looks nearly perfect while 21 crossings were wrong, and tomorrow they may not cancel. Always report "total error" and "all mistakes" together.

Then remove staff. If 14 of the 120 were staff and 5 were riders, real guests were 101. The box said 117, so it is 16% too high as a **guest** count, although its camera work was fine.

**Quick daily check without counting:** 200 x (entries - exits) / (entries + exits). With 402 in and 390 out it is 3.0%. Axis calls under 5% "a good first indication". It works only if everybody uses this door, and it cannot see people missed in both directions.

**Pass marks (our choice):** total error within 5% over a day and within 10% per session; at least 90% found in quiet hours and 80% in the rush. If it fails, move the strip first, then the score settings, then the camera view.

### Worked example: the queue (invented numbers)

For the same 30 minutes, one person writes down how many people wait at the start of every minute (30 numbers). Another times every person who joins, from joining to reaching the window.

- Hand head counts add up to 126, so the average is 4.2. The box says 3.8: 10% low.
- 42 people reached the window. The box counted 40: 5% low.
- Timed waits: average 180 s. The box: 3.8 / (40 / 30) = 2.85 minutes = 171 s. That is 9 s, or 5%, low.
- Cross-check of the hand work: 4.2 / (42 / 30) = 3.0 minutes = 180 s. If the two hand results differ by more than about 15%, a hand count is wrong, or the queue was not nearly empty at the start and end.

Pass marks (our choice): head count within 1 person in 9 of 10 minutes, and the average wait within 1 minute.

For the alarm: go through the silent week. List every time the hand or video count passed the limit. Count alarms that were right, false and missed.

## Repos, papers and products worth knowing

Checked 23 December 2026. Papers are in the accuracy table above.

| Name | What it gives us | Licence | Last update | Fit for us |
|---|---|---|---|---|
| [supervision](https://github.com/roboflow/supervision) (52,261 stars, Python) | `LineZone` for the door, `PolygonZone` with `time_in_zone` for the queue, and a [time in zone example](https://github.com/roboflow/supervision/tree/0.34.2/examples/time_in_zone) | MIT | v0.34.2, 22 Dec 2026 | **Yes.** Pin the version: it changes weekly, and counts changed in the last one. Do not copy the `ultralytics_*` example files (see below) |
| [trackers](https://github.com/roboflow/trackers) (4,042 stars, Python 3.10+) | ByteTrack and others. Accepts real times, so skipped pictures do not confuse it. Appearance matching is off unless you name a model | Apache 2.0 | v2.7.1, 27 Nov 2026 | **Yes.** ByteTrack, no ReID |
| [person-detection-retail-0013](https://github.com/openvinotoolkit/open_model_zoo/tree/master/models/intel/person-detection-retail-0013) | Intel's small person detector for shops: 2.3 GFlops, input 544 x 320. Needs people 100 pixels tall on a 1080p picture, less than half hidden | Apache 2.0 (repo) | Repo 16 Dec 2026; the model itself is old | **Maybe.** Light and free of licence trouble. Compare detectors in [02-software-for-the-box.md](02-software-for-the-box.md) |
| [Intel queue kit and people counter demo](https://github.com/openvinotoolkit/openvino_build_deploy) (220 stars) | Counts heads per zone and shows a message above a limit. The people counter has Windows start files. No waiting time | Apache 2.0, but both use Ultralytics (AGPL) | **Archived 30 Jul 2026.** The page names no new home, and our search found none | **Read only.** Good zone file example. Its own page says not for production |
| [OpenVINO person counting notebook](https://github.com/openvinotoolkit/openvino_notebooks/tree/latest/notebooks/person-counting-webcam) | The nearest living Intel example: in and out counting with YOLOv8 | Apache 2.0, but needs Ultralytics (AGPL) | Repo 22 Dec 2026 | **Read only** |
| [Ultralytics](https://github.com/ultralytics/ultralytics) (64,477 stars) | Ready counting and queue functions | **AGPL-3.0**: may force us to publish our code, or buy a licence | 22 Dec 2026 | **No**, unless the company buys a licence |
| [Frigate](https://github.com/blakeblackshear/frigate) (38,851 stars) | Zones, minimum stay time, head counts. Its zone page describes no line count with direction ([zones](https://docs.frigate.video/configuration/zones/)) | MIT | 22 Dec 2026 | **Maybe** for the queue, no for the door |
| [Queue-Analysis-System](https://github.com/S-harsith/Queue-Analysis-System) (12 stars) | Small readable example: zone, smoothing over 8 counts, web page | MIT, but uses Ultralytics | 1 Aug 2026 | **Read only** |
| [Queue-Monitoring-System](https://github.com/GabrielCC03/Queue-Monitoring-System) (1 star) | Groups people who stand together, to drop bystanders | MIT, YOLOv8 inside | Not found | **Idea only.** No readable results |

Small "people counter" repos on GitHub are mostly student work with 0 to 12 stars. None published a tested accuracy that we could read.

### Test videos to try the code before the box arrives

| Dataset | What is in it | Allowed for a company? | Use |
|---|---|---|---|
| [Intel sample videos](https://github.com/intel-iot-devkit/sample-videos) | Short clips: people walking one by one, people detection, a store aisle | Yes, CC BY 4.0 (name the source). Archived, still downloadable | **Start here.** Count by hand, tune, compare |
| [MEVA](https://mevadata.org) ([paper](https://arxiv.org/abs/2012.00914)) | Acted CCTV scenes, indoor and outdoor. One label is "person enters scene through structure" (through a door) | Yes, CC BY 4.0 according to the paper. Actors signed consent. We did not open the download site | **Best match** for angled CCTV doors. Large, so take only a few clips |
| [PCDS](https://github.com/shijieS/people-counting-dataset) | Bus doors from above, with counts for each video | **No licence stated.** Ask the authors first | Avoid |
| [Sunmi store set](https://github.com/Sunmi-AI-Lab/head-detection-and-tracking) | Heads, acted shop scenes | **No:** "no commercial usage is allowed" | Avoid |

No free, clearly licensed video of a restaurant queue was found. The best queue test is 30 minutes from our own recorder.

## What goes wrong in real life

- **The promise and the street differ.** The bus counter sold as 98% measured 53 to 78% on boarding. The authors suspect missing updates and shaking. Lesson: check again every few months, not once.
- **Mistakes add up.** On the same buses, the commercial counter's number of people on board was only 58% right, and 21% when it was reset once a day. A 2026 study shows that entries and exits alone cannot tell how many people are inside; one head count per period fixes it ([arXiv 2612.21325](https://arxiv.org/abs/2612.21325)). If we ever need "guests inside", count heads in the room.
- **Context beats a cleverer model.** In the bus study, counting only while the door was open raised the total from 74% to 92%. A second detector for heads did not help. For us: count only in opening hours, and spend time on the strip, not on models.
- **Staff at the window are counted as customers.** A student canteen project saw exactly this ([report](https://app.readytensor.ai/publications/canteen-queue-monitoring-system-GXd36WPHPbWE)). Keep the window spot on the guest side.
- **A served guest walks back past the queue** and numbers swap. This happened in the bakery. It hurts method (a), not (b).
- **The queue leaves the picture.** Then the count stops growing just when it matters. If people stand at the edge of the area for more than a minute, report "at least 8 waiting".
- **Somebody moves the camera, or a promotion stand blocks the view.** Compare a still picture with the first one every morning, and stop the count if the view has changed.

## Not verified and open questions

- **Our real accuracy.** All starting values and all estimates here are untested on our cameras.
- No independent error figure was found for method (b) on people in a queue. Our simulation is the only number, and it is invented data.
- The camera angle, height, light and whether the test outlet's door camera sees the outside floor are unknown.
- Whether staff wear a clear uniform at the test outlet, and whether the till can export a time for each ticket.
- The airport study that matched passengers at the entrance and exit of a queue reports 22% better precision and 16% better recall than its own simple version ([ICIP 2020](https://rc.signalprocessingsociety.org/conferences/icip-2020/icip20vid485)). We could not open the full paper for the absolute numbers. It is not a road for us anyway.
- The text of Malaysia's April 2026 guidelines on CCTV and biometric data was not read, only law-firm summaries.
- Dahua's own queue and people-counting functions exist on some cameras. Whether ours have them: see [07-dahua-cameras-and-items.md](07-dahua-cameras-and-items.md).

## Sources

1. Ultralytics: https://www.ultralytics.com/blog/people-counting-occupancy-analytics
2. arXiv 2512.00424: https://arxiv.org/abs/2512.00424
3. arXiv 2411.03724: https://arxiv.org/abs/2411.03724
4. Sensors, 2023: https://www.mdpi.com/1424-8220/23/18/7719/htm
5. supervision guide: https://github.com/roboflow/supervision/blob/0.34.2/docs/how_to/count_line_crossings.md
6. model list: https://github.com/KaiyangZhou/deep-person-reid/blob/master/docs/MODEL_ZOO.md
7. Frigate: https://docs.frigate.video/frigate/camera_setup/
8. arXiv 2411.10072: https://arxiv.org/abs/2411.10072
9. arXiv 2004.05685: https://arxiv.org/abs/2004.05685
10. 1804.04339: https://arxiv.org/abs/1804.04339
11. Energies 2014: https://www.mdpi.com/1996-1073/7/3/1685
12. 2108.11719: https://arxiv.org/abs/2108.11719
13. manual: https://help.axis.com/en/axis-people-counter
14. CrowdVision study group report (ESGI138): https://miis.maths.ox.ac.uk/755/1/esgi-crowdvision-draft-v1.pdf
15. Axis white paper: https://whitepapers.axis.com/en-us/axis-counting-solutions
16. Axis: https://help.axis.com/en-us/axis-object-analytics
17. guide: https://github.com/roboflow/trackers/blob/develop/docs/guides/dynamic-frame-rate.md
18. release notes: https://github.com/roboflow/supervision/releases/tag/0.34.2
19. arXiv 2004.09672: https://arxiv.org/abs/2004.09672
20. arXiv 2005.08009: https://arxiv.org/abs/2005.08009
21. FPF: https://fpf.org/blog/malaysia-charts-its-digital-course-a-guide-to-the-new-frameworks-for-data-protection-and-ai-ethics/
22. Guidelines 3/2019, point 82: https://www.edpb.europa.eu/sites/default/files/files/file1/edpb_guidelines_201903_video_devices_en_0.pdf
23. Chambers: https://chambers.com/practice-guides/guides/data-protection-privacy-2026/malaysia/trends-and-developments
24. Hogan Lovells: https://www.hlc.com/en/publications/malaysia-issues-three-data-protection-risk-management-guides
25. Axis story: https://www.axis.com/en-us/customer-story/passenger-experience-airport-toronto
26. Little's Law as Viewed on Its 50th Anniversary, 2011: https://people.cs.umass.edu/~emery/classes/cmpsci691st/readings/OS/Littles-Law-50-Years-Later.pdf
27. TP-Link: https://www.tp-link.com/us/support/faq/4833
28. Fora Soft: https://www.forasoft.com/learn/video-surveillance/articles-vms/retail-analytics-people-counting-heatmaps
29. ISA: https://www.automation.com/article/solve-common-problems-industrial-automation-alarm-systems
30. arXiv 1802.03341: https://arxiv.org/abs/1802.03341
31. 2104.09697: https://arxiv.org/abs/2104.09697
32. supervision: https://github.com/roboflow/supervision
33. time in zone example: https://github.com/roboflow/supervision/tree/0.34.2/examples/time_in_zone
34. trackers: https://github.com/roboflow/trackers
35. person-detection-retail-0013: https://github.com/openvinotoolkit/open_model_zoo/tree/master/models/intel/person-detection-retail-0013
36. Intel queue kit and people counter demo: https://github.com/openvinotoolkit/openvino_build_deploy
37. OpenVINO person counting notebook: https://github.com/openvinotoolkit/openvino_notebooks/tree/latest/notebooks/person-counting-webcam
38. Ultralytics: https://github.com/ultralytics/ultralytics
39. Frigate: https://github.com/blakeblackshear/frigate
40. zones: https://docs.frigate.video/configuration/zones/
41. Queue-Analysis-System: https://github.com/S-harsith/Queue-Analysis-System
42. Queue-Monitoring-System: https://github.com/GabrielCC03/Queue-Monitoring-System
43. Intel sample videos: https://github.com/intel-iot-devkit/sample-videos
44. MEVA: https://mevadata.org
45. paper: https://arxiv.org/abs/2012.00914
46. PCDS: https://github.com/shijieS/people-counting-dataset
47. Sunmi store set: https://github.com/Sunmi-AI-Lab/head-detection-and-tracking
48. arXiv 2612.21325: https://arxiv.org/abs/2612.21325
49. report: https://app.readytensor.ai/publications/canteen-queue-monitoring-system-GXd36WPHPbWE
50. ICIP 2020: https://rc.signalprocessingsociety.org/conferences/icip-2020/icip20vid485
