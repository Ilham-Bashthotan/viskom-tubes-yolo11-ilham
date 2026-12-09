"""Print the Python and vision runtime versions used for an experiment."""

import importlib
import platform
import sys


def describe_module(name: str) -> None:
    try:
        module = importlib.import_module(name)
    except ImportError:
        print(f"{name}: belum terpasang")
        return
    print(f"{name}: {getattr(module, '__version__', 'versi tidak tersedia')}")
    if name == "torch":
        print(f"torch.cuda.available: {module.cuda.is_available()}")
        if module.cuda.is_available():
            print(f"torch.cuda.device: {module.cuda.get_device_name(0)}")


print(f"Python: {sys.version.split()[0]}")
print(f"Platform: {platform.platform()}")
for package in ("torch", "ultralytics", "cv2"):
    describe_module(package)
