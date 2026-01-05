from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import subprocess
import json

from app.db.database import get_db
from app.routers.auth import get_current_user

router = APIRouter(tags=["admin"])


@router.post("/add-batch")
async def add_batch_patients(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Yeni batch hasta ekle (5-25 arası random)
    - CSV'den random hasta seçer
    - Hastanın reçetelerini ekler
    - Stokları günceller
    - Kritik stokta uyarı oluşturur
    """
    try:
        # batch_add.py'yi çalıştır
        result = subprocess.run(
            ['python', '/app/batch_add.py'],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode == 0:
            # İstatistikleri parse et (stdout'dan)
            output = result.stdout
            
            # Basit parse (batch_add.py output'undan sayıları çek)
            import re
            
            patients_match = re.search(r'Yeni Hasta:\s*(\d+)', output)
            prescriptions_match = re.search(r'Reçete:\s*(\d+)', output)
            items_match = re.search(r'İlaç Kalemi:\s*(\d+)', output)
            alerts_match = re.search(r'Uyarı Oluştu:\s*(\d+)', output)
            
            patients_added = int(patients_match.group(1)) if patients_match else 0
            prescriptions_added = int(prescriptions_match.group(1)) if prescriptions_match else 0
            items_added = int(items_match.group(1)) if items_match else 0
            alerts_created = int(alerts_match.group(1)) if alerts_match else 0
            
            return {
                "success": True,
                "message": f"✅ {patients_added} hasta, {prescriptions_added} reçete eklendi",
                "stats": {
                    "patients_added": patients_added,
                    "prescriptions_added": prescriptions_added,
                    "items_added": items_added,
                    "alerts_created": alerts_created
                }
            }
        else:
            raise HTTPException(
                status_code=500,
                detail=f"Batch ekleme başarısız: {result.stderr}"
            )
            
    except subprocess.TimeoutExpired:
        raise HTTPException(
            status_code=500,
            detail="Batch ekleme zaman aşımına uğradı (60 saniye)"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Hata: {str(e)}"
        )
