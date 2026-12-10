# YOLO11-seg untuk AlphaDent

Eksperimen Ilham untuk segmentasi instans empat kelas AlphaDent: Abrasion, Filling, Crown, dan Caries. [Panduan dan laporan progres](docs/02-panduan-dan-laporan-progres-ilham-yolo11.md) menjelaskan pemilihan data, pemetaan kelas, protokol, hasil uji, dan status training.

## Isi repo

- `src/prepare_alphadent_4class.py`: audit dan konversi label sembilan kelas menjadi empat kelas.
- `configs/alphadent-4class.yaml`: konfigurasi dataset hasil konversi.
- `src/run_baseline_xpu.py`: training YOLO11-seg pada Intel Arc/XPU dengan NMS validasi di CPU.
- `src/run_baseline_local.sh`: jalur CPU.
- `src/validate_alphadent_640.py`: pembandingan validasi checkpoint pada XPU dan CPU.
- `reports/`: ringkasan audit dataset dan versi lingkungan CPU.

Dataset, environment Python, bobot, checkpoint, hasil run, log, dan PDF unduhan sengaja diabaikan oleh Git. Unduh [AlphaDent](https://zenodo.org/records/16582489) sendiri dan letakkan arsipnya sebagai `dataset.zip`. Arsip asli dipertahankan; skrip konversi membuat salinan empat kelas di `data/` menggunakan hard link. Lihat [panduan](docs/02-panduan-dan-laporan-progres-ilham-yolo11.md) sebelum menjalankan konversi dan training.

## Hasil utama

Run `I-03-xpu` selesai **100 epoch dalam 9,124 jam** pada 10 Desember 2026. Validasi akhir `best.pt` pada 83 gambar memberi **mask mAP50–95 0,446** dan **box mAP50–95 0,495**. Kelas Caries memiliki mask AP50 0,340, mask AP50–95 0,107, dan recall mask 0,299. Lihat [ringkasan lengkap](reports/I-03-xpu-summary.md), [CSV per epoch](reports/I-03-xpu-results.csv), dan [kurva training](reports/I-03-xpu-results.png). Angka ini berasal dari **validasi**, bukan test resmi.

## Menjalankan run baru pada laptop Intel Arc yang sudah disiapkan

Jalankan dari root proyek dengan environment `.venv-xpu` yang berisi PyTorch XPU dan Ultralytics. Pada laptop yang diuji, konfigurasi training adalah `yolo11s-seg.pt`, `imgsz=640`, `batch=2`, `epochs=100` maksimum, `patience=20`, dan `seed=42`.

```bash
set -o pipefail
mkdir -p runs
.venv-xpu/bin/python -u src/run_baseline_xpu.py --full --run-id I-04-xpu 2>&1 | tee runs/I-04-xpu.log
```

Jika run baru sudah menyimpan `runs/segment/runs/I-04-xpu/weights/last.pt`, lanjutkan setelah proses lama berhenti:

```bash
.venv-xpu/bin/python -u src/run_baseline_xpu.py --resume --run-id I-04-xpu 2>&1 | tee -a runs/I-04-xpu.log
```

Percobaan `I-02-xpu` pada 9 Desember 2026 terputus sebelum checkpoint pertama. `I-03-xpu` sudah selesai, sehingga jangan menjalankannya lagi dengan `--resume`. Gunakan ID baru untuk eksperimen berikutnya dan catat di laporan.

Sumber: [dataset AlphaDent](https://zenodo.org/records/16582489), [kode penulis AlphaDent](https://github.com/ZFTurbo/AlphaDent), [YOLO11 Ultralytics](https://docs.ultralytics.com/models/yolo11/), dan [PyTorch XPU](https://docs.pytorch.org/docs/stable/notes/get_start_xpu.html). Proyek ini merupakan implementasi eksperimen lokal, bukan salinan kode training AlphaDent.
