@echo off
REM YouTube Shorts Generator - Setup Script for Windows

echo.
echo YouTube Shorts Generator - Setup
echo ====================================
echo.

REM Check if Docker is installed
where docker >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Error: Docker is not installed. Please install Docker Desktop first.
    exit /b 1
)

REM Check if Docker Compose is installed
where docker-compose >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Error: Docker Compose is not installed. Please install Docker Desktop first.
    exit /b 1
)

REM Create .env file if it doesn't exist
if not exist .env (
    echo Creating .env file from .env.example...
    copy .env.example .env
    echo .env file created. Please update it with your API keys.
)

echo.
echo Starting Docker containers...
docker-compose up -d

echo.
echo Waiting for services to be ready...
timeout /t 10

echo.
echo Setup complete!
echo.
echo Access the application:
echo    Frontend: http://localhost:5173
echo    Backend API: http://localhost:8000
echo    API Docs: http://localhost:8000/docs
echo.
echo Next steps:
echo    1. Update .env with your API keys (OpenAI, YouTube, Telegram)
echo    2. Create a Telegram bot and get your chat ID
echo    3. Start generating shorts!
echo.
echo To stop: docker-compose down
echo To view logs: docker-compose logs -f
echo.
pause
