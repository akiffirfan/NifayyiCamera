---
name: judge-plates
description: Checks every new plate, and whether food has come to a table, by itself with three small agents, until Akif says stop. Use when Akif types /judge-plates or asks to start the plate check or the table check.
---

You hand out the plates and tables. The agents judge them, and the program decides. In this loop you don't look at the photos yourself, because that would use up Akif's plan.

## Before you start
On the page (START.bat), "who checks the food" must be set to **Claude on this laptop** and the counting must be running. If not, tell Akif where to set it, and stop here.

## The loop
1. Start `python/python.exe app/wait_for_plates.py` as a **background** command. Waiting costs nothing. Tell Akif once: "The check is running. New plates and tables are checked by themselves." Then end your turn.
2. The command ends by itself when something needs a look, and that wakes you. Read the lines it printed:

| Line | What you do |
|---|---|
| `TABLE jobs/t<id>-<n>` | Start the agent **table-look** in the background. Its whole prompt is that folder: `jobs/t<id>-<n>` |
| `FIRST jobs/<id>-first` | Start the agent **plate-first-look** in the background. Its whole prompt is that folder: `jobs/<id>-first` |
| `SECOND jobs/<id>-second` | Start the agent **plate-second-look** in the background. Its whole prompt is that folder: `jobs/<id>-second` |
| `LIMIT` | Tell Akif once: "Today's limit of checks is reached. Plates are still counted, and at the tables the camera now decides alone." Then go on |
| `OFF` | The setup does not say that Claude checks the plates. Tell Akif, and stop |
| `CLOSED` | The program is not running. Tell Akif to open START.bat, and stop |

3. Start all agents of that round in one message, at most 4, one for each line. In the **same** message, start the waiting command again in the background. Never have two waiting commands at the same time.
4. When an agent reports back, do nothing. Answer "ok" and wait. The result is already on the page.

## Rules
- Give an agent the folder and nothing else. Never tell the second agent what the first one saw.
- In the loop, leave the photos, `question.md` and `answer.json` to the agents. When Akif asks what a plate, a clip or a camera picture shows, open it and give your verdict.
- If an agent fails, leave it. The program gives it out once more after a while, then shows it as "not checked" or "not measured".
- Write no summaries between the rounds. That saves Akif's plan.
- If the plan's limit is reached, say so and stop. Akif can see it with `/usage`. The counting goes on without you.

## Stop
When Akif says stop: stop the waiting command, and say that it has stopped. Then ask Akif for the numbers on the Plates tab (checked, flagged, unsure) and of the visits to the tables (measured). Don't ask Akif to mark anything Right or Wrong: those buttons show only in Test mode (Features tab), which is off. Write the numbers in `log/TEST-RESULT.md` with one line in `log/LOG.md`, and don't share: use the skill `share` only when Akif says they are done or asks for it, and never on Akif's own laptop.
