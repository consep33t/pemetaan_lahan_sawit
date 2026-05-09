from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Any, Optional
import json

from app.core.database import get_db
from app.models.domain import AreaSawit, PohonSawit
from app.schemas.domain import AreaSawitCreate, PohonSawitCreate, AreaSawitResponse, PohonSawitResponse

router = APIRouter()

@router.get("/areas")
def get_areas(db: Session = Depends(get_db)) -> Any:
    # Mengembalikan FeatureCollection GeoJSON dari AreaSawit
    query = """
    SELECT json_build_object(
        'type', 'FeatureCollection',
        'features', COALESCE(json_agg(ST_AsGeoJSON(t.*)::json), '[]'::json)
    )
    FROM (
        SELECT id, nama, deskripsi, warna, transparansi, tanggal_tanam,
               (ST_Area(geom::geography) / 10000) AS luas_hektar,
               EXTRACT(YEAR FROM age(NOW(), tanggal_tanam)) AS usia_tahun,
               geom 
        FROM area_sawit
    ) as t;
    """
    result = db.execute(text(query)).scalar()
    return result if result else {"type": "FeatureCollection", "features": []}

@router.get("/areas/filter")
def filter_areas(
    min_usia: Optional[int] = Query(None),
    max_usia: Optional[int] = Query(None),
    min_luas: Optional[float] = Query(None),
    max_luas: Optional[float] = Query(None),
    db: Session = Depends(get_db)
) -> Any:
    base_query = """
    WITH area_calc AS (
        SELECT id, nama, deskripsi, warna, transparansi, tanggal_tanam,
               (ST_Area(geom::geography) / 10000) AS luas_hektar,
               EXTRACT(YEAR FROM age(NOW(), tanggal_tanam)) AS usia_tahun,
               geom 
        FROM area_sawit
    )
    SELECT json_build_object(
        'type', 'FeatureCollection',
        'features', COALESCE(json_agg(ST_AsGeoJSON(t.*)::json), '[]'::json)
    )
    FROM area_calc t
    WHERE 1=1
    """
    
    params = {}
    if min_usia is not None:
        base_query += " AND t.usia_tahun >= :min_usia"
        params["min_usia"] = min_usia
    if max_usia is not None:
        base_query += " AND t.usia_tahun <= :max_usia"
        params["max_usia"] = max_usia
    if min_luas is not None:
        base_query += " AND t.luas_hektar >= :min_luas"
        params["min_luas"] = min_luas
    if max_luas is not None:
        base_query += " AND t.luas_hektar <= :max_luas"
        params["max_luas"] = max_luas

    result = db.execute(text(base_query), params).scalar()
    return result if result else {"type": "FeatureCollection", "features": []}

@router.get("/areas/{id}/stats")
def get_area_stats(id: int, db: Session = Depends(get_db)):
    query = text("""
    SELECT 
        a.id, a.nama,
        (ST_Area(a.geom::geography) / 10000) AS luas_hektar,
        COUNT(p.id) AS total_pohon,
        SUM(CASE WHEN p.status = 'SEHAT' THEN 1 ELSE 0 END) AS pohon_sehat,
        SUM(CASE WHEN p.status = 'SAKIT' THEN 1 ELSE 0 END) AS pohon_sakit,
        SUM(CASE WHEN p.status = 'MATI' THEN 1 ELSE 0 END) AS pohon_mati
    FROM area_sawit a
    LEFT JOIN pohon_sawit p ON p.area_id = a.id
    WHERE a.id = :id
    GROUP BY a.id
    """)
    result = db.execute(query.bindparams(id=id)).fetchone()
    if not result:
        raise HTTPException(status_code=404, detail="Area not found")
        
    return dict(result._mapping)

@router.post("/areas", response_model=AreaSawitResponse)
def create_area(area: AreaSawitCreate, db: Session = Depends(get_db)):
    geom_str = json.dumps(area.geom)
    query = text("ST_GeomFromGeoJSON(:geom)")
    db_area = AreaSawit(
        nama=area.nama,
        deskripsi=area.deskripsi,
        warna=area.warna,
        transparansi=area.transparansi,
        tanggal_tanam=area.tanggal_tanam,
        geom=query.bindparams(geom=geom_str)
    )
    db.add(db_area)
    db.commit()
    db.refresh(db_area)
    
    calc_query = text("SELECT (ST_Area(geom::geography) / 10000) AS luas_hektar, EXTRACT(YEAR FROM age(NOW(), tanggal_tanam)) AS usia_tahun FROM area_sawit WHERE id = :id")
    calc = db.execute(calc_query.bindparams(id=db_area.id)).fetchone()

    return AreaSawitResponse(
        id=db_area.id,
        nama=db_area.nama,
        deskripsi=db_area.deskripsi,
        warna=db_area.warna,
        transparansi=db_area.transparansi,
        tanggal_tanam=db_area.tanggal_tanam,
        luas_hektar=calc.luas_hektar if calc else None,
        usia_tahun=calc.usia_tahun if calc else None,
        created_at=db_area.created_at
    )

@router.get("/trees")
def get_trees(db: Session = Depends(get_db)) -> Any:
    query = """
    SELECT json_build_object(
        'type', 'FeatureCollection',
        'features', COALESCE(json_agg(ST_AsGeoJSON(t.*)::json), '[]'::json)
    )
    FROM (
        SELECT id, status, area_id, geom FROM pohon_sawit
    ) as t;
    """
    result = db.execute(text(query)).scalar()
    return result if result else {"type": "FeatureCollection", "features": []}

@router.get("/trees/filter")
def filter_trees(status: Optional[str] = Query(None), area_id: Optional[int] = Query(None), db: Session = Depends(get_db)) -> Any:
    base_query = """
    SELECT json_build_object(
        'type', 'FeatureCollection',
        'features', COALESCE(json_agg(ST_AsGeoJSON(t.*)::json), '[]'::json)
    )
    FROM (
        SELECT id, status, area_id, geom FROM pohon_sawit WHERE 1=1
    """
    params = {}
    if status:
        base_query += " AND status = cast(:status as statuspohon)"
        params["status"] = status.upper()
    if area_id:
        base_query += " AND area_id = :area_id"
        params["area_id"] = area_id
        
    base_query += " ) as t;"
    
    result = db.execute(text(base_query), params).scalar()
    return result if result else {"type": "FeatureCollection", "features": []}

@router.post("/trees", response_model=PohonSawitResponse)
def create_tree(tree: PohonSawitCreate, db: Session = Depends(get_db)):
    query = text("ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)")
    db_tree = PohonSawit(
        status=tree.status,
        geom=query.bindparams(lng=tree.lng, lat=tree.lat),
        area_id=tree.area_id
    )
    db.add(db_tree)
    db.commit()
    db.refresh(db_tree)
    
    # Otomatis deteksi poligon jika area_id tidak dikirim (Spatial Join)
    if not db_tree.area_id:
        find_area_query = text("""
        UPDATE pohon_sawit 
        SET area_id = a.id 
        FROM area_sawit a 
        WHERE pohon_sawit.id = :id AND ST_Contains(a.geom, pohon_sawit.geom)
        RETURNING area_id
        """)
        updated_area = db.execute(find_area_query.bindparams(id=db_tree.id)).scalar()
        if updated_area:
            db_tree.area_id = updated_area
            db.commit()

    pt_query = text("SELECT ST_X(geom) as lng, ST_Y(geom) as lat FROM pohon_sawit WHERE id = :id")
    coords = db.execute(pt_query.bindparams(id=db_tree.id)).fetchone()
    
    return PohonSawitResponse(
        id=db_tree.id,
        status=db_tree.status,
        lat=coords.lat,
        lng=coords.lng,
        area_id=db_tree.area_id,
        created_at=db_tree.created_at
    )
