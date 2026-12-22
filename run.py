"""
Точка входа в приложение.
Запускает пакетную обработку файлов с заказами.
"""
import config
from src.analyzer import OrderAnalyzer


def main():
    """Главная функция: создаёт анализатор и запускает обработку."""
    analyzer = OrderAnalyzer(config)
    analyzer.run()


if __name__ == "__main__":
    main()