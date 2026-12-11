from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from .. import models
from ..auth import create_access_token
from ..config import DEMO_EMAIL
from ..db import get_db
from ..limiter import limiter

router = APIRouter(prefix="/demo", tags=["Demo"])


def demo_company(db: Session) -> models.Company:
    company = DEMO_EMAIL and db.query(models.Company).filter(models.Company.email == DEMO_EMAIL).first()
    if not company:
        raise HTTPException(status_code=404, detail="Demo workspace not configured")
    return company


@router.get("/key")
def demo_key(db: Session = Depends(get_db)):
    # The API key only allows sending events, so publishing the demo one is safe.
    return {"api_key": demo_company(db).api_key}


@router.post("/session")
@limiter.limit("30/hour")
def demo_session(request: Request, db: Session = Depends(get_db)):
    token = create_access_token({"company_id": demo_company(db).id})
    return {"access_token": token, "token_type": "bearer"}
