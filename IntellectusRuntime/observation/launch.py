"""Local bootstrap. Connectivity affects tool availability, never model routing."""
from contextlib import closing
from http.client import HTTPConnection
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
from time import sleep
import webbrowser

from colibri import Colibri, MODEL
from mcp_host import Host, endpoint
from mcp_proxy import defaults
from temporal import GSON


def connected():
    # A TCP handshake only. No prompts, credentials or model requests.
    try:
        with socket.create_connection(("1.1.1.1",443),timeout=2):
            return True
    except OSError:
        return False


def running():
    conn = HTTPConnection("127.0.0.1",8000,timeout=3)
    try:
        headers = {}
        if os.getenv("COLI_API_KEY"):
            headers["Authorization"] = "Bearer "+os.environ["COLI_API_KEY"]
        conn.request("GET","/v1/models",headers=headers)
        response = conn.getresponse()
        if response.status != 200 or not any(m["id"]==MODEL for m in json.load(response)["data"]):
            raise RuntimeError("Expected local "+MODEL+" on port 8000. Check model and COLI_API_KEY.")
        return True
    except ConnectionRefusedError:
        return False
    finally:
        conn.close()


def ensure_model():
    if running():
        return
    script = Path(defaults()["colibri"]["command"][-1]).with_name("coli")
    print("Starting the installed Colibri configuration",flush=True)
    subprocess.run([sys.executable,script,"start","--background"],check=True,timeout=120)
    for _ in range(90):
        if running():
            return
        sleep(2)
    raise RuntimeError("Local Qwen did not become ready")


def serve(args):
    from console import Console
    online = not args.offline and connected()
    print("Online" if online else "Offline", "· local Qwen only",flush=True)
    home = args.karaf or os.getenv("KARAF_HOME")
    if not home and os.name == "nt":
        candidates = sorted(Path("C:/workspace/Intellectus-Karaf-qualification").glob("*/apache-karaf-4.4.13"))
        home = candidates[-1] if candidates else None
    if not home or not (Path(home)/"lib/boot").is_dir():
        raise SystemExit("Set KARAF_HOME to the local Apache Karaf distribution.")
    for cmd in ("node","java","javac"):
        if not shutil.which(cmd):
            raise SystemExit("Missing local prerequisite: "+cmd)
    if not GSON.is_file():
        raise SystemExit("Missing "+str(GSON))
    if not args.config:
        defaults()
    ensure_model()
    with closing(Host(Colibri(),endpoint(home,args.config,online),online)) as host:
        with Console(args.port,host=host) as server:
            url = "http://"+server.host+"/"
            observer = url+"#observer="+server.observer_key
            print(f"User view · {len(host.catalog)} MCP tools · {url}",flush=True)
            print("Private observation console · do not share this link · "+observer,flush=True)
            if not args.no_browser:
                webbrowser.open(observer)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
