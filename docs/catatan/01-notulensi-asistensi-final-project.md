---
matkul: CII4Q3 Visi Komputer (Computer Vision)
pertemuan: 01
topik: "Notulensi Asistensi Final Project — DentalScan (Deteksi Penyakit Gigi)"
asisten_dosen: Bang Rifqi
sumber_dokumen:
  - docs/DOKUMEN VISKOM KEL.pdf
  - CV_Final_Project_Brief_and_Rubric.pdf
sumber_transkrip: Responsi viskom.txt
tags: [kuliah, visi-komputer, final-project, notulensi, asistensi, dental-caries-detection]
---

# 01. Notulensi Asistensi Final Project — DentalScan (Deteksi Penyakit Gigi)

## Ringkasan

Asistensi proyek akhir (*Final Project*) mata kuliah Visi Komputer ini dilaksanakan bersama asisten dosen **Bang Rifqi** untuk meninjau rancangan awal aplikasi kelompok bernama **DentalScan** (*Camera-Based Dental Caries Screening*) yang tertuang dalam dokumen ide aplikasi. Fokus utama pembahasan meliputi kelayakan penggunaan *pretrained model* tanpa pelatihan ulang, batasan antara *object detection* dan *instance segmentation*, kewajiban eksperimen perbandingan model, serta ancaman kebocoran data (*data leakage*). Hasil utama asistensi menegaskan bahwa meskipun penggunaan *pretrained model* diperbolehkan pada rubrik, tim tetap harus membangun *codebase* secara mandiri, melakukan *fine-tuning* atau pelatihan ulang dengan dataset yang berbeda dari data *pretraining*, membandingkan beberapa variasi model atau *hyperparameter*, serta menyiapkan aplikasi web yang disarankan untuk di-*deploy*. Selain itu, terdapat dua poin aturan akademik yang masih perlu dikonfirmasi ulang oleh Bang Rifqi kepada dosen pengampu.

---

## Rencana Awal Proyek DentalScan dan Pilihan Track

Berdasarkan dokumen ide aplikasi (*DOKUMEN VISKOM KEL.pdf*), tim merencanakan aplikasi skrining awal penyakit gigi berlubang (*dental caries*) berbasis kamera ponsel atau unggahan gambar melalui antarmuka web. Dalam rancangan awal di dokumen tersebut, tim menargetkan pendekatan **tanpa *training*** (*no-training pipeline*) dengan memanfaatkan bobot (*weights*) siap pakai berbasis **YOLOv8**—yakni **AlphaDent** atau model pihak ketiga untuk dataset **DentalAI**—lalu mengujinya menggunakan dataset eksternal seperti **Annotated Intraoral Image Dataset** guna memenuhi komponen evaluasi pada rubrik.

Saat asistensi, tim memaparkan bahwa mereka telah meninjau dua repositori model berbasis YOLOv8 di GitHub beserta bobot bawaannya:

| Aspek Rujukan | Opsi 1 (Deteksi Objek / AlphaDent) | Opsi 2 (Segmentasi / DentalAI) |
| --- | --- | --- |
| **Tugas utama** | *Object detection* (kotak pembatas / *bounding box*) | *Instance segmentation* (masking kontur piksel objek) |
| **Keluaran model** | Lokasi *bounding box* dan klasifikasi penyakit | Masking area dan label kelas (*Tooth, Caries, Cavity, Crack*) |
| **Status kesiapan tim** | Baru ditinjau dari dokumentasi; dataset masih dicari | Sudah di-*clone* dari GitHub dan ditemukan file bobotnya |

Mengenai konsep antarmuka, tim berencana membuat aplikasi berbasis web yang memiliki izin akses kamera sehingga dapat langsung digunakan melalui peramban ponsel (*smartphone*), dan menampilkan hasil deteksi penyakit berupa *bounding box* beserta jenis kerusakannya.

Tim menanyakan kekhawatiran terkait pemilihan *track*: pada dokumen panduan proyek (*CV_Final_Project_Brief_and_Rubric.pdf*), *track* yang tersedia adalah **Object Detection** atau **Visual Grounding**, sedangkan salah satu model kandidat menggunakan **Instance Segmentation** (yang secara teknik menandai batas piksel setiap instans objek, bukan sekadar kotak persegi).

> [!question] Status Track Instance Segmentation
> Menurut penilaian awal Bang Rifqi, penggunaan *instance segmentation* seharusnya tidak menjadi masalah karena tingkat kesulitannya berada di atas *object detection*. Namun, hal ini tetap ditampung sebagai pertanyaan terbuka untuk dikonfirmasi secara resmi kepada dosen pengampu.

---

## Evaluasi Rencana Tanpa Training dan Kewajiban Eksperimen

Bagian terpenting dari asistensi ini adalah koreksi terhadap asumsi awal di dokumen ide bahwa tim cukup mengandalkan *pretrained model* (*model yang sudah dilatih sebelumnya pada dataset besar/spesifik*) hanya untuk tahap *inference* (*menjalankan prediksi pada data baru tanpa mengubah bobot model*). Tim menanyakan apakah mengikuti alur *pretrained model* apa adanya sudah cukup memenuhi kriteria **Idea Originality** pada rubrik.

Bang Rifqi menegaskan bahwa **pendekatan hanya *inference* tanpa *training* tidak akan mendapatkan nilai maksimal** (cenderung bernilai rendah pada rubrik). Walaupun panduan proyek membolehkan pemakaian *pretrained model*, inti penilaian proyek akhir ini berada pada kemampuan mahasiswa merancang eksperimen, melakukan adaptasi model, dan membandingkan performa secara kritis.

> [!important] Aturan Eksperimen dan Fine-Tuning
> Tim **tidak boleh hanya melakukan *inference* atau prediksi saja**. Minimal harus ada proses **fine-tuning** (*melatih ulang sebagian atau seluruh bobot model pretrained pada dataset baru*) atau *training* ulang memakai dataset yang **berbeda** dari dataset asal *pretrained model* tersebut.

Untuk mencapai nilai yang baik pada aspek *Technical Approach & Model Implementation*, Bang Rifqi menyarankan langkah kerja berikut:

1. **Identifikasi dataset asal model:** Periksa terlebih dahulu dataset apa yang digunakan untuk melatih bobot *pretrained* yang hendak dipakai (misalnya AlphaDent atau DentalAI).
2. **Siapkan dataset berbeda untuk adaptasi:** Cari dataset gigi lain yang terpisah dari data *pretraining* tersebut untuk melakukan *fine-tuning* menggunakan *pipeline* pelatihan yang dibangun tim.
3. **Lakukan minimal tiga eksperimen perbandingan:** Jangan berhenti pada satu model atau satu konfigurasi. Tim dapat membandingkan:
   - **Perbedaan arsitektur atau versi model**, misalnya membandingkan **YOLOv8**, **YOLO11**, dan **YOLO26**; atau
   - **Perbedaan pendekatan pelatihan**, misalnya membandingkan performa model *pretrained* langsung (*baseline*) melawan model yang telah di-*fine-tuning*, atau menguji variasi *hyperparameter* (*pengaturan parameter pelatihan seperti learning rate, epoch, atau ukuran batch*).

Walaupun pada akhirnya **aplikasi produksi hanya menggunakan satu model terbaik**, seluruh proses eksperimen perbandingan tersebut wajib dilakukan dan didokumentasikan agar terlihat bagaimana tim mengambil keputusan teknis berbasis bukti kuantitatif.

---

## Pencegahan Data Leakage dan Konsistensi Evaluasi

Pada sesi akhir asistensi, Bang Rifqi memberikan peringatan khusus mengenai **kebocoran data (*data leakage*)**—kondisi ketika data yang seharusnya dipakai untuk menguji model ternyata sudah pernah dilihat oleh model saat proses pelatihan (*pretraining* maupun *fine-tuning*).

> [!important] Waspadai Kebocoran Data (Data Leakage)
> Pastikan dataset yang dipakai untuk *fine-tuning* maupun pengujian akhir (*testing*) **tidak tumpang tindih** dengan dataset yang digunakan untuk melatih *pretrained model* awal. Menguji model pada data yang sudah dikenalnya akan menghasilkan skor evaluasi yang tampak sangat tinggi secara semu, padahal saat diaplikasikan ke dunia nyata performanya anjlok.

Masalah ini sangat krusial bagi tim karena dalam dokumen ide sebelumnya terdapat rencana memadukan model dari dataset publik dengan dataset evaluasi lain. Tim mengakui sempat hampir melakukan pelatihan atau pengujian memakai dataset yang sama dengan data *pretraining* bawaan repositori. Sebagai prinsip evaluasi yang sehat, Bang Rifqi menekankan bahwa **performa yang konsisten antara data pengujian (*testing*) dan pengujian langsung di aplikasi jauh lebih baik** daripada angka akurasi atau mAP yang tinggi di pengujian namun gagal total saat menerima foto dari kamera pengguna di aplikasi.

> [!note] Catatan Tambahan dari Dokumen Ide
> Dalam `DOKUMEN VISKOM KEL.pdf`, penggabungan dataset seperti *pretrained AlphaDent* dengan dataset evaluasi eksternal (*Annotated Intraoral Dataset*) juga menuntut penyamaan definisi kelas dan format anotasi terlebih dahulu sebelum pengujian dilakukan.

---

## Originalitas Ide dan Implementasi Codebase Mandiri

Ketika tim menanyakan apakah meng-upgrade kode repositori YOLOv8 ke versi lebih baru (seperti YOLO11) sudah cukup dianggap sebagai kontribusi, Bang Rifqi merujuk langsung pada **Kriteria 1 (*Idea Originality & Problem Definition*)** di rubrik proyek.

Dalam rubrik tersebut, proyek dilarang merupakan salinan langsung atau variasi dangkal dari tutorial publik, *notebook* Kaggle, atau proyek lain yang sudah ada. Mengingat topik deteksi karies gigi sudah memiliki sejumlah implementasi publik, tim diarahkan untuk:

- **Membangun *codebase* secara mandiri dari awal**, bukan sekadar melakukan *git clone* lalu *copy-paste* dengan mengubah beberapa baris kode saja. Dokumentasi GitHub yang ditemukan dapat dijadikan referensi alur teknis, tetapi implementasi kode proyek harus ditulis dan dirangkai ulang oleh tim sendiri.
- **Menjaga keunikan masalah dan solusi aplikasi**, sebagaimana catatan pada dokumen ide bahwa aplikasi perlu diposisikan sebagai **alat bantu skrining awal** (bukan pengganti diagnosis dokter gigi) dengan nilai tambah nyata, seperti panduan pengambilan foto gigi dan validasi kualitas gambar bagi pengguna awam.

---

## Kebutuhan Fitur Aplikasi, Arsitektur Web, dan Deployment

Tim turut mengklarifikasi batasan fitur aplikasi yang diharapkan dalam penilaian, termasuk apakah aplikasi perlu dirancang sebagai **PWA (*Progressive Web App*)**, memiliki fitur autentikasi/registrasi pengguna, serta apakah harus di-*deploy* secara daring.

Arahan yang diberikan Bang Rifqi mengenai pengembangan aplikasi mencakup tiga hal utama:

- **Fokus pada inti Visi Komputer:** Fitur tambahan seperti **PWA** ataupun sistem registrasi akun tidak memiliki keterkaitan langsung dengan penilaian mata kuliah Visi Komputer, sehingga tidak perlu diprioritaskan. Media aplikasi pun dibebaskan selama dapat dijalankan secara nyata (web, mobile, desktop, ataupun dasbor interaktif), sehingga membangun aplikasi **berbasis web** yang dapat mengakses kamera atau unggah gambar sudah memenuhi syarat minimum.
- **Fitur pendukung sebagai nilai tambah (*bonus*):** Menambahkan fitur manajemen data sederhana seperti **CRUD (*Create, Read, Update, Delete*)**—misalnya dokter atau pengguna dapat menambahkan data pasien atau menyimpan riwayat hasil pemindaian (*scan*) agar bisa ditinjau kembali—akan menjadi nilai bonus dibandingkan aplikasi yang hanya menampilkan prediksi sekali pakai.
- **Saran *deployment* sederhana:** Meskipun tidak diwajibkan secara mutlak dalam kondisi skala besar, tim **sangat disarankan melakukan *deployment* sederhana** agar aplikasi dapat diakses langsung dan didemokan dengan lancar saat presentasi. Selain itu, langkah *deployment* memungkinkan tim mengevaluasi apakah performa model menurun ketika berpindah dari lingkungan *notebook/testing* ke lingkungan aplikasi nyata, serta menunjukkan cara tim menangani masalah penurunan performa tersebut.

---

## Struktur Technical Report dan Penyesuaian Bobot Rubrik

### Format Laporan Teknis (*Technical Report*)

Saat ditanyakan mengenai template baku laporan, belum ditemukan template resmi dari instruksi maupun LMS pada saat asistensi berlangsung (Bang Rifqi mengarahkan tim untuk mengecek ulang LMS kelas masing-masing). Apabila memang tidak ada template khusus, format laporan dibebaskan—namun Bang Rifqi **menyarankan penggunaan struktur layaknya *paper* ilmiah** dengan komponen inti berikut:

- **Latar Belakang & *Related Work*:** Menjelaskan permasalahan, pengguna sasaran, serta posisi proyek dibanding penelitian/solusi terdahulu (rubrik mensyaratkan sitasi dan perbandingan minimal 3 paper/model relevan untuk skor maksimal).
- **Metode (*Method*):** Menjelaskan secara transparan arsitektur model yang digunakan, status *pretraining* vs *fine-tuning*, rincian dataset beserta **tautan/link sumber dataset** agar dapat diverifikasi, serta prapemrosesan data.
- **Hasil dan Pembahasan (*Results & Discussion*):** Menyajikan hasil eksperimen perbandingan model secara kuantitatif (metrik seperti *mAP*, *IoU*, *precision*, *recall*) maupun kualitatif (analisis kasus berhasil dan kasus gagal).

### Klarifikasi Bobot Penilaian Rubrik

Dalam sesi tanya jawab sempat terjadi pembahasan singkat mengenai persentase bobot tiap komponen penilaian dari ringkasan grup. Berdasarkan dokumen resmi `CV_Final_Project_Brief_and_Rubric.pdf`, berikut rincian bobot rubrik yang berlaku sebagai acuan tim:

| Kriteria Penilaian | Bobot | Fokus Utama untuk Nilai Maksimal |
| --- | --- | --- |
| 1. *Idea Originality & Problem Definition* | 15% | Bukan salinan tutorial/demo; alasan kuat mengapa *detection/grounding* tepat |
| 2. *Related Work / Literature Grounding* | 5% | Mengutip dan membandingkan minimal 3 paper/model relevan |
| 3. *Technical Approach & Model Implementation* | 25% | Bobot terbesar: *pipeline* tepat, adaptasi/*fine-tuning* model, penanganan *edge case* |
| 4. *Dataset Handling & Preprocessing* | 10% | Kurasi data jelas, pembersihan, dan protokol anotasi konsisten |
| 5. *Application Development (UI/UX & Usability)* | 15% | Aplikasi berjalan mulus, input nyata, inferensi stabil, dan *error handling* baik |
| 6. *Evaluation & Analysis of Results* | 15% | Metrik tepat (*mAP*, *IoU*, *precision/recall*) disertai analisis mendalam kasus sukses & gagal |
| 7. *Technical Report & Documentation* | 10% | Laporan 4–8 halaman terstruktur rapi; repositori kode terdokumentasi dan *reproducible* |
| 8. *Presentation & Live Demo* | 5% | Presentasi 8 menit + tanya jawab 5 menit beserta demo langsung yang berjalan lancar |

> [!note] Klarifikasi Catatan Transkrip
> Pada transkrip otomatis sempat tertulis *"aplikasi development cuma 50%"* saat anggota tim membacakan ringkasan rubrik. Merujuk pada dokumen resmi `CV_Final_Project_Brief_and_Rubric.pdf` dan penegasan Bang Rifqi bahwa bobot terbesar berada pada *Technical Approach & Model Implementation* (25%), bobot *Application Development* yang sebenarnya adalah **15%**.

---

## Poin Penting

- **Tidak cukup hanya *inference*:** Menggunakan *pretrained model* secara langsung tanpa *fine-tuning* atau eksperimen baru akan menghasilkan nilai yang rendah, sekalipun diperbolehkan oleh brief.
- **Eksperimen perbandingan wajib ada:** Lakukan minimal tiga variasi eksperimen (misalnya membandingkan YOLOv8, YOLO11, dan YOLO26, atau membandingkan *baseline pretrained*, model *fine-tuned*, dan variasi *hyperparameter*).
- **Bangun *codebase* sendiri:** Hindari *copy-paste* mentah repositori atau tutorial GitHub; bangun ulang struktur kode dan integrasinya secara mandiri.
- **Jaga kebersihan data (*no data leakage*):** Pastikan dataset untuk *fine-tuning* dan pengujian berbeda dari dataset yang melatih *pretrained model* awal.
- **Prioritaskan fungsionalitas Visi Komputer dibanding fitur web pelengkap:** Fokuskan aplikasi web pada akses kamera/unggah foto, keluaran prediksi yang informatif, penyimpanan hasil/CRUD sederhana (nilai bonus), serta *deployment* sederhana agar konsistensi performa model dapat diuji langsung. Fitur pelengkap seperti PWA atau registrasi akun tidak perlu diprioritaskan karena tidak masuk penilaian inti Visi Komputer.
- **Transparansi sumber data di laporan:** Cantumkan tautan (*link*) seluruh dataset yang dipakai di bagian metode laporan agar mudah diverifikasi.

---

## Istilah

| Istilah | Arti singkat |
| --- | --- |
| *Pretrained model* | Model yang bobotnya sudah dilatih sebelumnya pada dataset tertentu sehingga siap dipakai atau diadaptasi ulang |
| *Fine-tuning* | Proses melatih kembali model *pretrained* menggunakan dataset baru agar bobotnya beradaptasi dengan domain/kasus spesifik |
| *Inference* | Tahap menjalankan model terlatih untuk menghasilkan prediksi pada data baru tanpa memperbarui bobot model |
| *Object detection* | Tugas mengenali jenis objek sekaligus menentukan lokasinya menggunakan kotak pembatas (*bounding box*) |
| *Instance segmentation* | Tugas mendeteksi setiap objek sekaligus menandai bentuk pikselnya (*mask*) secara terpisah per instans |
| *Data leakage* | Kebocoran data uji ke dalam proses pelatihan model sehingga metrik evaluasi menjadi tinggi secara semu |
| *Hyperparameter* | Parameter konfigurasi pelatihan model yang ditentukan sebelum training (mis. *learning rate*, jumlah *epoch*, ukuran gambar) |
| *Deployment* | Proses memasang dan menjalankan aplikasi/model pada lingkungan server atau hosting agar dapat diakses dan diuji pengguna |
| *mAP & IoU* | Metrik evaluasi deteksi objek: *Intersection over Union* (akurasi tumpang tindih kotak prediksi vs asli) dan *mean Average Precision* |
| *Dental caries* | Kerusakan atau pembusukan jaringan gigi yang umum dikenal sebagai gigi berlubang |
| *PWA* | *Progressive Web App*; teknologi aplikasi web agar berperilaku mirip aplikasi native di ponsel |

---

## Pertanyaan Terbuka

Dua pertanyaan yang dicatat langsung oleh Bang Rifqi pada akhir asistensi untuk dikonfirmasi kepada dosen pengampu:

1. **Kelayakan *Instance Segmentation* pada *track Object Detection*:** Apakah tim diperbolehkan menggunakan pendekatan *instance segmentation* (seperti pada model berbasis dataset DentalAI) apabila *track* resmi yang tertera di brief proyek akhir adalah *Object Detection*?
2. **Pelaporan kontribusi individu anggota kelompok:** Apakah rincian pembagian kontribusi per individu wajib dituliskan secara eksplisit di dalam *Technical Report*, cukup disampaikan lisan saat presentasi, atau keduanya?

---

## Info Perkuliahan

- **Penilaian kontribusi anggota & GitHub:** Menurut Bang Rifqi, riwayat *commit* GitHub tim tidak dijadikan tolok ukur penilaian individual secara langsung (pembagian tugas misalnya dua orang mengerjakan pemodelan dan satu orang menyusun laporan pada prinsipnya diperbolehkan, sambil menunggu konfirmasi formal dosen terkait pencantumannya di laporan/presentasi).
- **Kewajiban dokumen *Technical Report* & repositori:** Mengacu pada `CV_Final_Project_Brief_and_Rubric.pdf`, proyek akhir memiliki bobot **25% dari total nilai mata kuliah**, dengan luaran utama berupa proposal proyek, repositori kode sumber lengkap beserta README dan lisensi/atribusi, laporan teknis **4–8 halaman**, serta presentasi langsung **8 menit** dan tanya jawab **5 menit** pada **Week 15** (pengumpulan laporan & tautan repositori paling lambat akhir batas waktu **Week 14**).
- **Rencana tindak lanjut tim:**
  1. Memastikan dataset baru yang terpisah dari data *pretraining* agar bebas dari *data leakage* (mempertimbangkan opsi *fine-tuning* maupun *training* ulang dari awal berdasarkan referensi dokumentasi repositori yang ada).
  2. Menyiapkan minimal tiga skenario eksperimen perbandingan model/konfigurasi (misalnya YOLOv8, YOLO11, YOLO26, atau variasi *hyperparameter*) sebelum memilih satu model terbaik untuk aplikasi web **DentalScan**.
  3. Membangun *codebase* dan aplikasi web secara mandiri serta melakukan *deployment* sederhana untuk kebutuhan demo dan evaluasi langsung.
