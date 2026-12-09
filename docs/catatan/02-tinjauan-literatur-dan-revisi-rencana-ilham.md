---
matkul: CII4Q3 Visi Komputer
proyek: DentalScan
topik: Tinjauan literatur untuk eksperimen YOLO11 dan evaluasi eksternal
tanggal: 2026-12-08
status: telaah sumber dan audit awal dataset selesai; training YOLO11 berlangsung
---

# Tinjauan literatur dan pemeriksaan rencana Ilham

Dokumen ini menelaah sumber primer sebelum eksperimen dimulai. Sumber utama adalah [PDF AlphaDent v2 lokal](https://arxiv.org/abs/2507.22512), bukan sekadar ringkasan halaman unduh. Temuan berikut digunakan untuk memperbarui [panduan kerja Ilham](../02-panduan-dan-laporan-progres-ilham-yolo11.md).

## Pertanyaan penelitian yang sesuai

**Pertanyaan utama:** Dengan data dan protokol yang sama, bagaimana kinerja YOLOv8-seg, YOLO11-seg, dan YOLO26-seg dalam melokalisasi kondisi gigi, terutama karies, pada foto intraoral AlphaDent?

**Pertanyaan lanjutan:** Seberapa baik model terpilih menghadapi foto dari sumber lain, setelah perbedaan target anotasi diperiksa?

Klaim aplikasi dibatasi pada skrining visual awal pada foto yang cukup jelas. Skor model pada dataset penelitian tidak cukup untuk menyimpulkan kemampuan diagnosis klinis.

## Temuan dari paper dan sumber primer

| Sumber | Temuan yang relevan | Implikasi untuk pekerjaan Ilham |
| --- | --- | --- |
| Sosnin dkk., *AlphaDent* v2 (2025), [PDF lokal](https://arxiv.org/abs/2507.22512), [versi daring](https://arxiv.org/abs/2507.22512) | Foto DSLR intraoral; 1.320 gambar dari 295 pasien untuk data berlabel yang dijelaskan; sembilan kelas dengan polygon/mask instans. Train/valid dipisahkan menurut pasien: 273 dan 22 pasien. Validasi berisi 83 gambar. Enam subkelas karies berdasarkan lokasi menurut klasifikasi Black. | Dataset cocok untuk *instance segmentation*. Pertahankan pemisahan pasien, identifikasi urutan kelas, dan audit mask. Ukuran validasi serta ketimpangan kelas perlu dibahas. |
| Sosnin dkk., hasil eksperimen (bagian 6 paper yang sama) | Model peneliti adalah YOLOv8x-seg, 100 epoch, input 640/960. Saat enam subkelas karies digabung menjadi satu, rata-rata mask mAP@50 = 0,680, tetapi mAP@50 kelas Caries = 0,316 dan recall Caries = 0,314 pada validasi 960 px. | Gabungan empat kelas masuk akal sebagai baseline. Rata-rata semua kelas tidak cukup untuk memilih model skrining karies; laporkan metrik kelas Caries secara terpisah. Angka paper adalah konteks, bukan target langsung untuk eksperimen `s`/640 px. |
| Ahmed dkk., *Annotated intraoral image dataset for dental caries detection* (2025), [paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12297690/), [dataset](https://zenodo.org/records/14827784) | 6.313 foto smartphone. Anotasinya berupa bounding box **mengelilingi seluruh gigi yang memiliki karies**, dengan kelas gigi susu/permanen. | Cocok untuk melihat perbedaan domain kamera, tetapi target lokalisasinya berbeda dari mask area patologi AlphaDent. Jangan langsung menghitung box mAP antara prediksi area lesi AlphaDent dan kotak seluruh gigi. Perlu definisi evaluasi baru atau anotasi ulang sampel. |
| Liu dkk., *Caries-DETR* (2026), [paper](https://arxiv.org/abs/2604.23718), [kode](https://github.com/XuefenLiu-SZU/Caries-DETR) | Meneliti kesulitan lesi karies yang kecil dan kontras rendah serta memakai AlphaDent dan DentalAI. Implementasinya mengubah anotasi segmentasi menjadi format deteksi COCO dengan box turunan dari mask. | Relevan sebagai *related work* untuk alasan fokus pada lesi kecil dan generalisasi. Angka deteksinya tidak langsung sebanding dengan mask mAP eksperimen ini. |
| [DentalAI, metadata distribusi](https://datasetninja.com/dentalai) | 2.495 foto, polygon per instans, kelas Tooth, Caries, Cavity, Crack. | Kandidat lebih dekat untuk evaluasi mask eksternal. Pemetaan kelas dan definisi objek harus diverifikasi dari contoh gambar/mask sebelum menghitung metrik. |
| [Dokumentasi YOLO11](https://docs.ultralytics.com/models/yolo11/) dan [YOLO26 paper](https://arxiv.org/abs/2606.03748) | Ketiga keluarga YOLO yang dipilih mendukung segmentasi; YOLO26 memiliki perubahan arsitektur dan proses training. | Perbandingan versi layak sebagai eksperimen, tetapi catat skala model, parameter, input, dan waktu agar hasil dapat ditafsirkan. |

## Literatur tambahan: terindeks Scopus dan teks lengkap terbuka

Pemeriksaan dilakukan pada 8 Desember 2026. Status indeks di bawah dibedakan antara **bukti artikel** dan **bukti jurnal**; indeks jurnal saja tidak diklaim sebagai verifikasi entri artikel tertentu di Scopus. Tautan "baca" mengarah ke teks lengkap gratis.

| Prioritas dan artikel | Bukti Scopus | Akses dan kegunaan untuk penelitian | Batas perbandingan |
| --- | --- | --- | --- |
| **1. Liu dkk. (2024)**, *Oral screening of dental calculus, gingivitis and dental caries through segmentation on intraoral photographic images using deep learning*, *BMC Oral Health* 24:1287, DOI [10.1186/s12903-024-05072-1](https://doi.org/10.1186/s12903-024-05072-1) | [BMC Oral Health tercatat sebagai jurnal Scopus, Source ID 24341](https://ngdc.cncb.ac.cn/openlb/journal/BMC%20Oral%20Health). Status entri artikel individual belum diperiksa langsung di Scopus. | [PDF lokal](https://doi.org/10.1186/s12903-024-05072-1), [teks lengkap open access](https://link.springer.com/article/10.1186/s12903-024-05072-1). Paling dekat dengan tujuan: segmentasi area karies, gingivitis, dan kalkulus pada foto intraoral; berguna untuk latar masalah, pemilihan metrik mask, dan pembahasan skrining. | Model Oral-Mamba dan citra endoskop; pembagian data acak per gambar yang dilaporkan, bukan bukti pemisahan pasien. IoU/akurasi/recall yang dilaporkan tidak setara langsung dengan mask mAP YOLO AlphaDent. |
| **2. Park dkk. (2022)**, *Caries detection with tooth surface segmentation on intraoral photographic images using deep learning*, *BMC Oral Health* 22:573, DOI [10.1186/s12903-022-02589-1](https://doi.org/10.1186/s12903-022-02589-1) | [Portal institusi penulis memuat ID Scopus 85143505900](https://research.knu.ac.kr/en/publications/caries-detection-with-tooth-surface-segmentation-on-intraoral-pho/). | [PDF lokal](https://doi.org/10.1186/s12903-022-02589-1), [teks lengkap open access](https://link.springer.com/article/10.1186/s12903-022-02589-1). Mendukung hipotesis bahwa isolasi area gigi dapat membantu lokalisasi karies; bisa menjadi dasar eksperimen tambahan crop/ROI OpenCV bila baseline sudah stabil. | Yang disegmentasi adalah **permukaan gigi**, sedangkan karies dilokalisasi dengan deteksi. Bukan pembanding langsung mask lesi AlphaDent. |
| **3. Adnan dkk. (2024)**, *Developing an AI-based application for caries index detection on intraoral photographs*, *Scientific Reports* 14:26752, DOI [10.1038/s41598-024-78184-x](https://doi.org/10.1038/s41598-024-78184-x) | [Rekaman bibliografi artikel menyatakan “Indexed in Scopus: Yes”](https://ouci.dntb.gov.ua/en/works/4EBEyQNl/). | [PDF lokal](https://doi.org/10.1038/s41598-024-78184-x), [teks lengkap gratis di PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC11538444/). Relevan untuk konteks implementasi aplikasi smartphone, batas interpretasi hasil, dan pelaporan performa skrining. | Menggunakan **YOLOv5s object detection**, bukan segmentasi; precision/sensitivity/F1-nya tidak dapat disandingkan sebagai mask mAP. |

Paper **AlphaDent** yang menjadi sumber utama juga terbit di *Computer Optics* 49(6):1129–1137, DOI [10.18287/COJ1802](https://doi.org/10.18287/COJ1802); [daftar publikasi institusi penulis menandainya “Scopus Q3”](https://hpc.hse.ru/science/publications). [PDF jurnal dapat dibaca gratis](https://www.computeroptics.ru/KO/PDF/KO49-6/490629.pdf). Untuk daftar referensi yang mensyaratkan Scopus, sitasi versi jurnal ini lebih tepat daripada hanya mencantumkan preprint arXiv. Periksa kembali apakah rincian versi jurnal dan PDF v2 lokal identik sebelum mengutip angka eksperimennya.

**Urutan pakai dalam laporan:** AlphaDent untuk definisi dataset/kelas/split; Liu untuk penelitian segmentasi penyakit pada foto intraoral; Park untuk alasan uji ROI gigi bila dilakukan; Adnan untuk relevansi aplikasi. Preprint *Caries-DETR* tetap boleh dibaca sebagai kerja terkait, tetapi jangan dihitung sebagai referensi yang telah terverifikasi Scopus.

### Ketidakkonsistenan dalam PDF AlphaDent

Bagian 3 menyebut **135 gambar test** dengan label tertutup; diagram struktur folder pada bagian 5 menyebut **121 gambar test**. Audit `dataset.zip` yang diunduh menemukan **1.237 train + 83 valid + 135 test**. Jadi jumlah aktual arsip mendukung angka 135, sementara perbedaan dalam PDF tetap perlu disebutkan. Test resmi dengan label tertutup tidak dapat dipakai menghitung mask mAP lokal tanpa akses evaluasi resmi.

Audit arsip menemukan **271 ID pasien train dan 22 valid**, tanpa tumpang tindih; paper menyebut 273 dan 22. Selain itu, ada **32 polygon dengan kurang dari tiga titik** (31 train, 1 valid). Dalam baseline empat kelas, hanya objek invalid itu yang dibuang dari label turunan; data asli tidak diubah. [Laporan audit JSON](<../../reports/dataset-audit.json>) dan [skrip konversi](<../../src/prepare_alphadent_4class.py>) mencatat keputusan ini.

Kolom tabel hasil dalam PDF tertulis `mAP@50:90`, sedangkan penjelasan teksnya menyebut `mAP@50:95`. Untuk kutipan angka pembanding, gunakan mAP@50 yang jelas, lalu jelaskan ketidakkonsistenan tersebut jika memakai metrik rentang IoU dari paper. Untuk hasil kelompok, tetapkan satu definisi metrik yang eksplisit, yaitu mask mAP50–95 dari alat evaluasi yang dipakai.

## Keputusan rancangan setelah telaah

1. Jadikan **empat kelas AlphaDent** sebagai baseline bersama: Abrasion, Filling, Crown, Caries. Catat bahwa Filling/Crown adalah kondisi restorasi, sehingga tujuan aplikasi skrining harus menjelaskan keluaran yang ditampilkan. Jika pertanyaan penelitian akhirnya hanya tentang karies, eksperimen satu kelas dapat dilakukan sebagai studi tambahan yang terpisah.
2. Mulai tiap versi dari bobot segmentasi pretrained umum dan fine-tune pada AlphaDent. Bobot resmi AlphaDent adalah referensi, karena telah dilatih pada dataset tersebut.
3. Gunakan daftar train/valid yang sama pada ketiga versi. Audit pemisahan pasien dari nama file dan periksa ketimpangan kelas. Jika perlu test berlabel lokal, buat split pasien sebelum eksperimen dan bekukan daftar file; konsekuensinya data train/valid lebih kecil.
4. Tetapkan **mask AP/mAP kelas Caries dan recall Caries** sebagai indikator utama tujuan skrining, dengan mask mAP50–95 seluruh kelas dan waktu inferensi sebagai metrik pendamping. Pilih ambang confidence menggunakan validasi dan laporkan precision bersama recall agar trade-off terlihat.
5. Catat jumlah parameter, resolusi, seed, epoch, augmentasi, serta perangkat. Huruf skala model yang sama tidak menjamin jumlah parameter identik. Hasil paper AlphaDent `v8x` pada 960 px tidak dijadikan perbandingan langsung untuk model `s` pada 640 px.
6. Evaluasi eksternal dilakukan setelah audit kesetaraan target. DentalAI menjadi kandidat pertama untuk mask. Dataset smartphone Ahmed dipakai untuk pemeriksaan domain secara kualitatif atau evaluasi dengan definisi target baru; box mAP langsung terhadap label seluruh gigi tidak sah untuk prediksi area lesi.
7. Konfirmasi ke dosen/asisten apakah segmentasi diterima dalam *track* Object Detection, karena rubrik menyebut dua track dan notulensi belum memuat keputusan final.

## Pemeriksaan sebelum training utama

- [x] Protokol empat kelas, split, bobot awal, skala model, dan metrik utama ditetapkan sebagai acuan kelompok.
- [x] Arsip AlphaDent diperiksa: jumlah gambar tiap split, validitas polygon, konsistensi class ID, dan pasien train/valid.
- [x] Perbedaan 121/135 gambar test dilaporkan sesuai hitungan arsip; label test resmi tidak diasumsikan tersedia.
- [ ] Tiga model selesai memakai protokol yang sama dan sumber komputasi yang terdokumentasi.
- [ ] Rencana evaluasi eksternal mencantumkan kesetaraan objek yang dianotasi, bukan hanya kesamaan nama kelas.

**Status:** telaah literatur dan audit awal arsip selesai; run baseline YOLO11 `I-01` sedang berlangsung, hasil model belum final.
