"""Build an offline, self-contained packet explorer from replay.py --out."""
from base64 import b64encode
import csv
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
template = (root/"tools/story.html").read_text()
dataset = {}
for window in ("start","early","late","clean-start"):
    with (Path(sys.argv[1])/(window+".csv")).open() as f:
        dataset[window] = [[int(p["unit"]), int(p["read_end"]), int(p["write_end"]), int(p["margin"]),
                            float(p["ratio"]), int(p["offset"]), int(p["hit"]),
                            (int(p["source_next_ns"])-int(p["read_ns"]))/1000] for p in csv.DictReader(f)]
for name in ("margins","timeline"):
    template = template.replace("@@"+name.upper()+"@@", b64encode((root/"figures"/(name+".png")).read_bytes()).decode())
print(template.replace("@@DATA@@",json.dumps(dataset,separators=(",",":"))),end="")
