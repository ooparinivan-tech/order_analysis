"""
Модуль с классом OrderAnalyzer для пакетной обработки CSV-файлов с заказами.
"""
from datetime import datetime
from pathlib import Path

import pandas as pd


class OrderAnalyzer:
    """
    Класс для пакетного анализа данных о заказах интернет-магазина.
    """

    def __init__(self, config):
        """
        Инициализация анализатора на основе конфигурации.
        """
        self.data_dir = Path(config.DATA_DIR)
        self.reports_dir = Path(config.REPORTS_DIR)
        self.logs_dir = Path(config.LOGS_DIR)
        self.log_file = Path(config.LOG_FILE)
        self.report_file = Path(config.REPORT_FILE)
        self.status_column = config.STATUS_COLUMN
        self.delivered_status = config.DELIVERED_STATUS
        self.amount_column = config.AMOUNT_COLUMN

        # Создаём необходимые папки
        self._ensure_directories()

        # Счётчики для итоговой статистики
        self.processed_count = 0
        self.error_count = 0

    def _ensure_directories(self):
        """Создаёт рабочие директории, если их нет."""
        for directory in (self.data_dir, self.reports_dir, self.logs_dir):
            directory.mkdir(parents=True, exist_ok=True)

    def _log_error(self, file_path: str, error: Exception):
        """Записывает информацию об ошибке в лог-файл."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        error_message = (
            f"[{timestamp}] Файл: {file_path} | "
            f"Ошибка: {type(error).__name__}: {error}\n"
        )
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(error_message)
        except OSError as e:
            print(f"Не удалось записать в лог: {e}")

    def load_file(self, file_path: Path) -> pd.DataFrame:
        """Загружает CSV-файл в DataFrame."""
        if not file_path.exists():
            raise FileNotFoundError(f"Файл не найден: {file_path}")

        if file_path.stat().st_size == 0:
            raise ValueError("Файл пустой")

        df = pd.read_csv(file_path)

        # Проверка обязательных колонок
        required_columns = {self.status_column, self.amount_column}
        missing = required_columns - set(df.columns)
        if missing:
            raise ValueError(f"Отсутствуют обязательные колонки: {missing}")

        return df

    def filter_delivered(self, df: pd.DataFrame) -> pd.DataFrame:
        """Фильтрует DataFrame, оставляя только доставленные заказы."""
        return df[df[self.status_column] == self.delivered_status].copy()

    def calculate_metrics(self, df: pd.DataFrame) -> dict:
        """Рассчитывает метрики по доставленным заказам."""
        if df.empty:
            return {
                "total_revenue": 0.0,
                "average_check": 0.0,
                "order_count": 0,
            }

        amounts = pd.to_numeric(df[self.amount_column], errors="coerce").fillna(0.0)

        return {
            "total_revenue": round(float(amounts.sum()), 2),
            "average_check": round(float(amounts.mean()), 2),
            "order_count": int(len(df)),
        }

    def process_single_file(self, file_path: Path) -> dict | None:
        """Обрабатывает один CSV-файл."""
        try:
            df = self.load_file(file_path)
            delivered_df = self.filter_delivered(df)
            metrics = self.calculate_metrics(delivered_df)

            return {
                "file_name": file_path.name,
                "total_revenue": metrics["total_revenue"],
                "average_check": metrics["average_check"],
                "order_count": metrics["order_count"],
            }

        except Exception as e:
            self._log_error(str(file_path), e)
            return None

    def process_all_files(self) -> list:
        """Обрабатывает все CSV-файлы в папке data/."""
        results = []
        csv_files = sorted(self.data_dir.glob("*.csv"))

        if not csv_files:
            print(f"В папке {self.data_dir} не найдено CSV-файлов.")
            return results

        print(f"Найдено файлов для обработки: {len(csv_files)}")

        for file_path in csv_files:
            result = self.process_single_file(file_path)
            if result is not None:
                results.append(result)
                self.processed_count += 1
                print(f"  + {file_path.name}: {result['order_count']} заказов")
            else:
                self.error_count += 1
                print(f"  x {file_path.name}: пропущен с ошибкой")

        return results

    def save_report(self, results: list) -> bool:
        """Сохраняет результаты обработки в CSV-отчёт."""
        if not results:
            print("Нет данных для сохранения в отчёт.")
            return False

        try:
            df_report = pd.DataFrame(results)
            df_report.to_csv(self.report_file, index=False, encoding="utf-8")
            return True
        except OSError as e:
            self._log_error(str(self.report_file), e)
            print(f"Ошибка сохранения отчёта: {e}")
            return False

    def run(self) -> dict:
        """Запускает полный цикл обработки."""
        print(f"\n{'=' * 60}")
        print(f"Запуск анализа: {self.data_dir}")
        print(f"{'=' * 60}\n")

        results = self.process_all_files()
        report_saved = self.save_report(results)

        print(f"\n{'=' * 60}")
        print("ИТОГИ:")
        print(f"  Обработано файлов: {self.processed_count}")
        print(f"  Файлов с ошибками: {self.error_count}")
        print(f"  Отчёт сохранён: {'Да' if report_saved else 'Нет'}")
        if report_saved:
            print(f"  Путь к отчёту: {self.report_file}")
        if self.error_count > 0:
            print(f"  Лог ошибок: {self.log_file}")
        print(f"{'=' * 60}\n")

        return {
            "processed": self.processed_count,
            "errors": self.error_count,
            "report_saved": report_saved,
        }