r"""Checks app/check_connection.py without a cable: made-up network parts, a stand-in recorder and a stand-in program page.
Run: python\python.exe app\tests\test_connection.py   (about 20 seconds)
"""
import ipaddress, io, json, socket, sys, tempfile, threading, time, contextlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import check_connection as cc

cc.RESULT = Path(tempfile.mkdtemp()) / "data" / "connection.json"
ip = ipaddress.ip_interface
CABLE = dict(name="Ethernet", kind="cable", up=True, ranges=[ip("192.0.2.50/24")])
OFF = dict(CABLE, up=False, ranges=[]); LONELY = dict(CABLE, ranges=[ip("169.254.3.4/16")])
WIFI = dict(name="Wi-Fi", kind="wifi", up=True, ranges=[ip("198.51.100.7/24")]); SAME = dict(WIFI, ranges=[ip("192.0.2.77/24")])
SECRET = "Geheim#2026"
status = {}


class Page(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        body = json.dumps(status).encode(); self.send_response(200); self.end_headers(); self.wfile.write(body)


def recorder(reply):
    """Answers on 127.0.0.1 with this text. It writes down what it was asked."""
    s = socket.create_server(("127.0.0.1", 0)); asked = []
    def serve():
        while True:
            c, _ = s.accept()
            with c:
                asked.append(c.recv(500).decode()); c.sendall(reply)
    threading.Thread(target=serve, daemon=True).start(); return s.getsockname()[1], asked


def run(parts, now, minutes=.05, addresses=("127.0.0.1",), find=False, typed="", rtsp=None, change=None):
    global status
    status = now; cc.adapters = lambda: parts; cc.RTSP = rtsp or good; cc.time.sleep = lambda s: sleep(min(s, .2))
    check = cc.Check(page.server_address[1] if now is not None else dead, minutes, list(addresses), find); check.ask = lambda q: typed
    if change: threading.Timer(1, change).start()
    out = io.StringIO()
    with contextlib.redirect_stdout(out): ok = check.run()
    return ok, out.getvalue()


def cam(n, working=True, **more): return dict(cam=n, name=f"Camera {n}", working=working, state="ok" if working else "no picture, trying again", refused=False, **more)
def running(*cams): return dict(step="run", mode="real", recorders=[], wall=[], cameras=list(cams))


sleep = time.sleep; fails = 0
def expect(name, got, ok, words):
    global fails
    good_ = got[0] is ok and all(w in got[1] for w in words) and SECRET not in got[1]; fails += not good_
    print("PASS" if good_ else "FAIL", name); good_ or print(got[1])


page = ThreadingHTTPServer(("127.0.0.1", 0), Page); threading.Thread(target=page.serve_forever, daemon=True).start()
free = socket.create_server(("127.0.0.1", 0)); dead = free.getsockname()[1]; free.close()
good, asked = recorder(b"RTSP/1.0 200 OK\r\nCSeq: 1\r\n\r\n"); web, _ = recorder(b"HTTP/1.1 400 Bad Request\r\n\r\n")
two = running(cam(1), cam(2))

expect("no cable", run([OFF, WIFI], two), False, ["No cable is connected", "Only Wi-Fi is on"])
expect("no address", run([LONELY, WIFI], two), False, ["gave this laptop no address", "Do not type an address"])
expect("same range on Wi-Fi", run([CABLE, SAME], two), True, ["use a phone hotspot", "Everything works"])
expect("all good", run([CABLE, WIFI], two), True, ["No login was sent", "2 of 2 chosen cameras", "stayed on"])
expect("nobody at the address", run([CABLE], two, rtsp=dead), False, ["Nothing answers at 127.0.0.1"])
expect("something else at the address", run([CABLE], two, rtsp=web), False, ["does not talk like a camera recorder"])
expect("internet address refused", run([CABLE], two, addresses=["8.8.8.8"]), False, ["not an address of a recorder"])
expect("no address known", run([CABLE], two, addresses=[]), False, ["I need the address"])
expect("address from the program", run([CABLE], dict(two, recorders=["127.0.0.1"]), addresses=[]), True, ["Everything works"])
expect("typed address", run([CABLE], two, addresses=[], typed="127.0.0.1"), True, ["Everything works"])
expect("find without yes", run([CABLE], two, addresses=[], find=True, typed="no"), False, ["Nobody typed yes"])
expect("program closed", run([CABLE], None), False, ["Open START.bat"])
expect("practice", run([CABLE], dict(two, mode="practice")), False, ["practice videos"])
expect("no login yet", run([CABLE], dict(step="start", mode=None, wall=[])), False, ["No login yet"])
expect("login refused", run([CABLE], running(dict(cam(1, False), refused=True))), False, ["refused the login", "35 minutes"])
expect("choose cameras first", run([CABLE], dict(step="choose", mode="real", wall=[1, 2, 3])), False, ["3 cameras sent a picture"])
expect("one camera off", run([CABLE], running(cam(1), cam(2, False))), False, ["1 of 2 chosen", "Camera 2: no picture", "Not steady"])
expect("no camera works", run([CABLE], running(cam(1, False))), False, ["No camera gives a picture"])
def off(): status["cameras"][0]["working"] = False
expect("camera drops out", run([CABLE], running(cam(1), cam(2)), change=off), False, ["Not steady", "Camera 1", "1 breaks"])
def shut(): global status; status = dict(step="start")
expect("program closed while watching", run([CABLE], running(cam(1)), change=shut), False, ["closed or stopped counting"])

mine = ip("127.0.0.1/24"); cc.RTSP = good; t = time.time(); net, found = cc.look_around(mine)
expect("looking around stays on its own network", (True, f"{net} {len(found)} {time.time() - t:.0f}"), True, ["127.0.0.0/24"])
saved = json.loads(cc.RESULT.read_text()); expect("result file", (saved["ok"], json.dumps(saved)), False, ["passed", "steps"])
expect("no login in the question", (True, " ".join(asked)), True, ["OPTIONS rtsp://127.0.0.1"])
if any("uthorization" in a or "@" in a for a in asked): fails += 1; print("FAIL a login was sent")
print("ALL PASS" if not fails else f"{fails} FAILED"); sys.exit(bool(fails))
