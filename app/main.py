from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints import router as api_router
from app.core.database import Base, engine
from app.core.config import settings
from sqlalchemy import text

# Inisialisasi tabel di database
Base.metadata.create_all(bind=engine)

# Auto-migration sederhana untuk memastikan kolom baru tersedia di server
with engine.connect() as conn:
    try:
        conn.execute(text("ALTER TABLE area_sawit ADD COLUMN IF NOT EXISTS tanggal_tanam DATE;"))
        conn.execute(text("ALTER TABLE pohon_sawit ADD COLUMN IF NOT EXISTS area_id INTEGER REFERENCES area_sawit(id);"))
        conn.commit()
    except Exception as e:
        print("Info: Migrasi kolom dilewati atau gagal:", e)

app = FastAPI(title=settings.PROJECT_NAME)

# Setup CORS agar Frontend (Next.js) bisa memanggil API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Ganti dengan domain frontend yang sebenarnya di production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")

@app.get("/")
def root():
    return {"message": "Welcome to Pemetaan Sawit API"}
