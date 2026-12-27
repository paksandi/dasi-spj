# P01F — Deteksi laporan ARKAS sebelum unduhan

Pada satu komputer Windows dengan ARKAS 4.3.3, DASI SPJ dapat menemukan
dan membuka PDF BKU lokal saat pratinjau tampil tanpa pengguna menekan
Unduh. Operator masih perlu membentuk laporan di ARKAS. Deteksi berkas
belum membuktikan bahwa semua transaksi bisa diekstrak atau disinkronkan.

## Bukti dan batas pemeriksaan

- Enam proses arkas_desktop aktif pada pengamatan awal. printarkas.exe
  tersedia dalam instalasi, tetapi prosesnya tidak terlihat saat itu.
  Tidak dilakukan pelacakan handle atau pembacaan memori.
- Folder output di profil ARKAS berisi 32 PDF. bku-output.pdf memiliki
  waktu tulis dalam sesi berjalan. rincian-object-output.pdf sudah ada
  sejak sesi sebelumnya. Keduanya dapat dibuka baca saja, berawalan
  %PDF- dan berakhir %%EOF. Nama tidak memuat periode. Isi halaman,
  periode dan identitas sekolah tidak diperiksa.
- Folder query memuat 18 berkas SQL dan report memuat enam templat FR3.
  Untuk masing-masing nama dasar bku dan rincian-object ada tiga SQL
  dan satu FR3 dengan waktu tulis sekitar satu hingga dua detik sebelum
  PDF terkait. Urutan ini konsisten dengan pembentukan laporan lokal.
  Hubungan sebab akibat dan proses penulis belum dibuktikan. SQL dan
  templat tidak dibaca atau dijalankan.
- Folder out dan blob_storage tidak menunjukkan berkas saat diperiksa.
  Cache, Code Cache, GPUCache, Local Storage dan Session Storage adalah
  lokasi internal. Pemeriksaan hanya memakai metadata. Tidak ditemukan
  nama berkas terkait kedua laporan di folder sementara pengguna.
  Di profil ARKAS ada tiga JSON tanpa indikasi laporan pada nama berkas,
  tanpa CSV, XML, HTML, JSONL, XLS, XLSX atau ODS yang terdeteksi.
  Berkas singkat yang sudah dihapus bisa luput.
- Pemeriksaan pasif daftar TCP Windows menemukan nol listener milik PID
  ARKAS pada saat pengukuran. Tidak ditemukan layanan Windows bernama
  ARKAS atau dokumentasi API publik pembacaan BKU dalam pencarian ini.
  Tidak ada koneksi percobaan. Layanan sesaat atau bernama lain masih mungkin.

[Panduan resmi Cetak BKU](https://pusatinformasi.rumahpendidikan.kemendikdasmen.go.id/hc/id/articles/52436938890777-Cara-Cetak-BKU-ARKAS-4)
menjelaskan pilihan format dan periode, termasuk Buku Pembantu Rincian
Objek Belanja semester. Nama berkas di atas merupakan hasil observasi
versi ini dan bisa berubah. Rincian Objek perlu validasi format sendiri
sebelum dipakai untuk mencocokkan belanja. Jangan menjumlahkan kedua
laporan sebagai dua sumber transaksi independen.

## Reproduksi dan keputusan

Jalankan dari akar proyek dengan Python 3 di Windows, sebagai pengguna
ARKAS yang sama. Jalankan diagnostik sebelum dan sesudah pratinjau.

```powershell
python -B scripts/test_check_reports.py
python -B scripts/check_reports.py
```

Diagnostik memeriksa dua nama tetap di bawah folder output ARKAS.
Dua sampel berjarak satu detik membandingkan identitas, ukuran, waktu
tulis dan status penanda PDF. Hanya nama generik dan status dicetak.
candidate berarti kedua pengamatan cocok, termasuk untuk PDF lama.
changing berarti ada perubahan. missing, unavailable, skip dan incomplete
harus ditunda. Pemeriksaan ini tidak memvalidasi struktur internal PDF.

| Jalur | Keandalan dan keputusan lintas komputer |
|---|---|
| Pantau output setelah pratinjau | Pilihan utama untuk uji berikutnya. Terbukti dapat dibaca di satu profil. Uji lagi pada versi dan komputer lain. |
| Pantau folder ekspor pilihan operator | Cadangan jika lokasi internal berubah. Masih perlu menyimpan PDF, pemilihan berkas untuk impor dapat diotomatisasi. |
| Cache dan berkas sementara | Rendah. Tidak ditemukan ekspor stabil yang didukung. |
| API atau ekspor terstruktur | Belum ada kontrak yang dapat diuji. Evaluasi ulang bila diterbitkan. |
| Database aktif | Ditunda sesuai [P01D](ARKAS-COMPATIBILITY.md). |

Untuk prototipe Go, catat keadaan awal sebelum pratinjau, pantau pembuatan
dan penggantian berkas, lalu pindai ulang secara berkala. Abaikan berkas
lama dan ulangi pembacaan bila terkunci atau berubah. Uji pada PDF sintetis
dengan judul, periode, sumber dana, halaman, saldo dan total yang diketahui.
Tolak hasil ambigu, cegah duplikasi dan minta tinjauan untuk revisi periode
yang sama. Jangan menyimpan baris transaksi ke log.
