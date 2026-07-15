# Google Slides Embed Extractor

Mengekstrak slide dari Google Presentation yang di-embed (tidak bisa didownload)
dengan cara screenshot setiap slide lalu menggabungkannya menjadi satu PDF.

## Instalasi

```bash
pip install playwright Pillow
playwright install chromium
```

Aktifkan virtual environment bila menggunakan `venv`:
```bash
.\venv\Scripts\activate
```

## Cara pakai

```bash
python google_slides_extractor.py <URL_EMBED> [output.pdf] [opsi]
```

Contoh:
```bash
python google_slides_extractor.py "https://docs.google.com/presentation/d/e/2PACX-.../pubembed?start=false&loop=false&delayms=3000&slide=id.p3" output.pdf
```

Bila argumen `output.pdf` dikosongkan, file akan dibuat otomatis dengan nama
`output1.pdf`, `output2.pdf`, … (menyesuaikan angka terbesar yang ada).

### Opsi

| Opsi           | Default | Keterangan                          |
|----------------|---------|-------------------------------------|
| `--width`      | 1280    | Lebar screenshot                    |
| `--height`     | 720     | Tinggi screenshot                   |
| `--max-slides` | 200     | Batas maksimal slide yang diambil   |
| `--wait`       | 1500    | Waktu tunggu per slide (milidetik)  |

## Catatan

- URL yang didukung berformat `/pubembed?...` atau `/pub?...`; parameter
  `slide=id...` otomatis dihapus agar mulai dari slide pertama.
- Resolusi 2x (retina) digunakan untuk hasil lebih tajam.
- Navigasi antar-slide mencoba tombol "Next", lalu panah kanan, lalu klik
  tengah + panah kanan.
- Deteksi slide terakhir berdasarkan dua screenshot berturut-turut yang identik.
