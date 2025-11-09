import tkinter as tk
from tkinter import messagebox
import threading
import random
import time
import pyautogui
import keyboard
from pynput import mouse


class AutoClicker:
    def __init__(self):
        self.running = False
        self.coord_clicks = []
        self.coord_entries = []
        self.listener = None
        self.max_points = 10

        # GUI
        self.root = tk.Tk()
        self.root.title("Python Clicker")
        self.root.geometry("340x500")

        # контейнер для координатных полей
        self.coords_frame = tk.Frame(self.root)
        self.coords_frame.pack(pady=5)

        # интервал
        tk.Label(self.root, text="Интервал (мс):").pack()
        self.interval_entry = tk.Entry(self.root)
        self.interval_entry.insert(0, "500")
        self.interval_entry.pack(pady=5)

        # кнопки
        self.set_area_btn = tk.Button(
            self.root, text="Выбрать точки мышкой (до 10)", command=self.get_area_with_mouse
        )
        self.set_area_btn.pack(pady=5)

        self.start_btn = tk.Button(self.root, text="Старт", command=self.start_clicking)
        self.start_btn.pack(pady=10)

        self.stop_btn = tk.Button(self.root, text="Стоп", command=self.stop_clicking)
        self.stop_btn.pack(pady=5)

        self.test_hotkey_btn = tk.Button(
            self.root, text="Тест: Ctrl + F — остановить кликер", state="disabled"
        )
        self.test_hotkey_btn.pack(pady=5)

        # глобальная горячая клавиша
        keyboard.add_hotkey("ctrl+f", self.stop_clicking)

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.mainloop()

    # -------------------
    # GUI UPDATE HELPERS
    # -------------------
    def update_coord_entries(self):
        """Обновляет поля координат в GUI в зависимости от выбранных точек"""
        for widget in self.coords_frame.winfo_children():
            widget.destroy()
        self.coord_entries.clear()

        for i, (x, y) in enumerate(self.coord_clicks, start=1):
            frame = tk.Frame(self.coords_frame)
            frame.pack(pady=2)

            tk.Label(frame, text=f"X{i}:").pack(side="left", padx=2)
            x_entry = tk.Entry(frame, width=7)
            x_entry.insert(0, str(x))
            x_entry.pack(side="left")

            tk.Label(frame, text=f"Y{i}:").pack(side="left", padx=2)
            y_entry = tk.Entry(frame, width=7)
            y_entry.insert(0, str(y))
            y_entry.pack(side="left")

            self.coord_entries.append((x_entry, y_entry))

    # -------------------
    # CLICK LOGIC
    # -------------------
    def click_loop(self, coords, interval):
        while self.running:
            x, y = random.choice(coords)
            pyautogui.click(x, y)
            time.sleep(interval / 1000.0)

    def start_clicking(self):
        if not self.coord_clicks:
            messagebox.showerror("Ошибка", "Сначала выберите точки кликов.")
            return

        try:
            interval = int(self.interval_entry.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректный интервал в миллисекундах.")
            return

        self.running = True
        t = threading.Thread(target=self.click_loop, args=(self.coord_clicks, interval))
        t.daemon = True
        t.start()

    def stop_clicking(self):
        self.running = False

    # -------------------
    # MOUSE INPUT
    # -------------------
    def get_area_with_mouse(self):
        self.coord_clicks = []
        messagebox.showinfo(
            "Инструкция",
            "Кликните до 10 точек на экране.\n"
            "Когда закончите — нажмите Enter.\n"
            "Если выбрали меньше 10 — это ок 👍",
        )

        if self.listener:
            self.listener.stop()

        self.listener = mouse.Listener(on_click=self.on_mouse_click)
        self.listener.start()

        # поток для ожидания Enter, чтобы не блокировать GUI
        threading.Thread(target=self.wait_for_enter, daemon=True).start()

    def wait_for_enter(self):
        keyboard.wait("enter")
        self.finish_point_selection()

    def on_mouse_click(self, x, y, button, pressed):
        if pressed:
            if len(self.coord_clicks) < self.max_points:
                self.coord_clicks.append((x, y))
                if len(self.coord_clicks) == self.max_points:
                    self.finish_point_selection(auto=True)
                    return False
            else:
                return False
        return True

    def finish_point_selection(self, auto=False):
        """Завершает выбор точек безопасно"""
        try:
            if self.listener and self.listener.running:
                self.listener.stop()
        except Exception:
            pass

        message = (
            f"Вы выбрали {len(self.coord_clicks)} точек (максимум достигнут)."
            if auto
            else f"Вы выбрали {len(self.coord_clicks)} точек."
        )
        self.root.after(100, lambda: messagebox.showinfo("Выбор завершён", message))
        self.root.after(100, self.update_coord_entries)

    # -------------------
    # EXIT
    # -------------------
    def on_close(self):
        self.stop_clicking()
        try:
            if self.listener and self.listener.running:
                self.listener.stop()
        except Exception:
            pass
        self.root.destroy()


if __name__ == "__main__":
    AutoClicker()
