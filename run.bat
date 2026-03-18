@echo off
REM 微信客服系统启动脚本

echo ======================================================
echo 微信智能客服系统 - 本地启动
echo ======================================================
echo.

REM 进入项目目录
cd /d %~dp0

REM 检查虚拟环境
if not exist "venv" (
    echo ❌ 虚拟环境不存在，创建中...
    python -m venv venv
    if errorlevel 1 (
        echo 虚拟环境创建失败
        pause
        exit /b 1
    )
)

echo ✅ 虚拟环境已准备

REM 检查 .env 文件
if not exist ".env" (
    echo ❌ 缺少 .env 文件
    echo 正在从 .env.example 复制...
    copy .env.example .env
    echo.
    echo ⚠️  请编辑 .env 文件，填写你的 DeepSeek API Key:
    echo    OPENAI_API_KEY=sk-xxxxx
    echo.
    pause
)

REM 激活虚拟环境
call venv\Scripts\activate.bat

echo.
echo ✅ 虚拟环境已激活
echo.
echo ======================================================
echo 启动服务器...
echo ======================================================
echo.

REM 启动应用
python app.py

pause
