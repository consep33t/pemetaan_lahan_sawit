# 🌴 Pemetaan Sawit API (Backend)

![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![PostGIS](https://img.shields.io/badge/PostGIS-336791?style=for-the-badge&logo=postgresql&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)

API tangguh berbasis spasial untuk memetakan dan memonitor perkebunan kelapa sawit, ditenagai oleh **FastAPI** dan **PostGIS**.

## ✨ Fitur Utama

- **Geospatial Data Handling**: Penyimpanan dan pengolahan poligon area serta titik pohon sawit.
- **RESTful API**: Endpoint super cepat menggunakan FastAPI.
- **Environment Management**: Konfigurasi aman dengan `.env` menggunakan `pydantic-settings`.
- **Database Skalabel**: Ditenagai oleh PostgreSQL dengan ekstensi PostGIS untuk query spasial yang kompleks.

## 🚀 Persiapan & Instalasi

### 1. Clone Repository & Setup Virtual Environment
```bash
git clone <repository_url>
cd sawit_be
python -m venv venv
venv\Scripts\activate  # Windows
# atau: source venv/bin/activate  # Mac/Linux
```

### 2. Instalasi Dependensi
```bash
pip install -r requirements.txt
```

### 3. Konfigurasi Environment
Salin `.env.example` menjadi `.env` dan sesuaikan dengan kredensial database Anda.
```bash
cp .env.example .env
```
*(Pastikan kredensial di `.env` sudah benar dan terhubung ke database yang memiliki ekstensi `postgis`).*

### 4. Menjalankan Server

Pastikan *virtual environment* sudah aktif sebelum menjalankan server:

```bash
venv\Scripts\activate  # Untuk Windows
# source venv/bin/activate  # Untuk Mac/Linux

uvicorn app.main:app --reload
```
API akan berjalan di `http://localhost:8000`. Akses dokumentasi interaktif (Swagger UI) di `http://localhost:8000/docs`.

## 📂 Struktur Direktori

```text
sawit_be/
├── app/               # Logic aplikasi (Routes, Models, Config)
├── venv/              # Virtual environment
├── .env               # File environment (Aman, tidak di-push)
├── .env.example       # Template environment variables
├── requirements.txt   # Dependensi project
└── README.md          # Dokumentasi ini
```

## 🔒 Keamanan
Semua kredensial (seperti URL database) disimpan dengan aman di file `.env` yang sudah ditambahkan ke dalam `.gitignore` sehingga tidak akan terekspos saat di-push ke GitHub.
