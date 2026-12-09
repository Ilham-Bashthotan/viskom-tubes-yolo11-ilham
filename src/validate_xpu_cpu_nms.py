"""Validate the 320px XPU smoke checkpoint with CPU NMS."""
from ultralytics import YOLO

from xpu_cpu_nms import enable_cpu_nms_for_xpu


if __name__ == "__main__":
    enable_cpu_nms_for_xpu()
    YOLO("runs/segment/runs/I-smoke-xpu-01/weights/best.pt").val(
        data="configs/alphadent-4class.yaml",
        imgsz=320,
        batch=2,
        device="xpu:0",
        workers=0,
        project="runs",
        name="I-smoke-xpu-01-hybridval",
        exist_ok=True,
    )
