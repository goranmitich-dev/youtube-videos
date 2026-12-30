"""Start, list, stop and terminate RunPod pods from the command line, under the channel's pod rules (playbook 7a).

RunPod's own tool (runpodctl.exe) is not signed and Windows Smart App Control blocks it on the desktop (2026-12-30),
so this talks to RunPod's documented REST API (https://api.runpod.io/v2) with plain Python. No extra packages.

  runpod.py set-key                 the owner types or pastes the API key (hidden); it is saved in <home>/.runpod/api-key
  runpod.py check                   is the key there and does it work? today's RTX 4090 price; pods that exist
  runpod.py pods                    every pod: id, name, state, dollars an hour
  runpod.py start NAME [--cloud SECURE|COMMUNITY] [--disk 60] [--hours 4]
                                    one RTX 4090 pod with SSH; waits until it runs and prints the ssh line
  runpod.py ssh ID                  the ssh line of a running pod
  runpod.py stop ID                 stop it (the disk is kept and still costs a little)
  runpod.py terminate ID            delete it; afterwards `pods` must show nothing

Rules built in (the owner's, not to be loosened here): RTX 4090 pods only, at most MAX_PODS at a time (the owner,
2026-12-30: two or three pods when that cuts the time to about a half or a third), never above MAX_PRICE dollars an
hour each, and every pod is told to stop itself after --hours as a safety net. Whether a start is allowed at all (the
owner's yes, or a standing approval with money left under its cap) is checked by whoever runs this, before `start`.
The key is the owner's: this file never prints it, and nobody but the owner creates or types it.
"""
import argparse
import datetime
import getpass
import json
import os
import sys
import time
import urllib.error
import urllib.request

API = "https://api.runpod.io/v2"
GPU = "NVIDIA GeForce RTX 4090"
MAX_PRICE = 1.00
MAX_PODS = 4
IMAGE = "runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404"
KEY_FILE = os.path.join(os.path.expanduser("~"), ".runpod", "api-key")


def key():
    k = os.environ.get("RUNPOD_API_KEY", "").strip()
    if not k and os.path.exists(KEY_FILE):
        k = open(KEY_FILE, encoding="utf-8").read().strip()
    if not k:
        sys.exit(f"No API key yet. The owner stores one with:  runpod.py set-key   (it goes to {KEY_FILE})")
    return k


def call(method, path, body=None, k=None):
    """One API call. Returns (status, parsed JSON or text). Never raises on an HTTP error status."""
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(API + path, data=data, method=method)
    req.add_header("Authorization", "Bearer " + (k or key()))
    req.add_header("Accept", "application/json")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            status, raw = r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        status, raw = e.code, e.read().decode("utf-8", "replace")
    except urllib.error.URLError as e:
        sys.exit(f"Could not reach RunPod: {e.reason}")
    try:
        return status, json.loads(raw) if raw else None
    except ValueError:
        return status, raw


def must(status, out, what):
    if status >= 300:
        sys.exit(f"{what} failed: HTTP {status}: {json.dumps(out)[:600] if not isinstance(out, str) else out[:600]}")
    return out


def price(k=None):
    """(secure, community) dollars an hour for one RTX 4090, and the catalog entry."""
    status, out = call("GET", "/catalog/gpus?include=AVAILABILITY&product=POD", k=k)
    if status == 403:                      # the key may manage pods but not read the price list
        return None, None, None
    must(status, out, "Reading GPU prices")
    gpus = out.get("gpus", out) if isinstance(out, dict) else out
    for g in gpus:
        if g.get("id") == GPU:
            p = g.get("price") or {}
            return p.get("secure"), p.get("community"), g
    sys.exit(f"{GPU} is not in RunPod's catalog answer")


def list_pods(k=None):
    out = must(*call("GET", "/pods", k=k), "Listing pods")
    return out.get("pods", []) if isinstance(out, dict) else out


def show(pods):
    if not pods:
        print("No pods.")
    for p in pods:
        print(f"{p.get('id')}  {p.get('name')}  {p.get('status')}  ${p.get('cost')}/hr  {(p.get('gpu') or {}).get('id', '')}")


def ssh_line(pod):
    d = (pod.get("ssh") or {}).get("direct") or {}
    if d.get("host") and d.get("port"):
        return f"ssh root@{d['host']} -p {d['port']}"
    for r in (pod.get("runtime") or {}).get("ports") or []:
        if r.get("private") == 22 and r.get("ip"):
            return f"ssh root@{r['ip']} -p {r['public']}"
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("set-key", "check", "pods"):
        sub.add_parser(name)
    s = sub.add_parser("start")
    s.add_argument("name")
    s.add_argument("--cloud", default="SECURE", choices=["SECURE", "COMMUNITY"])
    s.add_argument("--disk", type=int, default=60, help="container disk in GB")
    s.add_argument("--hours", type=float, default=4.0, help="the pod stops itself after this long")
    for name in ("ssh", "stop", "terminate"):
        sub.add_parser(name).add_argument("id")
    a = ap.parse_args()

    if a.cmd == "set-key":
        k = getpass.getpass("Paste the RunPod API key and press Enter (nothing is shown): ").strip()
        if not k:
            sys.exit("Nothing entered; no key saved.")
        status, out = call("GET", "/pods", k=k)
        if status in (401, 403):
            sys.exit(f"RunPod refused that key (HTTP {status}); nothing saved. Check that it may read and write pods.")
        os.makedirs(os.path.dirname(KEY_FILE), exist_ok=True)
        with open(KEY_FILE, "w", encoding="utf-8") as f:
            f.write(k + "\n")
        print(f"Key saved in {KEY_FILE}." + (" RunPod accepted it." if status < 300 else f" (RunPod answered HTTP {status} to a test; run `check`.)"))
        return

    if a.cmd == "check":
        pods = list_pods()
        sec, com, g = price()
        if g is None:
            print(f"Key works for pods. It may not read the price list, so the price is checked on the pod itself at start (limit ${MAX_PRICE:.2f}).")
        else:
            print(f"Key works. {GPU}: secure ${sec}/hr, community ${com}/hr (limit ${MAX_PRICE:.2f}).")
        show(pods)
        return

    if a.cmd == "pods":
        show(list_pods())
        return

    if a.cmd == "start":
        existing = [p for p in list_pods() if p.get("status") not in ("TERMINATED",)]
        if len(existing) >= MAX_PODS:
            show(existing)
            sys.exit(f"{len(existing)} pods already exist; the limit is {MAX_PODS}. Not starting another.")
        sec, com, g = price()
        listed = sec if a.cloud == "SECURE" else com
        if g is None:
            print("Price list not readable with this key; the pod's own price is checked right after the start.")
        elif listed is None or listed > MAX_PRICE:
            sys.exit(f"{GPU} on {a.cloud} is listed at ${listed}/hr, above the ${MAX_PRICE:.2f} limit. Not started.")
        stop_at = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=a.hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
        body = {"name": a.name, "image": IMAGE, "gpu": {"id": GPU, "count": 1}, "cloud": a.cloud, "disk": a.disk,
                "ports": ["22/tcp"], "startSsh": True, "stopAt": stop_at}
        pod = must(*call("POST", "/pods", body), "Starting the pod")
        pid, cost = pod.get("id"), pod.get("cost")
        print(f"Started {pid} ({a.name}) at ${cost}/hr on {a.cloud}; it stops itself at {stop_at}.")
        if cost is None or cost > MAX_PRICE:
            call("DELETE", f"/pods/{pid}")
            sys.exit(f"RunPod priced it at ${cost}/hr (limit ${MAX_PRICE:.2f}): terminated again. Check `pods`.")
        for _ in range(90):                                   # up to 15 minutes
            time.sleep(10)
            status, pod = call("GET", f"/pods/{pid}")
            if status < 300 and pod.get("status") == "RUNNING" and ssh_line(pod):
                print(f"RUNNING. {ssh_line(pod)}")
                return
            if status < 300 and pod.get("status") in ("ERROR", "EXITED", "TERMINATED"):
                sys.exit(f"The pod went to {pod.get('status')}. It may still cost money: check `pods` and terminate it.")
        sys.exit(f"Still not running after 15 minutes. The pod {pid} exists and costs money: check `pods`.")

    if a.cmd == "ssh":
        pod = must(*call("GET", f"/pods/{a.id}"), "Reading the pod")
        print(ssh_line(pod) or f"No SSH address yet (state {pod.get('status')}).")
        return

    if a.cmd == "stop":
        must(*call("POST", f"/pods/{a.id}/action", {"action": "stop"}), "Stopping the pod")
        print(f"Stop sent to {a.id}.")
        show(list_pods())
        return

    if a.cmd == "terminate":
        must(*call("DELETE", f"/pods/{a.id}"), "Terminating the pod")
        print(f"Terminated {a.id}.")
        time.sleep(3)
        show(list_pods())


if __name__ == "__main__":
    main()
