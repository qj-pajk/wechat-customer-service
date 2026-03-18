"""
Flask 主应用
启动 Web 服务器接收微信消息
"""

from flask import Flask, request
from config import SERVER_CONFIG, LOG_CONFIG
from wechat_handler import WeChatHandler
import logging
import sys

# 配置日志
logging.basicConfig(
    level=LOG_CONFIG['level'],
    format=LOG_CONFIG['format'],
    stream=sys.stdout
)
logger = logging.getLogger(__name__)

# 创建 Flask 应用
app = Flask(__name__)
wechat_handler = WeChatHandler()


@app.route('/wechat', methods=['GET', 'POST'])
def wechat():
    """
    微信消息接收端点
    
    GET: 微信服务器验证
    POST: 用户消息处理
    """
    if request.method == 'GET':
        # 验证请求
        logger.info("📥 收到微信验证请求")
        return wechat_handler.validate_request(request)
    else:
        # 处理消息
        logger.info("📨 收到微信消息")
        return wechat_handler.handle_message(request)


@app.route('/health', methods=['GET'])
def health():
    """
    健康检查端点
    用于服务监控和负载均衡检查
    """
    return {'status': 'ok', 'service': 'wechat-customer-service'}, 200


@app.route('/', methods=['GET'])
def index():
    """主页"""
    return {
        'service': 'WeChat Customer Service',
        'status': 'running',
        'endpoints': {
            '/wechat': '微信消息接收端点',
            '/health': '健康检查',
            '/': '主页'
        }
    }, 200


@app.errorhandler(404)
def not_found(error):
    logger.warning(f"404 错误: {request.path}")
    return {'error': 'Not Found', 'path': request.path}, 404


@app.errorhandler(500)
def server_error(error):
    logger.error(f"500 错误: {error}")
    return {'error': 'Internal Server Error'}, 500


if __name__ == '__main__':
    logger.info("=" * 60)
    logger.info("🚀 启动微信客服服务器")
    logger.info("=" * 60)
    logger.info(f"📍 服务器地址: {SERVER_CONFIG['host']}:{SERVER_CONFIG['port']}")
    logger.info(f"🔗 微信消息端点: http://{SERVER_CONFIG['host']}:{SERVER_CONFIG['port']}/wechat")
    logger.info(f"❤️ 健康检查: http://{SERVER_CONFIG['host']}:{SERVER_CONFIG['port']}/health")
    logger.info(f"📋 主页: http://{SERVER_CONFIG['host']}:{SERVER_CONFIG['port']}/")
    logger.info("=" * 60)
    logger.info("")
    logger.info("💡 快速开始：")
    logger.info("1. 配置 .env 文件（WECHAT_APPID, OPENAI_API_KEY 等）")
    logger.info("2. 使用 ngrok 进行内网穿透：ngrok http 5000")
    logger.info("3. 在微信公众号后台配置服务器地址")
    logger.info("4. 发送消息到公众号，查看回复")
    logger.info("=" * 60)
    
    app.run(
        host=SERVER_CONFIG['host'],
        port=SERVER_CONFIG['port'],
        debug=SERVER_CONFIG['debug']
    )
