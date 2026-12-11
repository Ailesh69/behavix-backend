from fastapi import APIRouter , Depends , Query , Request
from sqlalchemy.orm import Session
from ..db import get_db
from typing import Optional, List
from .. import schemas , models , crud
from ..auth import get_current_company , get_company_by_api_key
from ..limiter import limiter

router = APIRouter(tags=["Events"])

@router.post("/events",response_model=schemas.EventResponse)
@limiter.limit("120/minute")
def ingest_event(
        request : Request ,
        data : schemas.EventCreate ,
        company : models.Company = Depends(get_company_by_api_key) ,
        db : Session = Depends(get_db)
):
    if not data.ip_address and request.client:
        data.ip_address = request.client.host
    return crud.create_event(db,data,company.id)

@router.get("/events",response_model=List[schemas.EventResponse])
def get_events(
        skip : int = Query(0 , ge=0) ,
        limit : int = Query(20 , ge=1 , le=100) ,
        event_type : Optional[str] = None ,
        company : models.Company = Depends(get_current_company) ,
        db : Session = Depends(get_db)
):
    return crud.get_events(db , company.id , skip , limit , event_type)