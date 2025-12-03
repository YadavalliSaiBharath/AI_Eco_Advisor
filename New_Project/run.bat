@echo off
REM AI Eco-Advisor Windows Launcher
echo 🌱 AI Eco-Advisor Launcher
echo.

if "%1"=="web" goto web
if "%1"=="info" goto info

:terminal
echo 🚀 Starting Terminal Version...
python eco_advisor.py
goto end

:web
echo 🌐 Starting Web Dashboard...
python -m streamlit run web_dashboard.py
goto end

:info
echo 🌱 AI Eco-Advisor: Your Personal Sustainability Companion
echo.
echo 📋 Description:
echo    An intelligent, AI-powered carbon footprint tracker
echo.
echo 🚀 Usage:
echo    run.bat           - Terminal interface
echo    run.bat web       - Web dashboard
echo    run.bat info      - Show this info
echo.
echo 📚 Requirements:
echo    - Python 3.6+
echo    - Run setup.py first to install dependencies
echo.
goto end

:end
echo.
echo 👋 Thanks for using AI Eco-Advisor!



