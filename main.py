# main.py
import tkinter as tk
from tkinter import messagebox
import sys


def main():
    """Основная функция приложения"""
    try:
        # Сначала создаем главное окно
        root = tk.Tk()
        root.title("Менеджер интернет-магазина")
        root.geometry("1200x700")

        # Немного ждем инициализации окна
        root.update_idletasks()

        # Теперь импортируем модули
        from db import Database
        from gui import MainApp

        # Инициализация базы данных
        db = Database()

        # Создание приложения
        app = MainApp(root, db)

        # Центрирование окна
        root.update_idletasks()
        x = (root.winfo_screenwidth() - root.winfo_width()) // 2
        y = (root.winfo_screenheight() - root.winfo_height()) // 2
        root.geometry(f"+{x}+{y}")

        # Обработка закрытия окна
        def on_closing():
            if messagebox.askokcancel("Выход", "Вы уверены, что хотите выйти?"):
                root.destroy()
                sys.exit(0)

        root.protocol("WM_DELETE_WINDOW", on_closing)

        # Запуск основного цикла
        root.mainloop()

    except Exception as e:
        # Показываем ошибку в простом окне
        try:
            error_root = tk.Tk()
            error_root.withdraw()
            messagebox.showerror("Ошибка запуска", f"Не удалось запустить приложение:\n{str(e)}")
            error_root.destroy()
        except:
            print(f"Ошибка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()