@echo off
REM Скрипт для быстрого запуска SamoCAT на Windows

REM Переходим в папку проекта
cd /d "%~dp0"

REM Проверяем, что виртуальное окружение создано
if not exist "venv" (
    echo Создание виртуального окружения...
    python -m venv venv
)

REM Активируем виртуальное окружение
call venv\Scripts\activate.bat

REM Проверяем, установлены ли зависимости
pip list | find "Flask" >nul
if errorlevel 1 (
    echo Установка зависимостей...
    pip install -r requirements.txt
)

REM Запускаем приложение
echo.
echo ========================================
echo Запуск SamoCAT...
echo Приложение доступно по адресу:
echo http://localhost:5000
echo ========================================
echo.
python run.py

pause
