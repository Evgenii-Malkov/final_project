import unittest
import sys
import os

if __name__ == '__main__':
    # Добавляем путь к проекту
    sys.path.insert(0, os.path.abspath(''))

    print("Запуск тестов...")
    print("=" * 50)

    # Загрузка тестов
    loader = unittest.TestLoader()

    # Загружаем тесты из файлов
    test_models_suite = loader.loadTestsFromName('test_models')
    test_analysis_suite = loader.loadTestsFromName('test_analysis')

    # Объединяем тесты
    all_tests = unittest.TestSuite([test_models_suite, test_analysis_suite])

    # Запускаем тесты
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(all_tests)

    print("=" * 50)
    print(f"Результат: {result.testsRun} тестов выполнено")
    print(f"Ошибки: {len(result.errors)}")
    print(f"Провалы: {len(result.failures)}")
    print(f"Пропущено: {len(result.skipped)}")

    # Выход с кодом ошибки если есть failures или errors
    sys.exit(not result.wasSuccessful())