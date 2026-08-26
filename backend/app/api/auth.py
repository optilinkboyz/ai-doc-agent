import secrets

from fastapi import APIRouter, Cookie, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import get_settings
from app.core.security import create_access_token
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserRead
from app.services.google_oauth import GoogleOAuthNotConfigured, get_google_oauth_client

router = APIRouter(prefix="/auth", tags=["auth"])

STATE_COOKIE = "oauth_state"


@router.get("/login")
def login():
    try:
        oauth_client = get_google_oauth_client()
    except GoogleOAuthNotConfigured as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    state = secrets.token_urlsafe(24)
    url = oauth_client.build_authorization_url(state)
    response = RedirectResponse(url)
    response.set_cookie(STATE_COOKIE, state, httponly=True, max_age=600, samesite="lax")
    return response


@router.get("/callback")
def callback(
    code: str = Query(...),
    state: str = Query(...),
    oauth_state: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
):
    if not oauth_state or state != oauth_state:
        raise HTTPException(status_code=400, detail="Invalid OAuth state")

    try:
        oauth_client = get_google_oauth_client()
    except GoogleOAuthNotConfigured as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    userinfo = oauth_client.exchange_code_for_userinfo(code)
    email = userinfo["email"]
    sub = userinfo["sub"]
    name = userinfo.get("name", email)

    user = db.query(User).filter_by(google_sub=sub).first()
    if not user:
        is_first_user = db.query(User).count() == 0
        user = User(email=email, name=name, google_sub=sub, role="admin" if is_first_user else "member")
        db.add(user)
        db.commit()
        db.refresh(user)

    token = create_access_token(subject=user.id, email=user.email)
    settings = get_settings()
    response = RedirectResponse(f"{settings.frontend_url}/auth/callback#token={token}")
    response.delete_cookie(STATE_COOKIE)
    return response


@router.get("/me", response_model=UserRead)
def me(user: User = Depends(get_current_user)):
    return user
