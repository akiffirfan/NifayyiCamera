# Which software should run on the box, and how many cameras it can handle

> Keep Windows 11 and let Claude Code write one normal Python program that uses the box's own Intel graphics. Six cameras fit comfortably. Up to 15 (or even 35) can fit only if most of them send one photo every 10 seconds instead of being watched all the time.

**Checked:** 23 December 2026

## In short

- **Nobody has published a test of this exact setup** (Intel N150, Windows 11, several cameras). Every speed below comes from a close relative or from Linux. That is why day one starts with measuring.
- **The "40 to 60 checks a second" in our plan is only true for small pictures.** Frigate, a well-known camera program, lists 16 ms per check on the N150 for a 320 x 320 pixel picture ([table](https://docs.frigate.video/frigate/hardware)). For a whole camera view at 640 x 640 we estimate about 25 to 45 checks a second.
- **Best person finder for us: YOLOv9-t in its MIT version.** Both the code and the trained model file ("weights") may be used commercially for free ([weights card](https://huggingface.co/LibreYOLO/LibreYOLO9t)). It is also the only model with a published speed on our exact chip.
- **Do not use the popular Ultralytics YOLO models.** Their maker says a business needs a paid licence even for internal use, or must publish its whole program ([licence page](https://www.ultralytics.com/license)). DEIMv2 and EdgeCrafter forbid commercial use altogether ([DEIMv2](https://github.com/Intellindust-AI-Lab/DEIMv2/blob/main/LICENSE.md), [EdgeCrafter](https://github.com/Intellindust-AI-Lab/EdgeCrafter/blob/main/LICENSE.md)).
- **Do not use Frigate on this Windows box.** Its makers say Windows "is not officially supported" and passing the graphics chip through "may be difficult or impossible" ([docs](https://docs.frigate.video/frigate/installation)).
- **Reading the video is not the problem if we use the recorder's light copy.** Intel expects more than 16 streams at 1080p on this chip family ([datasheet](https://edc.intel.com/content/www/us/en/design/products/platforms/processor-and-core-i3-n-series-datasheet-volume-1-of-2/001/hardware-accelerated-video-decode/)). Fifteen light copies are roughly a tenth of that (estimate).
- **There is no useful AI add-on card for this box today.** The free second slot is described as SATA only, which is for drives ([review 1](https://www.virtualizationhowto.com/2025/05/gmktec-nucbox-g3-plus-review-as-a-home-lab-server/), [review 2](https://minipc-review.com/en/gmktec-g3-plus-n150-review)).

## What this means for our project

**Do:**
- Keep Windows 11. Run one Python program, started when the box's own user signs in.
- Give every camera a job: "watch" (door, queue), "look once a second" (counter, a few tables) or "one photo every 10 to 30 seconds" (the rest).
- Cut out the part of the picture that matters before checking it. This is both faster and better for small people.
- Write down, for every model file, where it came from and its licence.

**Do not:**
- Do not check every camera five times a second. By our sums, even six cameras at 640 pixels would need more than 100% of the graphics chip.
- Do not install anything only because its web page says "free". Check the code licence and the weights licence separately.
- Do not install Linux, Docker or a second system on the box now. Nobody on site can repair it.

**Decide later:**
- More cameras: decided by the day-one test at the end of this file.
- A bigger model: only if people are missed and the graphics chip is under 40% busy.
- An add-on card: only if the lighter steps fail (see "Small upgrades").

## The recommendation, part by part

| Part | Choice | Second choice |
|---|---|---|
| Operating system | Windows 11, native, no WSL2, no Docker | Ubuntu 24.04 on the same box, only if Windows fails the day-one test |
| Language | Python 3.12, 64-bit | none |
| Engine | [OpenVINO](https://github.com/openvinotoolkit/openvino) 2026.5.1 on `GPU` | same engine on `CPU`, for faults only |
| Person finder | YOLOv9-t, MIT weights, at 320 (cut-outs) and 640 (whole view) | YOLOX-Tiny INT8, ready-made by Intel |
| Video reading | [PyAV](https://github.com/PyAV-Org/PyAV) with `d3d11va`, on the recorder's light copy | plain software decoding of the light copy |
| Following people | ByteTrack from [Roboflow trackers](https://github.com/roboflow/trackers) | OC-SORT from the same package |
| Lines and zones | [Roboflow supervision](https://github.com/roboflow/supervision) (`LineZone`, `PolygonZone`) | our own 30 lines of geometry |

Why Python 3.12: PyAV's page asks for 3.12 or later ([README](https://github.com/PyAV-Org/PyAV)), OpenVINO needs 3.11 or later ([PyPI](https://pypi.org/project/openvino/)), and the trackers need 3.10 or later.

## Speed: what is known about this chip

The N150 has 4 cores, 24 graphics units at up to 1 GHz, one memory channel and a heat limit of 105 °C ([Intel](https://www.intel.com/content/www/us/en/products/sku/241636/intel-processor-n150-6m-cache-up-to-3-60-ghz/specifications.html)). The N100 is the same design with graphics at up to 750 MHz ([Intel](https://www.intel.com/content/www/us/en/products/sku/231803/intel-processor-n100-6m-cache-up-to-3-40-ghz/specifications.html)).

| Chip | Model and picture size | Result | Source and conditions |
|---|---|---|---|
| **N150** | YOLOv9-t, 320 | 16 ms | [Frigate](https://docs.frigate.video/frigate/hardware), Linux, "known examples" |
| **N150** | YOLOv9-s, 320 | 24 ms | same |
| N100 | YOLOv9-s, 320 | 30 ms | same, "can only run one detector instance" |
| UHD 730 | YOLOv9-t, 320 / 640 | 14 / 34 ms | same |
| N97 | YOLOv9-t, 320 | about 18 ms | [user blog](https://yanghu.github.io/posts/frigate-yolov9t-openvino/), Debian 13, 8 streams |
| N100 | YOLOv8n, INT8, graphics | 47.0 a second, 22.9 ms | [Intel's data file](https://docs.openvino.ai/2026/_static/benchmarks_files/data/graph-data-ov.json), see below |
| N100 | YOLOv8n, FP16, graphics | 35.0 a second | same |
| N100 | YOLOv8n, INT8, processor only | 23.5 a second, 43.5 ms | same |
| N100 | YOLOv9-t, 2,000 checks | 25 s, so about 80 a second | [Scrypted](https://scripts.scrypted.app/object-detection-benchmark.html), sent in groups, picture size not stated |
| N100 | YOLOv8n, INT8, probably **Windows** | 15 to 20 a second | [board maker's guide](https://www.digikey.es/en/maker/projects/run-yolov8-on-lattepanda-mu-intel-n100-processor-with-openvino/e8bac6c250be401cb5bdfdf3ad1e1056), whole demo program; the guide shows a Windows setup but does not state the test system |

Intel's test used OpenVINO 2026.5 on Ubuntu 24.04, one 16 GB DDR5-4800 stick, on 30 November 2026 ([test machine list](https://docs.openvino.ai/2026/_static/download/benchmarking_OV_platform_list.pdf)). The file does not state the picture size.

What we take from this:

1. **At 640 pixels, plan with 39 ms per check.** This is an estimate: 16 ms x (34 / 14), using the UHD 730 row to go from 320 to 640. That gives 26 a second.
2. **INT8 should help by about a third.** INT8 means the model's numbers are stored in 8 bits. On the N100 it moved YOLOv8n from 35 to 47 a second.
3. **The Windows demo is slower than the Linux lab numbers.** Part of that is probably the slow demo code around the model. We must measure, not assume.
4. **Our memory is slower than Intel's test machine.** We have one DDR4-3200 stick: about 25.6 GB a second against 38.4 (arithmetic). Our graphics clock is higher. No measured comparison was found.
5. **The processor suffers more than the graphics when the box is busy.** On an N100 running a classifier, the slow cases on the graphics rose from 85 to 92 ms under load. On the processor they rose from 199 to 415 ms ([test, November 2026](https://github.com/MilBia/IS-GOAT-BURNING/issues/152)).

## How many cameras: the budget

Count graphics time, not cameras. One second has 1,000 ms. Plan to use at most 600.

`load = sum over cameras of (checks per second x ms per check) / 1000`

We use 16 ms at 320 pixels and 39 ms at 640. All rows are estimates, without video reading and without Windows itself.

| Plan | Checks | Graphics time |
|---|---|---|
| **A. Start: 6 cameras.** 2 door cut-outs at 320, 5 a second. 4 whole views at 640, once a second | 14/s | 316 ms, **32%** |
| **B. 15 cameras.** Plan A + 9 cameras, one photo every 10 s | 14.9/s | 351 ms, **35%** |
| **C. 35 cameras.** Plan A + 29 cameras, one photo every 10 s | 16.9/s | 429 ms, **43%** |
| D. 15 cameras, all at 640, once a second | 15/s | 585 ms, 59%: at the limit |
| E. 15 cameras, all at 320, 5 a second | 75/s | 1,200 ms, **120%: impossible** |
| F. 6 cameras, all at 640, 5 a second | 30/s | 1,170 ms, **117%: impossible** |

### The same plans, tried out on Windows (23 December, our laptop)

We have no N150 yet, so this is a stand-in, not a measurement of the box. Real parts: Windows 11, reading the videos, preparing the pictures, deciding which camera is next. Replaced part: the graphics chip. The program waits as long as one check should take.

- **Normal** uses the 16 and 39 ms above.
- **Slow** uses the worst figure we found for this chip family: 15 whole pictures a second, from a board maker's demo, probably on Windows. That is 67 ms, or 27 ms for a small picture.
- The program was held to 2 of the laptop's 6 processor cores. By general processor scores that is about one N150 ([N150 5,391, laptop 16,421](https://technical.city/en/cpu/Ryzen-5-5600H-vs-N150)).

| Cameras | Graphics busy, normal | Graphics busy, slow | Processor busy | Checks done in time |
|---|---|---|---|---|
| 3: door, queue, counter | 20% | 34% | 5% | all |
| **6: plan A** | **32%** | **54%** | **10%** | **all** |
| 15: plan B | 35% | 60% | 13% | all |
| 25 | 39% | 67% | 16% | all |
| 35: plan C | 43% | 73% | 21% | all |
| 15, all checked 5 times a second | overloaded | overloaded | 18% | only 67% normal, 44% slow |

What we take from it:

1. **Six cameras fit even with the slowest published speed.** This is the number we can plan with. Fifteen is a goal, reached only if the box proves the normal speed. Thirty-five is not promised to anyone.
2. **It is not the number of cameras, it is how often we look.** Going from 6 to 35 cameras costs 11 points when the extra ones send one photo every 10 seconds. Looking 5 times a second at 15 cameras breaks it.
3. **Windows is not the slow part.** Reading six light copies and preparing the pictures took about a tenth of the processor, without any help from the graphics chip.
4. **There is a safety net.** If the graphics chip did not work at all, Intel's own N100 figure for the processor (23.5 checks a second) would still cover six cameras at about 34% (calculated).

Not in this test: tracking, saving, uploading, antivirus, Windows updates, heat, and the fact that the processor and graphics share one memory. That is why the limit stays at 60%.

**If the box gets too busy, give up in this order:** photo cameras every 30 seconds instead of 10, then tables and counter every 2 seconds, then fewer photo cameras. The door and the queue go last.

What real users report on this chip class:

| Report | Load | How good is the evidence |
|---|---|---|
| N100, 6 cameras (4K, checked on a 720p copy) | processor 25 to 30% | [user, June 2024](https://github.com/blakeblackshear/frigate/discussions/11717). No graphics load, no temperature |
| N100, 8 to 10 cameras | "without issues", no numbers | [developer comment, January 2024](https://community.home-assistant.io/t/frigate-is-using-more-than-90-cpu/665276/20) |
| N97, 8 streams at 1 to 5 pictures a second | 18.5 ms per check | [blog](https://yanghu.github.io/posts/frigate-yolov9t-openvino/) |
| N100, 12 cameras | none | [Scrypted buyer's guide](https://docs.scrypted.app/buyers-guide/servers) (vendor claim) |
| N150, 4 cameras, no graphics used | processor about 20% | [user, 2026](https://github.com/blakeblackshear/frigate/discussions/22293), after the graphics setup crashed |

**Warning about these reports.** Frigate only checks parts of the picture where something moves ([docs](https://docs.frigate.video/frigate/hardware)). Most of these are probably homes with little movement. A full dining room moves all the time. On busy street video, one tester counted 10 to 20 areas to check in each picture ([test on a stronger UHD 770](https://linuxgpu.eu/en/blog/frigate-without-coral-openvino-intel-gpu/)). So "8 to 10 cameras" at home does not mean 8 to 10 in a cafe.

## Which person finder

"Accuracy" is the standard COCO score (AP), a general test with 80 kinds of objects. It is not a score for people in a cafe. "GFLOPs" is the amount of sums per picture: lower is faster.

| Model | Accuracy | GFLOPs | Code licence | Weights licence | Works on Intel graphics? | Verdict |
|---|---|---|---|---|---|---|
| **YOLOv9-t, MIT version** ([code](https://github.com/MultimediaTechLab/YOLO), [weights](https://huggingface.co/LibreYOLO/LibreYOLO9t)) | 38.3 at 640 (score of the original version) | 7.7 | MIT | **MIT**, stated on the card | Yes, 16 ms on N150 at 320 | **First choice** |
| YOLOv9, original ([repo](https://github.com/WongKinYiu/yolov9)) | t 38.3, s 46.8 | 7.7 / 26.4 | GPL-3.0 | in the same GPL repo, no separate licence seen | Yes | No: copyleft |
| **YOLOX-Tiny** ([repo](https://github.com/Megvii-BaseDetection/YOLOX), [Intel INT8 file](https://huggingface.co/OpenVINO/yolox_tiny-int8-ov)) | 32.8 at 416 | 6.45 | Apache-2.0 | **Apache-2.0**, stated on Intel's card | Yes per [Frigate 0.17](https://github.com/blakeblackshear/frigate/blob/v0.17.2/docs/docs/configuration/object_detectors.md) | **Second choice**, ready to run |
| YOLOX-S ([Intel INT8 file](https://huggingface.co/OpenVINO/yolox_s-int8-ov)) | 40.5 at 640 | 26.8 | Apache-2.0 | **Apache-2.0**, stated | Yes | Slow cameras only |
| Intel person-detection-0203 ([sheet](https://github.com/openvinotoolkit/open_model_zoo/blob/master/models/intel/person-detection-0203/README.md)) | 40.8 on Intel's own test, not comparable | 6.5 at 864 x 480 | Apache-2.0 | repo licence; no separate statement found | Made for it; no N150 speed found | Test it: people only, wide shape |
| Intel person-detection-retail-0013 ([sheet](https://github.com/openvinotoolkit/open_model_zoo/blob/master/models/intel/person-detection-retail-0013/README.md)) | 88.6% on a different scale | 2.3 | Apache-2.0 | same | same | No: made for upright people at least 100 px high on 1080p |
| DEIM-D-FINE-N ([repo](https://github.com/Intellindust-AI-Lab/DEIM), [weights](https://huggingface.co/LibreYOLO/LibreDEIMn)) | 43.0 | 7 | Apache-2.0 | **Apache-2.0**, stated | **Doubtful**, see below | Later test |
| D-FINE-N ([repo](https://github.com/Peterande/D-FINE), [weights](https://huggingface.co/LibreYOLO/LibreDFINEn)) | 42.8 | 7 | Apache-2.0 | **Apache-2.0** for the COCO file. The "Objects365" files are not cleared for commercial use, says the README | **Doubtful** | Later test |
| RT-DETRv2-S ([repo](https://github.com/lyuwenyu/RT-DETR)), RT-DETRv4-S ([repo](https://github.com/RT-DETRs/RT-DETRv4)) | 48.1 / 49.8 | 60 / not listed | Apache-2.0 | no separate statement seen | not tested | No: too heavy |
| RF-DETR Nano ([repo](https://github.com/roboflow/rf-detr)) | 48.4 at 384 | not listed | Apache-2.0 | Apache-2.0 for Nano to Large. XL and 2XL: paid licence for own hardware | Runs, but 33 ms on Iris Xe, where YOLOv9-t takes 6 | No: about 5 times slower |
| NanoDet-Plus-m ([repo](https://github.com/RangiLyu/nanodet)) | 30.4 at 416 | 0.9 at 320 | Apache-2.0 | no separate statement seen | made for phones | No: weaker, last change January 2024 |
| PicoDet-M ([repo](https://github.com/PaddlePaddle/PaddleDetection)) | 34.4 at 320 | 2.6 | Apache-2.0 | no separate statement seen | not tested | Reserve |
| Ultralytics YOLO26n ([docs](https://docs.ultralytics.com/models/yolo26/)) | 40.9 | 5.5 | **AGPL-3.0 or paid** | **AGPL-3.0 or paid** | Yes | **No** |
| DEIMv2 ([licence](https://github.com/Intellindust-AI-Lab/DEIMv2/blob/main/LICENSE.md)), EdgeCrafter ([licence](https://github.com/Intellindust-AI-Lab/EdgeCrafter/blob/main/LICENSE.md)) | 43.0 (N) / 51.7 (S) | 6.8 / 50 | **non-commercial** | **non-commercial**, named in the text | doubtful | **No** |
| YOLO-NAS | not compared | | | Weights "can't be used commercially" ([Frigate docs](https://github.com/blakeblackshear/frigate/blob/master/docs/data/object_detectors_models.yaml)) | Yes | **No** |

**Two traps:**

- **The Ultralytics licence reaches further than people think.** Its page lists "internal business tools or private company applications" as needing the paid licence. It says all trained models fall under AGPL-3.0 by default, also ones you train yourself. No price is shown; you must ask. Intel also hosts ready-made [YOLO11 files](https://huggingface.co/OpenVINO/YOLO11n-int8-ov); do not take those just because Intel hosts them.
- **The same model name can have two licences.** "YOLOv9" exists as GPL-3.0 (WongKinYiu/yolov9) and as MIT (MultimediaTechLab/YOLO, which shares an author). Our file must be `v9-t.pt` from the [MIT release v1.0-alpha](https://github.com/MultimediaTechLab/YOLO/releases/tag/v1.0-alpha), or `LibreYOLO9t.pt`, which the card says is the same file with renamed parts. Do not use Frigate's export recipe: it downloads the GPL version.

This is a careful reading of licence texts, not legal advice.

**Why the newer "DETR" models are not first.** DEIM and D-FINE score higher for the same amount of sums. But Frigate 0.17 wrote that they only run on the processor and that graphics chips "currently fail to compile the model" ([docs](https://github.com/blakeblackshear/frigate/blob/v0.17.2/docs/docs/configuration/object_detectors.md)). Its current model list still tells users to pick `CPU` for them. Intel now publishes ready-made DEIM-D-FINE files for OpenVINO 2026.1 and later ([example](https://huggingface.co/OpenVINO/deim_dfine_m-int8-ov)), so this may have improved. The smallest one we found is size M, too heavy for us. We found no speed on Intel graphics. A short test in week 2 would settle it.

### Preparing the model

Do the conversion once, on any PC. The box then needs only `openvino`, not PyTorch. Set `half=True` yourself: the exporter's own default is off.

```
# pip install "libreyolo[onnx,openvino]" nncf      (without "onnx" it stops with an error)
from libreyolo import LibreYOLO
for size in (320, 640):          # fixed shape, FP16; rename the result after each run
    LibreYOLO("LibreYOLO9t.pt").export(format="openvino", imgsz=size, half=True, dynamic=False)
```

**Tried on 23 December 2026** on Windows 11 with Python 3.13 and LibreYOLO 1.8.0: both sizes converted, in about 9 seconds each, and found people in Intel's sample videos. On 66 pictures the whole view at 640 found someone in 59, the whole view at 320 in 55, and a cut-out at 320 in 58. That is only a check that it works, not an accuracy test.

**Trap: the boxes come out as corners, not as centre and size.** The output is 84 rows by 2,100 (at 320) or 8,400 (at 640) candidates. Rows 1 to 4 are left, top, right, bottom in pixels of the picture you sent. Row 5 is the score for "person". Doubles are not removed yet. We first read it as centre and size, and every box was wrong while the scores looked fine. Always draw the boxes on a picture once and look.

For INT8, add `int8=True, data="ours.yaml"` with about 300 of our own frames (day, evening, crowded, empty). The exporter itself asks for "roughly 300 or more representative images" and warns against its 8-image sample set, which it uses for some other formats ([source](https://github.com/LibreYOLO/libreyolo/blob/release/libreyolo/export/exporter.py)). Those frames show people, so keep them on company equipment and delete them afterwards. Compare INT8 with FP16 on the same 200 photos. Keep INT8 only if it misses no more than 1 extra person in 100. In the N100 test above, the safe confidence limit changed with each version and device, so set it again after every conversion.

### Settings for the engine

```python
import openvino as ov
core = ov.Core()
assert "GPU" in core.available_devices          # stop and report, never fall back in silence
core.set_property({"CACHE_DIR": r"C:\cameras\ovcache"})
net = core.compile_model("yolo9t_320.xml", "GPU",
        {"PERFORMANCE_HINT": "LATENCY", "GPU_QUEUE_THROTTLE": "LOW"})
```

- **One program loads the model once** and all cameras share it. Frigate notes "one detector instance" for the N100.
- **`CACHE_DIR` matters.** Preparing the model for the graphics chip took 4 to 9 seconds at each start on an N100 ([test](https://github.com/MilBia/IS-GOAT-BURNING/issues/152)).
- **`GPU_QUEUE_THROTTLE: LOW` saves processor time.** On an older Intel chip it cut processor time per check from 13.0 to 5.1 ms, without slowing the check ([test](https://github.com/charles8051/frame-flow/pull/522)). Confirm on our box.
- **Use OpenVINO, not DirectML.** In the same test DirectML needed 24.7 ms and OpenVINO 13.3 ms.
- **If results look wrong,** run the same photo on `CPU` and compare. Intel advises forcing `INFERENCE_PRECISION_HINT: "f32"` when the graphics chip gives different answers ([Intel article found in search](https://www.intel.com/content/www/us/en/support/articles/000095957.html), snippet only).

## Reading the video

**Main choice: PyAV with D3D11VA.** D3D11VA is the Windows way to let the graphics chip unpack video. PyAV's own example says it works with the normal Windows download, while Intel's Quick Sync mode "requires custom ffmpeg" ([source](https://github.com/PyAV-Org/PyAV/blob/main/examples/basics/hw_decode.py)). There is also an open report of Quick Sync failing on RTSP camera streams under Windows ([ticket 9766](https://fftrac-bg.ffmpeg.org/ticket/9766), snippet only).

```python
from av.codec.hwaccel import HWAccel
hw = HWAccel(device_type="d3d11va", allow_software_fallback=False)   # False while testing
c = av.open(url, hwaccel=hw, timeout=(10, 10),
            options={"rtsp_transport": "tcp"})
```

Leave `allow_software_fallback=False` during tests. The default is `True`, and then a broken setup looks fine while the processor does all the work. In production, allow it but log it.

| Way | Verdict |
|---|---|
| **PyAV + d3d11va** | Yes. BSD licence, version 19.1.0 (12 December 2026), Windows download included |
| Software decoding of the light copy | Good reserve. Frigate calls it "inexpensive" for a small picture ([docs](https://docs.frigate.video/troubleshooting/gpu)) |
| ffmpeg as a separate program | Works. Every frame travels through a pipe, and there are more parts to restart |
| OpenCV `VideoCapture` | For quick tests only. Little control over reconnects and over which decoder is used |
| GStreamer with [Intel DL Streamer](https://github.com/open-edge-platform/dlstreamer) | Later. MIT, has a Windows 11 installer. But Intel's tested list shows only one Windows machine, a Core Ultra, and no N-series ([list](https://docs.openedgeplatform.intel.com/2026.2/_sources/edge-ai-libraries/dlstreamer/system_requirements.md.txt)) |

**What decoding costs (estimates).** Intel's datasheet says "more than 16 simultaneous decode streams @ 1080p" and adds that it depends on the chip, the bit rate and the memory. It does not state the frame rate. We assume 30, which is about 995 million pixels a second.

| Streams | Million pixels a second | Share of Intel's figure |
|---|---|---|
| 15 light copies, 704 x 576, 15 pictures a second | 91 | about 9% |
| 6 full pictures, 2560 x 1440, 25 a second | 553 | about 56% |
| 15 full pictures, same | 1,382 | about 139%: impossible |

As a cross-check, eight 1080p streams at 25 a second used about a quarter of the video part of a stronger UHD 770 ([test](https://linuxgpu.eu/en/blog/frigate-without-coral-openvino-intel-gpu/)). The same test measured decoding at 1.7% of one processor core per 1080p camera on graphics, and 12% on the processor.

**H.265.** The datasheet lists both H.264 and H.265, up to 4K at 60, in hardware. So H.265 is not a blocker. But Frigate warns that H.265 may cause "far more" frame errors than H.264 on some chips ([docs](https://docs.frigate.video/troubleshooting/gpu)). Prefer H.264 for the light copy. Changing that is a recorder setting, so ask the CCTV man; see [07-dahua-cameras-and-items.md](07-dahua-cameras-and-items.md).

**Three habits that save the most:**
1. Always keep only the newest frame per camera. Never let a queue grow.
2. For "photo" cameras, do not keep a full stream open. Take a snapshot from the recorder, or set `stream.codec_context.skip_frame = "NONKEY"` so only complete key pictures are unpacked ([PyAV example](https://github.com/PyAV-Org/PyAV/blob/main/examples/basics/save_keyframes.py)).
3. Fetch the full 4 MP picture only when a photo must go to Claude.

## Small or far people

A 2560-pixel-wide picture squeezed to 640 makes a person 4 times smaller. Someone 80 pixels high becomes 20. Cutting out first avoids this.

1. **Fixed cut-outs, our default.** The camera does not move, so mark one square around the door or the queue once. Check only that square at 320. Frigate gives the same advice: because it cuts out the moving part first, a 320 model is "actually better at small and distant objects" ([docs](https://docs.frigate.video/configuration/object_detectors)).
2. **Two overlapping squares** for a wide room, about 20% overlap. This costs two checks.
3. **Movement areas.** Skip the check when nothing changed. This saves work in empty hours, but not at lunch. Never use it for seated guests: they sit still and would vanish.
4. **Full tiling** (SAHI). On aerial photos it raised accuracy by 5.1 to 6.8 points ([paper](https://arxiv.org/abs/2202.06934): "Slicing Aided Hyper Inference and Fine-tuning for Small Object Detection", Akyon and others, 2022). A 3 x 2 tiling costs six checks or more. Use it for a photo every 10 seconds, never for live cameras. The [library](https://github.com/obss/sahi) is MIT, but the idea is 20 lines of code.

Cut from the light copy if a person is at least about 60 pixels high there. If not, use the full picture for that one camera. The 60 is our own rule of thumb, to be tested.

## Following people and drawing zones

A tracker gives each person a temporary number, so one person is not counted twice. It uses box positions only: no faces, no looks.

| Tracker | MOT17 score (HOTA) | Note |
|---|---|---|
| SORT | 58.4 | simplest |
| **ByteTrack** | 60.1 | also uses weak detections, which helps when people overlap |
| OC-SORT | 61.9 | better after a person was hidden |
| BoT-SORT | 63.7 | corrects for a moving camera; ours do not move |

Source: [Roboflow trackers](https://github.com/roboflow/trackers), default settings, public street video. A few points do not matter for us. The picture rate and the person finder matter more.

**The default settings are wrong for us.** They assume 30 pictures a second. At 5 a second:

```python
ByteTrackTracker(frame_rate=5.0, lost_track_buffer=90,   # 90/30 = keep a lost person 3 s
    track_activation_threshold=0.5, high_conf_det_threshold=0.5,
    minimum_consecutive_frames=2, minimum_iou_threshold=0.1)
```

- The code keeps a lost person for `frame_rate / 30 x lost_track_buffer` pictures ([source](https://github.com/roboflow/trackers/blob/develop/src/trackers/core/bytetrack/tracker.py)). With the default 30 that is only 1 second.
- The other numbers are starting points, not tested values.
- **Do not track below about 3 pictures a second** (our judgement). At one a second a walking person has left their old box. For tables, use zones and timers instead.
- **Leave the "ReID" option off.** It compares how people look. That goes against our "count only" rule.

`LineZone` counts crossings and `PolygonZone` counts people inside an area. Use the feet (bottom centre of the box), not the middle. The counting rules are in [03-walk-ins-and-queue.md](03-walk-ins-and-queue.md) and [04-tables-and-staff.md](04-tables-and-staff.md).

## Windows or Linux

| Question | Windows 11, native | Windows + WSL2 + Docker (for Frigate) | Ubuntu on the same box |
|---|---|---|---|
| Is it on the box already? | Yes | Partly | No: the drive must be wiped |
| Claude Code | Supported ([setup](https://code.claude.com/docs/en/setup)) | Supported | Supported |
| Claude Code's built-in fence (sandbox) | Not supported | Supported | Supported |
| Graphics for AI | Supported by [OpenVINO](https://docs.openvino.ai/2026/about-openvino/release-notes-openvino/system-requirements.html) | Fragile | Supported, most field experience |
| Graphics for video | D3D11VA | None in the container | Good |
| Frigate | No Windows version | Unsupported | Supported |
| Who repairs it on site | People know Windows | Nobody | Nobody |
| Main risk | Updates restart it; must be signed in | All of these together | First setup from far |

**What fails with Frigate on Windows.** A tester ran 11 cameras on Windows 11 with WSL2 for weeks ([write-up, 2026](https://helencam.com/frigate/windows/)). It worked, but only with repairs: WSL2 shut itself down when the last window closed; Frigate could not see the graphics chip, so the tester wrote a separate detector; there was no hardware video decoding; it needed three scheduled tasks and a two-minute watchdog. The PC was a stronger i7-8700. Another user got "Context was not initialized for 0 device" with OpenVINO inside WSL2 and [never received a working answer](https://github.com/blakeblackshear/frigate/discussions/22210). Frigate also does not measure table waits or staff against a roster, so we would write that part anyway.

**Windows rules for the builder:**
- **Do not run the camera program as a Windows service.** (Claude's own remote connection is a different program and may be a service, see file 08.) Several sources say Intel hardware video does not work from a service ([Wowza](https://wowza.com/docs/how-to-enable-hardware-accelerated-transcoding-when-running-as-a-windows-service), older, snippet only). Use Task Scheduler, "when this user logs on", with restart on failure. The box must then sign in by itself after a power cut. The safety side is in [08-running-the-box-from-far.md](08-running-the-box-from-far.md).
- **Windows Update may also replace the graphics driver.** Write the driver version into the daily log. If speed or results change, look there first.
- **Test without a screen plugged in.** Frigate lists a dummy HDMI plug as the fix for one user whose chip was not found ([docs](https://docs.frigate.video/troubleshooting/gpu)). That was Linux, but it costs nothing to check.

## How the parts fit together

```
one thread per live camera:  open light copy -> decode -> keep ONLY the newest frame
scheduler, every 20 ms:
    pick the camera that is most overdue (door first, then queue, then the rest)
    frame older than 1 s?  -> count as "stale", skip
    cut out the marked square -> 320 model, or whole view -> 640 model
    keep only "person", drop boxes outside the zones
    door and queue: tracker + LineZone     tables: PolygonZone + timer
    write numbers to a local SQLite file    (sending: see file 11)
every 60 s: write one health line (see day one)
too busy?  slow the "photo" cameras first, then "once a second". Never the door.
```

The last line is the safety valve. If a day is busier than planned, the box gives fewer table photos and never a wrong walk-in count.

## Heat, memory and small upgrades

- **This box:** one reviewer measured 73 to 75 °C after 30 minutes of full processor load, and 8 to 10 °C more in a closed space ([review](https://minipc-review.com/en/gmktec-g3-plus-n150-review); the site earns from sales links and contradicts itself elsewhere). **Another N150 box** reached 85 °C and slowed down after about a minute ([Geerling, 2025](https://www.jeffgeerling.com/blog/2025/almost-perfect-mini-nas-my-mini-rack/)). Our rack is warm, so leave space around the box.
- **Start-up menu:** "Power Limit Select" is on "Balance". "High Performance" raised a processor test from 2,555 to 2,919 points, about 14% ([PC Watch](https://pc.watch.impress.co.jp/docs/column/short-review/1656336.html)). Leave it on Balance in the warm rack. A review also lists "Auto Power On", which the setup guide needs.
- **Memory:** there is one slot, so one channel is all it can do. A second stick is not possible. 16 GB is enough for this program (estimate).

| Upgrade | Fits? | Windows? | Price seen | Verdict |
|---|---|---|---|---|
| Hailo-8, M.2 card | Not in the free slot (SATA). The Wi-Fi slot is unknown; the main slot holds the drive | Yes, by Hailo's installer (search result only) | Starter kit RM935 at [element14 Malaysia](https://my.element14.com/raspberry-pi/hm218b1c2xae/starter-kit-ai-acceleration-mod/dp/4906523) (snippet only, 23 Dec) | No |
| MemryX MX3, M.2 card | Same problem | Windows 10/11 in the [datasheet](https://www.mouser.com/catalog/specsheets/MemoryX_M.2_datasheet_1_0.pdf) (snippet only) | US$149 at launch ([news](https://www.tomshardware.com/tech-industry/artificial-intelligence/memryx-launches-usd149-mx3-m-2-ai-accelerator-module-capable-of-24-tops-compute-power)). No Malaysian price found | No |
| Google Coral, USB | Yes | Old driver | not checked | No: [its library](https://github.com/google-coral/libedgetpu) is archived, last release October 2022 |
| **Bigger drive in the 2242 slot** | Yes, SATA, up to 2 TB | Yes | not checked | Only if photos fill the 256 GB |

If the box is too busy, do these first, in this order. They cost nothing: INT8, smaller cut-outs, fewer checks on slow cameras, fewer cameras.

## Repos, papers and products worth knowing

All pages opened on 23 December 2026.

| Name | What it gives us | Licence | Stars | Last release (or change) | Fit |
|---|---|---|---|---|---|
| [OpenVINO](https://github.com/openvinotoolkit/openvino) | engine for Intel graphics | Apache-2.0 | 13,915 | 2026.5.1, Dec 2026 | **Yes** |
| [NNCF](https://github.com/openvinotoolkit/nncf) | makes INT8 models | Apache-2.0 | 1,226 | 3.5.0, 1 Dec 2026 | **Yes** |
| [MultimediaTechLab/YOLO](https://github.com/MultimediaTechLab/YOLO) | YOLOv9 under MIT, with weights | MIT | 1,772 | 1.0, 30 Dec 2025 | **Yes**, weights only. Quiet for a year |
| [LibreYOLO](https://github.com/LibreYOLO/libreyolo) | loads and exports many models | MIT. Each weights file has its own licence | 1,134 | 1.8.0, 15 Nov 2026 | **Yes**, for the conversion. It also offers DEIMv2: not for us |
| [YOLOX](https://github.com/Megvii-BaseDetection/YOLOX) | person finder | Apache-2.0 | 10,762 | 0.3.0, Apr 2022 (change Jun 2025) | **Yes**, reserve. Old but stable |
| [Open Model Zoo](https://github.com/openvinotoolkit/open_model_zoo) | Intel's person models | Apache-2.0 | 4,453 | 2024.6.0, Dec 2024, "maintenance mode" | Maybe |
| [PyAV](https://github.com/PyAV-Org/PyAV) | reads video | BSD-3 | 3,360 | 19.1.0, 12 Dec 2026 | **Yes** |
| [supervision](https://github.com/roboflow/supervision) | lines, zones, dwell time | MIT | 52,261 | 0.34.2, 22 Dec 2026 | **Yes** |
| [trackers](https://github.com/roboflow/trackers) | ByteTrack and others, rewritten | Apache-2.0 | 4,042 | 2.7.1, 27 Nov 2026 | **Yes** |
| [ByteTrack original](https://github.com/FoundationVision/ByteTrack) | the first version | MIT | 6,870 | none (Dec 2022) | No: not maintained |
| [BoT-SORT original](https://github.com/NirAharon/BoT-SORT) | same | MIT | 1,600 | none (Oct 2022) | No: not maintained |
| [OC-SORT](https://github.com/noahcao/OC_SORT) | same | MIT | 1,171 | none (Apr 2026) | Maybe |
| [Norfair](https://github.com/tryolabs/norfair) | simple tracker | BSD-3 | 2,711 | 2.3.0, Apr 2025 | Maybe |
| [BoxMOT](https://github.com/mikel-brostrom/boxmot) | many trackers | **AGPL-3.0** | 8,350 | 26.0.0, 27 Oct 2026 | **No** |
| [Ultralytics](https://github.com/ultralytics/ultralytics) | YOLO26 and others | **AGPL-3.0 or paid** | 64,477 | 8.4.254, 22 Dec 2026 | **No** |
| [Frigate](https://github.com/blakeblackshear/frigate) | whole camera program, Linux | MIT | 38,851 | 0.18.4, 8 Dec 2026 | No on Windows. Good to learn from |
| [DL Streamer](https://github.com/open-edge-platform/dlstreamer) | Intel's fast video pipeline | MIT | 654 | 2026.3.0, plus weekly builds | Later |
| [go2rtc](https://github.com/AlexxIT/go2rtc) | shares one camera stream | MIT | 14,993 | 1.11.0, 16 Dec 2026 | Maybe, if the recorder refuses many connections |
| [SAHI](https://github.com/obss/sahi) | tiling for small objects | MIT | 5,656 | 0.16.0, 22 Dec 2026 | Idea only |

## What goes wrong in real life

- **The AI runs on the processor without telling anyone.** One user's Frigate fell back to a processor model that gave "near-100% confidence scores on everything" ([blog](https://yanghu.github.io/posts/frigate-yolov9t-openvino/)). Our program must stop and report instead.
- **Wrong setup on N100 and N150 looks like a broken chip.** Two users had crash loops. In [one](https://github.com/blakeblackshear/frigate/discussions/17679), the only cause was that no model file had been set.
- **Processor at 57% with the graphics at 4%.** An N150 owner saw this with a single test video. The maintainer suspected the link to the graphics chip ([thread](https://github.com/blakeblackshear/frigate/discussions/21158)).
- **Cameras looking straight down.** Models trained on COCO "have a difficult time with top-down camera angle", says a Frigate developer ([thread](https://github.com/blakeblackshear/frigate/discussions/11717)). Check the ceiling cameras by hand first.
- **Long running is untested.** The best N100 stability test lasted about 4.5 minutes. We need our own 24-hour run.

## Day one: what to measure, and what means "too many cameras"

The steps below add up to about 3 hours of running tests, then one 24-hour run. Claude Code can do them from far. The limits below are our own judgement. Change them only with a written reason.

**Step 0. Write down the machine.** Windows version, graphics driver version, memory, "Power Limit Select", room temperature near the box.

**Step 1. Speed of the model alone, no cameras (30 minutes).** `benchmark_app` comes with OpenVINO.
```
benchmark_app -m yolox_tiny.xml  -d GPU -hint latency    -shape "[1,3,416,416]" -t 60
benchmark_app -m yolo9t_320.xml  -d GPU -hint latency    -t 60
benchmark_app -m yolo9t_640.xml  -d GPU -hint latency    -t 60
benchmark_app -m yolo9t_640.xml  -d GPU -hint throughput -t 60
benchmark_app -m yolo9t_640.xml  -d CPU -hint latency    -t 60
```
Start with Intel's ready-made YOLOX-Tiny: it needs no conversion, so it shows whether graphics and driver work. Then put the real ms into the budget formula above.

| Result for YOLOv9-t on GPU | Meaning |
|---|---|
| 320 in 20 ms or less, and 640 in 45 ms or less | as planned |
| 320 in 20 to 35 ms | works, but halve the "photo" cameras |
| 320 over 35 ms, or GPU no faster than CPU | something is wrong: driver, wrong device or heat. Fix it before adding cameras |

**Step 2. Video alone, no AI (30 minutes).** Open 1, 6, then 15 light copies. Then 1 and 6 full pictures. Note processor load, "videodecode" load, lost frames and reconnects. Repeat once with software decoding. If the recorder refuses connections, that is a recorder limit, not a box limit.

**Step 3. Everything together, step by step.** Use 2, 4, 6, 10, then 15 cameras, 10 minutes each, with the planned job per camera. Then leave plan A running for 24 hours, including a lunch and a dinner.

**Step 4. Heat.** After at least 60 minutes of step 3, stop the cameras and repeat the 640 test at once. Compare it with step 1.

**The health line, every 60 seconds:**
```
time, cameras_open, checks_planned, checks_done, stale_frames, ms_p50, ms_p95,
frame_age_p95 per camera, reconnects, cpu_percent, gpu_compute, gpu_decode,
free_memory_mb, cpu_performance_percent, driver_version
```
Windows gives the graphics load without extra software: `Get-Counter "\GPU Engine(*)\Utilization Percentage"`. Group it by the `engtype_` part of the name and add up each group. Look at `3D` and `Compute` together (AI work) and at `VideoDecode` separately. We saw these names on another Windows 11 PC; check them on the box. `\Processor Information(_Total)\% Processor Performance` shows slowing down.

**The verdict, using the busiest 10 minutes:**

| Measurement | Good | Careful: add no more | **Too many cameras** |
|---|---|---|---|
| **Checks done / checks planned** | 99% or more | 95 to 99% | **under 95%** |
| **Age of a door picture when checked (p95)** | under 0.4 s | 0.4 to 1 s | **over 1 s** |
| Graphics, AI part | under 60% | 60 to 80% | **over 80%** |
| Graphics, video part | under 50% | 50 to 75% | **over 75%** |
| Processor, average | under 50% | 50 to 70% | **over 70%** |
| Free memory | over 4 GB | 2 to 4 GB | **under 2 GB, or falling every hour** (a leak) |
| 640 test after an hour, against cold | under 10% slower | 10 to 20% | **over 20%: that is heat, not cameras** |

The first two rows decide. If one of them is red, remove the last cameras added, or turn them into "photo" cameras, and run the step again. A high graphics load alone is no fault while every check still arrives on time. The highest step with no red and with the first two rows green is our safe number. Write it into the project notes.

These tests show whether the box keeps up. Whether the counts are right is a different test: see [09-real-cases-testing-and-law.md](09-real-cases-testing-and-law.md).

## Final recommendation

**Windows 11 (native) + OpenVINO on the Intel graphics + YOLOv9-t with MIT weights + PyAV with D3D11VA on the recorder's light copy + ByteTrack from Roboflow trackers + zones from Roboflow supervision.** Start with 6 cameras (plan A).

Reasons:
1. Every part may be used commercially at no cost, and both the code and the weights licence were checked.
2. The person finder is the only one with a published time on our exact chip.
3. It is one program on the system already on the box. Claude Code can repair it from far, and there is no Docker or WSL2 to break.
4. Each part can be swapped alone. If YOLOv9-t disappoints, Intel's YOLOX-Tiny file can take its place without a conversion.
5. The budget leaves room: plan A needs about a third of the graphics chip (estimate). The day-one table says when to stop.

## Not verified and open questions

- **No N150 speed on Windows was found for our model.** The nearest is one Geekbench AI upload: an N150 on Windows 11 with OpenVINO, processor only, ran a small detection model at 43 pictures a second ([result](https://browser.geekbench.com/ai/v1/279871), snippet only, one user). The 39 ms at 640 is our calculation.
- **The accuracy of the MIT `v9-t.pt` file was not found.** The 38.3 belongs to the original GPL version of the same model.
- **No accuracy figure for people in a cafe** was found for any of these models.
- Whether DEIM-N or D-FINE-N now runs correctly on Intel graphics.
- The Wi-Fi slot type of the box, and whether it can carry an AI card. GMKtec's own page did not open.
- The hardware-video-from-a-service problem: sources are older and not about Windows 11. A quick try on the box will tell.
- Our recorders: how many connections they allow, H.264 or H.265, and the size of the light copy. See file 07.
- The code snippets here were not run on the box. The conversion was run on our laptop, see "Preparing the model".
- Pages quoted from GitHub threads and blogs were partly read through a summary tool. The licence texts, Frigate's speed table, Intel's data file and the datasheet were read in the original.

## Sources

1. Frigate: [hardware](https://docs.frigate.video/frigate/hardware), [installation](https://docs.frigate.video/frigate/installation), [detectors](https://docs.frigate.video/configuration/object_detectors), [detectors 0.17.2](https://github.com/blakeblackshear/frigate/blob/v0.17.2/docs/docs/configuration/object_detectors.md), [model list](https://github.com/blakeblackshear/frigate/blob/master/docs/data/object_detectors_models.yaml), [graphics problems](https://docs.frigate.video/troubleshooting/gpu)
2. Frigate threads: [11717](https://github.com/blakeblackshear/frigate/discussions/11717), [17679](https://github.com/blakeblackshear/frigate/discussions/17679), [21158](https://github.com/blakeblackshear/frigate/discussions/21158), [22210](https://github.com/blakeblackshear/frigate/discussions/22210), [22293](https://github.com/blakeblackshear/frigate/discussions/22293)
3. Intel OpenVINO: [benchmark data](https://docs.openvino.ai/2026/_static/benchmarks_files/data/graph-data-ov.json), [test machines](https://docs.openvino.ai/2026/_static/download/benchmarking_OV_platform_list.pdf), [requirements](https://docs.openvino.ai/2026/about-openvino/release-notes-openvino/system-requirements.html), [graphics device](https://docs.openvino.ai/2026/openvino-workflow/running-inference/inference-devices-and-modes/gpu-device.html)
4. Intel chips: [N150](https://www.intel.com/content/www/us/en/products/sku/241636/intel-processor-n150-6m-cache-up-to-3-60-ghz/specifications.html), [N100](https://www.intel.com/content/www/us/en/products/sku/231803/intel-processor-n100-6m-cache-up-to-3-40-ghz/specifications.html), [video decode datasheet](https://edc.intel.com/content/www/us/en/design/products/platforms/processor-and-core-i3-n-series-datasheet-volume-1-of-2/001/hardware-accelerated-video-decode/)
5. Ready-made models: [YOLOX-Tiny INT8](https://huggingface.co/OpenVINO/yolox_tiny-int8-ov), [YOLOX-S INT8](https://huggingface.co/OpenVINO/yolox_s-int8-ov), [DEIM-D-FINE-M INT8](https://huggingface.co/OpenVINO/deim_dfine_m-int8-ov), [LibreYOLO9t](https://huggingface.co/LibreYOLO/LibreYOLO9t), [LibreDEIMn](https://huggingface.co/LibreYOLO/LibreDEIMn), [LibreDFINEn](https://huggingface.co/LibreYOLO/LibreDFINEn)
6. Licences: [Ultralytics](https://www.ultralytics.com/license), [DEIMv2](https://github.com/Intellindust-AI-Lab/DEIMv2/blob/main/LICENSE.md), [EdgeCrafter](https://github.com/Intellindust-AI-Lab/EdgeCrafter/blob/main/LICENSE.md), [MIT YOLO](https://github.com/MultimediaTechLab/YOLO)
7. Measurements by others: [N97 blog](https://yanghu.github.io/posts/frigate-yolov9t-openvino/), [N100 classifier](https://github.com/MilBia/IS-GOAT-BURNING/issues/152), [OpenVINO against DirectML](https://github.com/charles8051/frame-flow/pull/522), [UHD 770 with 8 cameras](https://linuxgpu.eu/en/blog/frigate-without-coral-openvino-intel-gpu/), [Scrypted test](https://scripts.scrypted.app/object-detection-benchmark.html), [Scrypted servers](https://docs.scrypted.app/buyers-guide/servers), [N100 board guide](https://www.digikey.es/en/maker/projects/run-yolov8-on-lattepanda-mu-intel-n100-processor-with-openvino/e8bac6c250be401cb5bdfdf3ad1e1056), [Home Assistant thread](https://community.home-assistant.io/t/frigate-is-using-more-than-90-cpu/665276/20)
8. Windows: [Frigate on WSL2](https://helencam.com/frigate/windows/), [its setup page](https://helencam.com/frigate/windows/setup/), [Claude Code setup](https://code.claude.com/docs/en/setup), [Wowza on services](https://wowza.com/docs/how-to-enable-hardware-accelerated-transcoding-when-running-as-a-windows-service) (snippet only)
9. Video: [PyAV hardware example](https://github.com/PyAV-Org/PyAV/blob/main/examples/basics/hw_decode.py), [PyAV key pictures](https://github.com/PyAV-Org/PyAV/blob/main/examples/basics/save_keyframes.py), [DL Streamer tested systems](https://docs.openedgeplatform.intel.com/2026.2/_sources/edge-ai-libraries/dlstreamer/system_requirements.md.txt)
10. The box: [virtualizationhowto](https://www.virtualizationhowto.com/2025/05/gmktec-nucbox-g3-plus-review-as-a-home-lab-server/), [minipc-review](https://minipc-review.com/en/gmktec-g3-plus-n150-review), [PC Watch](https://pc.watch.impress.co.jp/docs/column/short-review/1656336.html), [Geerling, another N150 box](https://www.jeffgeerling.com/blog/2025/almost-perfect-mini-nas-my-mini-rack/)
11. Paper: [SAHI, arXiv 2202.06934](https://arxiv.org/abs/2202.06934)
12. All repositories in the table above, opened on 23 December 2026
