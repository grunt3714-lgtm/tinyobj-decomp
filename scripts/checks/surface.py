"""Coverage judge (check `surface`): which functions the original objects define (nm), and which of them a parity
item checks. Reports reference_coverage (0..1) and the uncovered functions. Runs in the referee's copy."""
import glob
import json
import os
import re
import subprocess

defined = []
for o in sorted(glob.glob("orig/*.o")):
    out = subprocess.run(["nm", "--defined-only", o], capture_output=True, text=True, check=True).stdout
    defined += [ln.split()[-1] for ln in out.splitlines() if re.match(r"^[0-9a-f]+ T ", ln)]
yaml_text = open("swarm.yaml").read()
par = yaml_text.split("\nparity:", 1)[1] if "\nparity:" in yaml_text else ""
listed = set(re.findall(r"checks:\s*\[\s*match_(\w+)\s*\]", par))
uncovered = [f for f in defined if f not in listed]
json.dump({"status": "pass",
           "metrics": {"reference_coverage": (len(defined) - len(uncovered)) / max(1, len(defined))},
           "uncovered": uncovered},
          open(os.path.join(os.environ["SWARM_OUT"], "result.json"), "w"))
