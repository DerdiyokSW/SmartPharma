from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Prescription
from app.routers.auth import get_current_user
from app.routers.schemas import PrescriptionResponse

router = APIRouter(tags=["prescriptions"])


@router.get("", response_model=List[PrescriptionResponse])
async def list_prescriptions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=10000),
    patient_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Reçete listesini getir"""
    from sqlalchemy import text
    
    query = db.query(Prescription)
    
    if patient_id:
        query = query.filter(Prescription.patient_id == patient_id)
    
    prescriptions = query.order_by(Prescription.prescription_date.desc()).offset(skip).limit(limit).all()
    
    # Her reçete için ilaç sayısını ve hasta adını ekle
    result = []
    for prescription in prescriptions:
        item_count_result = db.execute(
            text("SELECT COUNT(*) FROM prescription_items WHERE prescription_id = :prescription_id"),
            {"prescription_id": prescription.id}
        ).scalar()
        
        # Hasta adını çek
        patient_name_result = db.execute(
            text("SELECT first_name || ' ' || last_name FROM patients WHERE id = :patient_id"),
            {"patient_id": prescription.patient_id}
        ).scalar()
        
        prescription_dict = {
            "id": prescription.id,
            "patient_id": prescription.patient_id,
            "patient_name": patient_name_result,
            "prescription_no": prescription.prescription_no,
            "doctor_name": prescription.doctor_name,
            "hospital": prescription.hospital,
            "diagnosis": prescription.diagnosis,
            "prescription_date": prescription.prescription_date,
            "is_fulfilled": prescription.is_fulfilled,
            "notes": prescription.notes,
            "item_count": item_count_result or 0
        }
        result.append(prescription_dict)
    
    return result


@router.get("/{prescription_id}", response_model=PrescriptionResponse)
async def get_prescription(
    prescription_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Belirli bir reçeteyi getir"""
    prescription = db.query(Prescription).filter(Prescription.id == prescription_id).first()
    if not prescription:
        raise HTTPException(status_code=404, detail="Reçete bulunamadı")
    return prescription
