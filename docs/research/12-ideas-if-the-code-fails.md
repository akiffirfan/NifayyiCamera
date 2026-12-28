# Ideas to try if the first code does not work as intended

> **Not part of the plan, and not agreed by Mr Jon or Ms Azren.** Mr Jon's code runs first, as it is. Change something only when a feature fails its check, and try only the row that matches the fault. Mr Jon's Claude makes the change.
>
> **This page is not a summary of the research.** The main reference is always [README.md](README.md) and files 01 to 11. Always read this page together with the file for that feature, never alone.

**Saved:** 23 December 2026. None of this has been tested on our box, our cameras or real plates.

## The till: Zeoniq

- Fair Park uses Zeoniq, and the company's main admin site on Vercel runs on it (Akif, 23 December 2026).
- **Not known yet:** whether orders arrive live, and whether each one shows its dishes, order time, table number and remarks.
- **Free check, look only:** take the time and dishes of one order just made at Fair Park, then see when it appears on the admin site and what it shows.

## Plating

| If this goes wrong | Try this | Details |
|---|---|---|
| Wrong dish names, or slow answers | **1. Till orders of the last 15 minutes** that have no plate yet. A few dishes to choose from instead of 56. Needs live orders with dishes | [05](05-plating-check.md) |
| The same, but the till is not live | **2. A shorter menu:** leave out drinks, and dishes not sold at that time of day. Only helps if Fair Park's menu really changes by time | new idea |
| Still mixing up similar dishes | **3. Let Haiku name its two best matches,** or answer "not sure". "Not sure" is counted, never judged | new idea, except "not sure" ([05](05-plating-check.md)) |
| Too many wrong alarms | **Second look by Sonnet** only when a check fails, without telling it the first answer | [06](06-claude-photo-checks.md) |
| Blurred plates, or a hand in the way | **Take 3 photos, 0.3 seconds apart.** Keep the sharpest with no hand over the plate. Needs a hand detector: the standard YOLO finds people, not hands | [05](05-plating-check.md) |
| Too many photos of the same plate | **Take a photo only when something new has been still for 1 second,** and skip a plate that has not moved or changed | [05](05-plating-check.md), [10](10-our-own-tests.md) |
| Plates missed in a rush because hands never stop | **After 3 seconds, use the quietest picture.** If that fails, a separate timer for each part of the counter | [05](05-plating-check.md); separate timers are a new idea |

A shorter list should make the answer more accurate, and also cheaper and a little faster. How much faster has not been measured.

## Customers and staff

| If this goes wrong | Try this | Details |
|---|---|---|
| Claude costs too much, or the box sends too many photos | **Count on the box and send only numbers** for walk-ins, queue and staff at the posts | [03](03-walk-ins-and-queue.md), [04](04-tables-and-staff.md) |
| Table wait is wrong | **Start from the Zeoniq order time,** if the order has a table number. The box notices something new on the table, and Claude confirms with one yes/no question about two photos | [04](04-tables-and-staff.md) |
| Too many wrong hairnet alarms | **Two photos at least 60 seconds apart must agree** | [06](06-claude-photo-checks.md) |

## How to use this page

1. Write down what failed, with photos or counts as proof.
2. Read the research file for that feature. The cause is often explained there, and this page leaves most of it out.
3. Change one thing at a time, then run the same check again.
4. The pass marks are in [05](05-plating-check.md) for plating and [09](09-real-cases-testing-and-law.md) for the rest.
