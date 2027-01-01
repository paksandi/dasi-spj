# Kajian konektor langsung ARKAS

## Bukti terverifikasi
- Metadata statis installer pembanding 4.2.19 menunjukkan ARKAS 4.2.19 dan Inno Setup Setup Data 6.0.0. Installer tidak dijalankan. Ekstraksi paket penuh belum berhasil karena alat ekstraksi tidak tersedia dan pengunduhan alat gagal.
- Audit 4.3.3 sebelumnya menemukan templat SQLite, bukan data transaksi aktif. Header kandidat aktif nonstandar dan WAL konsisten dengan keluarga SQLite. Cipher aktual belum terkonfirmasi.
- Uji SQLite standar independen menggunakan dua baris sintetis berhasil membaca jumlah dan total dalam mode read-only; percobaan DELETE ditolak; hash file tidak berubah. Ini bukan pengujian SQLCipher atau database ARKAS aktif.
- Tidak tersedia berkas database aktif di lingkungan pengujian ini.

## Referensi publik
- https://github.com/rofiq2774/Aplikasi-SPJ-BOSP-v2 : dokumentasi menyebut pembaca read-only mendukung SQLite/SQLCipher serta parameter kunci khusus. Lisensi terbatas; tidak ada kode yang disalin.
- https://github.com/kevindoni/SMARTSPJ_APP_NEW : dokumentasi mengklaim SQLCipher dan sinkronisasi ARKAS, bukan verifikasi independen terhadap 4.3.3.
- https://github.com/sqlcipher/sqlcipher dan https://utelle.github.io/SQLite3MultipleCiphers/docs/features/feat_rekey/ : dukungan enkripsi dan kebutuhan kunci/konfigurasi yang sesuai.

## Keputusan
Koneksi langsung tetap menjadi prioritas investigasi, tetapi belum siap implementasi produksi. Prasyarat: mekanisme akses baca yang diizinkan beserta parameter yang sesuai dan uji lokal atas salinan database. Tidak membongkar enkripsi, menyalin kode berlisensi tidak kompatibel atau mengunggah database sekolah. Tidak perlu membeli alat pembaca tambahan. Tidak ada hasil ekstraksi transaksi aktif pada tahap ini.

## Bukti pembanding 28 Desember 2026
Operator menguji SPJ BOSP v1.4.8 pada Windows. Dialog Data BKU melaporkan sumber arkas.db dan menemukan 373 baris BPU/BNU serta 52 baris pajak untuk BOS Reguler 2026. Ini bukti pembacaan yang dilaporkan aplikasi pembanding, bukan validasi independen atas SQLCipher, isi transaksi, atau rekonsiliasi. Bukti tangkapan layar tidak dimasukkan ke repo publik.

## Tool independen P02
`tools/arkas_probe.py` adalah alat diagnostik Python sementara; Go tetap target aplikasi utama. Tidak ada kode aplikasi pembanding yang disalin. Tidak mengirim data, tidak menyimpan kunci, tidak mengekspor transaksi. Koneksi membuka salinan dengan URI read-only/immutable dan query_only. Sidecar WAL/SHM/journal ditolak; salinan harus konsisten setelah aplikasi ditutup. Hash isi dibandingkan sebelum dan sesudah pembacaan. Hanya jumlah tabel biasa dan hitungan tabel yang sudah dikenal (kas_umum, kas_umum_nota, anggaran) dikeluarkan; hitungan mentah tidak setara dengan baris hasil sinkronisasi pembanding.

Uji aktual Linux, Python sqlite3 3.46.1: `python tools/arkas_probe.py --self-test` lulus (hitungan sintetis, penolakan DELETE, hash tetap, penolakan sidecar dan file tidak valid). Uji path tidak ada menghasilkan FileNotFoundError dan exit 1. Blob kode di GitHub diverifikasi identik dengan kode yang diuji: 5680ede799a3b064e56b93ebe9b68efc1d5f0758.

Mode SQLCipher bersifat eksperimental dan belum diuji: memerlukan driver sqlcipher3 yang kompatibel, kunci akses yang diizinkan serta parameter yang benar. Tidak ada tebakan kunci atau pengambilan kredensial. Referensi API: https://www.zetetic.net/sqlcipher/sqlcipher-api/ dan https://github.com/coleifer/sqlcipher3 . Driver belum tersedia di lingkungan Linux pengujian, Windows dan ARKAS aktif belum diuji. Jangan memasang driver sembarang dari internet. Jangan membagikan kunci atau database asli.

### Cara menjalankan
- `py -3 tools/arkas_probe.py --self-test` (Windows dengan Python).
- `py -3 tools/arkas_probe.py --copy "C:\Users\User\Desktop\UJI-ARKAS\arkas.db"` (SQLite standar; diperkirakan gagal pada kandidat aktif yang sebelumnya gagal di Letos).
- Mode `--engine sqlcipher` hanya untuk akses dengan kunci dan parameter yang sah setelah driver diverifikasi; jangan mengulang pengujian tanpa prasyarat itu.

Gerbang berikutnya: validasi SQLCipher sintetis menggunakan driver terverifikasi, lalu pengujian konektor langsung dengan salinan ARKAS dan akses yang diizinkan, kemudian pemetaan transaksi dan rekonsiliasi. Belum ada rilis atau merge main.

## Validasi Windows 28 Desember 2026
Operator memasang sqlcipher3 0.7.0 pada venv Python 3.14 Windows amd64. PRAGMA cipher_version melaporkan 4.22.0 community. Operator menjalankan tools/test_arkas_sqlcipher.py dari commit 3011e8061dbda889723257c95fc26c8f5b5c7724. Screenshot hasil: Ran 4 tests in 1.119s; OK. Pembacaan fixture terenkripsi, penolakan SQLite biasa, penolakan tulis, dan penolakan kunci sintetis salah lulus. Pesan HMAC pada uji negatif sesuai ekspektasi. Bukti dilaporkan operator, bukan eksekusi ulang oleh agen. Tidak ada data transaksi asli atau kredensial yang digunakan. Gerbang driver SQLCipher sintetis Windows lulus; akses ARKAS asli tetap belum terverifikasi. Prasyarat berikutnya adalah konfigurasi dan kunci yang diperoleh melalui akses yang diizinkan, atau sumber ekspor yang didukung. Jangan mengunggah data/kunci atau mencoba menebak kunci.

## Identifikasi implementasi pembanding v1.4.8
Audit metadata instalasi operator menunjukkan Electron, app.asar, direktori resources/backend, dan modul canvas native; tidak ditemukan DLL SQLCipher atau modul SQLite native dalam daftar yang dihasilkan. Manifest publik tag v1.4.8 (https://github.com/rofiq2774/Aplikasi-SPJ-BOSP-v2/blob/v1.4.8/frontend/package.json) menyatakan dependensi @7mind.io/sqlcipher-wasm ^1.4.0, entry index.js, dan backend/main.exe sebagai extra resource. README proyek menempatkan pembaca ARKAS pada proses utama Electron, sedangkan backend Python mengelola API dan database aplikasi. Ini menjelaskan kemungkinan mengapa driver tidak terdeteksi dalam audit nama DLL; isi paket terpasang tidak diverifikasi. Library independen https://github.com/7mind/sqlcipher-wasm mendokumentasikan SQLCipher WebAssembly dan lisensi MIT; versi aktual yang digunakan installer belum diverifikasi. Identifikasi dependensi tidak membuktikan parameter enkripsi, tidak menyediakan kunci, dan tidak mengubah gerbang akses. Reader Python native telah lulus uji fixture Windows; tidak ada alasan mengganti driver tanpa bukti incompatibility. Tidak ada kode pembanding, kredensial, atau data sekolah yang dimasukkan.

## Opsi adaptasi internal (belum disetujui)
Pemeriksaan ulang README pada tag v1.4.8 (https://github.com/rofiq2774/Aplikasi-SPJ-BOSP-v2/blob/v1.4.8/README.md#lisensi) menunjukkan izin penggunaan, penyalinan dan modifikasi untuk kebutuhan internal sekolah/instansi pemerintahan dengan atribusi dan pembatasan distribusi. Ini bukan lisensi GPL-3.0 yang kompatibel untuk redistribusi publik. Opsi: adaptasi lokal aplikasi pembanding untuk format dokumen kabupaten, dengan fungsi sinkronisasi normal tetap utuh, tanpa ekstraksi kunci atau perubahan kontrol akses; pisahkan sepenuhnya dari repository publik DASI SPJ. Perlu keputusan pemilik proyek sebelum mengubah arsitektur atau lingkup distribusi. Izin hak cipta perangkat lunak tidak merupakan izin melewati proteksi ARKAS. Dokumentasi resmi yang ditemukan belum menyediakan API baca pihak ketiga umum. Konektor independen publik tetap belum lulus uji ARKAS aktif. Tidak ada kode pembanding disalin, tidak ada data sekolah dipublikasikan, tidak ada perubahan lisensi, dan tidak ada merge main.


## Adaptasi internal — persetujuan pemilik 1 Januari 2027
Pemilik menyetujui kajian adaptasi internal SPJ BOSP v1.4.8, terpisah dari DASI SPJ publik. Dasar lisensi: README dan frontend/license.txt pada tag tersebut. Pertahankan atribusi, tidak mengubah mekanisme proteksi atau mengambil kunci, dan tidak menerbitkan kode pihak ketiga pada repo ini. Otorisasi akses ARKAS harus dipastikan tersendiri.

Audit sumber publik pada tag v1.4.8 melalui konektor GitHub:
- frontend/src/spjConfig.js: kategori belanja, dokumen wajib/opsional, foto dan field lampiran.
- frontend/src/pdf/spjPdf.js: renderer pdfmake; buildKwitansiSection, buildBastSection, buildRabSection, lampiran, buildSpjDocumentDefinition; payload dan pengaturan kertas harus dipertahankan atau diuji saat perubahan format.
- backend/main.py: kumpulkan_data_spj dan endpoint GET /kwitansi/{id}/spj-data menyiapkan payload; PDF legacy dinonaktifkan. frontend/src/app.js menggunakan buildSpjPdf untuk mencetak.
- frontend/tests/spjPdf.font.test.mjs: regresi dokumen, font, kategori, pergantian halaman, tanda tangan. Tidak dijalankan pada audit ini.
- root dan frontend package-lock.json tersedia; backend/requirements.txt tidak seluruhnya dipin; backend/main.spec tersedia. Build upstream memakai Python 3.10 x64, PyInstaller, Vite, Electron-builder/NSIS. Runtime aktual belum diuji.
- backend/database.py menyimpan data produksi di LOCALAPPDATA/AplikasiSPJ dan mode development di folder backend. Upload serta log diturunkan dari BASE_DIR. frontend/index.js menyimpan konfigurasi di Electron userData dan versi paket memeriksa update upstream. Backend bind 127.0.0.1 dengan port dinamis.
- Sumber publik: https://github.com/rofiq2774/Aplikasi-SPJ-BOSP-v2/tree/v1.4.8 .

Urutan: checkout lokal terpisah, pastikan profil Electron/data backend serta updater adaptasi tidak bertabrakan dengan aplikasi asli, pertahankan baseline dan atribusi, tinjau dependensi dan jalankan tes sintetis, sesuaikan renderer dan konfigurasi berdasarkan contoh dokumen daerah yang disetujui, uji regresi dan hasil cetak, uji alur normal sinkronisasi hanya jika akses diizinkan dan menggunakan salinan lokal. Tidak memakai data asli di GitHub. Foto bukti wajib autentik; jangan menghasilkan bukti transaksi fiktif. Jangan mengganti format daerah berdasarkan dugaan.

Batas audit: clone dari lingkungan eksekusi gagal karena DNS github.com tidak tersedia; pembacaan file tertentu melalui konektor berhasil. Tidak ada perubahan kode upstream, instalasi, pengujian Windows atau build baru. Format daerah belum diterima dalam tahap ini. Tidak ada merge atau rilis.

## Milestone adaptasi internal — 1 Januari 2027
Operator melaporkan checkout lokal adaptasi selesai, skrip isolasi dijalankan, dan aplikasi berhasil terbuka setelah pemasangan greenlet di .venv. Screenshot memperlihatkan halaman identitas kosong dan lokasi log terpisah DASI-SPJ-Internal. Tes PDF awal 9/12 lulus; patch fixture dan assertion disiapkan, tetapi ringkasan tes ulang tidak diterima. Operator kemudian mengonfirmasi data ARKAS 2026 terbaca sama melalui aplikasi adaptasi internal. Ini keberhasilan yang dilaporkan operator dengan konektor upstream yang dipertahankan, bukan verifikasi independen jumlah baris, pajak, hash file, atau konektor GPL DASI SPJ. Tindak lanjut: permanenkan dependensi SQLAlchemy asyncio, verifikasi regresi dan integritas lokal, kumpulkan format SPJ Kabupaten Sambas, sesuaikan modul dokumen; tidak ada kode terbatas atau data sekolah yang ditambahkan ke repo publik. Belum ada build installer, rilis, atau merge main.
