# News-image-03

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/ahh955/News-image-03/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/ahh955/News-image-03/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

**The World Ledger** merangkum 35 berita dalam koran berbahasa Inggris bertanggal Kamis, 3 Desember 2026 (WIB): klaim IRGC di Hormuz, peringatan enkripsi pascakuantum dan harga Bitcoin sebagai fakta terpisah, serta anomali suhu global November. Peta dengan sepuluh penanda menghubungkan lokasi dengan nomor berita; grid empat kolom memuat politik, ekonomi, teknologi, olahraga, sains, budaya, dan dunia. Kotak DATE CHECK menjelaskan jendela laporan 1–3 Desember dan tanggal olahraga setempat. Semua teks digambar dengan font sistem FreeSerif/FreeSans, bukan gambar teks generatif; seluruh kode dan bentuk peta dibuat dari nol dalam sesi ini, dengan NEWS.md yang disediakan sebagai sumber isi.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=./output node main.ts
```

Node.js 22.18+ memakai pustaka standar saja. Program menyalin `entry.png` yang berada di sebelah `main.ts`, membuat direktori keluaran bila belum ada, dan tidak memerlukan jaringan atau akses tulis ke direktori sumber.

Untuk membangun ulang gambar dan menjalankan pemeriksaan lokal, gunakan Python 3, Pillow, dan font FreeFont di `/usr/share/fonts/truetype/freefont`:

```sh
python3 build_image.py
python3 verify.py
```

Gambar RGB 1024×1024 disimpan deterministik tanpa metadata waktu. `verification-report.json` mencatat dua hash build, pemeriksaan ukuran dan kotak teks, serta lima fixture runtime. Preview 300px dan 256px disertakan; daftar kecil membutuhkan gambar ukuran penuh. Verifikasi lokal tidak menjalankan penilaian atau mengirim entry ke make.fun.

<sub>Entered on [make.fun](https://make.fun/?ref=xsff4jzh&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>
