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
