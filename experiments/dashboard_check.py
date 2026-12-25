"""Smoke-test the local HTTP surface with a real campaign snapshot."""
import json
import shutil
import subprocess
from urllib.request import urlopen
from observatory import serve


def check(path):
    server = serve(path,0)
    try:
        root = f"http://127.0.0.1:{server.server_port}"
        with urlopen(root,timeout=5) as response:
            assert b"Research observatory" in response.read()
        with urlopen(root+"/data",timeout=5) as response:
            snapshot = json.load(response)
            assert len(snapshot["ages"])==128
            assert snapshot["edges"]>640
            assert any(r["links"] for r in snapshot["claims"])
            assert any(r["actual"]!=r["predicted"] for r in snapshot["claims"] if r["witness"] is not None)
        if shutil.which("google-chrome"):
            page = subprocess.check_output(["google-chrome","--headless","--disable-gpu",
                "--virtual-time-budget=5000","--dump-dom",root],text=True,timeout=30)
            assert 'data-id="640"' in page and '<polyline stroke-width="3"' in page and '>Connected · local</span>' in page
            print("V10 browser rendered live data")
    finally:
        server.shutdown()
        server.server_close()
