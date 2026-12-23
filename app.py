"""REST API CRUD Perpustakaan berbasis OOP (FastAPI + SQLite)."""
import sqlite3
from contextlib import closing

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


class BukuInput(BaseModel):
    """Data buku yang dikirim oleh client (sekaligus validasi)."""
    judul: str = Field(min_length=1)
    penulis: str = Field(min_length=1)
    tahun: int = Field(ge=1000, le=2100)
    stok: int = Field(ge=0)


class Buku(BukuInput):
    """Data buku tersimpan. Mewarisi BukuInput (inheritance)."""
    id: int


class BukuRepository:
    """Mengurus semua akses database (encapsulation)."""

    def __init__(self, db_path: str = "perpustakaan.db"):
        self._db_path = db_path
        self._buat_tabel()

    def _eksekusi(self, sql: str, params: tuple = ()):
        with closing(sqlite3.connect(self._db_path)) as conn:
            conn.row_factory = sqlite3.Row
            with conn:  # commit otomatis
                cursor = conn.execute(sql, params)
                return cursor.fetchall(), cursor.lastrowid, cursor.rowcount

    def _buat_tabel(self):
        self._eksekusi(
            """CREATE TABLE IF NOT EXISTS buku (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   judul TEXT NOT NULL,
                   penulis TEXT NOT NULL,
                   tahun INTEGER NOT NULL,
                   stok INTEGER NOT NULL)"""
        )

    def tambah(self, data: BukuInput) -> Buku:
        _, id_baru, _ = self._eksekusi(
            "INSERT INTO buku (judul, penulis, tahun, stok) VALUES (?, ?, ?, ?)",
            (data.judul, data.penulis, data.tahun, data.stok),
        )
        return Buku(id=id_baru, **data.model_dump())

    def semua(self) -> list[Buku]:
        rows, _, _ = self._eksekusi("SELECT * FROM buku ORDER BY id")
        return [Buku(**dict(row)) for row in rows]

    def cari(self, buku_id: int) -> Buku | None:
        rows, _, _ = self._eksekusi("SELECT * FROM buku WHERE id = ?", (buku_id,))
        return Buku(**dict(rows[0])) if rows else None

    def ubah(self, buku_id: int, data: BukuInput) -> Buku | None:
        _, _, jumlah = self._eksekusi(
            "UPDATE buku SET judul = ?, penulis = ?, tahun = ?, stok = ? WHERE id = ?",
            (data.judul, data.penulis, data.tahun, data.stok, buku_id),
        )
        return Buku(id=buku_id, **data.model_dump()) if jumlah else None

    def hapus(self, buku_id: int) -> bool:
        _, _, jumlah = self._eksekusi("DELETE FROM buku WHERE id = ?", (buku_id,))
        return jumlah > 0


class PerpustakaanAPI:
    """Mendefinisikan endpoint REST dan menghubungkannya ke repository."""

    def __init__(self, repository: BukuRepository):
        self.repository = repository
        self.app = FastAPI(title="API Perpustakaan")
        self._daftarkan_route()

    def _daftarkan_route(self):
        route = self.app.add_api_route
        route("/buku", self.create, methods=["POST"], status_code=201)
        route("/buku", self.read_all, methods=["GET"])
        route("/buku/{buku_id}", self.read_one, methods=["GET"])
        route("/buku/{buku_id}", self.update, methods=["PUT"])
        route("/buku/{buku_id}", self.delete, methods=["DELETE"])

    @staticmethod
    def _tidak_ditemukan() -> HTTPException:
        return HTTPException(status_code=404, detail="Buku tidak ditemukan")

    def create(self, data: BukuInput) -> Buku:
        return self.repository.tambah(data)

    def read_all(self) -> list[Buku]:
        return self.repository.semua()

    def read_one(self, buku_id: int) -> Buku:
        buku = self.repository.cari(buku_id)
        if buku is None:
            raise self._tidak_ditemukan()
        return buku

    def update(self, buku_id: int, data: BukuInput) -> Buku:
        buku = self.repository.ubah(buku_id, data)
        if buku is None:
            raise self._tidak_ditemukan()
        return buku

    def delete(self, buku_id: int) -> dict:
        if not self.repository.hapus(buku_id):
            raise self._tidak_ditemukan()
        return {"pesan": "Buku berhasil dihapus"}


app = PerpustakaanAPI(BukuRepository()).app
