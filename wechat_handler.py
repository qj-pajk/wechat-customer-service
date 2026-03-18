"""
微信消息处理模块
负责消息验证、解析和回复
"""

import hashlib
import xml.etree.ElementTree as ET
from datetime import datetime
import logging
from config import WECHAT_CONFIG
from ai_reply import AIReplyEngine

logger = logging.getLogger(__name__)


class WeChatHandler:
    """微信消息处理器"""
    
    def __init__(self):
        self.token = WECHAT_CONFIG['token']
        self.ai_engine = AIReplyEngine()
        logger.info("✅ WeChatHandler 初始化成功")
    
    def validate_request(self, request):
        """
        验证微信服务器请求（GET 请求）
        
        微信初始化验证时会发送 GET 请求，包含：
        - signature：签名，由微信生成用于验证
        - timestamp：时间戳
        - nonce：随机数
        - echostr：回显字符串（你需要原样返回）
        
        验证流程：
        1. 将 token、timestamp、nonce 三个参数进行字典序排序
        2. 将三个参数字符串拼接成一个字符串进行 sha1 加密
        3. 加密后的字符串与 signature 对比
        """
        signature = request.args.get('signature', '')
        timestamp = request.args.get('timestamp', '')
        nonce = request.args.get('nonce', '')
        echostr = request.args.get('echostr', '')
        
        # 验证签名
        if self._check_signature(signature, timestamp, nonce):
            logger.info(f"✅ 微信验证成功 - echostr: {echostr[:20]}...")
            return echostr
        else:
            logger.error(f"❌ 微信验证失败 - signature: {signature}")
            return 'Invalid'
    
    def handle_message(self, request):
        """
        处理用户发来的消息（POST 请求）
        
        微信会将用户消息以 XML 格式发送到这里
        """
        try:
            # 解析 XML 消息体
            msg_xml = request.data.decode('utf-8')
            logger.info(f"📨 收到 XML 消息: {msg_xml[:200]}...")
            
            # 解析 XML
            root = ET.fromstring(msg_xml)
            
            # 提取关键字段
            from_user = root.find('FromUserName').text      # 用户的 OpenID
            to_user = root.find('ToUserName').text          # 公众号 ID
            msg_type = root.find('MsgType').text            # 消息类型
            create_time = root.find('CreateTime').text      # 消息时间
            msg_id = root.find('MsgId').text                # 消息 ID
            
            logger.info(f"👤 用户: {from_user}, 消息类型: {msg_type}, 消息ID: {msg_id}")
            
            # 仅处理文本消息
            if msg_type == 'text':
                content = root.find('Content').text
                logger.info(f"💬 用户问题: {content}")
                
                # 调用 AI 获取回复
                reply_text = self.ai_engine.generate_reply(content)
                logger.info(f"🤖 AI 回复: {reply_text[:100]}...")
                
                # 构建回复 XML
                response_xml = self._build_text_reply(
                    from_user=from_user,
                    to_user=to_user,
                    content=reply_text,
                    msg_id=msg_id
                )
                logger.info(f"📤 返回回复")
                return response_xml
            
            elif msg_type == 'image':
                # 暂不支持图片
                logger.warning(f"⚠️ 收到图片消息，暂不支持")
                return self._build_text_reply(
                    from_user=from_user,
                    to_user=to_user,
                    content="暂不支持图片消息，请发送文字问题。",
                    msg_id=msg_id
                )
            
            elif msg_type == 'voice':
                # 暂不支持语音
                logger.warning(f"⚠️ 收到语音消息，暂不支持")
                return self._build_text_reply(
                    from_user=from_user,
                    to_user=to_user,
                    content="暂不支持语音消息，请发送文字问题。",
                    msg_id=msg_id
                )
            
            else:
                # 其他类型的消息
                logger.warning(f"⚠️ 收到未支持的消息类型: {msg_type}")
                return self._build_text_reply(
                    from_user=from_user,
                    to_user=to_user,
                    content="暂不支持此消息类型。",
                    msg_id=msg_id
                )
        
        except Exception as e:
            logger.error(f"❌ 处理消息异常: {e}")
            import traceback
            traceback.print_exc()
            return 'error'
    
    def _check_signature(self, signature, timestamp, nonce):
        """
        验证签名
        """
        data = sorted([self.token, timestamp, nonce])
        temp_str = ''.join(data)
        sha1_obj = hashlib.sha1(temp_str.encode('utf-8'))
        result = sha1_obj.hexdigest()
        
        is_valid = signature == result
        logger.debug(f"签名验证: {signature} == {result} → {is_valid}")
        return is_valid
    
    def _build_text_reply(self, from_user, to_user, content, msg_id):
        """
        构建文本回复 XML
        
        微信要求以下格式：
        - ToUserName: 发送给谁（用户的 OpenID）
        - FromUserName: 谁发送的（你的公众号 ID）
        - CreateTime: 创建时间戳
        - MsgType: 消息类型（text）
        - Content: 回复的内容
        """
        create_time = int(datetime.now().timestamp())
        
        # 确保内容长度不超过 2048 字
        if len(content) > 2048:
            content = content[:2045] + "..."
        
        reply_xml = f"""<xml>
<ToUserName><![CDATA[{from_user}]]></ToUserName>
<FromUserName><![CDATA[{to_user}]]></FromUserName>
<CreateTime>{create_time}</CreateTime>
<MsgType><![CDATA[text]]></MsgType>
<Content><![CDATA[{content}]]></Content>
</xml>"""
        
        return reply_xml
