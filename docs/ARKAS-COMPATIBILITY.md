# P01D — kompatibilitas ARKAS 4.3.3 di Windows

**Keputusan:** tunda konektor langsung dan sinkronisasi otomatis. Satu instalasi
menunjukkan bukti kuat penggunaan keluarga SQLite, tetapi format halaman
database aktif dan jalur baca yang didukung belum terverifikasi.

## Bukti lokal

Audit deteksi, lokasi, skema dan hitungan dibandingkan dengan instalasi saat
proses arkas_desktop tidak terdeteksi. Tidak ada baris transaksi yang diekspor.

| Kandidat | Hasil dan fungsi |
|---|---|
| DB-001 dan DB-002 | Dua jalur audit ke satu berkas fisik (samefile), empty-arkas.db dalam sumber daya instalasi. Akar pemindaian berbeda pada separator akhir. Skema audit identik, masing-masing 499 entri kolom. Konsisten dengan templat awal. |
| DB-003 | arkas.db di profil pengguna, kandidat utama data kerja. Pemeriksaan 16 byte awal tidak menemukan tanda SQLite format 3 standar. |
| DB-004 | Pendamping -shm, lazimnya indeks bersama WAL. |
| DB-005 | Pendamping -wal. Dua belas byte pertama menunjukkan magic SQLite WAL, versi 3007000 dan halaman 4096 byte. Panjang setelah header 32 byte habis dibagi ukuran frame 24 + 4096. |

Executable arkas_desktop.exe dan manifest arkas-desktop menunjukkan 4.3.3.
Di resources/app terdapat manifest dengan dependensi Electron, TypeORM
^0.3.31, better-sqlite3 dan better-sqlite3-multiple-ciphers (keduanya
^12.9.0). Ini rentang versi deklaratif. Di .webpack/main terdapat db,
native_modules dengan dua modul better_sqlite3*.node dan print dengan
sqlite3.dll 1.6.3.0 pada kedua varian pencetak. Konfigurasi pembaruan
memuat bidang penyedia, versi dan lokasi unduhan. Tidak diperlukan nilai
konfigurasi privat atau pemuatan pustaka ARKAS.

Menurut [spesifikasi SQLite](https://sqlite.org/fileformat2.html#walformat),
struktur WAL tersebut sesuai dengan SQLite. Pemeriksaan tidak memvalidasi
checksum atau isi frame. Dukungan beberapa cipher membuat enkripsi masuk
akal, tetapi dependensi tidak membuktikan codec yang digunakan. Header khusus,
format lain atau kerusakan belum dapat disingkirkan. Perlakukan DB-003
sebagai terlindungi. Tidak ada percobaan membuka sesi SQL pada DB-003.

## Uji terbatas pada templat

SQLite Python dengan mode=ro, immutable=1 dan query_only=ON pada templat
statis tanpa WAL menemukan 44 tabel di sqlite_master. COUNT(*) menghasilkan
nol pada kas_umum, kas_umum_nota, kas_umum_temp, aktivasi_bku, anggaran,
rapbs, rapbs_periode, report_bku dan rpt_bku, sesuai audit sebelumnya.
Jangan gunakan immutable pada basis data kerja yang bisa berubah.

kas_umum dan kas_umum_temp memiliki id_kas_umum, id_kas_nota,
id_rapbs_periode, id_ref_bku dan id_anggaran. id_kas_nota juga ada di
kas_umum_nota. PRAGMA foreign_key_list kosong pada sembilan tabel.
Nama kolom memberi petunjuk hubungan nota, periode dan anggaran.
Kardinalitas, aturan pembatalan, sumber transaksi final dan kesamaan
skema aktif belum diketahui. Hitungan ini tidak menyatakan saldo sekolah.

## Jalur yang didukung dan tindak lanjut

[Panduan bantuan database](https://pusatinformasi.rumahpendidikan.kemendikdasmen.go.id/hc/id/articles/58293412123673-Panduan-Mengambil-Database-ARKAS-4-untuk-Melengkapi-Laporan-Kendala)
menjelaskan lokasi untuk pelaporan kendala. [Pemulihan dari MARKAS](https://pusatinformasi.rumahpendidikan.kemendikdasmen.go.id/hc/id/articles/52435087052825-Cara-Perbaikan-dan-Mengunduh-Database-ARKAS-dari-MARKAS-di-ARKAS-4)
merupakan fungsi internal. Dalam sumber yang diperiksa belum ditemukan
kontrak API baca pihak ketiga atau ekspor transaksi terstruktur untuk 4.3.3.

- Deteksi kandidat layak diuji melalui %APPDATA% milik pengguna saat ini,
  subfolder Arkas dan nama arkas.db. Periksa versi, deduplikasi berdasarkan
  identitas berkas dan kecualikan templat serta pendamping. Jika ambigu,
  tidak ada akses atau versi berbeda, hentikan deteksi otomatis. Validasi
  lintas profil dan versi dengan direktori sintetis sebelum P02.
- [Panduan 4.2.17, bab XXI](https://arkas.kemendikdasmen.go.id/download/arkas4/panduan#page=152)
  mendokumentasikan cetak dan simpan PDF. Pada menu 4.3.3 yang diperiksa
  sebelumnya hanya PDF BKU yang ditemukan. Uji berikutnya memakai PDF
  sintetis multipagina, termasuk baris terpotong, saldo awal, debit,
  kredit dan saldo akhir. Tolak selisih dan tandai impor berulang untuk
  tinjauan operator. PDF hanya mendukung evaluasi impor per periode.
- Minta spesifikasi resmi ekspor atau API baca sebelum menguji data aktif.
  Sinkronisasi memerlukan identitas stabil, penanganan koreksi dan penghapusan,
  serta rekonsiliasi agregat pada sumber uji yang diizinkan.
