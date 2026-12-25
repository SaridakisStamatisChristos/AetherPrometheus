"""Smoke-test the local HTTP surface with a real campaign snapshot."""
import json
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
    finally:
        server.shutdown()
        server.server_close()
