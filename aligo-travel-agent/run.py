"""AliGo 智能差旅助手 - 启动入口"""
import uvicorn
from dotenv import load_dotenv

load_dotenv()

if __name__ == "__main__":
    from app.config import settings

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
