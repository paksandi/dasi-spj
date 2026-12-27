# Progres

- P00: repository publik tersedia; lisensi GPL-3.0 tersedia; dokumen dasar disiapkan. Perlindungan branch belum diverifikasi.
- P01A: audit deteksi instalasi berhasil pada Windows. Dua kandidat SQLite standar terdeteksi; format penyimpanan utama belum diketahui. Tidak ada isi transaksi yang diperlukan untuk audit awal.
- P01B–P01D: [investigasi Windows 4.3.3](docs/ARKAS-COMPATIBILITY.md) selesai terbatas pada satu instalasi. Dua kandidat adalah satu templat SQLite, 44 tabel dan sembilan hitungan nol. WAL kandidat aktif sesuai SQLite, header utama nonstandar. Enkripsi belum pasti. Akses SQL aktif dan sinkronisasi ditunda. Berikutnya uji PDF BKU sintetis dan konfirmasi jalur baca resmi.
- P01F: [deteksi laporan](docs/ARKAS-REPORT-CONNECTOR.md) diuji pada ARKAS 4.3.3 di Windows. PDF BKU terbaca sebelum unduh. PDF Rincian Objek lama juga terbaca. Uji sintetis lulus untuk kandidat, berkas hilang, berubah, terpotong dan penanda salah. Ekstraksi transaksi belum diuji.
- P01G: [Detail Pembelanjaan](docs/ARKAS-TRANSACTION-DETAIL.md) diuji lewat UI Automation pada BKU selesai di Windows. Label penyedia, ID, tanggal lapor dan NTPN terdeteksi. Kepala tiga PDF berhasil dibandingkan. Ekspor detail dan API baca belum ditemukan. Pemetaan nilai, harga per item, pembayaran dan pajak belum tervalidasi.
- P02–P15: belum dimulai.

Default port 9193, fallback port kosong, larang 5774 dan 8535. Jangan mempublikasikan hasil audit sekolah.
