---
name: share
description: Sends the log and any fixes to Akif's main Claude through GitHub, or fetches what the main Claude changed. Use ONLY when Akif says they are done or finished, types /share, or asks for the new version. Never by itself after a step, a test or a fix. Never on Akif's own laptop.
---

`app/share.py` is the only way to send anything. Never use `git push` yourself.

## Send
1. Write the log first (`log/LOG.md`, and `log/TEST-RESULT.md` if there are results).
2. Run `python/python.exe app/share.py "docs: what changed" "why"`.
   - The first text: `feat`, `fix`, `docs`, `style`, `refactor`, `test` or `chore`, a colon, then what changed. At most 72 characters, no full stop.
   - The second text says why.
   - One subject at a time. A fix and its log line go together.
3. Good: it says "Shared". Tell Akif: "Shared. In the main chat you can say: check the Dell."

## Fetch
`python/python.exe app/share.py --get` brings in what the main Claude changed. Do this at the start of a test day. If something new came in, the program has to be closed and opened again.

## When it says STOP
| It says | What you do |
|---|---|
| A photo, key, password or network address | Take it out of the file it names. Never make the check weaker, and never send it another way |
| GitHub did not let this laptop in | Akif signs in to GitHub in the window that opens. You never type a password |
| No internet | Fine. The work is saved here and goes up the next time |
| The same files were changed on both sides | Leave the files as they are. Akif tells the main Claude: "check the Dell, there is a conflict" |
| Strangers can read this repository | Akif sets the repository to Private on GitHub first |
| Git is missing | Akif installs Git for Windows from https://git-scm.com/downloads/win |
