#!/bin/bash
# Скрипт для быстрого запуска SamoCAT на macOS/Linux

# Получаем директорию скрипта
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

# Проверяем, что виртуальное окружение создано
if [ ! -d "venv" ]; then
    echo "Создание виртуального окружения..."
    python3 -m venv venv
fi

# Активируем виртуальное окружение
source venv/bin/activate

# Проверяем, установлены ли зависимости
if ! python -c "import flask" 2>/dev/null; then
    echo "Установка зависимостей..."
    pip install -r requirements.txt
fi

# Запускаем приложение
echo ""
echo "========================================"
echo "Запуск SamoCAT..."
echo "Приложение доступно по адресу:"
echo "http://localhost:5000"
echo "========================================"
echo ""
python run.py
