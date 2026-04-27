@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ========================================
echo 流体模拟前处理工具
echo ========================================
echo.
echo 正在启动GUI界面...
python main.py
pause
