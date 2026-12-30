---
name: practice-test
description: Guides Akif through the test without the cable, with the practice videos. Use when Akif types /practice-test or wants to test before the cable goes in.
---

No cable, no recorder, no password. One step at a time: say one step, wait for Akif's answer, then the next. Skip steps that `log/LOG.md` already shows as done, except the ones marked **version 2** when the log doesn't show them for version 2.

1. **The laptop itself.** Ask: is it on the charger, lid open, on a hard table? Does it lie flat, with no part pushed up? If the battery bulges: stop, unplug it, don't charge it, and tell Akif not to use this laptop.
2. **The self-tests (version 2).** Run each file in `app/tests/`: `python/python.exe app/tests/<file>`.
   - Good: every one ends with `ALL PASS`. If not, stop and explain what failed.
   - `test_finder.py` matters most here: it shows whether the graphics part finds the same people as the processor. Write its lines in the log.
3. **The speed test, 20 minutes.** Akif closes everything else and double-clicks `START-ON-DELL.bat`. Don't work during it, because that disturbs the numbers. Afterwards read the newest folder in `results/` and `docs/SPEED-TEST.md`.
   - Good: 3 live cameras are GOOD. If 3 is TOO MUCH, stop and tell Akif.
4. **The program (version 2).** Akif double-clicks `START.bat` and chooses **Practice**. The drawings are already filled in. Akif presses **Start counting**.
   - Good on the **Live** tab after about 5 minutes: people walked in, tables start a clock, plates appear, and every camera says it works. With nobody checking, most clocks don't stop when food comes and turn yellow. That is normal: tell Akif before they ask.
   - **The door:** after 8 minutes of measured time there should be about 61 walk-ins. 55 or more is good. Fewer: write down the number and the looks a second of the door camera (Cameras tab), and tell the main Claude.
5. **The plate check.** In the setup, Akif chooses **Claude on this laptop** (it checks plates and tables). Then follow the skill `judge-plates`. After about 8 plates (the limit in practice), look with Akif at the results on the **Plates** tab. Nothing has to be marked.
   - **The tables:** only now, with Claude checking. The dining video takes 9 and a half minutes, then starts again. Akif watches one guest sit down and get food, with a watch, and compares with the page.
   - The right answers are not on this laptop, on purpose. Never guess them for Akif.
6. **Close and open again.** Akif closes the black window and opens `START.bat` again.
   - Good: it goes on by itself, the numbers are still there, and the time in between is shown as not measured, not as 0.
7. **The report.** Akif opens the **Report** tab. Can they read it without help? Write down what was unclear.

**Stop** at the first step that isn't good. Explain it in one or two simple sentences, say what you would change, and wait for Akif's yes before you change anything.

**Write down:** the table of part 1 in `log/TEST-RESULT.md`, and one line for each step in `log/LOG.md`. Use the skill `share` only when Akif says they are done or asks for it.
