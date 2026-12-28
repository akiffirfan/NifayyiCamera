# Getting pictures out of the Dahua system, and choosing a close camera for plates

> Our software can read every camera through the recorder with one address and a login that may only watch. For plates, what matters is how much counter the camera sees and whether its lens can focus that close: a normal 4 MP camera that sees only 2 metres of counter gives a plate about 350 pixels wide, which is enough, and an adjustable (zoom) lens is the safest way to get that.

**Checked:** 23 December 2026

## In short

- **One address opens any camera.** `rtsp://<user>:<password>@<recorder>:554/cam/realmonitor?channel=1&subtype=1` gives the light copy of channel 1. `subtype=0` gives the full picture. This is in [Dahua's own HTTP API document v3.26](https://cdn.shopify.com/s/files/1/0747/5383/5293/files/HTTP_API_3.26.pdf) [1] and on the [recorder's Port screen](https://static.nadzor.ua/uploads/products/18310/10305/Dahua%20Network%20Video%20Recorder_User's_Manual_V2.3.0-Eng.pdf) [2].
- **Long fixed lenses cannot focus close to a counter.** A 6 mm lens is sharp only from [3.0 m](https://www.dahuatech.com/sa/products/All-Products/Discontinued-Products/Network-Cameras/IPC-HDW5442TM-ASE=S3) [13] or [3.8 m](https://cdn.shopify.com/s/files/1/0273/7297/8236/files/Dahua_IPC-HFW5442T-AS-LED_Security_Camera_Datasheet.pdf) [14], depending on the camera. An 8 mm lens needs about 4.9 m (snippet only). The 2.7 to 13.5 mm zoom lens is listed from [0.8 m](https://www.dahuatech.com/products/network-products/network-cameras/wizsense-2-series/ir/ipc-hdbw2441r-zs) [7].
- **8 MP does not fix this by itself.** The 8 MP version with a 3.6 mm fixed lens needs [1.9 m](https://www.dahuatech.com/products/network-products/network-cameras/wizsense-2-series/ir/ipc-hdw2841t-s) [11], against 1.2 to 1.6 m for 4 MP models.
- **Five wrong passwords lock the login for 30 minutes** in the recorder manual's default screen [2]. Our program must stop after two failed logins, not keep trying.
- **The recorder will not count walk-ins for us.** The NVR4108HS-4KS3 can only tell human movement from other movement, on [4 channels](https://www.dahuatech.com/products/network-products/network-recorders/lite-series/nvr4-4ks3-series/nvr4108hs-4ks3) [3]. People counting needs a camera that has it.
- **Never open these devices to the internet.** Two Dahua holes from 2021 were still being used in June and July 2026, in an operation that took over [more than 14,530 devices](https://hunt.io/blog/operation-cameraswarm-dahua-cameras-compromised) [21] (one research company's count, not confirmed by others).
- **Local prices found:** a fixed 4 MP PoE dome is [RM245](https://www.lazada.com.my/products/dahua-ipc-hdw1431s1-s4-network-poe-4mp-fixed-h265-ir-full-hd-dome-indoor-ip-camera-i1967368705.html) [25]. A Dahua 5 MP zoom dome is [RM980](https://www.lazada.com.my/products/dahua-5mp-hdbw2541r-zs-ir-vari-focal-dome-wizsense-network-camera-i2172401797.html) [27]. The plan's RM300 to RM550 fitted fits a fixed lens, not a zoom lens bought locally.

## What this means for our project

**Do:**
- Read everything through the recorder, never straight from the cameras. One login, one address, and the cameras' own limits are not touched.
- Find out the camera model first. It costs nothing and decides the rest (next section).
- Before buying anything, save one full-size picture of the serving counter with a plate on it, and measure the plate in pixels.
- If a camera is bought, choose it after measuring the distance from the camera to the plates. Buy a zoom lens if that distance is not certain.
- Test the watch-only login with the two commands below on install day.

**Do not:**
- Do not buy a fixed 6 mm or 8 mm camera to hang 1 to 2.5 m above a counter. It will be blurred.
- Do not change any setting while looking. "Modify", "Apply", "Initialize" and "Edit IP" are never pressed during a check.
- Do not type an address containing `action=setConfig` into a browser. On Dahua devices, simply opening such an address changes the setting [1].
- Do not plan the walk-in count around the recorder's built-in functions.

**Decide later:**
- Fixed or zoom, 4 MP or 8 MP: the measured distance and the free picture decide it.
- Extra light over the counter: only if the free picture is grainy or blurred at lunch.

## First: which camera is it? (look only, change nothing)

**Best answer: one photo of one recorder screen.** On the recorder's own monitor open **Main Menu > CAMERA > Camera List > Firmware**. The manual says this page shows the IP address, manufacturer, **type** (the model) and software version of every connected camera [2]. Photograph the whole list and leave with the right mouse button. Do not press Update.

If the type column is empty or only says "IPC", photograph the sticker on the camera over the serving counter. If the menu needs the main password and nobody has it, the sticker is the only way.

Three more photos are worth taking on the same visit:

| Photo of this screen | What it tells us |
|---|---|
| Main Menu > MAINTAIN > System Info > BPS | Real picture size and data rate of each channel |
| Main Menu > CAMERA > Encode > Audio/Video, main and sub stream | H.264 or H.265, picture size, pictures per second, Smart Codec on or off. Press Back, not Apply |
| Main Menu > NETWORK > TCP/IP | The recorder's address, and whether its two sockets work as one ("Fault Tolerance" or "Load Balance") or separately ("Single NIC") |

**How to read the model name.** These are the patterns in the Dahua names we checked. Confirm the exact model on Dahua's site before relying on them.

| In the name | Meaning | Example |
|---|---|---|
| `-ZS`, `-ZE`, `-Z` at the end | Motor zoom lens, adjustable from the menu | IPC-HDW2441T-**ZS** |
| `-27135` | Zoom lens, 2.7 to 13.5 mm | IPC-HDW2441T-ZS-27135 |
| `-0280B`, `-0360B`, `-0600B` | Fixed lens of 2.8, 3.6 or 6 mm | IPC-HFW2441S-S-0280B |
| No Z at all | Almost always a fixed lens | IPC-HFW1431S1 |
| First digit after HFW, HDW, HDBW | 1 = entry, 2 = has tripwire, 5 = has counting on many models | HFW**1**431S1 |

**What to do for each answer:**

| If it is | Then |
|---|---|
| **Zoom lens** (Z in the name) | Good news, probably no purchase. Someone allowed to do it zooms in until about 2 m of counter fills the picture and refocuses. This is a real setting change: agree it with whoever is responsible first, because the camera then no longer films the area around the counter, and security recording changes too |
| **Fixed 2.8 mm** | A plate passes 200 pixels only within about 1.8 m. Farther away, a new or moved camera is needed |
| **Fixed 3.6 mm** | 200 pixels within about 2.5 m. Worth testing with the free picture first |
| **Fixed, and aimed at the whole kitchen** | Leave it alone. Add a second camera for plates instead |
| **Older or analogue camera, or below 4 MP** | Too few pixels for plates. Use it for people only |

## How wide a plate looks

**Formula:**

```
plate_px = plate_m x f_mm x picture_px / (sensor_mm x distance_m)

example, 2.8 mm lens at 2 m:
0.26 x 2.8 x 2688 / (5.376 x 2) = 182 pixels
```

`sensor_mm` is the width of the light-sensitive chip. 5.376 mm is 2688 dots of 0.002 mm, a normal value for a 1/2.7 inch 4 MP chip (assumption, Dahua does not print it). `distance_m` runs from the lens to the plate, not from the ceiling to the floor.

Dahua also prints an "Identify" distance, the distance at which 1 metre covers 250 pixels. That gives an easier formula which needs no chip size:

```
plate_px = 0.26 x 250 x identify_distance_m / distance_m
```

**Proof against Dahua's published figures.** The 4 MP zoom camera, fully zoomed in, has a published view of [29 degrees and an Identify distance of 21.0 m](https://www.dahuatech.com/products/network-products/network-cameras/wizsense-2-series/ir/ipc-hdw2441t-zs) [8].
- From the angle: at 2 m it sees 2 x 2 x tan(14.5°) = 1.03 m, so a plate is 0.26 / 1.03 x 2688 = **676 pixels**.
- From the Identify distance: 0.26 x 250 x 21.0 / 2 = **682 pixels**. The two agree within 1%.
- For the [2.8 mm lens](https://www.dahuatech.com/id/products/network-products/network-cameras/Lite-Series/4-MP/IPC-HFW1431S1-A-S4=S4) [5] the chip formula and the Identify distance (5.6 m) both give 182 pixels at 2 m.
- Warning: wide lenses squeeze the edges of the picture. The published 104 degrees gives only 137 pixels on average at 2 m. So 182 is for the **middle**, and a plate near the edge is smaller.

**Table: width of a 26 cm plate in pixels, in the middle of the full picture.** A star (*) means closer than the lens can focus according to Dahua, so blurred.

| Camera and lens | Focus starts at | 1.0 m | 1.5 m | 2.0 m | 3.0 m | 4.0 m | Source of the figures |
|---|---|---|---|---|---|---|---|
| 4 MP, 2.8 mm fixed | 0.7 m | 364 | 243 | 182 | 121 | 91 | [5] |
| 4 MP, 3.6 mm fixed | 1.2 m | 494* | 329 | 247 | 165 | 124 | [5] |
| 4 MP, 6 mm fixed (5 series) | 3.0 m | 630* | 420* | 315* | 210 | 158 | [13] |
| 4 MP, 8 mm fixed | 4.9 m (snippet only) | 1040* | 693* | 520* | 347* | 260* | formula |
| 4 MP zoom, widest (2.7 mm) | 0.8 m | 416 | 277 | 208 | 139 | 104 | [8] |
| 4 MP zoom, closest (13.5 mm) | 0.8 m | 1365 | 910 | 682 | 455 | 341 | [8] |
| 8 MP, 2.8 mm fixed | 1.3 m | 572* | 381 | 286 | 191 | 143 | [11] |
| 8 MP, 3.6 mm fixed | 1.9 m | 696* | 464* | 348 | 232 | 174 | [11] |
| 8 MP, 6 mm fixed | not found | 1076 | 717 | 538 | 359 | 269 | formula, 5.568 mm chip assumed |
| 8 MP, 8 mm fixed | not found | 1434 | 956 | 717 | 478 | 359 | formula, 5.568 mm chip assumed |
| 8 MP zoom, widest | 0.8 m | 552 | 368 | 276 | 184 | 138 | [12] |
| 8 MP zoom, closest | 0.8 m | 1820 | 1213 | 910 | 607 | 455 | [12] |

In the light copy (704 pixels wide), divide the 4 MP numbers by 3.8. A 247 pixel plate becomes 65 pixels. **Plate photos must always come from the full picture.**

**The simplest rule needs no lens at all.** If the picture is filled by a counter of width W metres, `plate_px = 0.26 x picture_px / W`:

| Counter seen | 1.0 m | 1.5 m | 2.0 m | 2.4 m | 3.0 m |
|---|---|---|---|---|---|
| 4 MP | 699 | 466 | 349 | 291 | 233 |
| 8 MP | 998 | 666 | 499 | 416 | 333 |

So 4 MP is enough for a 1.5 to 2 m counter, and 8 MP is a bonus. The 200 pixel mark is where Claude's documents warn of mistakes; see [06-claude-photo-checks.md](06-claude-photo-checks.md).

**Focus distance varies by model, not only by lens length.** Published minimum distances:

| Lens | 4 MP entry | 4 MP WizSense 2 | 4 MP 5 series | 8 MP WizSense 2 |
|---|---|---|---|---|
| 2.8 mm | 0.7 m [5], 0.8 m [6] | 0.9 m [9] | 1.3 m [13] | 1.3 m [11] |
| 3.6 mm | 1.2 m [5], 1.4 m [6] | 1.6 m [9] | 1.5 m [13], 1.9 m [14] | 1.9 m [11] |
| 6 mm | 2.6 m (snippet only) | not offered on the page | 3.0 m [13], 3.8 m [14] | not found |
| 8 mm | 4.9 m, older Lite model (snippet only) | not offered on the page | not found | not found |
| 2.7 to 13.5 mm zoom | | 0.8 m [7] [8] | | 0.8 m [12] |

Dahua gives one focus figure for the whole zoom range. Zoom lenses often need more distance when zoomed in, so 0.8 m may be true only at the wide end (not verified). At 1.5 to 2 m we need only a middle zoom, but ask the seller to allow a return if it cannot focus there.

### Which lens and height for a 1.5 to 2 m counter

| Lens to plates | Lens needed to see 2 m | Practical choice |
|---|---|---|
| 1.0 m | 2.7 mm | 2.8 mm fixed; plates at the edges look stretched |
| 1.2 to 1.5 m | 3.2 to 4.0 mm | 2.8 mm fixed at 1.2 m sees about 2.3 m, plate about 300 pixels; or zoom |
| 1.6 to 2.0 m | 4.3 to 5.4 mm | 3.6 mm fixed from its focus limit, plate 247 to 309 pixels; zoom is better |
| 2.0 to 3.0 m | 5.4 to 8.1 mm | Zoom. Second choice: 8 MP with a 3.6 mm fixed lens, which gives 348 pixels at 2 m and 232 at 3 m but also films a lot around the counter |

Hang it above the counter and slightly to the customer side, looking down steeply, about 50 to 70 degrees below level (our estimate). Straight down hides the height of food. A flat angle turns plates into thin ovals and lets one plate hide another. Keep it out of the steam and out of reach of raised hands.

## For the builder: video

| Need | Address |
|---|---|
| Light copy, channel n, through the recorder | `rtsp://U:P@REC:554/cam/realmonitor?channel=n&subtype=1` |
| Full picture | same with `subtype=0` |
| Second light copy | `subtype=2`, only if the device has it |
| Straight from a camera | camera address and **camera** login, `channel=1` |

- `channel` starts at 1 [1]. It is the recorder's channel number, not the socket number [15]. Special characters in the password must be percent-encoded (`@` becomes `%40`).
- Use TCP. Dahua supports both TCP and UDP [1], and lost UDP packets show as grey smears.
- Login is digest: the first request is answered with 401 and a random value, the second carries a calculated answer [1]. So one 401 is normal. Two in a row means a wrong login.
- Light copy size on the cameras we checked: 704 x 576 at up to 25 pictures a second [5] [7]. Full picture: 2688 x 1520 at up to 20, or 2560 x 1440 at up to 25.

**Settings to ask for** (the CCTV man or the project owner changes these, not us, and we write down the old values first):

| Setting | Light copy | Full picture | Why |
|---|---|---|---|
| Compression | H.264 | H.264 or H.265 | The box decodes both. H.264 has fewer playback problems in [open-source reports](https://raw.githubusercontent.com/rroller/dahua/main/README.md) [16] |
| Coding strategy | General | General on the plate camera | The manual says Smart Codec reduces data for "non-important" video [2] |
| Pictures per second | 5 to 10 | leave | We check at most 5 a second |
| I-frame interval | 1 to 2 seconds of video | 1 to 2 seconds | A full picture arrives only at an I-frame, so a grab may wait that long |
| Data rate | 512 to 1024 kbit/s | leave | Recorder output budget |

Lowering the full picture also lowers the security recording, so leave that stream alone unless its owner agrees.

**How much can the recorder give?** The [NVR4108HS-4KS3](https://www.dahuatech.com/products/network-products/network-recorders/lite-series/nvr4-4ks3-series/nvr4108hs-4ks3) takes in 80 Mbps and sends out 60 Mbps through one 100 Mbps socket [3]. The [NVR4216-4KS3](https://www.dahuatech.com/products/network-products/network-recorders/lite-series/nvr4-series/nvr4216-4ks3) sends 80 Mbps, or 60 Mbps with its AI on [4]. The manual says at most 128 connections [2], but data rate runs out first. Estimate:

```
8 light copies x 1 Mbps          =  8 Mbps
1 full picture always open       =  4 to 8 Mbps
2 phones watching in the app     =  2 to 12 Mbps
total                            = 14 to 28 of 60 Mbps  -> fits
```

This is arithmetic, not a test. The open-source Dahua project warns that recorders cap how many RTSP streams they serve, "often quite low" [16], and Dahua publishes no number. Open streams one at a time on day one and watch for drops. Asking cameras directly is worse: entry models allow [6 users and 36 Mbps in total](https://www.dahuatech.com/id/products/network-products/network-cameras/Lite-Series/4-MP/IPC-HFW1431S1-A-S4=S4) [5], and the recorder is already one of them.

## For the builder: photos

```
GET http://REC/cgi-bin/snapshot.cgi?channel=1&type=0
```

- Returns one JPEG. `type=0` takes it from the camera, `type=1` re-encodes the live video [1].
- **Channel numbers are a trap.** Dahua's document says they start at 1 [1]. The open-source project says recorder channels are one lower than shown, and offers a switch because firmware differs [16]. Fetch 0, 1 and 2 once, compare with the live picture, and save the result.
- **Size is a trap.** The recorder's snapshot size is tied to the main or sub stream setting of that channel (Main Menu > CAMERA > Encode > Snapshot) [2]. Forum users got only a small picture (snippet only). Check that the JPEG is at least 2560 wide.
- **Rights are unknown.** No source says whether a watch-only user may call it. Speed is also unpublished. Measure both.

**If the snapshot fails or is small, take one frame from the full stream.** Watching live is exactly what the login allows, so this should always work:

```
ffmpeg -rtsp_transport tcp -i "rtsp://U:P@REC:554/cam/realmonitor?channel=3&subtype=0" \
       -frames:v 1 -q:v 2 plate.jpg
```

Opening a stream takes time, so for the serving counter keep the full stream open and decode only I-frames (`-skip_frame nokey` before `-i`). That gives a fresh sharp picture every 1 to 2 seconds for little work.

```
photo(ch):
    jpg = snapshot_cgi(ch, timeout=3s)
    if jpg ok and jpg.width >= 2560: return jpg
    remember "cgi not usable on this recorder"
    return latest_keyframe(ch)          # from the open full stream
```

## For the builder: login and rights

The recorder's "Add user" window has three tabs: **System, Search, Live** [2].

| Tab | For our login |
|---|---|
| System: ACCOUNT, SYSTEM, SYSTEM INFO, MANUAL CONTROL, STORAGE, EVENT, NETWORK, CAMERA, SECURITY, BACKUP, MAINTENANCE | **All off.** The Add window can open with "admin" as the group and every box ticked. Change the group first |
| Search (playback) | **All off** |
| Live | **On**, for every channel we read |

- A user can only have rights its group has [2]. The clean way is a new group with only Live, then the user in that group.
- "Period" limits the hours. Leave it at all day.
- ONVIF users are a separate list with their own passwords [2] [16]. We do not need ONVIF.
- Lockout: 5 attempts, 30 minutes in the manual's screen [2]. The manual says the account and the source address are both locked, so one bad password in our settings stops all cameras. Another recorder was reported at 5 failures and 300 seconds [16].

```
on 401 after a digest answer:
    failures += 1
    if failures >= 2: stop ALL logins for 35 min, send "CCTV login refused"
```

**Two-minute test on install day** (reads only):

```
curl.exe --digest -u USER -o a.jpg "http://REC/cgi-bin/snapshot.cgi?channel=1"
curl.exe --digest -u USER "http://REC/cgi-bin/magicBox.cgi?action=getSoftwareVersion"
```

Curl asks for the password, so it is not saved in the command history. If the first saves a picture, snapshots work with watch-only rights. If the second is refused, that is fine and even good: read the version from the screen. If everything gives 401 with a correct password, see "What goes wrong".

## Built-in AI: what we can get for free

| Device | People functions on its Dahua page | Use for us |
|---|---|---|
| IPC-HFW1431S1 type (entry) [5] [6] | Motion detection only, no human filter listed | None by itself |
| NVR4108HS-4KS3 [3], NVR4216-4KS3 [4] | SMD Plus (motion filtered to humans and vehicles) on 4 channels, done by the recorder. Counting and heat map only "by camera" | Wake-up signal |
| WizSense 2: HDW2441T, HDBW2441R, HDW2841T [7] [8] [12] | Tripwire and intrusion with human filter. No counting listed | Second opinion at the door |
| WizSense 3: HDW3441T-ZS-S2 (discontinued) [10] | Same. No counting listed | Same |
| 5 series: HDW5442TM-ASE-S3 (discontinued) [13] | Tripwire counting, people in area, queue number and queue time alarms | Real counting, if such a camera already hangs there |

**How accurate?** Dahua says ["up to 99%"](https://www.dahuatech.com/products/key-technologies/992/312) [23] without height, light or crowd conditions (vendor claim). We found no independent test of the single-lens models.

**Could it replace our walk-in count?** No, not with the equipment we know of. A tripwire sends one signal per crossing. It does not remove staff, and people walking side by side can merge (our reasoning, no measured figure found). Use it as a check against our own count; see [03-walk-ins-and-queue.md](03-walk-ins-and-queue.md).

**Reading events** (one connection that stays open) [1]:

```
GET http://REC/cgi-bin/eventManager.cgi?action=attach&codes=[SmartMotionHuman,CrossLineDetection,VideoLoss,VideoBlind]&heartbeat=5

--myboundary
Code=SmartMotionHuman;action=Start;index=0
```

`index` starts at 0 here, so add 1 for the RTSP channel. No line, not even `Heartbeat`, for 15 seconds means reconnect. With curl add `-g`, because of the brackets. Whether watch-only rights are enough is not documented. `VideoLoss` and `VideoBlind` are the most useful codes for us: they show a dead or covered camera for free.

**Reading people counts**, only on a camera that counts [1]:

```
now:      /cgi-bin/videoStatServer.cgi?action=getSummary&channel=1
          -> summary.EnteredSubtotal.Today, summary.ExitedSubtotal.Today
history:  action=startFind&channel=1&condition.StartTime=...&condition.EndTime=...
              &condition.Granularity=Hour&condition.RuleType=NumberStat   -> token
          action=doFind&channel=1&token=T&beginNumber=0&count=20
          action=stopFind&channel=1&token=T
```

Never call `action=clearSectionStat`: it resets a counter.

## Network and clock

- **Cameras on the recorder's own PoE sockets** get addresses from 10.1.1.1 upward, a small private network behind the recorder [2]. The box cannot reach them, and need not: the recorder hands out their video.
- **Two network sockets.** In "Fault Tolerance" or "Load Balance" both share one address. In "Single NIC" each works alone [2], so the rack may hold two networks. The box must be in the one with the address on the TCP/IP screen.
- **Find and test in two minutes:** read the address from the TCP/IP screen. On the laptop run `ping <address>`, then `Test-NetConnection <address> -Port 554` in PowerShell. Then open the RTSP address in VLC (Media > Open Network Stream). Dahua's free ConfigTool also lists devices, but it has Modify and Initialize buttons: look only.
- **Clock.** The recorder can be the clock for everything: it takes internet time (NTP, port 123), "NTP Server" offers it to other devices, and "CAM Time Sync" passes it to the cameras [2]. For Malaysia the time zone is GMT+8 and daylight saving is off. Ask the CCTV man to check these.
- In software, stamp every event with the **box's** clock on arrival and use the time printed in the picture only for people. Once a day compare with `/cgi-bin/global.cgi?action=getCurrentTime` (rights untested) and warn above 5 seconds.

## Security

| Holes | What an attacker can do | Which devices | Safe when |
|---|---|---|---|
| CVE-2021-33044, CVE-2021-33045 (9.8 of 10) | Log in without a password. On the US list of holes in real use since [21 August 2024](https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json) [22] | Many cameras; NVR4XXX on Singapore's list (snippet only) | Fixed firmware, available since October 2021 [21] |
| CVE-2024-39944 to 39950 (up to [9.8](https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=CVE-2024-39950)) [20] | Crash the recorder, or start its first-time set-up | [NVR4XXX](https://jvn.jp/en/vu/JVNVU99607268) [20] | Built on or after 2 Feb 2024 |
| CVE-2025-31700, CVE-2025-31701 (8.1) | Crash, or run own code | [IPC-1XXX, IPC-2XXX and others](https://www.dahuatech.com/about-dahua/trust-center/dahua-psirt/security-advisory-%E2%80%93vulnerabilities-found-in-some-dahua-embedded-products) [17] | Built after 16 Apr 2025 |
| CVE-2025-31702 (6.8) | A **normal user** reads admin files and becomes admin | [IPC-1XXX, IPC-2XXX and others](https://www.dahuatech.com/about-dahua/trust-center/dahua-psirt/security-advisory-%E2%80%93vulnerability-found-in-some-dahua-products) [18]; recorders not listed | Built on or after 1 Jul 2025 |
| CVE-2026-29116 (8.7), CVE-2026-29115 (6.9) | Reboot the device from the network, the first without login | [Some IPC, NVR, XVR](https://www.dahuatech.com/about-dahua/trust-center/dahua-psirt/dhcc-sa-202606-001:-security-advisory-%E2%80%93-vulnerabilities-found-in-some-dahua-products) [19] | Built on or after 26 Mar 2026 |

CVE-2025-31702 is one more reason to create our watch-only login on the **recorder** and not on each camera.

**Check the firmware:** Main Menu > MAINTAIN > System Info > Version for the recorder, and the Firmware page above for the cameras. The build date decides. An update is a job for the CCTV man, never during opening hours, with the settings saved first.

**Simple rules:**
1. No port forwarding on the router for 37777, 80, 443 or 554, and UPnP off. The 2026 attackers searched for port 37777 and tried common passwords [21].
2. Look once at Account > User. An unknown user such as `p2pwn` means the device was taken over [21]. Do not only delete it: tell the project owner.
3. Phone viewing (DMSS) uses P2P, which the same attackers abused through serial numbers [21]. So never post a photo of a device sticker where strangers see it: it shows the serial number.
4. A different long password for our login, kept in Windows' protected storage, never in code or chat.
5. Customers' Wi-Fi must not reach the recorder.

## Settings for sharp food photos

These are starting values, from the way cameras work, to be tested on the real counter.

- **Flicker:** Malaysia has 50 Hz power, so lamps can pulse 100 times a second. Set anti-flicker to 50 Hz (`AntiFlicker=1` in Dahua's settings [1]) and use shutter times of 1/100 or 1/50 s.
- **Movement:** at 1/100 s a plate sliding at 0.5 m/s moves 5 mm, about 7 pixels in a 2 m wide 4 MP picture. That is visible blur. Waiting until the plate is still, as in [10-our-own-tests.md](10-our-own-tests.md), solves it better than a faster shutter.
- **WDR** (wide dynamic range, which evens out very bright and dark areas) usually merges two pictures taken after each other. Moving things can then show [ghosts, and LED light can flicker in the bright parts](https://whitepapers.axis.com/wide-dynamic-range) [24]. Start with WDR off. Turn it on, at a low value, only if a window or heat lamp whitens the plate.
- **Colour:** fix the white balance instead of automatic, and force colour mode. Otherwise the camera may turn black and white in dim light, and infrared light makes food look grey. Take the official comparison photos under the same light with the same camera.
- **Light:** aim for about 500 lux on the counter with neutral lamps of 4000 K and CRI 90 or higher (estimate, a normal target for work surfaces). A free phone light meter is good enough to compare.
- **Grease:** wipe the front glass every week with a soft cloth. A dome cover can also reflect infrared light and shows every greasy film. A turret has a small flat window that is easier to clean, so prefer a turret if nobody can knock against it. Save one picture of the empty counter each week: falling sharpness is a cleaning reminder.

## Items and prices

Checked 23 December 2026. "Page read" means the price stood in the page. Lazada prices change with vouchers: one camera showed RM550 in a search result and RM715 on its page the same day.

| Item | Price | When it is really needed | Fit |
|---|---|---|---|
| [Dahua IPC-HDW1431S1-S4](https://www.lazada.com.my/products/dahua-ipc-hdw1431s1-s4-network-poe-4mp-fixed-h265-ir-full-hd-dome-indoor-ip-camera-i1967368705.html) 4 MP fixed, PoE | **RM245** (page read) | Close camera if it can hang 1.2 to 1.5 m from the plates. Ask for 2.8 mm and its focus distance | Yes, cheapest |
| [Dahua IPC-HDW1431T1-S4](https://www.lazada.com.my/products/dahua-ipc-hdw1431t1-s4-network-4mp-fixed-28mm-36mm-lens-h265-true-wdr-ir-full-hd-dome-ip-network-camera-cctv-i3812588887.html) 4 MP fixed, 2.8 or 3.6 mm | **RM381** (page read) | Same, with a choice of lens | Yes |
| [Dahua HDBW2541R-ZS](https://www.lazada.com.my/products/dahua-5mp-hdbw2541r-zs-ir-vari-focal-dome-wizsense-network-camera-i2172401797.html) 5 MP zoom dome | **RM980** (page read) | Distance 1.5 to 3 m, or not certain. The page says "2541-S2 series"; ask for the focus distance | Maybe |
| [Hikvision DS-2CD2743G2-LIZS2U](https://store.aacgroup.com.my/product_info/Network-Pro-Series-Camera-with-AcuSense/DS-2CD2743G2-LIZS2U-Hikvision-4MP-AcuSense-Smart-Hybrid-Light-Motorized-Varifocal-Dome-Network-Camera) 4 MP zoom dome, 2.8 to 12 mm | **RM1,034** list price (page read); 8 MP version RM1,193 | Second source. Would join a Dahua recorder by ONVIF, so more set-up | Maybe |
| Hikvision DS-2CD2H43G2-LIZS2U 4 MP zoom turret | RM797 (snippet only, page now gone) | Same | Ask |
| Dahua IPC-HDW2441T-ZS or IPC-HDBW2441R-ZS, 4 MP zoom | No Malaysian price found. About RM564 plus RM127 shipping from China (snippet only) | **Best technical match** (0.8 m focus, PoE, 7.6 W at most). Ask the CCTV man for a quote | Yes, if quoted locally |
| [PoE injector TP-Link TL-POE150S](https://my.rs-online.com/web/p/poe-injectors/2753548) (15.4 W) | RM141.39 (snippet only) | Only if the new camera goes to a switch without PoE. The rack's switch shows none. Not needed if the recorder has a free PoE socket | Maybe |
| [USB to network adapter TP-Link UE306](https://www.harveynorman.com.my/computing/computer-accessories-and-peripherals/chargers-cable-connectors-and-adapters/tp-link-usb-3.0-to-gigabit-ethernet-network-adapter-white-ue306.html) | RM54 (snippet only) | Only if recorder and internet turn out to be on two separate networks | Buy after the test |
| Junction box Dahua PFA137 | No local price; about US$9 abroad (snippet only) | Hides the plug, gives a firm base | With the camera |
| LED batten, [30 cm](https://my.rs-online.com/web/p/batten-lights/2889837) or [90 cm](https://my.rs-online.com/web/p/batten-lights/2889834) | RM98 or RM153 (snippet only, CRI not stated) | Only if the test picture is dark. An electrician fits it | Decide later |
| Cat6 cable | Not priced | Solid copper, not "CCA", and no more than 100 m | With the camera |

**Installer cost.** No Malaysian price per wired network camera was found. The nearest figures are [RM80 to RM150 per Wi-Fi camera, and RM400 to RM1,000 for labour when the customer brings the equipment](https://malaysia4u.com/cctv-guide) (mid-2026 guide) [26]. Ask for a quote with camera, cable, trunking and labour as separate lines. A sensible guess for one extra camera with a cable run is RM150 to RM400 (estimate, not verified).

**The recorder needs a free channel** for a new camera. An 8-channel recorder that is full cannot take a ninth. The Camera List photo answers this too.

## If the existing camera has a fixed lens

| Option | Cost | Risk |
|---|---|---|
| Turn it so the counter is in the middle | Nearly nothing | A few percent gain only. Another area is no longer filmed |
| Move it closer | Labour, maybe cable | Biggest gain for the money: half the distance doubles the plate. Mind the focus limit, steam and the lost security view |
| Swap the lens inside | Cheap part | Not advised. The factory focus and water seal are lost, probably the warranty too, and a 6 mm lens still has to be focused by hand |
| Digital zoom on the recorder | Free | Useless: it enlarges the same pixels |
| Add a second camera for plates | RM245 to RM1,034 plus fitting | Cleanest. Needs a free channel, power and a cable |

## Repos, papers and products worth knowing

| Name | What it gives us | Licence | Last update | Fit for us |
|---|---|---|---|---|
| [rroller/dahua](https://github.com/rroller/dahua) (Python, 596 stars) | Home Assistant add-on. Best list of event codes and firmware quirks, and working event-reading code | MIT | 3.4.0, 20 Dec 2026 | **Yes, to read and copy ideas from.** We do not need Home Assistant |
| [tchellomello/python-amcrest](https://github.com/tchellomello/python-amcrest) (Python, 231 stars) | Ready-made library for the same HTTP API (Amcrest is rebadged Dahua) | **GPL-2.0**, careful if our software is ever handed to others | 1.9.9, 14 Jul 2025 | Maybe. Our needs are about 100 lines with `requests` and digest login |
| [AlexxIT/go2rtc](https://github.com/AlexxIT/go2rtc) (Go, 14,994 stars) | Reads one RTSP stream and shares it, so the recorder sends it once | MIT | 1.11.0, 16 Dec 2026 | Maybe, if several programs need the same camera. See [02-software-for-the-box.md](02-software-for-the-box.md) |
| [mcw0/DahuaConsole](https://github.com/mcw0/DahuaConsole) (Python, 332 stars) | Research tool for Dahua's private protocol | MIT | Nov 2026 | No. It reaches into debug functions |
| Repos that use the login holes | Break-in tools | varies | | **Never run them** |

## What goes wrong in real life

- **Everything stops for 30 minutes.** A changed or mistyped password triggers the lockout. Home Assistant users lost all cameras for about half an hour this way [16]. The two-failures rule prevents it.
- **"Exceeded maximum number of connections".** Some devices then need a restart, not patience [16]. Close streams properly and never open a new connection per photo.
- **Right password, still refused.** Reported fixes are in the recorder's security menu: the CGI service off, HTTPS only (then use port 443), or MD5 switched off in the login settings [16]. These are changes for the CCTV man.
- **Wrong camera in the picture.** Channels were renumbered or start at 0. Our program should compare each camera with a saved picture every day.
- **A picture but no video.** Often H.265 in a program that cannot play it [16].
- **Tiny photos.** The snapshot follows the light copy. Check the width of every photo.
- **Blurred close camera.** The lens cannot focus that near, and no setting repairs that on a fixed lens.
- **A device reboots by itself.** It may be CVE-2026-29116 or a [similar one](https://seclists.org/fulldisclosure/2026/Aug/120) [28], or just heat. Note the times.

## Not verified and open questions

1. Camera and recorder models at the test outlet. Everything about lenses waits for this.
2. Whether a watch-only user may use the snapshot, event and time addresses.
3. How many RTSP streams the recorder really serves, and how fast snapshots are.
4. The focus distance of the zoom lens when zoomed in, and of the exact cameras on sale in Malaysia.
5. The 8 mm (4.9 m) and one 6 mm (2.6 m) figure come from search extracts; those pages could not be opened. The two 6 mm figures of 3.0 and 3.8 m were read on the page and in the datasheet.
6. The chip widths in the formula are assumed. The rows with a source number use Dahua's Identify distance instead.
7. The recorder manual is V2.3.0 from August 2022 and the API document is from February 2023, both from resellers' sites. Newer menus may look different.
8. No Malaysian price for the best-matching Dahua zoom models, for the junction box, or for an installer per wired camera.
9. The exact models affected by each hole are in separate Dahua lists that could not be opened.

## Sources

1. Dahua HTTP API v3.26, 28 Feb 2023: https://cdn.shopify.com/s/files/1/0747/5383/5293/files/HTTP_API_3.26.pdf (3.4 login, 3.5 RTSP, 4.4.2 snapshot, 4.5.4 encode, 4.9 events, 5.2 exposure, 9.3 counting)
2. Dahua NVR User's Manual V2.3.0, August 2022: https://static.nadzor.ua/uploads/products/18310/10305/Dahua%20Network%20Video%20Recorder_User's_Manual_V2.3.0-Eng.pdf (figures 5-183 ports, 5-225 and 5-227 rights, 5-245 lockout; 5.7.10.2 camera firmware list)
3. NVR4108HS-4KS3: https://www.dahuatech.com/products/network-products/network-recorders/lite-series/nvr4-4ks3-series/nvr4108hs-4ks3
4. NVR4216-4KS3: https://www.dahuatech.com/products/network-products/network-recorders/lite-series/nvr4-series/nvr4216-4ks3
5. IPC-HFW1431S1-A-S4: https://www.dahuatech.com/id/products/network-products/network-cameras/Lite-Series/4-MP/IPC-HFW1431S1-A-S4=S4
6. IPC-HFW1431S1P-S4: https://www.dahuatech.com/in/products/Dedicated-Products/Project-Exclusive/Network-Cameras/IPC-HFW1431S1P-S4
7. IPC-HDBW2441R-ZS: https://www.dahuatech.com/products/network-products/network-cameras/wizsense-2-series/ir/ipc-hdbw2441r-zs
8. IPC-HDW2441T-ZS: https://www.dahuatech.com/products/network-products/network-cameras/wizsense-2-series/ir/ipc-hdw2441t-zs
9. IPC-HDW2441T-S: https://www.dahuatech.com/products/network-products/network-cameras/wizsense-2-series/ir/ipc-hdw2441t-s (same figures in the IPC-HFW2441S-S-0280B datasheet: https://www.tssgroup.cz/buxus/docs/datasheety/Dahua%20IPC-HFW2441S-S-0280B%20en%20datasheet.pdf)
10. IPC-HDW3441T-ZS-S2, discontinued: https://www.dahuatech.com/products/discontinued-products/network-cameras/ipc-hdw3441t-zs-s2=s2
11. IPC-HDW2841T-S, 8 MP fixed: https://www.dahuatech.com/products/network-products/network-cameras/wizsense-2-series/ir/ipc-hdw2841t-s
12. IPC-HDW2841T-ZS, 8 MP zoom: https://www.dahuatech.com/products/network-products/network-cameras/wizsense-2-series/ir/ipc-hdw2841t-zs
13. IPC-HDW5442TM-ASE-S3, discontinued: https://www.dahuatech.com/sa/products/All-Products/Discontinued-Products/Network-Cameras/IPC-HDW5442TM-ASE=S3
14. IPC-HFW5442T-AS-LED datasheet: https://cdn.shopify.com/s/files/1/0273/7297/8236/files/Dahua_IPC-HFW5442T-AS-LED_Security_Camera_Datasheet.pdf
15. RTSP channel guide: https://www.smartrtsp.com/guides/dahua-nvr-rtsp-channel-subtype
16. rroller/dahua README: https://raw.githubusercontent.com/rroller/dahua/main/README.md
17. Dahua DHCC-SA-202507-001: https://www.dahuatech.com/about-dahua/trust-center/dahua-psirt/security-advisory-%E2%80%93vulnerabilities-found-in-some-dahua-embedded-products
18. Dahua DHCC-SA-202510-001: https://www.dahuatech.com/about-dahua/trust-center/dahua-psirt/security-advisory-%E2%80%93vulnerability-found-in-some-dahua-products
19. Dahua DHCC-SA-202606-001: https://www.dahuatech.com/about-dahua/trust-center/dahua-psirt/dhcc-sa-202606-001:-security-advisory-%E2%80%93-vulnerabilities-found-in-some-dahua-products
20. JVN on the 2024 holes: https://jvn.jp/en/vu/JVNVU99607268 ; scores from NVD: https://services.nvd.nist.gov/rest/json/cves/2.0?cveId=CVE-2024-39950
21. Hunt.io, 18 Aug 2026: https://hunt.io/blog/operation-cameraswarm-dahua-cameras-compromised
22. CISA list of exploited holes, version of 22 Dec 2026: https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json
23. Dahua people counting page: https://www.dahuatech.com/products/key-technologies/992/312
24. Axis white paper on wide dynamic range, March 2026: https://whitepapers.axis.com/wide-dynamic-range
25. Lazada, IPC-HDW1431S1-S4: https://www.lazada.com.my/products/dahua-ipc-hdw1431s1-s4-network-poe-4mp-fixed-h265-ir-full-hd-dome-indoor-ip-camera-i1967368705.html
26. Malaysian CCTV price guide: https://malaysia4u.com/cctv-guide
27. Lazada, HDBW2541R-ZS: https://www.lazada.com.my/products/dahua-5mp-hdbw2541r-zs-ir-vari-focal-dome-wizsense-network-camera-i2172401797.html
28. Full Disclosure, August 2026: https://seclists.org/fulldisclosure/2026/Aug/120
