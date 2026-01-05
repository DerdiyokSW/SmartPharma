from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Patient
from app.routers.auth import get_current_user
from app.routers.schemas import PatientResponse


def parse_pg_array(pg_array_string):
    """PostgreSQL array string'ini Python liste çevir"""
    if not pg_array_string or pg_array_string == "{}":
        return []
    # {item1,item2} formatından liste oluştur
    content = pg_array_string.strip('{}')
    if not content:
        return []
    # Virgülle ayrılmış elemanları böl
    items = [item.strip().strip('"') for item in content.split(',')]
    return items


router = APIRouter(tags=["patients"])


@router.get("", response_model=List[PatientResponse])
async def list_patients(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=10000),
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Hasta listesini getir"""
    query = db.query(Patient)
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (Patient.first_name.ilike(search_term)) |
            (Patient.last_name.ilike(search_term)) |
            (Patient.tc_no.ilike(search_term))
        )
    
    patients = query.order_by(Patient.created_at.desc()).offset(skip).limit(limit).all()
    
    # PostgreSQL array'lerini düzelt
    for patient in patients:
        if isinstance(patient.chronic_diseases, str):
            patient.chronic_diseases = parse_pg_array(patient.chronic_diseases)
        if isinstance(patient.allergies, str):
            patient.allergies = parse_pg_array(patient.allergies)
    
    return patients


@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Belirli bir hastayı getir"""
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Hasta bulunamadı")
    return patient
