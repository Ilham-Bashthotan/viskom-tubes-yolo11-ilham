#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
exec .venv/bin/yolo segment train \
  model=yolo11s-seg.pt \
  data=configs/alphadent-4class.yaml \
  epochs=100 \
  imgsz=640 \
  batch=2 \
  seed=42 \
  patience=20 \
  device=cpu \
  workers=0 \
  cache=False \
  amp=False \
  project=runs \
  name=I-01 \
  exist_ok=False
