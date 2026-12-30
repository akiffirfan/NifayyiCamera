# Start here

What this folder does: it counts people, measures how long guests wait for their food, and checks plates, with the CCTV cameras. First you test it **without the cable**, then **with the cable**. Claude on the Dell guides you.

## 1. Get the Dell ready (once)
1. Put the Dell on its charger, on a table, lid open. If the battery bulges, stop.
2. Connect the Dell to the internet. The hotspot of your phone is best. The download is about 350 MB.
3. Install **Git for Windows**: https://git-scm.com/downloads/win. Every standard answer is fine.
4. Install **Claude Code**. Press the Windows key, type `powershell`, press Enter, then paste this line and press Enter:

   `irm https://claude.ai/install.ps1 | iex`

5. If you like, turn off the switch that lets Anthropic learn from your chats: https://claude.ai/settings/data-privacy-controls

## 2. Get this folder and start Claude in it
1. Is an older copy running? Close its black window, and close Claude there. The old folder can stay, but never open both.
2. Press the Windows key, type `powershell`, press Enter. Paste these lines one by one:

   `git clone -b main https://github.com/akiffirfan/NifayyiCamera.git C:\NifayyiCamera`

   `cd C:\NifayyiCamera`

   `claude`

   The first line opens a window to sign in to GitHub, if the repository is Private.
3. Sign in to Claude with your own Pro plan, if it asks. It also asks whether you trust this folder: say yes.
4. Type `start`. From here Claude tells you every step.

**Something new from the main Claude?** Tell the Dell's Claude: `get the new version`. You don't have to clone again.

## 3. Test without the cable
Type `/practice-test`. It uses sample videos. You need no cable and no password.

## 4. Test with the cable, at Cathay
Only when you have all of these:
- [ ] the staff know that the waiting time at the tables is measured
- [ ] the view-only login `nfybox`, and the address of the recorder with the chosen cameras (the second recorder only if a camera is on it)
- [ ] the outlet manager knows about it

Then type `/plug-in-test`. The cable goes into **socket 13** of the black TP-Link switch, only if it is empty.

**If anything in the outlet stops working: pull out your own cable. Nothing else.**

## Three things to remember
- **Never type a password in the Claude chat.** Type it on the page of the program. Refused twice? Stop and ask the person who made it.
- **The black window must stay open.** Close it, and the counting stops. Closing the lid stops it too.
- **When you say you are done, Claude shares the log.** It never does that by itself. Then tell your main Claude: `check the Dell`. The first time, GitHub asks you to sign in. The log goes into your repository `NifayyiCamera`, on the branch `dell`. As long as that repository is public, nothing is sent: set it to Private on GitHub first.

## The files you click
| File | What for |
|---|---|
| `START.bat` | The program and its page. The first start can take two minutes |
| `CHECK-CONNECTION.bat` | Does the cable work? |
| `START-ON-DELL.bat` | Speed test, 20 minutes |
| `START-CAMERA-TEST.bat` | Is the counter camera close enough to the plates? |

## When the Dell goes back
1. Type `/logout` in Claude, and close it. Delete the folder `.claude\projects` in your user folder on the Dell: Claude's chats there hold copies of the photos it looked at.
2. Press the Windows key, type `credential manager`, open **Windows Credentials**, and remove the line with `git:https://github.com`.
3. Tell your main Claude, because the folder still holds numbers, plate photos and the locked login.
