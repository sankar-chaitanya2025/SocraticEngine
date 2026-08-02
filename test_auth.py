import asyncio, httpx
from app.core.config import settings

async def main():
    token_url = "https://oauth2.googleapis.com/token"
    data = {
        "code": "4/0AXEQxIDlsvViba516b4_SO9qFRBRr9otSVuM3xTW9eouvX8IMXThuAZ5vxLAi68KwL8U4w",
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code",
    }
    print(data)
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(token_url, data=data)
            print(response.status_code, response.text)
    except Exception as e:
        print(f"Exception: {e}")

asyncio.run(main())
