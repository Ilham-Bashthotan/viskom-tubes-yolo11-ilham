---
matkul: CII4Q3 Visi Komputer
proyek: DentalScan
penanggung_jawab: Ilham
bagian: YOLO11 instance segmentation dan dokumentasi progres
status: metode bersama ditetapkan; audit dataset berlangsung; training belum selesai
dibuat: 2026-12-08
---

# Laporan kerja Ilham — YOLO11-seg dan acuan metode kelompok

Dokumen ini mempunyai dua fungsi: **Bagian 1–2 untuk dibagikan kepada Kemas dan Wili** agar metode ketiga model seragam; **Bagian 3–7 untuk urutan kerja, hasil, dan progres Ilham pada YOLO11-seg**. Pengguna telah menetapkan metode pada Bagian 2 sebagai acuan, tanpa tahap kesepakatan tambahan. Hasil yang belum diukur harus ditulis **belum dijalankan**, bukan diisi angka perkiraan. Kode, konfigurasi, dan artefak eksperimen diletakkan di `/mnt/SharedData/Documents/coding/python/viskom tubes yolo v11`.

| Pertanyaan cepat untuk tim | Jawaban saat ini                                                                                                                                              |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Mengapa AlphaDent?         | Foto intraoral dengan polygon/mask per instans; cocok untuk *instance segmentation*.                                                                          |
| Kelas apa?                 | Baseline: **Abrasion, Filling, Crown, Caries**. Caries 1–6 digabung menjadi Caries; angka 1–6 adalah **lokasi menurut Black, bukan tingkat keparahan**.       |
| Apa yang harus sama?       | Versi dataset, daftar train/valid, pemetaan kelas dan urutan ID, bobot awal pretrained umum, `imgsz`, seed, epoch/aturan berhenti, augmentasi, dan evaluasi.  |
| Apa hasil utama?           | Mask AP50 dan recall kelas **Caries**, disertai precision Caries, mask mAP50–95 semua kelas, dan contoh kesalahan.                                            |
| Apa tugas Ilham?           | Audit data bersama tim, melatih/evaluasi YOLO11-seg, mengumpulkan konfigurasi dan progres.                                                                    |
| Bagaimana tanpa RTX?       | Training dilakukan **di laptop ini**. Periksa Intel Arc/XPU; jalur CPU tetap tersedia bila XPU belum siap. Tidak memakai Colab atau mesin lain untuk run ini. |

Landasan rinci ada di [tinjauan literatur](./catatan/02-tinjauan-literatur-dan-revisi-rencana-ilham.md). Sitasi, tautan daring, dan kegunaan tiap paper tersedia di [referensi ilham](<./referensi ilham/README.md>).

## Bagian bersama — 1. Konteks dan sasaran

Kelompok membandingkan YOLOv8, YOLO11, dan YOLO26 untuk *instance segmentation* kondisi gigi pada foto intraoral AlphaDent. Ilham bertanggung jawab atas eksperimen YOLO11 dan pengumpulan dokumentasi progres kelompok. Kemas menangani YOLOv8 dan template; Wili menangani YOLO26 dan format template. Pembagian ini mengikuti hasil diskusi kelompok; protokol pada Bagian 2 telah ditetapkan sebagai acuan kerja.

Target pribadi Ilham:

1. Menghasilkan satu baseline YOLO11-seg yang dapat dilatih dan dievaluasi ulang.
2. Menyerahkan konfigurasi, bobot, metrik, contoh prediksi, serta analisis kegagalan yang bisa dibandingkan dengan dua model lain.
3. Menyimpan riwayat keputusan dan progres kelompok untuk laporan teknis 4–8 halaman dan pernyataan kontribusi individu.

Rubrik resmi menuntut aplikasi berjalan, evaluasi kuantitatif dan kualitatif, kode yang dapat direproduksi, serta rincian kontribusi tiap anggota. [Lihat rubrik lokal] (berkas lokal tidak disertakan di repo) dan [notulensi asistensi](./catatan/01-notulensi-asistensi-final-project.md). Izin formal penggunaan segmentasi pada *track* Object Detection masih merupakan pertanyaan terbuka menurut notulensi; catat jawaban dosen/asisten ketika tersedia.

## Bagian bersama — 2. Protokol yang ditetapkan

**Cara memakai tabel:** kirim bagian ini kepada Kemas dan Wili sebagai protokol yang sudah ditetapkan. Empat kelas mengikuti baseline dalam [paper AlphaDent](https://arxiv.org/abs/2507.22512). `Filling` dan `Crown` adalah restorasi, sehingga tujuan aplikasi harus menjelaskan mengapa kondisi itu ikut ditampilkan. Pemetaan ID dari arsip: `0→0 Abrasion`, `1→1 Filling`, `2→2 Crown`, dan `3–8→3 Caries`.

| Keputusan                    | Protokol bersama                                                                                                                                                                              |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Tugas model                  | *Instance segmentation* untuk ketiga versi YOLO.                                                                                                                                              |
| Kelas                        | Empat kelas: Abrasion, Filling, Crown, Caries; enam subkelas karies AlphaDent digabung menjadi Caries.                                                                                        |
| Bobot awal                   | Bobot segmentasi pretrained umum sesuai masing-masing versi, bukan bobot yang sudah dilatih pada AlphaDent.                                                                                   |
| Skala model                  | Varian `s` untuk ketiga versi sebagai baseline.                                                                                                                                               |
| Pembagian data               | Split train/valid resmi AlphaDent; jangan menaruh foto pasien yang sama pada split berbeda. Test resmi tanpa label tidak dipakai untuk menghitung mAP lokal.                                  |
| Pengaturan training baseline | `imgsz=640`, maksimum `epochs=100`, `seed=42`, `patience=20`; gunakan augmentasi bawaan Ultralytics dan catat versi perangkat lunak. `Batch` disesuaikan dengan memori perangkat dan dicatat. |
| Metrik pemilihan             | Mask AP50, recall, dan precision kelas Caries; mask mAP50–95 seluruh kelas sebagai pendamping.                                                                                                |

Satu versi arsip, satu daftar file train/valid, dan satu pemetaan label harus dipakai ketiga anggota. Bobot awal harus berasal dari model segmentasi pretrained umum pada masing-masing versi. `Batch` boleh menyesuaikan memori perangkat, tetapi harus dicatat; jika `imgsz`, split, atau kelas berubah, hasilnya menjadi eksperimen lain. Waktu inferensi hanya layak dibandingkan jika prosedur dan perangkatnya sama.

**Mengapa bukan langsung dataset lain?** [DentalAI](https://datasetninja.com/dentalai) memiliki polygon dan merupakan kandidat evaluasi mask eksternal, tetapi kesetaraan area `Caries`/`Cavity` perlu diaudit dahulu. [Annotated Intraoral Image Dataset](https://zenodo.org/records/14827784) menandai **seluruh gigi berkaries dengan kotak**, sedangkan AlphaDent menandai area patologi; mAP kotak langsung di antara keduanya akan mengukur target yang berbeda. Uji luar dilakukan setelah model dibandingkan pada AlphaDent. [Rincian literatur dan batas perbandingan](./catatan/02-tinjauan-literatur-dan-revisi-rencana-ilham.md)

**Catatan metodologis:** paper AlphaDent menjelaskan bahwa train dan valid dibagi per pasien, tetapi validasi hanya berisi 83 gambar. Bagian 3 paper menyebut 135 gambar test, sedangkan diagram folder pada bagian 5 menyebut 121; label test resmi tertutup untuk leaderboard. Hitung jumlah aktual dari arsip dan jangan mengklaim metrik test lokal sebelum ada label/protokol resmi. Jika kelompok membuat test berlabel sendiri, lakukan sebelum melihat hasil model dan jaga pemisahan pasien. [Paper AlphaDent v2 lokal](https://arxiv.org/abs/2507.22512)

Pilihan bobot awal perlu dicatat persis. Skrip peneliti AlphaDent memulai training dari `yolov8x-seg.pt` lalu melatihnya pada AlphaDent. Bobot rilis AlphaDent sudah pernah melihat dataset tersebut, sehingga penggunaannya sebagai titik awal eksperimen pada data yang sama memerlukan audit kebocoran data. [Skrip training resmi](https://github.com/ZFTurbo/AlphaDent/blob/main/train.py)

## Bagian Ilham — 3. Kondisi awal dan pilihan komputasi

Pemeriksaan pada 2026-12-08:

| Item                | Temuan                                                                                                     | Dampak                                                                                                                                   |
| ------------------- | ---------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| Folder eksperimen   | Sudah ada dan berisi kerangka proyek                                                                       | Konfigurasi, kode audit, dan hasil training ditambahkan di sana                                                                          |
| Python sistem       | 3.14.7; `uv` juga menemukan Python 3.12.14 terpasang                                                       | Lingkungan proyek dibuat dengan Python 3.12.14                                                                                           |
| GPU                 | `nvidia-smi` tidak tersedia; `lspci` menunjukkan Intel Arc Graphics                                        | Tidak ada NVIDIA RTX lokal. Intel Arc berpotensi dipakai melalui PyTorch XPU, tetapi perlu runtime GPU dan build PyTorch XPU yang teruji |
| Paket Python sistem | `torch`, `ultralytics`, dan `opencv-python` belum ditemukan                                                | Dependensi dipasang terpisah di lingkungan `uv` proyek; catat versi aktual setelah pemasangan                                            |
| Dataset AlphaDent   | Arsip `dataset.zip` sudah diunduh dan lulus pemeriksaan CRC; audit awal serta konversi empat kelas selesai | Gunakan laporan audit dan konfigurasi hasil konversi, bukan YAML sembilan kelas asli                                                     |

Status ini menggambarkan mesin saat pemeriksaan, bukan lingkungan training akhir. Apabila training dilakukan di Colab atau mesin anggota lain, catat GPU, RAM, Python, PyTorch, Ultralytics, dan perangkat `device` dari lingkungan tersebut.

Lingkungan `uv` Python 3.12.14 telah dibuat pada `.venv/` dalam folder eksperimen. Instalasi awal dari indeks umum dihentikan karena menarik paket CUDA yang tidak diperlukan pada mesin ini. Instalasi dilanjutkan dengan build PyTorch CPU resmi. Pemeriksaan lingkungan dari `.venv` berhasil: PyTorch 2.15.0+cpu, Ultralytics 8.4.230, OpenCV 5.1.0.95, `torch.cuda.is_available() == False`, dan `torch.xpu.is_available() == False`. Jalur training GPU perlu dicatat sebagai lingkungan berbeda.

Pemeriksaan lanjutan 2026-12-09: Intel Arc Graphics Meteor Lake-H terdeteksi dengan driver kernel `i915` dan perangkat `/dev/dri/renderD128`. Setelah `intel-compute-runtime` dan `intel-graphics-compiler` dipasang, lingkungan terpisah `.venv-xpu` memakai PyTorch `2.15.0+xpu` dan berhasil mengenali satu XPU. Operasi tensor 512×512 serta satu epoch training YOLO11-seg berhasil berjalan pada `device=xpu:0`. PyTorch menjelaskan backend [XPU](https://docs.pytorch.org/docs/2.15/notes/get_start_xpu.html) dan Ultralytics menerima [`device=xpu:0`](https://docs.ultralytics.com/modes/train/#intel-gpu-training). Validasi ulang 640 px pada 83 gambar berhasil tanpa peringatan NMS setelah batas waktunya disesuaikan; waktunya 35,6 detik pada XPU dengan NMS CPU dan 43,4 detik pada CPU. Ini hanya satu uji validasi checkpoint smoke, belum membuktikan lama atau stabilitas training penuh. Run CPU `I-01` dihentikan atas permintaan Ilham setelah epoch pertama; checkpoint parsial dipertahankan.

### Jika laptop tidak mempunyai RTX

**Status saat ini:** training YOLO11 dilakukan **di laptop ini**. Lingkungan CPU `.venv` dan XPU `.venv-xpu` tersedia. Run CPU `I-01` hanya menghasilkan checkpoint parsial, sedangkan training penuh `I-03-xpu` telah selesai 100 epoch pada Intel Arc. Simpan `best.pt`, `last.pt`, `args.yaml`, dan `results.csv` di folder run lokal. Hasil validasi dan analisis awal `I-03-xpu` dicatat pada Tahap E dan tabel eksperimen di bawah.

Intel Arc di laptop memakai backend **XPU**, bukan CUDA. Uji pada 320 px menunjukkan NMS langsung di XPU mencapai batas waktu dan dapat melewatkan prediksi validasi. Pemindahan NMS ke CPU melalui `src/xpu_cpu_nms.py` membuat validasi 320 px selesai tanpa peringatan dan menghasilkan metrik identik dengan validasi CPU pada checkpoint yang sama. Pada uji awal 640 px ada satu peringatan NMS. Batas waktu NMS untuk jalur XPU kemudian dinaikkan menjadi 10 detik per gambar dan validasi ulang `src/validate_alphadent_640.py` selesai tanpa peringatan: **83 gambar, 871 objek**, box mAP50–95 **0,00437195** dan mask mAP50–95 **0** pada XPU maupun CPU (selisih box hanya pembulatan). Waktu total XPU dengan NMS CPU **35,6 detik**; CPU **43,4 detik**. Keduanya memakai checkpoint satu epoch dari 1% data train, 640 px, batch 2, dan `plots=False`, sehingga metrik akurasi ini **bukan hasil penelitian** dan selisih waktu satu kali validasi belum boleh diekstrapolasi ke 100 epoch training. Skrip `src/run_baseline_xpu.py --full` tetap perlu dipantau saat dijalankan karena stabilitas training panjang belum diuji.

Untuk mengulang pembandingan validasi dari folder eksperimen, jalankan kedua perintah ini secara bergantian (bukan bersamaan):

```bash
.venv-xpu/bin/python src/validate_alphadent_640.py --device xpu:0
.venv/bin/python src/validate_alphadent_640.py --device cpu
```

### Jika mendapat akses ke NVIDIA RTX

1. Periksa model GPU dan VRAM dengan `nvidia-smi`. Pasang build PyTorch **CUDA** yang cocok lewat [pemilih instalasi resmi](https://pytorch.org/get-started/locally/) dalam environment GPU tersendiri; paket `+cpu` di laptop saat ini tidak otomatis berubah menjadi CUDA.
2. Pastikan `torch.cuda.is_available()` bernilai `True` dan nama GPU benar. Pada Ultralytics, gunakan `device=0` untuk GPU pertama. Jalankan uji kecil lebih dulu untuk memastikan label dan mask benar.
3. Jalankan konfigurasi bersama, simpan checkpoint/log, lalu evaluasi pada split yang dibekukan. Jika memori GPU habis, turunkan `batch` terlebih dahulu. Perubahan `imgsz` perlu ditandai sebagai eksperimen berbeda dan disepakati ulang.

**Perbandingan yang adil:** metrik akurasi dari perangkat berbeda masih dapat dibahas bila data dan konfigurasi sama serta perangkat dicatat, tetapi angka kecepatan CPU, RTX, dan Colab tidak boleh dibandingkan langsung sebagai keunggulan arsitektur. Keputusan memakai CPU, XPU, atau CUDA harus berdasarkan pemeriksaan lingkungan nyata, bukan merek laptop saja.

## Bagian Ilham — 4. Urutan kerja pribadi

### Tahap A — Protokol bersama (selesai)

Protokol Bagian 2 telah ditetapkan. Bagikan konfigurasi dan [laporan audit data](<../reports/dataset-audit.json>) kepada anggota lain agar split, pemetaan kelas, dan penanganan polygon invalid identik. Path lokal pada YAML perlu disesuaikan di komputer masing-masing tanpa mengubah daftar gambar/label.

### Tahap B — Siapkan lingkungan dan kerangka kode (lingkungan CPU sudah selesai)

Buat lingkungan Python terpisah, pasang dependensi yang sesuai perangkat, lalu simpan versi aktual. Struktur minimal yang disarankan:

```text
viskom tubes yolo v11/
├── README.md
├── requirements.txt atau pyproject.toml
├── configs/
├── src/
├── data/                 # data mentah/hasil olah; tidak dimasukkan ke Git
├── runs/                 # hasil training; tidak dimasukkan ke Git
└── reports/              # tabel metrik dan contoh hasil terpilih
```

Lingkungan CPU dan `src/check_environment.py` sudah ada. Pemeriksaan paket dan uji YOLO11-seg singkat pada data lokal berhasil. Skrip audit data tersedia sebagai `src/prepare_alphadent_4class.py`. Perintah pemeriksaan dari folder eksperimen:

```bash
.venv/bin/python src/check_environment.py
```

**Asal kode:** folder eksperimen lokal disusun baru untuk tugas Ilham; folder ini tidak merupakan clone/fork [repositori AlphaDent penulis paper](https://github.com/ZFTurbo/AlphaDent). Skrip `src/prepare_alphadent_4class.py`, `src/run_baseline_local.sh`, dan `src/run_baseline_xpu.py` ditulis untuk audit, konversi, dan konfigurasi eksperimen lokal. Pemetaan kelas 9→4 mengikuti definisi kelas dan eksperimen dalam paper AlphaDent, tetapi implementasi skrip konversinya bukan salinan `utils/convert_9_classes_dataset_to_4_classes.py` dari repositori penulis. Training menggunakan paket Ultralytics dengan bobot awal umum `yolo11s-seg.pt`; kode `train.py` milik penulis dan bobot YOLOv8 yang sudah dilatih pada AlphaDent tidak digunakan. Dalam laporan, atribusikan dataset dan ide pemetaan kelas kepada penulis AlphaDent, serta framework/model awal kepada Ultralytics.

**Selesai:** konfigurasi data empat kelas tersedia dan uji singkat menghasilkan prediksi serta checkpoint. Inferensi akhir memakai bobot baseline setelah training selesai.

### Tahap C — Audit AlphaDent

Arsip dari [Zenodo AlphaDent](https://zenodo.org/records/16582489) tersedia sebagai `dataset.zip` dengan SHA-256 `fd55fc05284821c1c2b338df3d9c691a2b7e95eedac0749ac7caad7d44c87821`. Pemeriksaan CRC seluruh arsip berhasil. Hitungan aktual: **1.237 train, 83 valid, 135 test**; train/valid memiliki **271 dan 22 ID pasien** tanpa tumpang tindih. Ini berbeda dari angka **273 dan 22 pasien** yang ditulis paper; laporkan perbedaan sebagai temuan audit, jangan ubah datanya agar cocok dengan paper. Test tidak memiliki label lokal. [Paper AlphaDent v2 lokal](https://arxiv.org/abs/2507.22512)

Label asli memiliki **32 polygon dengan kurang dari tiga titik** (31 train, 1 valid); objek itu dikeluarkan hanya dari **salinan empat kelas**, sedangkan arsip asli dipertahankan. Pemetaan `0→0`, `1→1`, `2→2`, `3–8→3` menghasilkan jumlah objek train **5.939 Abrasion, 2.187 Filling, 570 Crown, 3.305 Caries** dan valid **408, 186, 19, 258**. [Skrip audit/konversi](<../src/prepare_alphadent_4class.py>), [ringkasan JSON](<../reports/dataset-audit.json>), dan [daftar polygon yang dibuang](<../reports/invalid-polygons.tsv>) menyimpan bukti. Gambar turunan memakai **hard link**, bukan symlink, supaya Ultralytics membaca label empat kelas di folder turunan. Pemeriksaan YOLO pada uji singkat menemukan **0 label corrupt** pada 12 gambar train sampel dan seluruh 83 valid.

### Tahap D — Uji alur singkat YOLO11 (bukan training utama)

Uji singkat awal `yolo11s-seg.pt` telah selesai di CPU dengan **`imgsz=320`**, `epochs=1`, `fraction=0.01`, dan `batch=2`. Angka **320 hanya untuk uji alur `I-smoke-02`**, agar kesalahan data atau lingkungan cepat terlihat. Run awal `I-smoke` dan percobaan `I-01` pertama diberi akhiran `invalid-labels` karena symlink gambar menyebabkan Ultralytics membaca label asli sembilan kelas; **jangan gunakan metrik/checkpoint run tersebut**. Uji ulang menghasilkan checkpoint, visualisasi mask, dan pemindaian label empat kelas tanpa error. Setelah itu dilakukan pula uji XPU pada 320 dan 640 px serta validasi ulang pada 640 px. **Training utama `I-02-xpu` di Tahap E memakai `imgsz=640`, bukan 320.** Metrik semua uji singkat **bukan hasil penelitian**. [Model YOLO11-seg resmi](https://docs.ultralytics.com/models/yolo11/)

### Tahap E — Training baseline

Latih YOLO11-seg pada data train AlphaDent dengan konfigurasi bersama, terutama di GPU bila tersedia. Simpan bobot terbaik, konfigurasi, seed, versi dependensi, lama training, dan kurva. Pilih checkpoint berdasarkan validasi. Jika sumber daya mencukupi, ulangi beberapa seed atau lakukan satu eksperimen tambahan yang memiliki alasan jelas, misalnya resolusi gambar. **Selesai bila:** run dapat diulang dengan parameter yang tercatat dan hasil validasi lengkap.

Perintah berikut dipakai Ilham untuk **training penuh `I-03-xpu` pada Intel Arc**. Run tersebut sudah selesai; catatan ini disimpan agar konfigurasi dapat ditelusuri. Jika mengulang eksperimen, pakai ID run baru agar hasil `I-03-xpu` tidak tertimpa:

```bash
cd "/mnt/SharedData/Documents/coding/python/viskom tubes yolo v11"
set -o pipefail
.venv-xpu/bin/python -u src/run_baseline_xpu.py --full --run-id I-03-xpu 2>&1 | tee runs/I-03-xpu.log
```

Skrip XPU memakai YOLO11s-seg, empat kelas AlphaDent, 640 px, batch 2, seed 42, 100 epoch, dan `patience=20`. Run `I-02-xpu` terputus sebelum checkpoint pertama, sehingga percobaan lengkap diberi ID baru `I-03-xpu`. Log lokal ada di `runs/I-03-xpu.log`; checkpoint ada di `runs/segment/runs/I-03-xpu/weights/`. Jika run lain terputus setelah `last.pt` tersimpan dan proses lama sudah berhenti, pola perintah lanjutnya adalah:

```bash
.venv-xpu/bin/python -u src/run_baseline_xpu.py --resume --run-id I-04-xpu 2>&1 | tee -a runs/I-04-xpu.log
```

Perintah `--resume` di atas hanya contoh untuk run berikutnya yang **sudah dimulai tetapi belum selesai** dan telah menyimpan `last.pt`; `I-03-xpu` sudah mencapai 100 epoch, sehingga tidak perlu di-*resume*. Untuk mengulang eksperimen, gunakan `--full --run-id` dengan ID baru. Validasi XPU memakai NMS CPU yang telah diuji pada seluruh 83 gambar.

**Hasil `I-03-xpu` (10 Desember 2026):** 100 epoch selesai dalam **9,124 jam** (sekitar 9 jam 7 menit). Log mencatat 1.237 gambar train dan 83 valid, keduanya tanpa label corrupt. `best.pt` dan `last.pt` tersimpan. Validasi akhir yang dijalankan Ultralytics pada **`best.pt`** menghasilkan mask mAP50 **0,683**, mask mAP50–95 **0,446**, box mAP50 **0,686**, dan box mAP50–95 **0,495** pada 83 gambar/871 objek. Berdasarkan skor pemilihan checkpoint Ultralytics (jumlah box dan mask mAP50–95), epoch **86** adalah yang terbaik di `results.csv`; metrik pada epoch terakhir berbeda dari metrik `best.pt`. [Ringkasan hasil dan tabel per kelas](<../reports/I-03-xpu-summary.md>) menyimpan angka lebih rinci.

Untuk kelas **Caries**, validasi `best.pt` menghasilkan mask AP50 **0,340**, mask AP50–95 **0,107**, dan recall mask **0,299** pada 258 objek valid. Nilai ini jauh di bawah rata-rata seluruh kelas, sehingga Caries perlu menjadi fokus analisis kesalahan dan perbaikan berikutnya. Angka ini berasal dari split **validasi**, bukan test resmi; label test lokal tidak tersedia. Kurva menunjukkan mAP cenderung mendatar pada paruh akhir training sementara beberapa validation loss naik, sehingga tambahan epoch tidak otomatis meningkatkan hasil. Lihat [kurva training](<../reports/I-03-xpu-results.png>) dan [CSV seluruh epoch](<../reports/I-03-xpu-results.csv>).

Sebagai alternatif CPU, layanan training latar belakang sebelumnya telah dihentikan atas permintaan Ilham. Folder parsial dari layanan disimpan sebagai `runs/segment/runs/I-01-stopped-before-first-epoch`; run manual CPU `I-01` juga sudah dihentikan setelah epoch pertama. Untuk menjalankan ulang baseline CPU sendiri dan melihat progres langsung di terminal, buka terminal lalu jalankan:

```bash
cd "/mnt/SharedData/Documents/coding/python/viskom tubes yolo v11"
bash src/run_baseline_local.sh
```

Skrip tersebut menjalankan `yolo11s-seg.pt`, AlphaDent empat kelas, maksimum 100 epoch, ukuran 640, batch 2, seed 42, patience 20, dan CPU. Progres epoch dan validasi muncul di terminal yang sama. Biarkan terminal dan laptop tetap menyala; `Ctrl+C` pada terminal training akan menghentikan proses. Hasil tersimpan di `runs/segment/runs/I-01/`. Jika ingin menyimpan keluaran terminal sekaligus melihatnya, gunakan perintah berikut **sebagai pengganti** baris `bash` di atas:

```bash
bash src/run_baseline_local.sh 2>&1 | tee runs/I-01-manual.log
```

Training selesai ketika perintah kembali ke prompt terminal tanpa pesan error dan log menampilkan hasil akhir serta lokasi penyimpanan. Jumlah epoch bisa kurang dari 100 karena early stopping. Keberadaan `best.pt` saja belum membuktikan training selesai karena checkpoint disimpan selama proses berlangsung. Setelah minimal satu epoch menyimpan `last.pt`, run yang terputus dapat dilanjutkan dengan [prosedur resume Ultralytics](https://docs.ultralytics.com/modes/train/#resuming-interrupted-trainings); pastikan proses lama sudah berhenti sebelum resume.

### Tahap F — Evaluasi dan analisis

Hitung mask mAP50–95, mask mAP50, AP serta precision/recall kelas Caries, box mAP, dan waktu inferensi pada perangkat yang disebutkan. Pilih ambang confidence pada validasi dan ukur waktu dengan aturan yang sama untuk semua model. Tinjau contoh *true positive*, *false positive*, dan *false negative*, terutama karies kecil, foto buram, pantulan cahaya, atau sudut sulit. Catat apakah masalah berasal dari model, kualitas gambar, atau anotasi. **Selesai bila:** tabel hasil dan sedikitnya beberapa contoh keberhasilan/kegagalan memiliki penjelasan yang spesifik.

### Tahap G — Bandingkan dengan YOLOv8 dan YOLO26

Minta Kemas dan Wili menyerahkan format hasil yang sama: versi kode, bobot awal, kelas, split, seed, perangkat, ukuran input, epoch, mask mAP, recall karies, waktu inferensi, serta contoh kegagalan. Perbedaan selain arsitektur harus disebutkan agar pembaca memahami batas perbandingan. Pilih model untuk aplikasi berdasarkan hasil validasi/evaluasi yang disepakati. **Selesai bila:** ada tabel perbandingan dan alasan pemilihan model yang dapat ditelusuri.

### Tahap H — Uji pada dataset luar jika waktu memungkinkan

Untuk evaluasi mask eksternal, [DentalAI](https://datasetninja.com/dentalai) adalah kandidat karena menyediakan polygon per instans untuk Tooth, Caries, Cavity, dan Crack. Audit versi data, format, dan kesetaraan **objek yang ditandai** terlebih dahulu; `Caries`/`Cavity` tidak otomatis sama dengan label AlphaDent. [Annotated Intraoral Dataset](https://zenodo.org/records/14827784) berisi 6.313 foto smartphone, tetapi bounding box-nya mengelilingi **seluruh gigi yang memiliki karies**, sedangkan AlphaDent menandai area patologi. Karena target lokalisasinya berbeda, box mAP langsung tidak dapat ditafsirkan secara sah. Gunakan untuk pemeriksaan kualitatif pergeseran domain atau susun anotasi/protokol baru yang sepadan. Lakukan inferensi tanpa training lebih dulu; jika kemudian adaptasi dilakukan, pisahkan data train dan test eksternal. **Selesai bila:** protokol pemetaan label dan batas interpretasi metrik tertulis.

## Bagian Ilham — 5. Tabel eksperimen

Tambahkan satu baris setiap run. Jangan mengganti konfigurasi run lama tanpa ID baru.

| ID | Tanggal | Model/bobot awal | Data & kelas | `imgsz` | Epoch | Seed | Device | Mask mAP50–95 valid | Mask AP50 Caries | Recall Caries | Waktu inferensi | Artefak | Status |
| --- | --- | --- | --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: | --- | --- |
| I-smoke-02 | 2026-12-08 | `yolo11s-seg.pt` | AlphaDent empat kelas; `fraction=0.01` | 320 | 1 | 42 | CPU, batch 2 | — | — | — | — | `runs/segment/runs/I-smoke-02` | Selesai; hanya uji alur, metrik tidak dipakai |
| I-01 | 2026-12-09 | `yolo11s-seg.pt` | AlphaDent empat kelas; train/valid resmi | 640 | maks. 100 | 42 | CPU, batch 2 | — | — | — | — | `runs/segment/runs/I-01/weights/{last,best}.pt`; `results.csv` | Dihentikan manual setelah epoch pertama; hasil belum final |
| I-smoke-xpu-01 | 2026-12-09 | `yolo11s-seg.pt` | AlphaDent empat kelas; `fraction=0.01` | 320 | 1 | 42 | Intel XPU, batch 2 | — | — | — | — | `runs/segment/runs/I-smoke-xpu-01/` | Training berhasil; validasi XPU langsung terkena batas waktu NMS, metrik tidak dipakai |
| I-smoke-xpu-640 | 2026-12-09 | `yolo11s-seg.pt` | AlphaDent empat kelas; `fraction=0.01` | 640 | 1 | 42 | Intel XPU + NMS CPU, batch 2 | — | — | — | — | `runs/segment/runs/I-smoke-xpu-640/` | Training berhasil; validasi masih sempat memberi peringatan NMS, belum layak untuk hasil akhir |
| I-smoke-xpu-640-hybridval-recheck | 2026-12-09 | Checkpoint `I-smoke-xpu-640` | AlphaDent empat kelas; seluruh valid | 640 | validasi | 42 | Intel XPU + NMS CPU, batch 2 | 0 (uji alur) | — | — | 71,3 ms/gambar | `runs/alphadent-xpu-640-recheck.log` | Total 35,6 dtk; 83 gambar/871 objek; tanpa peringatan NMS; bukan hasil penelitian |
| I-smoke-xpu-640-cpuval-recheck | 2026-12-09 | Checkpoint `I-smoke-xpu-640` | AlphaDent empat kelas; seluruh valid | 640 | validasi | 42 | CPU, batch 2 | 0 (uji alur) | — | — | 181,5 ms/gambar | `runs/alphadent-cpu-640-recheck.log` | Total 43,4 dtk; 83 gambar/871 objek; metrik sama dengan XPU; bukan hasil penelitian |
| I-02-xpu | 2026-12-09 | `yolo11s-seg.pt` | AlphaDent empat kelas; seluruh train/valid resmi | 640 | maks. 100 | 42 | Intel Arc XPU, batch 2; NMS validasi di CPU | — | — | — | — | `runs/I-02-xpu.log`; `runs/segment/runs/I-02-xpu/` | Terputus pada epoch 1, batch 538/619; belum ada checkpoint atau metrik validasi |
| I-03-xpu | 2026-12-09–10 | `yolo11s-seg.pt` | AlphaDent empat kelas; seluruh train/valid resmi | 640 | 100 | 42 | Intel Arc XPU, batch 2; NMS validasi di CPU | **0,446** (`best.pt`) | **0,340** | **0,299** (mask) | **43,2 ms/gambar** | `runs/segment/runs/I-03-xpu/weights/{best,last}.pt`; `reports/I-03-xpu-summary.md` | Selesai 9,124 jam; metrik berasal dari 83 gambar valid, belum test |

## Bagian Ilham — 6. Jurnal progres

| Tanggal | Aktivitas dan keputusan | Bukti/tautan artefak | Kendala | Langkah berikutnya |
| --- | --- | --- | --- | --- |
| 2026-12-08 | Menyusun panduan, menyiapkan kerangka eksperimen, dan membuat lingkungan `uv` Python 3.12.14 dengan PyTorch CPU, Ultralytics, serta OpenCV; pemeriksaan lingkungan berhasil | Dokumen ini; `README.md`, `requirements.txt`, dan `src/check_environment.py` pada folder eksperimen | Dataset belum tersedia lokal; training CPU dapat lambat | Kunci protokol kelas/split bersama kelompok, lalu audit dataset |
| 2026-12-08 | Menelaah PDF AlphaDent v2 lokal dan literatur terkait; memperbarui prioritas metrik Caries, status test, dan evaluasi eksternal | [Tinjauan literatur](./catatan/02-tinjauan-literatur-dan-revisi-rencana-ilham.md) | Jumlah test berbeda di dua bagian paper; kesetaraan label DentalAI belum diperiksa dari data lokal | Audit arsip AlphaDent dan keputusan protokol kelompok |
| 2026-12-08 | Merapikan acuan metode bersama dan meninjau pilihan training tanpa RTX; Intel Arc tersedia tetapi lingkungan saat ini masih CPU | Dokumen ini; [catatan sitasi dan PDF](<./referensi ilham/README.md>); [dokumentasi PyTorch XPU](https://docs.pytorch.org/docs/stable/notes/get_start_xpu.html) | Jalur GPU lokal belum terverifikasi | Pengguna kemudian menetapkan CPU laptop untuk run ini |
| 2026-12-08 | Pengguna menetapkan protokol Bagian 2 dan training lokal. Audit `dataset.zip` selesai; 32 polygon invalid dikeluarkan dari salinan empat kelas, arsip asli tidak diubah. | [Ringkasan audit](<../reports/dataset-audit.json>); [skrip konversi](<../src/prepare_alphadent_4class.py>) | Hitungan pasien arsip berbeda dari paper; dokumentasikan | Gunakan label turunan untuk YOLO11 |
| 2026-12-08 | Uji awal menemukan symlink gambar membuat YOLO membaca label sembilan kelas; run itu dikarantina dengan akhiran `invalid-labels`. Data diperbaiki memakai hard link dan `I-smoke-02` selesai dengan 0 label corrupt. | `runs/segment/runs/I-smoke-02`; `runs/I-smoke-02.log` pada folder eksperimen | Metrik uji kecil tidak mewakili kinerja model | Jalankan baseline penuh |
| 2026-12-08 | Baseline `I-01` dimulai di CPU laptop: YOLO11s-seg, 640 px, batch 2, maksimum 100 epoch, patience 20. Run parsial sebelum epoch pertama dihentikan untuk memindahkan eksekusi ke layanan pengguna `dentalscan-yolo11.service`, lalu run dimulai ulang dengan perintah identik. | `src/run_baseline_local.sh`, `runs/I-01.log`, `runs/segment/runs/I-01` pada folder eksperimen | Satu epoch awal diperkirakan belasan menit; hasil belum final | Pantau status layanan, epoch, checkpoint, validasi, dan waktu |
| 2026-12-09 | Atas permintaan Ilham, layanan `dentalscan-yolo11.service` dihentikan sebelum epoch pertama selesai. Folder parsial dipindahkan ke `I-01-stopped-before-first-epoch`; skrip baseline kini menampilkan progres langsung di terminal. | `src/run_baseline_local.sh`; folder parsial dan `runs/I-01.log` pada folder eksperimen | Belum ada checkpoint dari run layanan | Ilham menjalankan `bash src/run_baseline_local.sh` dari folder eksperimen dan memantau progres langsung |
| 2026-12-09 | Ilham menjalankan ulang `I-01` secara manual di terminal. Atas permintaan Ilham, proses CPU dihentikan dengan `SIGINT` setelah epoch pertama selesai; PID training telah hilang. Checkpoint `last.pt` dan `best.pt` serta `results.csv` tetap tersedia. | `runs/segment/runs/I-01/` pada folder eksperimen | Run belum selesai; metrik parsial tidak dipakai sebagai hasil akhir | Uji jalur Intel Arc/XPU secara terpisah sebelum memutuskan eksperimen lanjutan |
| 2026-12-09 | Runtime Intel dan `.venv-xpu` disiapkan. `torch.xpu.is_available()` bernilai `True`; operasi tensor dan training YOLO11-seg pada 320/640 px berhasil. Validasi 320 px dengan NMS CPU cocok dengan validasi CPU, tetapi 640 px masih memberi satu peringatan NMS. Setelah VS Code terasa berat dan sesi terputus, pemeriksaan proses menunjukkan tidak ada training/validasi uji yang masih berjalan. | `src/xpu_cpu_nms.py`, `src/run_baseline_xpu.py`, `runs/segment/runs/I-smoke-xpu-01/`, dan `I-smoke-xpu-640/` pada folder eksperimen | Stabilitas serta kecepatan validasi 640 px belum cukup; metrik uji 1% tidak sah sebagai hasil penelitian | Jangan jalankan `--full` dulu; uji validasi 640 px lagi saat laptop senggang, pastikan tanpa peringatan dan bandingkan waktu total dengan CPU |
| 2026-12-09 | Validasi ulang checkpoint smoke 640 px selesai pada XPU dengan NMS CPU dan pada CPU, masing-masing 83 gambar/871 objek tanpa peringatan NMS. Metrik sama hingga pembulatan; waktu total XPU 35,6 detik dan CPU 43,4 detik. | `src/validate_alphadent_640.py`; log `runs/alphadent-{xpu,cpu}-640-recheck.log`; folder `runs/segment/runs/I-smoke-xpu-640-{hybridval,cpuval}-recheck/` pada folder eksperimen | Hanya satu kali validasi checkpoint yang dilatih 1% data; stabilitas training penuh belum diuji | Jika melanjutkan training XPU, jalankan saat laptop senggang dan pantau epoch pertama, RAM, serta peringatan NMS |
| 2026-12-09 | Ilham memulai `I-02-xpu` sendiri. Log menunjukkan `torch-2.15.0+xpu XPU:0 (Intel Arc Graphics)` dan `GPU_mem` sekitar 1,96 GB saat epoch pertama; proses membuka `/dev/dri/renderD128`, tanpa akses NPU yang terlihat. Gambar diproses pada input 640×640 piksel, batch 2. Pemeriksaan ulang menemukan proses sudah berhenti pada batch 538/619 epoch pertama. | `runs/I-02-xpu.log`; `runs/segment/runs/I-02-xpu/` pada folder eksperimen | Belum ada `results.csv` atau `last.pt`; run ini belum dapat di-*resume* dan belum menghasilkan metrik validasi | Catat penyebab gangguan bila diketahui, lalu mulai run baru dengan ID berbeda ketika laptop siap |
| 2026-12-10 | `I-03-xpu` selesai 100 epoch pada Intel Arc dalam 9,124 jam. Validasi akhir `best.pt` pada 83 gambar/871 objek menghasilkan mask mAP50–95 0,446 dan box mAP50–95 0,495. Caries mask AP50 0,340, AP50–95 0,107, recall 0,299; kelas ini menjadi prioritas analisis kesalahan. | `runs/I-03-xpu.log`; `runs/segment/runs/I-03-xpu/{results.csv,weights/best.pt,weights/last.pt}`; `reports/I-03-xpu-summary.md` pada folder eksperimen | Metrik masih validasi internal, belum test resmi atau evaluasi eksternal | Periksa contoh prediksi dan kegagalan terutama Caries; bandingkan protokol/metrik dengan YOLOv8 dan YOLO26 |

## Bagian Ilham — 7. Bahan untuk laporan teknis kelompok

Bagian Ilham dapat disarikan menjadi: alasan memilih YOLO11-seg; sumber dan split data; pemetaan kelas; proses training; konfigurasi dan perangkat; hasil mask/box; contoh keberhasilan dan kegagalan; serta perbandingan dengan dua versi lain. Cantumkan secara eksplisit kontribusi Ilham pada eksperimen dan dokumentasi. Laporan utama tetap harus memuat peran Kemas dan Wili, sumber dataset/model, atribusi kode yang diadaptasi, dan instruksi reproduksi.

## 8. Referensi kerja dan sitasi

Daftar paper dan format sitasi lengkap tersedia di [README referensi ilham](<./referensi ilham/README.md>). Gunakan [Sosnin dkk.](https://arxiv.org/abs/2507.22512) untuk data/kelas, [Liu dkk.](https://doi.org/10.1186/s12903-024-05072-1) untuk penelitian segmentasi penyakit pada foto intraoral, [Park dkk.](https://doi.org/10.1186/s12903-022-02589-1) bila menguji ROI gigi, dan [Adnan dkk.](https://doi.org/10.1038/s41598-024-78184-x) untuk konteks aplikasi. Metrik dari paper dengan data/tugas berbeda tidak diperlakukan sebagai perbandingan langsung hasil model kelompok.

- [AlphaDent dataset, Zenodo](https://zenodo.org/records/16582489)
- [Paper AlphaDent v2 lokal](https://arxiv.org/abs/2507.22512)
- [Kode dan bobot resmi AlphaDent](https://github.com/ZFTurbo/AlphaDent)
- [Dokumentasi YOLO11](https://docs.ultralytics.com/models/yolo11/)
- [Dokumentasi tugas instance segmentation Ultralytics](https://docs.ultralytics.com/tasks/segment/)
- [DentalAI](https://datasetninja.com/dentalai)
- [Annotated Intraoral Dataset dan paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12297690/)
- [Caries-DETR](https://arxiv.org/abs/2604.23718)
