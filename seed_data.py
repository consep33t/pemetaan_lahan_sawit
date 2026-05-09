from app.core.database import SessionLocal, engine
from app.models.domain import Base, AreaSawit, PohonSawit, StatusPohon
from sqlalchemy import text
import json
from datetime import date

def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    # Cek apakah sudah ada data
    if db.query(AreaSawit).count() == 0:
        print("Menambahkan data lahan (AreaSawit)...")
        # Menambahkan data dummy polygon 1 (Blok A - Rokan Hilir)
        geom1 = {
            "type": "Polygon",
            "coordinates": [[[100.160, 1.880], [100.170, 1.880], [100.170, 1.890], [100.160, 1.890], [100.160, 1.880]]]
        }
        
        # Menambahkan data dummy polygon 2 (Blok B - Rokan Hilir)
        geom2 = {
            "type": "Polygon",
            "coordinates": [[[100.175, 1.880], [100.185, 1.880], [100.185, 1.890], [100.175, 1.890], [100.175, 1.880]]]
        }

        query = text("ST_GeomFromGeoJSON(:geom)")
        
        area1 = AreaSawit(
            nama="Blok Rokan A",
            deskripsi="Area sawit tua, banyak butuh perawatan.",
            warna="#ff5733",
            transparansi=0.5,
            tanggal_tanam=date(2015, 5, 10),
            geom=query.bindparams(geom=json.dumps(geom1))
        )
        
        area2 = AreaSawit(
            nama="Blok Rokan B",
            deskripsi="Area baru produktif, hasil panen tinggi.",
            warna="#33ff57",
            transparansi=0.4,
            tanggal_tanam=date(2020, 11, 20),
            geom=query.bindparams(geom=json.dumps(geom2))
        )
        
        db.add(area1)
        db.add(area2)
        db.commit()
        db.refresh(area1)
        db.refresh(area2)
        print("Data AreaSawit berhasil diseed.")

        print("Menambahkan data pohon (PohonSawit)...")
        query_pt = text("ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)")
        
        # Pohon di area 1
        p1 = PohonSawit(status=StatusPohon.SAKIT, area_id=area1.id, geom=query_pt.bindparams(lng=100.165, lat=1.885))
        p2 = PohonSawit(status=StatusPohon.MATI, area_id=area1.id, geom=query_pt.bindparams(lng=100.162, lat=1.882))
        p3 = PohonSawit(status=StatusPohon.SEHAT, area_id=area1.id, geom=query_pt.bindparams(lng=100.168, lat=1.888))
        
        # Pohon di area 2
        p4 = PohonSawit(status=StatusPohon.SEHAT, area_id=area2.id, geom=query_pt.bindparams(lng=100.180, lat=1.885))
        p5 = PohonSawit(status=StatusPohon.SEHAT, area_id=area2.id, geom=query_pt.bindparams(lng=100.178, lat=1.888))
        p6 = PohonSawit(status=StatusPohon.KOSONG, area_id=area2.id, geom=query_pt.bindparams(lng=100.182, lat=1.882))

        db.add_all([p1, p2, p3, p4, p5, p6])
        db.commit()
        print("Data PohonSawit berhasil diseed.")
    else:
        print("Data sudah ada. Tidak melakukan seeding ulang.")
        
    db.close()

if __name__ == "__main__":
    seed()
