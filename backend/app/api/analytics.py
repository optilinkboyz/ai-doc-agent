from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.schemas.analytics import KnowledgeGap, PlatformOverview
from app.services import analytics

router = APIRouter(prefix="/analytics", tags=["analytics"], dependencies=[Depends(get_current_user)])


@router.get("/overview", response_model=PlatformOverview)
def overview(db: Session = Depends(get_db)):
    return analytics.platform_overview(db)


@router.get("/gaps", response_model=list[KnowledgeGap])
def gaps(
    threshold: int = Query(default=70, ge=0, le=100),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return analytics.knowledge_gaps(db, threshold=threshold, limit=limit)
