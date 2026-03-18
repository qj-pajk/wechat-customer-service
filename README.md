# 微信公众号智能客服系统

一个用 Python + Flask 构建的微信公众号智能客服系统，可自动回复用户消息。

## 🎯 核心功能

- ✅ 微信公众号接入（服务号/订阅号）
- ✅ 实时消息监听和自动回复
- ✅ AI 智能回复（支持 OpenAI ChatGPT、阿里通义千问等）
- ✅ 消息日志和错误处理
- ✅ 支持本地测试和云端部署

## 🚀 快速开始

### 前置条件

- Python 3.7+
- 微信公众号账号（推荐服务号）
- OpenAI API Key（或其他 AI 服务）
- 支持 HTTPS 的公网域名或内网穿透工具（ngrok）

### 1. 项目初始化

```bash
# 克隆或下载项目
cd wechat-customer-service

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env`，并填写你的信息：

```bash
cp .env.example .env
```

编辑 `.env`：

```
WECHAT_APPID=wx1234567890abcdef
WECHAT_APPSECRET=your-app-secret
WECHAT_TOKEN=your-secret-token
OPENAI_API_KEY=sk-xxxxxxxxxx
```

### 3. 本地测试

```bash
# 启动 Flask 应用
python app.py
```

你会看到：

```
🚀 启动微信客服服务器
📍 服务器地址: 0.0.0.0:5000
🔗 微信消息端点: http://0.0.0.0:5000/wechat
❤️ 健康检查: http://0.0.0.0:5000/health
```

### 4. 内网穿透（本地测试）

用 ngrok 暴露你的本地服务：

```bash
# 下载 ngrok：https://ngrok.com/download

# 运行穿透
ngrok http 5000
```

你会看到类似的输出：

```
Forwarding     https://abcd-1234-efgh.ngrok.io -> http://localhost:5000
```

### 5. 微信公众号后台配置

在微信公众号后台的 **开发 → 服务器配置**：

1. **URL**: `https://abcd-1234-efgh.ngrok.io/wechat`
2. **Token**: 与 `.env` 中的 `WECHAT_TOKEN` 一致
3. **消息加密方式**: 选择"兼容模式"
4. 点击"提交"

如果配置成功，你会看到"验证成功"的提示。

### 6. 测试

用个人微信关注你的公众号，发送任意消息，应该能收到 AI 的自动回复。

## 📁 项目结构

```
wechat-customer-service/
├── app.py                    # Flask 主应用
├── config.py                 # 配置管理
├── wechat_handler.py         # 微信消息处理
├── ai_reply.py               # AI 回复引擎
├── requirements.txt          # Python 依赖
├── .env.example              # 环境变量示例
├── .gitignore                # git 忽略配置
└── README.md                 # 本文件
```

## 🔧 模块说明

### `app.py` - Flask 主应用

- 定义 `/wechat` 端点接收微信消息
- 定义 `/health` 端点用于服务监控
- 错误处理和日志记录

### `config.py` - 配置管理

从环境变量加载配置：

- 微信公众号信息（AppID、Token 等）
- AI 服务配置（Provider、API Key 等）
- 服务器配置（主机、端口）

### `wechat_handler.py` - 微信消息处理

- 验证微信服务器请求（签名验证）
- 解析 XML 格式的用户消息
- 构建和返回 XML 格式的回复

### `ai_reply.py` - AI 回复引擎

- 支持多个 AI 服务商（OpenAI、阿里通义千问）
- 处理 API 调用、超时、限流等异常
- 生成简洁友好的客服回复

## 🌐 支持的 AI 服务

### OpenAI

```
AI_PROVIDER=openai
OPENAI_API_KEY=sk-xxxxxx
AI_MODEL=gpt-3.5-turbo  # 或 gpt-4
```

### 阿里通义千问

```
AI_PROVIDER=dashscope
OPENAI_API_KEY=sk-xxxxxx  # 通义千问的 API Key
AI_MODEL=qwen-plus  # 或 qwen-max
```

## 📚 微信消息格式

### 用户消息（XML）

```xml
<xml>
  <ToUserName>gh_xxxxx</ToUserName>
  <FromUserName>oxxxxxx</FromUserName>
  <CreateTime>1348831860</CreateTime>
  <MsgType><![CDATA[text]]></MsgType>
  <Content><![CDATA[用户的问题]]></Content>
  <MsgId>1234567890123456</MsgId>
</xml>
```

### 回复消息（XML）

```xml
<xml>
  <ToUserName><![CDATA[用户 OpenID]]></ToUserName>
  <FromUserName><![CDATA[公众号 ID]]></FromUserName>
  <CreateTime>1348831860</CreateTime>
  <MsgType><![CDATA[text]]></MsgType>
  <Content><![CDATA[AI 回复内容]]></Content>
</xml>
```

## ⚠️ 重要限制

- **回复时间**: 必须在 5 秒内回复，否则微信显示"服务器无响应"
- **消息长度**: 单条消息最长 2048 字
- **API 限流**: 各 AI 服务都有调用频率限制

## 🚀 部署

### 方案 1：CloudBase（推荐）

```bash
npm install -g @cloudbase/cli
tcb init
tcb functions:deploy
```

### 方案 2：Lighthouse（Linux VPS）

```bash
# SSH 连接到 VPS
ssh root@your-server-ip

# 安装 Python 和依赖
apt-get update
apt-get install python3 python3-pip

# 克隆项目
git clone your-repo
cd wechat-customer-service

# 安装依赖
pip3 install -r requirements.txt

# 后台运行
nohup python3 app.py > app.log 2>&1 &
```

### 方案 3：Docker

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
```

```bash
docker build -t wechat-customer-service .
docker run -p 5000:5000 --env-file .env wechat-customer-service
```

## 🐛 调试

### 查看日志

```bash
# 本地运行时直接输出到控制台
# 如果部署到云端，查看云端日志

# CloudBase
tcb functions:logs

# Linux VPS
tail -f app.log
```

### 常见问题

| 问题 | 原因 | 解决方案 |
|------|------|--------|
| 微信验证失败 | Token 不匹配 | 检查 `.env` 的 TOKEN 是否与微信后台一致 |
| 收到消息但不回复 | API 超时 | 检查 OpenAI API Key，增加超时时间 |
| 乱码 | 编码问题 | 确保使用 UTF-8 编码 |
| ngrok 断开 | 免费版长时间未活跃 | 需要重新启动 |

## 📖 相关文档

- [微信公众号文档](https://developers.weixin.qq.com/doc/offiaccount/Message_Management/Service_Center_messages.html)
- [OpenAI API 文档](https://platform.openai.com/docs)
- [阿里通义千问文档](https://help.aliyun.com/product/311355.html)

## 📝 License

MIT

## 💬 反馈和支持

如有问题或建议，欢迎提交 Issue 或 Pull Request。

---

**快速参考：**

- 启动服务：`python app.py`
- 内网穿透：`ngrok http 5000`
- 健康检查：`curl http://localhost:5000/health`
- 查看日志：`tail -f app.log`
