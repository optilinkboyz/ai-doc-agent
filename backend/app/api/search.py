from fastapi import APIRouter, Depends, Query

from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.document import SearchResult
from app.services import rag

router = APIRouter(tags=["search"])


@router.get("/search", response_model=list[SearchResult])
def search_documentation(
    q: str = Query(..., min_length=1),
    top_k: int = Query(default=5, ge=1, le=25),
    repository_id: int | None = None,
    user: User = Depends(get_current_user),
):
    return rag.search(query=q, top_k=top_k, repository_id=repository_id)
