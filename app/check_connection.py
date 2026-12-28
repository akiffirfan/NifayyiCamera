"""Connection check: is the cable in, does the recorder answer, do the pictures keep coming?

CHECK-CONNECTION.bat runs it. It goes step by step and stops at the first thing that does not work:
  1 the cable   2 this laptop's address   3 the recorder answers   4 the login   5 the pictures   6 ten quiet minutes

It only looks. It changes no setting of Windows, the switch or the recorder.
It never asks for, reads or shows a password: steps 3 to 6 use a question without a login, and what the program on this
laptop (START.bat) already knows. The result is also written to data/connection.json. That file holds the recorder's
address, so it stays on this laptop.
"""
import argparse, ipaddress, json, socket, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

import psutil

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path.insert(0, str(HERE))
RESULT = ROOT / "data" / "connection.json"
PAGE_PORT = 8766
RTSP = 554
SHORT_GAP = 10                                       # a break of up to 10 seconds is normal now and then
LEAST_WORKING = .99
SHARED = ipaddress.ip_network("169.254.0.0/16")      # what Windows gives itself when nobody hands out an address


class Stop(Exception):
    """The step that failed, in words the person can act on."""


# ---------------------------------------------------------------- what this laptop has
def adapters():
    """The network parts of this laptop: name, kind (cable, wifi or phone), up, addresses with their range."""
    ask = ("Get-NetAdapter -Physical | Select-Object Name,InterfaceDescription,PhysicalMediaType | ConvertTo-Json -Compress")
    try:
        out = subprocess.run(["powershell.exe", "-NoProfile", "-Command", ask], capture_output=True, text=True, timeout=30,
                             creationflags=0x08000000).stdout
        listed = json.loads(out); listed = listed if isinstance(listed, list) else [listed]
    except (OSError, ValueError, subprocess.SubprocessError): listed = []
    if not listed: listed = [dict(Name=n, InterfaceDescription=n, PhysicalMediaType="") for n in psutil.net_if_addrs()
                             if any(w in n.lower() for w in ("ethernet", "wi-fi", "wifi", "wlan")) and "vethernet" not in n.lower()]
    up, addresses, found = psutil.net_if_stats(), psutil.net_if_addrs(), []
    for a in listed:
        name = a["Name"]; words = f"{name} {a['InterfaceDescription']} {a['PhysicalMediaType']}".lower()
        kind = ("phone" if any(w in words for w in ("remote ndis", "rndis", "apple mobile")) else
                "wifi" if any(w in words for w in ("802.11", "wi-fi", "wireless")) else
                "other" if "bluetooth" in words else "cable")
        ranges = [ipaddress.ip_interface(f"{x.address}/{x.netmask or '255.255.255.0'}") for x in addresses.get(name, [])
                  if x.family == socket.AF_INET]
        found.append(dict(name=name, kind=kind, up=bool(up.get(name) and up[name].isup), ranges=ranges))
    return found


def program(port):
    """What the program on this laptop says about itself. None = it is not running."""
    try:
        with urlopen(f"http://127.0.0.1:{port}/status", timeout=10) as r: return json.loads(r.read())
    except (OSError, ValueError): return None


# ---------------------------------------------------------------- asking a recorder
def answers(address, source=None, timeout=4):
    """Asks "are you there?" the way a video player does, without a login. True = it speaks the camera language (RTSP)."""
    with socket.create_connection((address, RTSP), timeout, source_address=(source, 0) if source else None) as s:
        s.settimeout(timeout)
        s.sendall(f"OPTIONS rtsp://{address}:{RTSP}/ RTSP/1.0\r\nCSeq: 1\r\nUser-Agent: smart-camera\r\n\r\n".encode())
        return s.recv(200).startswith(b"RTSP/")


def look_around(mine, timeout=.6):
    """Which addresses on the cable's own network answer on the camera port. One short knock each, nothing else."""
    net = mine.network if mine.network.prefixlen >= 24 else ipaddress.ip_network(f"{mine.ip}/24", strict=False)
    def knock(ip):
        try: socket.create_connection((str(ip), RTSP), timeout, source_address=(str(mine.ip), 0)).close(); return str(ip)
        except OSError: return None
    with ThreadPoolExecutor(32) as pool: return net, [a for a in pool.map(knock, [h for h in net.hosts() if h != mine.ip]) if a]


# ---------------------------------------------------------------- the steps
class Check:
    def __init__(self, port, minutes, addresses, find):
        self.port, self.minutes, self.addresses, self.find, self.steps, self.cable = port, minutes, addresses, find, [], None
        self.recorders, self.cameras = [], []

    def say(self, mark, step, text):
        self.steps.append(dict(step=step, result=mark, text=text)); print(f"[{mark:^4}] {text}", flush=True)

    def ask(self, question):
        """Typed by a person at this window. Nothing typed = no."""
        try: return input(question).strip()
        except EOFError: return ""

    def link(self, parts):
        cables = [a for a in parts if a["kind"] == "cable"]
        if not cables: raise Stop("This laptop shows no network socket. Is a driver missing? Tell Akif's main Claude.")
        self.cable = next((a for a in cables if a["up"] and any(r not in SHARED for r in a["ranges"])), None) or \
            next((a for a in cables if a["up"]), None)
        if not self.cable:
            wifi = any(a["kind"] == "wifi" and a["up"] for a in parts)
            raise Stop("No cable is connected." + (" Only Wi-Fi is on, and Wi-Fi does not reach the cameras." if wifi else "") +
                       " Push both ends in until they click. A small light next to the socket should go on.")
        self.say("OK", "link", "The cable is connected.")

    def address(self, parts):
        for _ in range(10):                           # after plugging in, the address can take some seconds
            real = [r for r in self.cable["ranges"] if r not in SHARED]
            if real: break
            time.sleep(1); fresh = next((a for a in adapters() if a["name"] == self.cable["name"]), None)
            if fresh: self.cable = fresh
        if not real:
            raise Stop("The camera network gave this laptop no address. Try the cable once more. If it stays like this, stop "
                       "and tell Akif's main Claude. Do not type an address into Windows by hand.")
        self.mine = real[0]; self.say("OK", "address", f"This laptop has the address {self.mine.ip} on the cable.")
        for a in parts:
            if a["up"] and a["kind"] in ("wifi", "phone") and any(r not in SHARED and r.network.overlaps(self.mine.network) for r in a["ranges"]):
                self.say("NOTE", "address", "Wi-Fi and the cable use the same kind of address, so the laptop can mix them up. "
                         "Turn this Wi-Fi off and use a phone hotspot for Claude.")

    def which(self, status):
        given = self.addresses or (status or {}).get("recorders") or []
        if not given and self.find:
            if self.ask("Look for recorders on the cable's own network? It knocks once on each address. Type yes: ").lower() != "yes":
                raise Stop("Nobody typed yes, so I did not look.")
            net, found = look_around(self.mine)
            if not found: raise Stop(f"Nothing on {net} answers like a recorder. The recorder may be on the other network. Ask the CCTV man for its address.")
            self.say("NOTE", "recorder", f"These answer on the cable's network: {', '.join(found)}. Cameras can answer too. The right "
                     "address is on the recorder's own screen, under Network > TCP/IP.")
            given = found if len(found) == 1 else []
        if not given: given = self.ask("Address of the recorder (two recorders: a space between them): ").replace(",", " ").split()
        if not given:
            raise Stop("I need the address of the recorder. It is on the recorder's own screen, under Network > TCP/IP. "
                       "Then open CHECK-CONNECTION.bat and type it.")
        for a in given:
            try: ok = ipaddress.IPv4Address(a).is_private
            except ValueError: ok = False
            if not ok: raise Stop(f"{a} is not an address of a recorder on the cable. It should look like 192.168.1.108.")
        self.recorders = given

    def recorder(self):
        for a in self.recorders:
            far = ipaddress.ip_address(a) not in self.mine.network and not ipaddress.ip_address(a).is_loopback
            try: speaks = answers(a, None if ipaddress.ip_address(a).is_loopback else str(self.mine.ip))
            except OSError:
                raise Stop(f"Nothing answers at {a}. Check the address on the recorder's own screen." +
                           (f" It is outside the cable's network ({self.mine.network}), so this socket may belong to another network." if far else ""))
            if not speaks: raise Stop(f"Something answers at {a}, but it does not talk like a camera recorder. Check the address.")
            self.say("OK", "recorder", f"The recorder at {a} answers. No login was sent.")

    def login(self, s):
        if not s: raise Stop("The program is not running. Open START.bat, choose The real cameras and type the login there. Then run this check again.")
        if s.get("step") == "starting": raise Stop("The program is still starting. Wait a minute, then run this check again.")
        if s.get("mode") == "practice": raise Stop("The program is showing the practice videos. Choose The real cameras on the page, then run this check again.")
        if any(c.get("refused") for c in s.get("cameras") or []):
            raise Stop("The recorder refused the login. Do not try again and again: five wrong logins lock the recorder. "
                       "Ask the person who made the login, and wait 35 minutes.")
        if s.get("mode") != "real" or not (s.get("wall") or s.get("cameras")):
            raise Stop("No login yet. Type the recorder's address and the view-only login on the page (START.bat). Then run this check again.")
        self.say("OK", "login", "The recorder accepted the login.")

    def pictures(self, s):
        if s["step"] != "run":
            raise Stop(f"{len(s['wall'])} cameras sent a picture. Now choose the cameras on the page and press Start counting. "
                       "Then run this check again.")
        for _ in range(20):                           # the first pictures can take a moment
            off = [c for c in s["cameras"] if not c["working"]]
            if not off: break
            time.sleep(1.5); s = program(self.port) or s
        if len(off) == len(s["cameras"]): raise Stop("No camera gives a picture. " + self.why(off))
        self.say("OK", "pictures", f"{len(s['cameras']) - len(off)} of {len(s['cameras'])} chosen cameras give a picture.")
        if off: self.say("NOTE", "pictures", self.why(off))

    @staticmethod
    def why(cameras): return " ".join(f"{c['name']}: {c['state'].rstrip('.')}." for c in cameras)

    def steady(self):
        print(f"       Now watching for {self.minutes:g} minutes. Leave the cable alone.", flush=True)
        begin = last = time.time(); told = 0; seen = {}
        while time.time() - begin < self.minutes * 60:
            time.sleep(min(2, self.minutes * 60 / 5)); now = time.time(); s = program(self.port)
            if not s or s.get("step") != "run": raise Stop("The program was closed or stopped counting while I was watching.")
            for c in s["cameras"]:
                k = seen.setdefault(c["cam"], dict(name=c["name"], on=0.0, off=0.0, gap=0.0, longest=0.0, breaks=0))
                if c["working"]: k["on"] += now - last; k["gap"] = 0.0
                else:
                    if not k["gap"]: k["breaks"] += 1
                    k["off"] += now - last; k["gap"] += now - last; k["longest"] = max(k["longest"], k["gap"])
            last = now
            if (now - begin) // 60 > told: told += 1; print(f"       {told} min: {sum(1 for c in s['cameras'] if c['working'])} of {len(s['cameras'])} cameras working", flush=True)
        self.cameras = [dict(name=k["name"], working=round(k["on"] / max(.1, k["on"] + k["off"]), 3), breaks=k["breaks"],
                             longest=round(k["longest"])) for k in seen.values()]
        bad = [c for c in self.cameras if c["working"] < LEAST_WORKING or c["longest"] > SHORT_GAP]
        if bad:
            raise Stop("Not steady. " + " ".join(f"{c['name']}: picture {c['working']:.0%} of the time, {c['breaks']} breaks, "
                                                 f"the longest {c['longest']} seconds." for c in bad))
        self.say("OK", "steady", f"All {len(self.cameras)} cameras stayed on for {self.minutes:g} minutes.")

    def run(self):
        ok = False
        try:
            parts = adapters(); self.link(parts); self.address(parts)
            s = program(self.port); self.which(s); self.recorder()
            self.login(s); self.pictures(s); self.steady(); ok = True
        except Stop as e: self.say("STOP", "", str(e))
        passed = list(dict.fromkeys(x["step"] for x in self.steps if x["result"] == "OK"))
        out = dict(at=time.strftime("%Y-%m-%d %H:%M"), ok=ok, passed=passed, recorders=self.recorders, minutes=self.minutes,
                   cameras=self.cameras, steps=self.steps)
        RESULT.parent.mkdir(exist_ok=True); RESULT.write_text(json.dumps(out, indent=1), encoding="utf-8")
        print(f"\n{'Everything works.' if ok else 'Not finished.'} Passed: {', '.join(passed) or 'nothing yet'}.")
        print("For the log, write only this last part. Never write an address or a login there.")
        return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("address", nargs="*", help="address of the recorder, or of both recorders")
    ap.add_argument("--find", action="store_true", help="look for recorders on the cable's own network, after a typed yes")
    ap.add_argument("--minutes", type=float, default=10); ap.add_argument("--page", type=int, default=PAGE_PORT)
    a = ap.parse_args()
    sys.exit(0 if Check(a.page, a.minutes, a.address, a.find).run() else 1)


if __name__ == "__main__":
    main()
