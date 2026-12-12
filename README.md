# TugasBesar_DataRealtime

PEMANTAUAN GEMPA USGS

Proyek tugas besar Pemrosesan Data Real Time ini mengambil data gempa dari USGS, menyimpan riwayat revisinya di PostgreSQL, dan menampilkan hasil query melalui dashboard Streamlit. Satu gempa bisa muncul dalam beberapa polling. Kombinasi event_id dan updated_at digunakan untuk membedakan revisi baru dari data yang dikirim ulang.

Sumber data USGS GeoJSON harian
https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson

CARA MENJALANKAN PROYEK

Nomor sel pada panduan ini dihitung dari awal notebook, termasuk sel Markdown.
1. Siapkan PostgreSQL lokal dan Jupyter Notebook. Notebook juga bisa dibuka di VS Code menggunakan kernel Python 3.10 atau lebih baru. Buka notebook dari folder utama proyek agar file sampel, skrip SQL, dan bukti pengujian tersimpan di lokasi yang sesuai.
2. Buat database gempa_usgs satu kali. Jika menggunakan pgAdmin, buka Query Tool pada database postgres, lalu jalankan perintah berikut.
   CREATE DATABASE gempa_usgs;
3. Jalankan sel 2 sampai 5 secara berurutan. Sel 2 memasang dependensi Python. Konfigurasi awal menggunakan pengguna postgres, host localhost, dan port 5432. Masukkan password PostgreSQL saat diminta di sel 5. Jika PGPASSWORD sudah diatur pada sesi lokal, notebook akan menggunakannya. Koneksi berhasil jika output menampilkan nama database gempa_usgs dan nama pengguna.
4. Pastikan internet aktif, lalu jalankan sel 6 sampai 20. Notebook menyimpan respons asli USGS di folder samples/, memeriksa fitur GeoJSON, dan menyimpan hasilnya di tabel poll, quake, dan quake_version. View latest_quake memilih versi terbaru untuk setiap ID gempa. Hasil tiga query dan jawaban analitis dapat dilihat di sel 18 dan 20.
5. Jalankan sel 22 untuk membuat file streamlit_app.py, lalu jalankan sel 24 untuk memulai dashboard. Buka alamat yang muncul setelah tulisan “Dashboard siap”. Klik “Muat ulang” untuk membaca data terbaru dari PostgreSQL. Untuk melihat hasil replay, jalankan sel 32 dan 34 terlebih dahulu, lalu pilih “Tampilkan replay sampel USGS” pada dashboard.
   
## PERTANYAAN ANALITIS
1. Gempa terbaru mana yang melampaui ambang magnitudo? Ambang awal adalah magnitudo lebih dari 4,0. Hasil diurutkan dari waktu kejadian terbaru.
2. Bagaimana sebaran gempa per jam dan kelas kedalaman? Setiap ID gempa dihitung satu kali menggunakan versi terbarunya. Waktu dikelompokkan per jam dalam WIB. Gempa dangkal memiliki kedalaman kurang dari 70 km, gempa menengah dari 70 hingga kurang dari 300 km, dan gempa dalam mulai dari 300 km.
3. Bagaimana magnitudo berubah sepanjang revisi? Untuk ID gempa yang dipilih, magnitudo setiap versi dibandingkan dengan versi sebelumnya berdasarkan urutan updated_at.
Pada hasil notebook yang tersimpan, gempa dengan ID nc75473631 memiliki tiga versi dan ketiganya mencatat magnitudo 3,53. Contoh ini menunjukkan bahwa USGS dapat merevisi informasi kejadian sementara nilai magnitudonya tetap. Hasil query dapat berubah ketika kolektor mengambil data baru.

## OBSERVASI LANGSUNG MINIMAL 30 MENIT
1. Pada sel 26, ubah MULAI_OBSERVASI dari False menjadi True, lalu jalankan sel tersebut satu kali. Biarkan kernel, PostgreSQL, dan koneksi internet tetap aktif. Notebook menjadwalkan 32 percobaan polling dengan jarak mulai sekitar 60 detik. Jika sel aktif dijalankan ulang, notebook akan memulai sesi baru dengan run_id berbeda.
2. Setelah polling selesai, jalankan sel 28 dan 29. Periksa durasi aktual antara polling pertama dan terakhir. Pastikan durasinya mencapai minimal 30 menit. Output juga menunjukkan jumlah polling berhasil dan gagal, fitur yang diterima, ID unik, versi baru, jumlah sampel, median, serta P95.
3. Simpan notebook beserta outputnya. Bukti observasi tersedia di evidence/live/<run_id>/. Setelah sesi selesai, MULAI_OBSERVASI dapat dikembalikan ke False agar observasi baru hanya dimulai saat diperlukan.
Median dan P95 dihitung dari selisih antara waktu gempa terjadi dan waktu respons USGS diterima kolektor. Setiap versi yang baru tersimpan menyumbang satu sampel. Karena feed USGS mencakup 24 jam terakhir, polling pertama dapat memuat gempa yang sudah terjadi beberapa jam sebelumnya. Untuk melihat pengaruhnya, bandingkan umur_informasi.csv dengan umur_setelah_polling_awal.csv. Jika jumlah sampel nol, median dan P95 belum tersedia.

## PENGUJIAN INTEGRITAS
Jalankan sel 32 untuk menyiapkan skema uji dan uji_replay. Keduanya berada dalam database gempa_usgs.
1. Uji replay, sel 34. Notebook membaca file GeoJSON yang sama sebanyak dua kali. Pengiriman kedua seharusnya menambah nol versi baru. Nama file dan hash SHA-256 dicatat agar sampel yang digunakan dapat diperiksa kembali.
2. Uji payload tidak valid, sel 36. Payload dengan struktur yang salah menghasilkan status error. Pada payload campuran, fitur tanpa ID ditolak dan fitur yang valid tetap tersimpan.
3. Uji revisi magnitudo, sel 38. Dua data sintetis menggunakan ID dan waktu kejadian yang sama. Pada data kedua, waktu revisi maju sepuluh menit dan magnitudo berubah dari 4,2 menjadi 4,5. Hasil yang diharapkan adalah dua versi di quake_version dan satu baris bermagnitudo 4,5 di latest_quake.
4. Uji gangguan koneksi, sel 40. Pastikan internet aktif lalu tekan Enter pada prompt pertama. Putuskan internet pada komputer yang menjalankan kernel, lalu tekan Enter pada prompt kedua. Sambungkan kembali internet sebelum menekan Enter pada prompt terakhir. Biarkan setiap kolom input kosong. Urutan status yang diharapkan adalah ok, error, ok.
LOKASI FILE DAN BUKTI

Notebook .ipynb memuat kode kolektor, query analitis, observasi, dan pengujian. File streamlit_app.py memuat aplikasi dashboard.

sql/ berisi 01_inisialisasi.sql untuk pembuatan skema dan 02_query_wajib.sql untuk menjalankan tiga query melalui pgAdmin.

samples/ berisi respons GeoJSON aktual dari USGS yang dapat digunakan kembali untuk replay.

evidence/query/<waktu_ekspor>/ berisi hasil tiga query dalam format CSV beserta parameter yang digunakan.

evidence/live/<run_id>/ berisi polling.csv dan hasil perhitungan statistik untuk satu sesi observasi. Gunakan berkas dengan run_id yang sama ketika menyusun laporan.

evidence/uji/<sesi_uji>/ berisi sampel dan hasil pengujian, termasuk bukti replay dan revisi sintetis.

evidence/polling.log berisi catatan kolektor dan alasan penolakan fitur.

Setelah ketiga query selesai dijalankan, jalankan sel 42 untuk mengekspor skrip SQL dan hasil query ke folder masing-masing.
