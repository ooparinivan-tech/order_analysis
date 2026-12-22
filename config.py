"""
Конфигурация проекта.
Все пути, имена файлов и параметры фильтрации вынесены сюда.
"""
from pathlib import Path

# Базовая директория проекта
BASE_DIR = Path(__file__).resolve().parent

# Пути к папкам
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
LOGS_DIR = BASE_DIR / "logs"

# Файлы
LOG_FILE = LOGS_DIR / "errors.log"
REPORT_FILE = REPORTS_DIR / "summary_report.csv"

# Параметры фильтрации
STATUS_COLUMN = "status"
DELIVERED_STATUS = "Delivered"
AMOUNT_COLUMN = "total_amount"

# Метаданные
PROJECT_NAME = "Order Analysis"
VERSION = "1.0"