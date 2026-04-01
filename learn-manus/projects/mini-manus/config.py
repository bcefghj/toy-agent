import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    api_key: str = os.getenv("API_KEY", "")
    model: str = os.getenv("MODEL", "gpt-4o")
    base_url: str = os.getenv("BASE_URL", "https://api.openai.com/v1")
    max_steps: int = int(os.getenv("MAX_STEPS", "20"))
    
    def validate(self):
        if not self.api_key:
            raise ValueError("请在 .env 文件中设置 API_KEY")
        return self
