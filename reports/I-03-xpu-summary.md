# Hasil training YOLO11-seg `I-03-xpu`

Training selesai pada **10 Desember 2026**. Model `yolo11s-seg.pt` dilatih dari bobot awal umum pada AlphaDent empat kelas, memakai Intel Arc Graphics (`device=xpu:0`) dan NMS di CPU saat validasi. Konfigurasi: `imgsz=640`, `batch=2`, `seed=42`, `workers=0`, `amp=False`, `fraction=1.0`, `epochs=100`, `patience=20`. Data yang dibaca: **1.237 train** dan **83 valid**; log melaporkan **0 corrupt** pada keduanya.

**Seluruh 100 epoch selesai dalam 9,124 jam** (32.844,8 detik pada `results.csv`). Checkpoint lokal tersedia di `runs/segment/runs/I-03-xpu/weights/best.pt` dan `last.pt`; keduanya tidak disertakan di Git karena berkas model besar. Validasi akhir Ultralytics memakai `best.pt` pada 83 gambar dan 871 objek. Tidak ada hasil test resmi lokal karena label test tidak tersedia.

| Kelas | Gambar valid | Objek valid | Mask precision | Mask recall | Mask AP50 | Mask AP50–95 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Semua kelas | 83 | 871 | 0,659 | 0,670 | 0,683 | **0,446** |
| Abrasion | 73 | 408 | 0,653 | 0,865 | 0,808 | 0,629 |
| Filling | 48 | 186 | 0,710 | 0,672 | 0,666 | 0,341 |
| Crown | 9 | 19 | 0,805 | 0,842 | 0,918 | 0,708 |
| Caries | 64 | 258 | 0,467 | **0,299** | **0,340** | **0,107** |

Untuk seluruh kelas, box precision **0,655**, box recall **0,672**, box mAP50 **0,686**, dan box mAP50–95 **0,495**. Waktu inferensi yang dicetak validasi akhir adalah **43,2 ms/gambar** pada XPU; itu hanya waktu inferensi model, bukan waktu total prediksi termasuk praproses dan pascaproses.

`results.csv` memiliki 100 baris. Epoch **86** memiliki skor pemilihan checkpoint tertinggi menurut fungsi fitness Ultralytics untuk segmentasi, yaitu jumlah box mAP50–95 dan mask mAP50–95. Pada epoch itu nilainya 0,49516 dan 0,44624; validasi akhir `best.pt` membulat menjadi 0,495 dan 0,446. Nilai mask mAP50–95 tertinggi secara terpisah adalah **0,451 pada epoch 70**, tetapi itu bukan kriteria tunggal pemilihan `best.pt`. Epoch 100 berakhir dengan mask mAP50–95 **0,43574**.

**Interpretasi:** Caries adalah kelas terlemah pada validasi, terutama recall mask 0,299; contoh kesalahan perlu ditinjau sebelum menarik kesimpulan tentang aplikasi. Crown hanya memiliki 19 objek valid sehingga angkanya lebih sensitif terhadap beberapa gambar. Kurva menunjukkan mAP mendatar pada paruh akhir training, sementara beberapa validation loss naik; ini alasan untuk menilai checkpoint terbaik dan meninjau kemungkinan overfitting, bukan bukti tunggal bahwa model sudah optimal.

Artefak ringkas di repo: [CSV seluruh epoch](I-03-xpu-results.csv) dan [kurva training](I-03-xpu-results.png). Log penuh, checkpoint, dan visual prediksi tetap berada di folder `runs/` lokal yang diabaikan Git.
