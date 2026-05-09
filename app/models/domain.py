from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, Date, ForeignKey
from sqlalchemy.sql import func
from geoalchemy2 import Geometry
from app.core.database import Base
import enum

class StatusPohon(str, enum.Enum):
    SEHAT = "sehat"
    SAKIT = "sakit"
    MATI = "mati"
    KOSONG = "kosong"

class AreaSawit(Base):
    __tablename__ = "area_sawit"

    id = Column(Integer, primary_key=True, index=True)
    nama = Column(String, index=True)
    deskripsi = Column(String, nullable=True)
    warna = Column(String, default="#0891b2")
    transparansi = Column(Float, default=0.4)
    tanggal_tanam = Column(Date, nullable=True)
    geom = Column(Geometry('POLYGON', srid=4326), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class PohonSawit(Base):
    __tablename__ = "pohon_sawit"

    id = Column(Integer, primary_key=True, index=True)
    area_id = Column(Integer, ForeignKey("area_sawit.id"), nullable=True)
    status = Column(Enum(StatusPohon), nullable=False)
    # Gunakan Point untuk lokasi pohon
    geom = Column(Geometry('POINT', srid=4326), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
