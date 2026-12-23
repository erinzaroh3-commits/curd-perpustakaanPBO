# REST API CRUD Perpustakaan (Python OOP)

Studi kasus: pengelolaan data buku dengan FastAPI dan SQLite.

## Cara menjalankan
Butuh Python 3.10 atau lebih baru.

    pip install -r requirements.txt
    python -m uvicorn app:app --reload

Buka http://127.0.0.1:8000/docs untuk mencoba API.

## Endpoint
| Method | URL | Fungsi |
|---|---|---|
| POST | /buku | Tambah buku |
| GET | /buku | Lihat semua buku |
| GET | /buku/{id} | Lihat satu buku |
| PUT | /buku/{id} | Ubah buku |
| DELETE | /buku/{id} | Hapus buku |

Contoh body POST/PUT:

    {"judul": "Laskar Pelangi", "penulis": "Andrea Hirata", "tahun": 2005, "stok": 3}

## Konsep OOP
- Class: BukuInput, Buku, BukuRepository, PerpustakaanAPI
- Inheritance: Buku mewarisi BukuInput
- Encapsulation: akses database dibungkus di BukuRepository
- Composition: PerpustakaanAPI memakai objek BukuRepository
