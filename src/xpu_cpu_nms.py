"""Use CPU NMS for Intel XPU predictions, then return detections to XPU.

Ultralytics 8.4.230 times out during XPU NMS on this laptop, which truncates
validation batches. This patch affects only NMS; model training/inference
forward passes remain on Intel XPU.
"""
from __future__ import annotations

from functools import wraps

from ultralytics.utils import nms


def enable_cpu_nms_for_xpu() -> None:
    original = nms.non_max_suppression
    if getattr(original, "_cpu_nms_for_xpu", False):
        return

    @wraps(original)
    def wrapper(prediction, *args, **kwargs):
        tensor = prediction[0] if isinstance(prediction, (list, tuple)) else prediction
        if tensor.device.type != "xpu":
            return original(prediction, *args, **kwargs)
        kwargs.setdefault("max_time_img", 10.0)
        output = original(tensor.cpu(), *args, **kwargs)
        if isinstance(output, tuple):
            return tuple([[item.to(tensor.device) for item in group] for group in output])
        return [item.to(tensor.device) for item in output]

    wrapper._cpu_nms_for_xpu = True
    nms.non_max_suppression = wrapper
