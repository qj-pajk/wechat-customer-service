import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# ============ 微信配置 ============
WECHAT_CONFIG = {
    'app_id': os.getenv('WECHAT_APPID', 'your-app-id'),
    'app_secret': os.getenv('WECHAT_APPSECRET', 'your-app-secret'),
    'token': os.getenv('WECHAT_TOKEN', 'your-token'),
}

# ============ AI 配置 ============
AI_CONFIG = {
    'provider': os.getenv('AI_PROVIDER', 'openai'),  # 'openai' 或 'dashscope'
    'api_key': os.getenv('OPENAI_API_KEY', 'your-api-key'),
    'model': os.getenv('AI_MODEL', 'gpt-3.5-turbo'),
    'temperature': 0.7,
    'max_tokens': 300,
    'timeout': 5,  # 秒，必须 < 5 以满足微信要求
}

# ============ 服务器配置 ============
SERVER_CONFIG = {
    'host': os.getenv('SERVER_HOST', '0.0.0.0'),
    'port': int(os.getenv('SERVER_PORT', 5000)),
    'debug': os.getenv('DEBUG', 'False').lower() == 'true',
}

# ============ 日志配置 ============
LOG_CONFIG = {
    'level': os.getenv('LOG_LEVEL', 'INFO'),
    'format': '%(asctime)s - %(levelname)s - %(message)s',
}
