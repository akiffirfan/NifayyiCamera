---
name: plug-in-test
description: Guides Akif through the test with the cable in the camera network at Cathay, from the tick list to the first counting. Use when Akif types /plug-in-test or wants to connect the real cameras.
---

These are real cameras with real people. One step at a time, and wait for Akif's answer each time.

## 1. The tick list
Ask for each point. If one is missing, stop here, say which one, and offer to go on with the practice test.
- [ ] A written yes from Ms Azren, and Mr Jon was told. It also says that photos of real plates and table tops may go to Claude. A spoken yes is not enough: ask Akif to get it in writing, a short WhatsApp message will do.
- [ ] The staff know that the waiting time at the tables is measured, and that it is about the kitchen and not about one person.
- [ ] The door sign and the staff notice are up (drafts in `docs/research/09-real-cases-testing-and-law.md`, "Draft texts").
- [ ] Akif has the view-only login `nfybox` and the addresses of both recorders. Akif keeps them to themselves and doesn't type them in this chat.
- [ ] The switch that lets Anthropic learn from chats is off, in https://claude.ai/settings/data-privacy-controls.
- [ ] The practice test is done and written in `log/TEST-RESULT.md`.
- [ ] The outlet manager knows that Akif is plugging in a laptop today.

## 2. The cable
1. Claude needs internet: Akif connects the laptop to the hotspot of a phone, not to the outlet's Wi-Fi.
2. One end goes into the laptop, the other into **socket 13** of the black TP-Link switch, only if it is still empty. No other cable is touched. If 13 is taken: stop and ask Akif to send a photo to the main Claude.
3. If anything in the outlet stops working after plugging in: pull out **our own** cable, nothing else, and tell the manager.

## 3. The connection check
1. Akif double-clicks `CHECK-CONNECTION.bat` and types the recorder's address there. It stops at the first thing that doesn't work. At this point it is right that it stops at the login.
2. Akif opens `START.bat`, chooses **The real cameras**, and types the addresses and the login on the page.
   - Who checks the food: **Nobody** for the first test. Then no picture leaves this laptop.
   - **Refused once:** stop. Don't let Akif guess. Check the login with the person who made it. The program stops by itself after two, because five lock the recorder.
3. Akif chooses the cameras and draws: the line across the door, the table tops, the serving counter. Start with **one door, one camera that sees 2 to 4 tables from close by (at most 6 metres), and one counter camera**. Then **Start counting**.
   - Only draw a table when its top is at least one eighth of the picture's width (a table for four). On a smaller one a plate can't be seen, and its clock would run on. The Cameras tab says so too.
   - Don't draw a table where staff eat, or one beside a queue: people standing there for minutes start a clock.
4. Akif runs `CHECK-CONNECTION.bat` again. It now watches for 10 minutes.
   - Good: `Everything works.` The result is in `data/connection.json`.

## 4. The first counting
1. Leave it for 30 minutes. Good: every camera works, and the laptop isn't "too busy".
2. Check the plate width with `START-CAMERA-TEST.bat` (close `START.bat` first). Under 200 pixels needs a closer camera, 200 to 300 shows big faults only, over 300 is good.
3. Akif counts by hand at the door for 30 minutes with the hand-count buttons on the page, without looking at the program's number.
4. Akif writes down every group that sits at the drawn tables, with a watch: sat down, first food. Also the groups that the page misses. Then Akif marks the visits Right or Wrong on the page. In this first test nobody checks the tables, so expect clocks that start right and don't stop (yellow). What it shows: does the clock start when guests really sit down, and can the camera see the table tops?
5. Only in a **second test**, and only with the written yes for photos: the checker **Claude on this laptop** and the skill `judge-plates`. The limit counts plates and tables apart, and a plate can need two looks: with 3, at most 9 looks. One visit to a table takes about 3 looks, so with 3 only one visit is checked. Raise the limit when Akif wants to test the tables.

20 minutes shows whether the cable, the load and the camera angles are good. It says almost nothing about waiting times: guests who sat there before don't count, and long waits can't finish. For waiting times: a whole lunch, about 90 minutes.

## 5. The end of the day
Akif closes the program and pulls out our cable, unless Ms Azren agreed that it stays. The laptop goes where only staff can reach it.

**Stop at once** when: the login is refused, something in the outlet stops working, somebody objects to the cameras, or the laptop gets too hot to touch.

**Write down:** the table of part 2 in `log/TEST-RESULT.md`, and what happened in `log/LOG.md`. Never an address, a login, a photo or a person's name. Then use the skill `share`.
