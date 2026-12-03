"""Compare paired benchmark reports without noisy hard latency gates."""
import json
import sys
from pathlib import Path

def main():
    a,b=(json.loads(Path(path).read_text()) for path in sys.argv[1:])
    for key in ("python","platform","marimo","pillow"):
        if a[key]!=b[key]:
            raise ValueError("incompatible environment: "+key)
    report={}
    for name,before in a["workloads"].items():
        after=b["workloads"][name]
        report[name]={"baseline_seconds":before["median_seconds"],"optimized_seconds":after["median_seconds"],
                      "speedup":before["median_seconds"]/after["median_seconds"],
                      "baseline_peak_python_bytes":before["peak_python_bytes"],
                      "optimized_peak_python_bytes":after["peak_python_bytes"]}
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()
