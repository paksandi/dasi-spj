# P02A — prototipe penelitian BKU

Python hanya untuk validasi pendekatan ekstraksi, bukan perubahan arsitektur produk Go. Jalankan dari folder ini: `python -m pip install -r requirements.txt`, `python -m unittest -v`, dan `python bku_probe.py <file-lokal.pdf>`. Tidak ada koneksi jaringan saat membaca PDF. Output agregat dan fingerprint juga bersifat privat; jangan unggah ke GitHub.

Format yang diuji: laporan BKU berteks, tabel delapan kolom dengan garis, nomor halaman berurutan, rekening terpotong, uraian multibaris, saldo awal termasuk penerimaan, total akhir. Enam unit test sintetis lulus; satu laporan nyata direkonsiliasi tanpa selisih dalam lingkungan pengujian Linux. PDF asli dan hasil rinci tidak disimpan di repo.

Batasan: hanya format sampel; bukan validasi keaslian dokumen. Tidak mendukung scan/OCR, format alternatif, koreksi negatif penerimaan/pengeluaran atau baris terpecah lintas halaman. Tolak format tidak dikenal. Fingerprint belum disimpan ke database, belum ada deduplikasi persisten, revisi, pengelompokan SPJ maupun konektor produksi. Perlu uji lintas periode/sumber dana dan Windows, pemeriksaan identitas tiap halaman, batas sumber daya proses dan dependensi sebelum distribusi. Pertahankan rincian bukti berulang; jangan menganggap penerimaan/setoran SIPLah sebagai belanja baru. Data kurang harus dilengkapi dari bukti sah.
