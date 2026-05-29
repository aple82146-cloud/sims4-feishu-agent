import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # 飞书应用凭证
    FEISHU_APP_ID = os.getenv("FEISHU_APP_ID")
    FEISHU_APP_SECRET = os.getenv("FEISHU_APP_SECRET")
    # 飞书多维表格
    BITABLE_APP_TOKEN = os.getenv("FEISHU_BITABLE_APP_TOKEN")
    BITABLE_TABLE_ID = os.getenv("FEISHU_BITABLE_TABLE_ID")
    # DeepSeek
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
    DEEPSEEK_BASE_URL = "https://api.deepseek.com"
