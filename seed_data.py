from app.core.database import SessionLocal, engine
from app.models.domain import Base, AreaSawit, PohonSawit, StatusPohon
from sqlalchemy import text
import json

def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    # Cek apakah sudah ada data
    if db.query(AreaSawit).count() == 0:
        # Menambahkan data dummy polygon 1
        geom1 = {
            "type": "Polygon",
            "coordinates": [[[101.44, 0.50], [101.45, 0.50], [101.45, 0.51], [101.44, 0.51], [101.44, 0.50]]]
        }
        
        # Menambahkan data dummy polygon 2
        geom2 = {
            "type": "Polygon",
            "coordinates": [[[101.46, 0.50], [101.47, 0.50], [101.47, 0.51], [101.46, 0.51], [101.46, 0.50]]]
        }

        query = text("ST_GeomFromGeoJSON(:geom)")
        
        area1 = AreaSawit(
            nama="Blok A",
            deskripsi="Area sawit bagian timur, usia tanaman 5 tahun.",
            geom=query.bindparams(geom=json.dumps(geom1))
        )
        
        area2 = AreaSawit(
            nama="Blok B",
            deskripsi="Area sawit bagian barat, banyak tanaman baru ditanam.",
            geom=query.bindparams(geom=json.dumps(geom2))
        )
        
        db.add(area1)
        db.add(area2)
        db.commit()
        print("Data AreaSawit berhasil diseed.")

    if db.query(PohonSawit).count() == 0:
        query_pt = text("ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)")
        p1 = PohonSawit(
            status=StatusPohon.SAKIT,
            geom=query_pt.bindparams(lng=101.445, lat=0.505)
        )
        p2 = PohonSawit(
            status=StatusPohon.MATI,
            geom=query_pt.bindparams(lng=101.465, lat=0.505)
        )
        db.add(p1)
        db.add(p2)
        db.commit()
        print("Data PohonSawit berhasil diseed.")
        
    db.close()

if __name__ == "__main__":
    seed()
