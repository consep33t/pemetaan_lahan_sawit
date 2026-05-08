from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime
from app.models.domain import StatusPohon

class AreaSawitBase(BaseModel):
    nama: str
    deskripsi: Optional[str] = None
    warna: str = "#0891b2"
    transparansi: float = 0.4

class AreaSawitCreate(AreaSawitBase):
    # We pass geojson here for creation
    geom: Any

class AreaSawitResponse(AreaSawitBase):
    id: int
    created_at: datetime
    # We do not include geom in response to avoid WKBElement serialization error

    class Config:
        orm_mode = True
        from_attributes = True

class PohonSawitBase(BaseModel):
    status: StatusPohon
    lat: float
    lng: float

class PohonSawitCreate(PohonSawitBase):
    pass

class PohonSawitResponse(BaseModel):
    id: int
    status: StatusPohon
    lat: float
    lng: float
    created_at: datetime

    class Config:
        orm_mode = True
        from_attributes = True
