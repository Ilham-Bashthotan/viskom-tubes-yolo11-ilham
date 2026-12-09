"""Recheck the saved XPU smoke checkpoint at 640 px, optionally on CPU."""
import argparse
import sys
import time
from pathlib import Path

from ultralytics import YOLO

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))

parser = argparse.ArgumentParser()
parser.add_argument("--device", choices=["xpu:0", "cpu"], required=True)
args = parser.parse_args()

if args.device == "xpu:0":
    from xpu_cpu_nms import enable_cpu_nms_for_xpu
    enable_cpu_nms_for_xpu()

name = "I-smoke-xpu-640-hybridval-recheck" if args.device == "xpu:0" else "I-smoke-xpu-640-cpuval-recheck"
started = time.perf_counter()
metrics = YOLO(str(PROJECT / "runs/segment/runs/I-smoke-xpu-640/weights/best.pt")).val(
    data=str(PROJECT / "configs/alphadent-4class.yaml"),
    imgsz=640,
    batch=2,
    device=args.device,
    workers=0,
    plots=False,
    project=str(PROJECT / "runs/segment/runs"),
    name=name,
    exist_ok=False,
)
print(f"VALIDATION_WALL_SECONDS={time.perf_counter()-started:.3f}", flush=True)
print(f"VALIDATION_RESULTS={metrics.results_dict}", flush=True)
