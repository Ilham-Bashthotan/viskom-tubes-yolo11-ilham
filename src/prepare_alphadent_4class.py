"""Audit extracted AlphaDent and create reproducible four-class YOLO-seg labels.

Run from any directory: python src/prepare_alphadent_4class.py
The original dataset is never edited. Images are hard-linked to avoid a 5 GB copy.
"""

from __future__ import annotations

import collections
import json
import math
import os
import re
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
ORIGINAL = PROJECT / "data" / "AlphaDent-original"
DERIVED = PROJECT / "data" / "AlphaDent-4class"
CONFIG = PROJECT / "configs" / "alphadent-4class.yaml"
REPORT = PROJECT / "reports" / "dataset-audit.json"
INVALID = PROJECT / "reports" / "invalid-polygons.tsv"
NAMES = ["Abrasion", "Filling", "Crown", "Caries"]


def main() -> None:
    if not (ORIGINAL / "images" / "train").is_dir():
        raise SystemExit(f"Original images not found: {ORIGINAL}")
    if DERIVED.exists():
        raise SystemExit(f"Derived dataset already exists; refusing to overwrite: {DERIVED}")

    image_counts: dict[str, int] = {}
    original_counts: collections.Counter[str] = collections.Counter()
    mapped_counts: collections.Counter[str] = collections.Counter()
    patients: dict[str, set[str]] = {"train": set(), "valid": set()}
    invalid: list[tuple[str, int, str]] = []
    empty_labels: dict[str, int] = {}
    converted: dict[str, dict[str, str]] = {"train": {}, "valid": {}}

    for split in ("train", "valid"):
        images = sorted((ORIGINAL / "images" / split).glob("*.jpg"))
        labels = sorted((ORIGINAL / "labels" / split).glob("*.txt"))
        image_stems = {p.stem for p in images}
        label_stems = {p.stem for p in labels}
        if image_stems != label_stems:
            raise SystemExit(
                f"Unmatched images/labels in {split}: "
                f"images_only={len(image_stems - label_stems)}, "
                f"labels_only={len(label_stems - image_stems)}"
            )
        image_counts[split] = len(images)
        empty_labels[split] = 0
        for label in labels:
            patient = re.match(r"p\d+", label.name)
            if patient is None:
                raise SystemExit(f"Cannot identify patient from {label}")
            patients[split].add(patient.group())
            output_lines: list[str] = []
            for line_no, line in enumerate(label.read_text(encoding="utf-8-sig").splitlines(), 1):
                parts = line.split()
                if not parts:
                    continue
                try:
                    original_id = int(parts[0])
                    coords = [float(value) for value in parts[1:]]
                except (ValueError, IndexError) as exc:
                    raise SystemExit(f"Unparseable label {label}:{line_no}: {exc}") from exc
                if not 0 <= original_id <= 8:
                    raise SystemExit(f"Class ID out of range at {label}:{line_no}")
                original_counts[f"{split}:{original_id}"] += 1
                if len(coords) < 6 or len(coords) % 2 or not all(
                    math.isfinite(value) and 0 <= value <= 1 for value in coords
                ):
                    invalid.append((str(label.relative_to(ORIGINAL)), line_no, "invalid polygon coordinates"))
                    continue
                points = list(zip(coords[::2], coords[1::2]))
                area = abs(
                    sum(x * y2 - x2 * y for (x, y), (x2, y2) in zip(points, points[1:] + points[:1]))
                ) / 2
                if area < 1e-10:
                    invalid.append((str(label.relative_to(ORIGINAL)), line_no, "zero-area polygon"))
                    continue
                mapped_id = original_id if original_id < 3 else 3
                mapped_counts[f"{split}:{mapped_id}"] += 1
                output_lines.append(" ".join([str(mapped_id), *parts[1:]]))
            if not output_lines:
                empty_labels[split] += 1
            converted[split][label.name] = "\n".join(output_lines) + ("\n" if output_lines else "")

    if patients["train"] & patients["valid"]:
        raise SystemExit("Patient IDs overlap between train and valid")
    image_counts["test"] = len(list((ORIGINAL / "images" / "test").glob("*.jpg")))

    for split in ("train", "valid"):
        (DERIVED / "labels" / split).mkdir(parents=True)
        (DERIVED / "images" / split).mkdir(parents=True)
        for source in (ORIGINAL / "images" / split).glob("*.jpg"):
            os.link(source, DERIVED / "images" / split / source.name)
    for split, files in converted.items():
        for filename, contents in files.items():
            (DERIVED / "labels" / split / filename).write_text(contents)

    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(
        f"path: {DERIVED.relative_to(PROJECT)}\n"
        "train: images/train\n"
        "val: images/valid\n"
        "names:\n"
        + "".join(f"  {idx}: {name}\n" for idx, name in enumerate(NAMES))
    )
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    summary = {
        "source": str(ORIGINAL),
        "derived": str(DERIVED),
        "image_storage": "hard links to original images (same filesystem)",
        "images": image_counts,
        "patients": {split: len(ids) for split, ids in patients.items()},
        "patient_overlap": 0,
        "original_objects": dict(sorted(original_counts.items())),
        "mapped_objects": dict(sorted(mapped_counts.items())),
        "invalid_polygons_dropped": len(invalid),
        "empty_labels_after_conversion": empty_labels,
        "class_mapping": {str(idx): min(idx, 3) for idx in range(9)},
    }
    REPORT.write_text(json.dumps(summary, indent=2) + "\n")
    INVALID.write_text("label_file\tline\treason\n" + "".join(f"{p}\t{n}\t{reason}\n" for p, n, reason in invalid))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
