"""Train YOLO11-seg on Intel Arc with CPU NMS during validation."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import torch
from ultralytics import YOLO

from xpu_cpu_nms import enable_cpu_nms_for_xpu


def main() -> None:
    parser = argparse.ArgumentParser()
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--smoke", action="store_true", help="1 epoch, 1 percent of train images")
    choice.add_argument("--full", action="store_true", help="start a new 100-epoch full run")
    choice.add_argument("--resume", action="store_true", help="resume a run from last.pt")
    parser.add_argument("--run-id", help="name of the run; default is I-02-xpu for full/resume")
    args = parser.parse_args()

    run_id = args.run_id or ("I-smoke-xpu-640" if args.smoke else "I-02-xpu")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", run_id):
        raise SystemExit("--run-id may contain only letters, numbers, dashes, and underscores")
    run_dir = Path("runs/segment/runs") / run_id

    if not torch.xpu.is_available():
        raise SystemExit("Intel XPU unavailable in this Python environment")
    enable_cpu_nms_for_xpu()

    if args.resume:
        checkpoint = run_dir / "weights/last.pt"
        if not checkpoint.is_file():
            raise SystemExit(f"Resume checkpoint not found: {checkpoint}")
        YOLO(str(checkpoint)).train(resume=True, device="xpu:0", workers=0)
        return

    if run_dir.exists():
        raise SystemExit(f"Run directory already exists: {run_dir}. Choose a new --run-id or use --resume.")

    YOLO("yolo11s-seg.pt").train(
        data="configs/alphadent-4class.yaml",
        epochs=1 if args.smoke else 100,
        imgsz=640,
        batch=2,
        fraction=0.01 if args.smoke else 1.0,
        seed=42,
        patience=20,
        device="xpu:0",
        workers=0,
        cache=False,
        amp=False,
        project="runs",
        name=run_id,
        exist_ok=False,
    )


if __name__ == "__main__":
    main()
