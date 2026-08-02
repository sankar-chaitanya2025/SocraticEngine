import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.config import settings
from app.db.engine import get_session
from app.db.models import User
from app.schemas.auth import UserProfile
from app.core.security import create_access_token, get_current_user

router = APIRouter(prefix="/api/v1/auth")

@router.get("/google")
async def google_login():
    url = (
        f"https://accounts.google.com/o/oauth2/v2/auth?"
        f"response_type=code&"
        f"client_id={settings.GOOGLE_CLIENT_ID}&"
        f"redirect_uri={settings.GOOGLE_REDIRECT_URI}&"
        f"scope=openid%20email%20profile&"
        f"access_type=offline"
    )
    return RedirectResponse(url)

@router.get("/google/callback")
async def google_callback(code: str, session: AsyncSession = Depends(get_session)):
    token_url = "https://oauth2.googleapis.com/token"
    data = {
        "code": code,
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code",
    }
    async with httpx.AsyncClient() as client:
        response = await client.post(token_url, data=data)
        if response.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to retrieve token from Google")
        tokens = response.json()
        
    userinfo_url = "https://openidconnect.googleapis.com/v1/userinfo"
    async with httpx.AsyncClient() as client:
        user_resp = await client.get(userinfo_url, headers={"Authorization": f"Bearer {tokens['access_token']}"})
        if user_resp.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to retrieve user info from Google")
        user_info = user_resp.json()
        
    email = user_info.get("email")
    if not email:
        raise HTTPException(status_code=400, detail="Google did not return an email address")
        
    if not email.endswith(f"@{settings.ALLOWED_EMAIL_DOMAIN}"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail=f"Access denied. Only @{settings.ALLOWED_EMAIL_DOMAIN} emails are allowed."
        )
        
    username = email.split("@")[0]
    
    result = await session.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        user = User(username=username, email=email)
        session.add(user)
        await session.flush()
        await session.commit()
        
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return RedirectResponse(f"http://localhost:3000/login?token={access_token}")

@router.get("/me", response_model=UserProfile)
async def get_me(current_user: User = Depends(get_current_user)):
    return UserProfile(id=current_user.id, username=current_user.username, email=current_user.email)

@router.post("/dev-login")
async def dev_login(session: AsyncSession = Depends(get_session)):
    email = "n211031@rguktn.ac.in"
    username = "n211031"
    
    result = await session.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        user = User(username=username, email=email)
        session.add(user)
        await session.flush()
        await session.commit()
        
    access_token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": access_token}
