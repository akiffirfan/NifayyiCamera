# Speed test: how many cameras can this computer watch?

It uses sample videos only: no cameras, no recorder, no internet. Nothing is installed.

## On the Dell laptop, or another old office PC
It needs Intel graphics. Plug in the charger, close all programs, and double-click **START-ON-DELL.bat**. It starts with 3 live cameras and takes about 20 minutes. Leave the computer alone. The report opens by itself and is also saved in `results`.

- **Yes:** 3 live is GOOD. **Maybe:** 3 live is CAREFUL. **No:** 3 live is TOO MUCH.
- GOOD means: graphics under 60% busy, processor under 50%, and at least 99% of the looks done in time.
- **Heat:** a thin laptop often slows down after 10 to 20 minutes. To see that, run 3 live cameras many times and compare the first and the last rows: `python/python.exe app/speed_test.py --live 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 --no-open` (35 minutes).

Estimates for the Dell Latitude 3500, never measured:

| | Usual | If it is slow |
|---|---|---|
| Small picture (320) | 28 ms | 48 ms |
| Whole picture (640) | 68 ms | 117 ms |
| Graphics busy with 3 live cameras | 46% | 78% |

| What the test says | What it means on the Dell |
|---|---|
| NO under "Is it the box we ordered?" | Normal. That part checks for the mini PC |
| "This mini PC can..." | Read "this laptop can" |
| "The plan needs 6 live cameras" | That is the mini PC's plan. Here the target is 3 |
| "The graphics chip is too slow or no faster than the processor" | Can be normal here. Judge by the number of live cameras |
| "No Intel graphics chip was found" | Important. Stop and tell Akif |
| "Graphics video reading failed" | Write it down. The test goes on with the processor |

## On the mini PC, the day it arrives
1. Copy this folder to the box and open it there, not from the USB stick.
2. Let Windows Update finish first, restart, and close all programs.
3. Double-click **START-SPEED-TEST.bat** and leave the box alone for about 30 minutes.
4. A NO under "Is it the box we ordered?": don't press Order Received. Show Ms Janet the report.
5. "No Intel graphics chip was found" or "the graphics chip is too slow": install the Intel graphics driver through Windows Update, restart, run it again.

## On Akif's own laptop
**TRY-ON-LAPTOP.bat** (6 minutes) slows only this program to the speed of the mini PC. It is a trial, not a measurement.

## Not covered
Real cameras, the recorder, the network, heat in a closed rack, a full day of running, and whether people are counted correctly.

## Where the parts come from
YOLOv9-t from LibreYOLO (MIT). ByteTrack from Roboflow trackers (Apache-2.0), Roboflow supervision (MIT). OpenVINO, OpenCV (Apache-2.0), PyAV, psutil, NumPy (BSD). Sample videos: Intel IoT DevKit sample-videos (CC BY 4.0), resized and slowed to 15 pictures a second. Python 3.12.10.
