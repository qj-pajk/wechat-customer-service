# 本地启动测试指南

## 🚀 3 步快速启动

### Step 1: 更新 .env 文件

编辑 `.env` 文件，填写你的 DeepSeek API Key：

```
OPENAI_API_KEY=sk-xxxxx  # 替换为你真实的 DeepSeek API Key
```

**获取 DeepSeek API Key：**
1. 访问 https://platform.deepseek.com/
2. 注册/登录账号
3. 进入 API Keys 管理
4. 创建新的 API Key，复制粘贴到 `.env`

### Step 2: 安装依赖

打开 PowerShell 或 CMD，进入项目目录：

```powershell
# 进入项目目录
cd c:\Users\DD\WorkBuddy\Claw\wechat-customer-service

# 创建虚拟环境（如果还没有）
python -m venv venv

# 激活虚拟环境
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

你会看到类似的输出：
```
Successfully installed Flask-3.0.0 wechatpy-1.8.20 openai-1.3.0 ...
```

### Step 3: 启动服务

```powershell
python app.py
```

你会看到：
```
============================================================
🚀 启动微信客服服务器
============================================================
📍 服务器地址: 0.0.0.0:5000
🔗 微信消息端点: http://0.0.0.0:5000/wechat
❤️ 健康检查: http://0.0.0.0:5000/health
📋 主页: http://0.0.0.0:5000/
============================================================

💡 快速开始：
1. 配置 .env 文件（WECHAT_APPID, OPENAI_API_KEY 等）
2. 使用 ngrok 进行内网穿透：ngrok http 5000
3. 在微信公众号后台配置服务器地址
4. 发送消息到公众号，查看回复
============================================================

 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://0.0.0.0:5000
```

✅ **服务已启动！**

---

## 🧪 测试端点

打开新的 PowerShell/CMD 窗口，运行以下命令测试：

### 1. 测试健康检查

```powershell
curl http://localhost:5000/health
```

**预期输出：**
```json
{"status":"ok","service":"wechat-customer-service"}
```

### 2. 测试主页

```powershell
curl http://localhost:5000/
```

**预期输出：**
```json
{
  "service": "WeChat Customer Service",
  "status": "running",
  "endpoints": {
    "/wechat": "微信消息接收端点",
    "/health": "健康检查",
    "/": "主页"
  }
}
```

### 3. 测试 AI 回复（模拟微信消息）

在 `test_wechat.py` 中创建一个测试脚本（见下方）

---

## 🧪 完整测试脚本

创建文件 `test_wechat.py`：

```python
"""
测试脚本 - 模拟微信消息
"""

import requests
import time
from datetime import datetime

# 服务器地址
BASE_URL = "http://localhost:5000"

def test_health():
    """测试健康检查"""
    print("\n" + "="*60)
    print("🧪 测试 1: 健康检查")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    assert response.status_code == 200
    print("✅ 健康检查通过")

def test_home():
    """测试主页"""
    print("\n" + "="*60)
    print("🧪 测试 2: 主页")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/")
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    assert response.status_code == 200
    print("✅ 主页测试通过")

def test_wechat_validation():
    """测试微信服务器验证"""
    print("\n" + "="*60)
    print("🧪 测试 3: 微信服务器验证")
    print("="*60)
    
    # 这是微信验证时发送的参数示例
    timestamp = str(int(time.time()))
    nonce = "123456"
    
    # 生成签名（这里用简单的示例，实际需要正确的 token）
    import hashlib
    token = "test-token-12345"
    data = sorted([token, timestamp, nonce])
    signature = hashlib.sha1(''.join(data).encode('utf-8')).hexdigest()
    echostr = "test-echo-string"
    
    params = {
        'signature': signature,
        'timestamp': timestamp,
        'nonce': nonce,
        'echostr': echostr
    }
    
    print(f"参数: {params}")
    response = requests.get(f"{BASE_URL}/wechat", params=params)
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.text}")
    
    if response.text == echostr:
        print("✅ 微信验证通过")
    else:
        print("❌ 微信验证失败")

def test_wechat_message():
    """测试微信消息处理"""
    print("\n" + "="*60)
    print("🧪 测试 4: 微信消息处理")
    print("="*60)
    
    # 微信消息 XML 格式
    msg_xml = """<xml>
<ToUserName><![CDATA[gh_test_public_account]]></ToUserName>
<FromUserName><![CDATA[test_openid_12345]]></FromUserName>
<CreateTime>1348831860</CreateTime>
<MsgType><![CDATA[text]]></MsgType>
<Content><![CDATA[你好，今天天气怎么样？]]></Content>
<MsgId>1234567890123456</MsgId>
</xml>"""
    
    print("发送消息:")
    print(msg_xml)
    
    response = requests.post(
        f"{BASE_URL}/wechat",
        data=msg_xml,
        headers={'Content-Type': 'application/xml'}
    )
    
    print(f"\n状态码: {response.status_code}")
    print(f"响应（前 500 字符）:")
    print(response.text[:500])
    
    # 检查是否返回有效的 XML 响应
    if '<xml>' in response.text and '<Content>' in response.text:
        print("\n✅ 消息处理成功")
        print("   返回的回复包含 AI 生成的内容")
    else:
        print("\n❌ 消息处理可能有问题")

def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("🚀 开始测试微信客服系统")
    print("="*60)
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"服务器地址: {BASE_URL}")
    
    try:
        test_health()
        test_home()
        test_wechat_validation()
        test_wechat_message()
        
        print("\n" + "="*60)
        print("🎉 所有测试完成！")
        print("="*60)
    
    except Exception as e:
        print(f"\n❌ 测试出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    # 确保服务器已启动
    print("⏳ 等待服务器启动...")
    for i in range(10):
        try:
            requests.get(f"{BASE_URL}/health", timeout=1)
            print("✅ 服务器已启动")
            break
        except:
            print(f"   第 {i+1} 次尝试连接...")
            time.sleep(1)
    
    run_all_tests()
```

使用方法：

```powershell
# 确保 app.py 已启动
# 在新的 PowerShell 窗口运行：

python test_wechat.py
```

**预期输出：**
```
============================================================
🚀 开始测试微信客服系统
============================================================
测试时间: 2024-XX-XX XX:XX:XX
服务器地址: http://localhost:5000

============================================================
🧪 测试 1: 健康检查
============================================================
状态码: 200
响应: {'status': 'ok', 'service': 'wechat-customer-service'}
✅ 健康检查通过

...

🎉 所有测试完成！
```

---

## 📋 完整启动步骤总结

```powershell
# 第 1 步：编辑 .env 文件
# 填写你的 DeepSeek API Key

# 第 2 步：激活虚拟环境
cd c:\Users\DD\WorkBuddy\Claw\wechat-customer-service
venv\Scripts\activate

# 第 3 步：安装依赖（首次）
pip install -r requirements.txt

# 第 4 步：启动服务
python app.py

# 第 5 步：在新窗口测试
python test_wechat.py
```

---

## 🔍 查看日志

当你启动 `app.py` 时，会看到详细的日志输出：

```
[2024-03-18 10:30:45,123] INFO: ✅ WeChatHandler 初始化成功
[2024-03-18 10:30:46,456] INFO: 📥 收到微信验证请求
[2024-03-18 10:30:46,789] INFO: ✅ 微信验证成功
[2024-03-18 10:30:50,123] INFO: 📨 收到 XML 消息
[2024-03-18 10:30:50,456] INFO: 💬 用户问题: 你好，今天天气怎么样？
[2024-03-18 10:30:51,789] INFO: 🤖 调用 DeepSeek...
[2024-03-18 10:30:52,123] INFO: ✅ DeepSeek 回复成功
```

---

## ⚠️ 常见问题排查

### 问题 1: `ModuleNotFoundError: No module named 'flask'`

**原因**: 依赖未安装

**解决**:
```powershell
pip install -r requirements.txt
```

### 问题 2: `KeyError: 'OPENAI_API_KEY'`

**原因**: `.env` 文件未配置

**解决**:
```powershell
# 编辑 .env 文件，填写你的 API Key
notepad .env
```

### 问题 3: 连接超时或 API 错误

**原因**: DeepSeek API 密钥错误或网络问题

**解决**:
```powershell
# 检查 API Key 是否正确
# 检查网络连接
# 查看详细日志
```

---

## ✅ 启动成功的标志

当你看到以下日志时，说明启动成功：

```
============================================================
🚀 启动微信客服服务器
============================================================
📍 服务器地址: 0.0.0.0:5000
 * Running on http://0.0.0.0:5000
```

而且能收到测试请求的响应。

---

**现在准备好了吗？让我们开始吧！** 🚀

下一步：
1. 编辑 `.env` 文件，填写你的 DeepSeek API Key
2. 运行 `python app.py`
3. 新开窗口运行 `python test_wechat.py`
