"""Broker. The learner lives in an empty directory and talks only over pipes."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile


class Observer:
    def __init__(self, source=None, modules=(), frame_limit=8192):
        self.frame_limit = frame_limit
        self.home = tempfile.TemporaryDirectory()
        src = Path(self.home.name)/"observer.py"
        source = source or Path(__file__).with_name("observer.py")
        src.write_bytes(source.read_bytes())
        for module in modules:
            (src.parent / module.name).write_bytes(module.read_bytes())
        self.proc = subprocess.Popen([sys.executable,"-I","-S","-B",str(src)],
            cwd=self.home.name,env={},close_fds=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)

    def close(self):
        self.proc.stdin.close()
        self.proc.stdout.close()
        self.proc.wait(timeout=10)
        self.home.cleanup()
        if self.proc.returncode:
            raise RuntimeError("observer exited abnormally")

    def exchange(self,packet):
        print(json.dumps(packet),file=self.proc.stdin,flush=True)
        line=self.proc.stdout.readline(self.frame_limit)
        if not line.endswith("\n"):
            raise RuntimeError("invalid observer frame")
        return json.loads(line)

    def study(self,sensor,strategy="active",budget=16):
        packet=[17,3,budget,strategy]
        transcript=[]
        for _ in range(budget):
            question=self.exchange(packet)
            if set(question)!={"set"}:
                raise RuntimeError("expected intervention")
            row=question["set"]
            if not valid(row,17):
                raise ValueError("invalid state")
            packet=sensor(row)
            if not valid(packet,17):
                raise ValueError("invalid reading")
            transcript.append((row,packet))
        model=self.exchange(packet)
        if model.get("status") not in ("proposed","contradicted","incomplete"):
            raise ValueError("invalid submission")
        if model["status"]=="proposed":
            axes=model["offsets"]
            if (len(axes)>4 or axes!=sorted(set(axes)) or
                    not all(type(d) is int and -8<=d<=8 for d in axes)
                    or not valid(model["outputs"],3**len(axes))):
                raise ValueError("malformed model")
        return model,transcript


def valid(row,n):
    return isinstance(row,list) and len(row)==n and all(type(x) is int and 0<=x<3 for x in row)
