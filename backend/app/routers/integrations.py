from typing import List, Optional
from pydantic import BaseModel, HttpUrl
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import WebhookRegistration
from app.services.webhook_dispatcher import verify_webhook_signature
from app.routers.auth import get_current_user

router = APIRouter(prefix="/integrations", tags=["integrations"])


class WebhookRegisterRequest(BaseModel):
    """Webhook kayıt isteği"""
    url: str
    event_type: str  # e.g., "alert.created", "stock.updated"
    secret: str


class WebhookResponse(BaseModel):
    """Webhook yanıtı"""
    id: int
    url: str
    event_type: str
    is_active: bool
    
    class Config:
        from_attributes = True


class WebhookCallbackRequest(BaseModel):
    """Webhook callback isteği"""
    event: str
    payload: dict


@router.post("/webhook", response_model=WebhookResponse, status_code=status.HTTP_201_CREATED)
async def register_webhook(
    request: WebhookRegisterRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Webhook kaydet"""
    webhook = WebhookRegistration(
        url=request.url,
        event_type=request.event_type,
        secret=request.secret,
        is_active=True
    )
    db.add(webhook)
    db.commit()
    db.refresh(webhook)
    
    return webhook


@router.get("/webhooks", response_model=List[WebhookResponse])
async def list_webhooks(
    event_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Kayıtlı webhook'ları listele"""
    query = db.query(WebhookRegistration).filter(WebhookRegistration.is_active == True)
    
    if event_type:
        query = query.filter(WebhookRegistration.event_type == event_type)
    
    webhooks = query.all()
    return webhooks


@router.delete("/webhook/{webhook_id}", status_code=status.HTTP_204_NO_CONTENT)
async def unregister_webhook(webhook_id: int, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """Webhook kaydını pasifleştir"""
    webhook = db.query(WebhookRegistration).filter(WebhookRegistration.id == webhook_id).first()
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    webhook.is_active = False
    db.commit()


@router.post("/bridge/callback")
async def webhook_callback(request: WebhookCallbackRequest):
    """Test amaçlı internal webhook callback ucu"""
    return {
        "status": "received",
        "event": request.event,
        "message": "Webhook callback received"
    }
