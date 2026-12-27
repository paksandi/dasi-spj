# P01G — Detail Pembelanjaan ARKAS 4.3.3

**Kesimpulan.** Windows UI Automation (UIA) dapat mengenali detail yang
dibuka operator pada BKU selesai. Nama penyedia, ID transaksi, tanggal
lapor dan NTPN memiliki label khusus yang tidak ditemukan pada kepala
tabel dua laporan utama. Kelayakan membaca transaksi lengkap secara
otomatis masih perlu diuji dengan data sintetis.

## Perbandingan sumber

Satu dialog aktif diperiksa pada Windows. Untuk laporan lokal, pdftotext
4.06 berhasil memproses bagian atas halaman pertama ketiga PDF (kode
keluar 0). Hanya kata umum pada kepala laporan yang digunakan. Periode
dan kesamaan transaksi antarberkas tidak diverifikasi. Tanda — berarti
kolom atau label khusus belum teridentifikasi dalam cakupan tersebut.

| Informasi | Dialog Detail Pembelanjaan | BKU | Buku Pembantu Rincian Objek Belanja |
|---|---|---|---|
| ID dan tanggal | ID Transaksi, Tanggal Transaksi | Tanggal, No Bukti | Tanggal, No |
| Penyedia | Nama Penyedia Barang/Jasa | — | — |
| Kegiatan dan rekening | Kegiatan, Rekening Belanja | Kode Kegiatan, Kode Rekening | Kode Rekening di kepala laporan |
| Uraian | Uraian | Uraian | Uraian |
| Volume, satuan, harga satuan | Belum terpisah secara andal | — | — |
| Total | Total Transaksi | Penerimaan, pengeluaran, saldo | Realisasi dan jumlah anggaran |
| Metode pembayaran | Belum terikat ke dialog | — | — |
| Jenis, dasar, tarif dan nominal pajak | Rincian tidak terkonfirmasi | — | — |
| Tanggal pelaporan dan NTPN | Tanggal Lapor, Nomor Transaksi Penerimaan Negara (NTPN) | — | — |

Nomor bukti atau nomor urut belum terbukti sama dengan ID transaksi.
Pengeluaran kas dan realisasi per rekening juga belum tentu setara
dengan total satu nota. Jangan menggabungkan baris berdasarkan tanggal
dan nominal saja.

## Hasil uji aksesibilitas

1. Pemeriksaan awal hanya melihat sembilan panel. Pengulangan dalam sesi
   desktop pengguna menemukan dokumen, tabel latar dan dialog. Penyebab
   perbedaan belum terisolasi. Tidak ada perubahan konfigurasi ARKAS.
2. Pencarian dibatasi ke turunan jendela Detail Pembelanjaan. Inventaris
   mencakup 25 Text, 11 Group, dua Edit dan satu Button, termasuk elemen
   di luar tampilan. Pencocokan label hanya memakai kontrol terlihat.
   Dua Edit di sekitar label pelaporan mendukung ValuePattern. Nilainya
   tidak diminta. Dukungan pola ini belum menjamin isian tersedia atau
   dapat dipetakan dengan benar untuk setiap transaksi.
3. Teks uraian memiliki indikasi satuan atau perkalian, tetapi pola lengkap
   kuantitas × harga tidak terkonfirmasi. [Panduan pengisian barang dan jasa](https://pusatinformasi.rumahpendidikan.kemendikdasmen.go.id/hc/id/articles/52436628475417-Mengisi-Detail-Pembelanjaan-Barang-atau-Jasa-pada-BKU-ARKAS-4)
   membahas harga satuan saat input. Ketersediaannya pada tampilan BKU
   selesai perlu diuji terpisah.
4. Tabel latar memuat istilah pembayaran dan pajak. Belum ada pemetaan
   baris ke dialog aktif. Tombol Cetak ditemukan di luar dialog.
   Nama satu tombol dialog tidak cocok dengan cetak, simpan, ekspor atau
   unduh. Tidak ada tombol yang diaktifkan.

Pemeriksaan hanya memakai metadata kontrol dan pencocokan teks lokal.
Tidak ada klik, pengguliran, perubahan nilai, pembukaan ulang BKU,
transaksi baru atau akses database. Lihat [pola kontrol UIA Microsoft](https://learn.microsoft.com/en-us/windows/win32/winauto/uiauto-controlpatternsoverview).

## Keluaran lain dan integrasi

- Inventaris output, out, query dan report menemukan 32 PDF, 18 SQL dan
  enam FR3. Tidak ditemukan ekspor detail terstruktur di folder tersebut.
  Pencarian nama terkait pembelanjaan, transaksi dan kuitansi di profil
  ARKAS serta direktori sementara pengguna tidak menemukan kandidat.
  Berkas sesaat atau bernama lain masih mungkin.
- Buku Pembantu Pajak memuat penanda PPN dan PPh serta kolom debit,
  kredit dan saldo. Kepala tabel yang diperiksa tidak menunjukkan NTPN
  atau Tanggal Lapor. [Panduan Lapor Pajak](https://pusatinformasi.rumahpendidikan.kemendikdasmen.go.id/hc/id/articles/52436721740697-Lapor-Pajak-pada-ARKAS-4)
  menjelaskan asal NTPN dari bukti bayar. PDF bank dan tunai juga ada,
  tetapi belum diuji sebagai sumber metode pembayaran per nota.
- Tidak teramati listener TCP milik proses arkas_desktop saat pemeriksaan.
  [Integrasi ARKAS–SIPLah](https://pusatinformasi.rumahpendidikan.kemendikdasmen.go.id/hc/id/articles/52431233749273-Tentang-Integrasi-ARKAS-SIPLah-dan-Portal-Integrasi-Halaman-Pemetaan-Pembelanjaan)
  mendokumentasikan alur pemetaan belanja. Belum ditemukan API baca
  pihak ketiga untuk detail BKU selesai dalam sumber yang diperiksa.

## Keputusan untuk DASI SPJ

Pertahankan [deteksi laporan](ARKAS-REPORT-CONNECTOR.md) untuk rekonsiliasi.
Uji UIA sebagai pelengkap saat operator membuka satu detail. Gunakan
dialog sintetis dengan beberapa item, pajak kosong atau berganda, dan
dua nota bernominal sama. Verifikasi pasangan label dan nilai, ketepatan
ID, jumlah per item serta kaitan ke baris pembayaran. Jika dialog berubah,
label hilang atau pencocokan ambigu, hentikan pengambilan dan minta
pemeriksaan operator. Jangan mencatat isi kontrol dalam log.
