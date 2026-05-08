from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Any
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
        'features', json_agg(ST_AsGeoJSON(t.*)::json)
    )
    FROM (
        SELECT id, nama, deskripsi, warna, transparansi, geom FROM area_sawit
    ) as t;
    """
    result = db.execute(text(query)).scalar()
    return result if result else {"type": "FeatureCollection", "features": []}

@router.post("/areas", response_model=AreaSawitResponse)
def create_area(area: AreaSawitCreate, db: Session = Depends(get_db)):
    # area.geom is expected to be a GeoJSON dictionary
    geom_str = json.dumps(area.geom)
    query = text("ST_GeomFromGeoJSON(:geom)")
    db_area = AreaSawit(
        nama=area.nama,
        deskripsi=area.deskripsi,
        warna=area.warna,
        transparansi=area.transparansi,
        geom=query.bindparams(geom=geom_str)
    )
    db.add(db_area)
    db.commit()
    db.refresh(db_area)
    return db_area

@router.get("/trees")
def get_trees(db: Session = Depends(get_db)) -> Any:
    # Mengembalikan FeatureCollection GeoJSON dari PohonSawit
    query = """
    SELECT json_build_object(
        'type', 'FeatureCollection',
        'features', json_agg(ST_AsGeoJSON(t.*)::json)
    )
    FROM (
        SELECT id, status, geom FROM pohon_sawit
    ) as t;
    """
    result = db.execute(text(query)).scalar()
    return result if result else {"type": "FeatureCollection", "features": []}

@router.post("/trees", response_model=PohonSawitResponse)
def create_tree(tree: PohonSawitCreate, db: Session = Depends(get_db)):
    # tree.lat and tree.lng will be converted to POINT
    query = text("ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)")
    db_tree = PohonSawit(
        status=tree.status,
        geom=query.bindparams(lng=tree.lng, lat=tree.lat)
    )
    db.add(db_tree)
    db.commit()
    db.refresh(db_tree)
    
    # Refresh to get coordinates back for response
    # We can fetch ST_X and ST_Y
    pt_query = text("SELECT ST_X(geom) as lng, ST_Y(geom) as lat FROM pohon_sawit WHERE id = :id")
    coords = db.execute(pt_query.bindparams(id=db_tree.id)).fetchone()
    
    return PohonSawitResponse(
        id=db_tree.id,
        status=db_tree.status,
        lat=coords.lat,
        lng=coords.lng,
        created_at=db_tree.created_at
    )
