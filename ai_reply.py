"""
AI 回复引擎
支持 OpenAI 和阿里通义千问
"""

import openai
import logging
import os
from config import AI_CONFIG

logger = logging.getLogger(__name__)


class AIReplyEngine:
    """AI 回复引擎"""
    
    def __init__(self):
        self.config = AI_CONFIG
        self.provider = self.config['provider']
        
        if self.provider == 'openai':
            openai.api_key = self.config['api_key']
            
            # 如果配置了自定义 API Base URL（如 DeepSeek），则使用它
            api_base = os.getenv('OPENAI_API_BASE')
            if api_base:
                openai.api_base = api_base
                logger.info(f"✅ OpenAI 配置已加载 (API Base: {api_base})")
            else:
                logger.info("✅ OpenAI 配置已加载")
        elif self.provider == 'dashscope':
            logger.info("✅ 阿里通义千问配置已加载")
    
    def generate_reply(self, user_question: str) -> str:
        """
        生成 AI 回复
        
        Args:
            user_question: 用户问题
        
        Returns:
            AI 回复文本（长度 < 2000 字）
        """
        if not user_question or user_question.strip() == '':
            return "请输入有效的问题。"
        
        try:
            if self.provider == 'openai':
                return self._call_openai(user_question)
            elif self.provider == 'dashscope':
                return self._call_dashscope(user_question)
            else:
                logger.error(f"未知的 AI 提供商: {self.provider}")
                return "AI 服务暂时不可用。"
        
        except Exception as e:
            logger.error(f"❌ AI 调用异常: {e}")
            return "抱歉，我暂时无法处理你的问题。请稍后重试或联系客服。"
    
    def _call_openai(self, user_question: str) -> str:
        """
        调用 OpenAI API
        """
        try:
            logger.info(f"🤖 调用 OpenAI: {user_question[:50]}...")
            
            response = openai.ChatCompletion.create(
                model=self.config['model'],
                messages=[
                    {
                        'role': 'system',
                        'content': (
                            '你是一个专业的客服助手。'
                            '请简洁友好地回答用户问题，回复长度控制在 200 字以内。'
                        )
                    },
                    {
                        'role': 'user',
                        'content': user_question
                    }
                ],
                temperature=self.config.get('temperature', 0.7),
                max_tokens=self.config.get('max_tokens', 300),
                timeout=self.config.get('timeout', 5)
            )
            
            reply = response['choices'][0]['message']['content'].strip()
            logger.info(f"✅ OpenAI 回复成功: {reply[:100]}...")
            return reply
        
        except openai.error.Timeout:
            logger.error("❌ OpenAI 超时")
            return "我正在思考您的问题，请稍后重试..."
        except openai.error.RateLimitError:
            logger.error("❌ OpenAI 限流")
            return "请求过于频繁，请稍后重试。"
        except openai.error.AuthenticationError:
            logger.error("❌ OpenAI 认证失败（API Key 错误）")
            return "AI 服务配置有误，请联系管理员。"
        except Exception as e:
            logger.error(f"❌ OpenAI 异常: {e}")
            return "AI 服务暂时不可用，请稍后重试。"
    
    def _call_dashscope(self, user_question: str) -> str:
        """
        调用阿里通义千问 API
        """
        try:
            from dashscope import Generation
            
            logger.info(f"🤖 调用通义千问: {user_question[:50]}...")
            
            response = Generation.call(
                model=self.config.get('model', 'qwen-plus'),
                messages=[
                    {
                        'role': 'system',
                        'content': (
                            '你是一个专业的客服助手。'
                            '请简洁友好地回答用户问题，回复长度控制在 200 字以内。'
                        )
                    },
                    {
                        'role': 'user',
                        'content': user_question
                    }
                ],
                timeout=self.config.get('timeout', 5)
            )
            
            if response.status_code == 200:
                reply = response.output.choices[0].message.content.strip()
                logger.info(f"✅ 通义千问回复成功: {reply[:100]}...")
                return reply
            else:
                logger.error(f"❌ 通义千问异常: {response.message}")
                return "AI 服务暂时不可用，请稍后重试。"
        
        except Exception as e:
            logger.error(f"❌ 通义千问异常: {e}")
            return "AI 服务暂时不可用，请稍后重试。"
