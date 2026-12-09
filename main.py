import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from logic import (
    TimeInputError,
    format_stopwatch,
    format_timer,
    check_and_parse_time,
)


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Таймер-секундомер")
        self.root.geometry("500x450")
        self.root.minsize(380, 350)

        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        self.sw_running = False
        self.sw_start = 0.0
        self.sw_elapsed = 0.0
        self.sw_last_lap = 0.0
        self.laps = []

        self.tm_running = False
        self.tm_total = 0
        self.tm_left = 0
        self.tm_job = None

        self.style = ttk.Style()
        self.build_menu()
        self.build_ui()
        self.set_theme("light")

        self.root.bind("<Configure>", self.on_resize)

    def build_menu(self):
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Сохранить круги...", command=self.save_laps)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.root.quit)
        menubar.add_cascade(label="Файл", menu=file_menu)

        view_menu = tk.Menu(menubar, tearoff=0)
        view_menu.add_command(
            label="Маленькое окно (400x360)",
            command=lambda: self.root.geometry("400x360"),
        )
        view_menu.add_command(
            label="Обычное окно (500x450)",
            command=lambda: self.root.geometry("500x450"),
        )
        view_menu.add_command(
            label="Большое окно (720x580)",
            command=lambda: self.root.geometry("720x580"),
        )
        view_menu.add_separator()
        view_menu.add_command(
            label="Светлая тема", command=lambda: self.set_theme("light")
        )
        view_menu.add_command(
            label="Темная тема", command=lambda: self.set_theme("dark")
        )
        menubar.add_cascade(label="Вид", menu=view_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="О программе", command=self.show_info)
        menubar.add_cascade(label="Справка", menu=help_menu)

        self.root.config(menu=menubar)

    def build_ui(self):
        self.tabs = ttk.Notebook(self.root)
        self.tabs.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        self.sw_tab = ttk.Frame(self.tabs, padding=15)
        self.tabs.add(self.sw_tab, text="Секундомер")
        self.init_stopwatch_tab()

        self.tm_tab = ttk.Frame(self.tabs, padding=15)
        self.tabs.add(self.tm_tab, text="Таймер")
        self.init_timer_tab()

    def init_stopwatch_tab(self):
        self.sw_tab.columnconfigure(0, weight=1)
        self.sw_tab.rowconfigure(2, weight=1)

        self.sw_label = ttk.Label(
            self.sw_tab,
            text="00:00:00.00",
            font=("Consolas", 34, "bold"),
            anchor="center",
        )
        self.sw_label.grid(row=0, column=0, pady=(10, 20), sticky="ew")

        btn_box = ttk.Frame(self.sw_tab)
        btn_box.grid(row=1, column=0, pady=(0, 15))

        self.sw_start_btn = ttk.Button(
            btn_box, text="Старт", width=12, command=self.toggle_sw
        )
        self.sw_start_btn.grid(row=0, column=0, padx=5)

        self.sw_lap_btn = ttk.Button(
            btn_box, text="Круг", width=12, command=self.add_lap, state="disabled"
        )
        self.sw_lap_btn.grid(row=0, column=1, padx=5)

        self.sw_reset_btn = ttk.Button(
            btn_box, text="Сброс", width=12, command=self.reset_sw
        )
        self.sw_reset_btn.grid(row=0, column=2, padx=5)

        list_box = ttk.Frame(self.sw_tab)
        list_box.grid(row=2, column=0, sticky="nsew")
        list_box.columnconfigure(0, weight=1)
        list_box.rowconfigure(0, weight=1)

        self.laps_list = tk.Listbox(list_box, font=("Consolas", 10))
        self.laps_list.grid(row=0, column=0, sticky="nsew")

        scroll = ttk.Scrollbar(
            list_box, orient="vertical", command=self.laps_list.yview
        )
        scroll.grid(row=0, column=1, sticky="ns")
        self.laps_list.config(yscrollcommand=scroll.set)
    def init_timer_tab(self):
        self.tm_tab.columnconfigure(0, weight=1)

        input_box = ttk.LabelFrame(self.tm_tab, text="Задать время", padding=10)
        input_box.grid(row=0, column=0, pady=(5, 15))

        ttk.Label(input_box, text="Часы:").grid(row=0, column=0, padx=4)
        self.h_entry = ttk.Entry(input_box, width=5, justify="center")
        self.h_entry.insert(0, "00")
        self.h_entry.grid(row=0, column=1, padx=4)

        ttk.Label(input_box, text="Мин:").grid(row=0, column=2, padx=4)
        self.m_entry = ttk.Entry(input_box, width=5, justify="center")
        self.m_entry.insert(0, "01")
        self.m_entry.grid(row=0, column=3, padx=4)

        ttk.Label(input_box, text="Сек:").grid(row=0, column=4, padx=4)
        self.s_entry = ttk.Entry(input_box, width=5, justify="center")
        self.s_entry.insert(0, "00")
        self.s_entry.grid(row=0, column=5, padx=4)

        presets = ttk.Frame(self.tm_tab)
        presets.grid(row=1, column=0, pady=(0, 15))

        ttk.Button(
            presets, text="+1 мин", command=lambda: self.add_minutes(1)
        ).grid(row=0, column=0, padx=4)
        ttk.Button(
            presets, text="+5 мин", command=lambda: self.add_minutes(5)
        ).grid(row=0, column=1, padx=4)
        ttk.Button(
            presets, text="+10 мин", command=lambda: self.add_minutes(10)
        ).grid(row=0, column=2, padx=4)

        self.tm_label = ttk.Label(
            self.tm_tab,
            text="00:01:00",
            font=("Consolas", 36, "bold"),
            anchor="center",
        )
        self.tm_label.grid(row=2, column=0, pady=(10, 15), sticky="ew")

        self.progress = ttk.Progressbar(
            self.tm_tab, orient="horizontal", mode="determinate"
        )
        self.progress.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 20))

        tm_btns = ttk.Frame(self.tm_tab)
        tm_btns.grid(row=4, column=0)

        self.tm_start_btn = ttk.Button(
            tm_btns, text="Старт", width=13, command=self.toggle_tm
        )
        self.tm_start_btn.grid(row=0, column=0, padx=6)

        self.tm_reset_btn = ttk.Button(
            tm_btns, text="Сброс", width=13, command=self.reset_tm
        )
        self.tm_reset_btn.grid(row=0, column=1, padx=6)

    def toggle_sw(self):
        if not self.sw_running:
            self.sw_running = True
            self.sw_start = time.perf_counter() - self.sw_elapsed
            self.sw_start_btn.config(text="Пауза")
            self.sw_lap_btn.config(state="normal")
            self.update_sw()
        else:
            self.sw_running = False
            self.sw_start_btn.config(text="Дальше")
            self.sw_lap_btn.config(state="disabled")

    def update_sw(self):
        if self.sw_running:
            self.sw_elapsed = time.perf_counter() - self.sw_start
            self.sw_label.config(text=format_stopwatch(self.sw_elapsed))
            self.root.after(20, self.update_sw)

    def add_lap(self):
        if not self.sw_running:
            return
        lap_time = self.sw_elapsed - self.sw_last_lap
        self.sw_last_lap = self.sw_elapsed
        num = len(self.laps) + 1

        line = (
            f"Круг {num:02d} | "
            f"Время: {format_stopwatch(lap_time)} | "
            f"Всего: {format_stopwatch(self.sw_elapsed)}"
        )
        self.laps.append(line)
        self.laps_list.insert(0, line)

    def reset_sw(self):
        self.sw_running = False
        self.sw_elapsed = 0.0
        self.sw_last_lap = 0.0
        self.laps.clear()
        self.sw_label.config(text="00:00:00.00")
        self.sw_start_btn.config(text="Старт")
        self.sw_lap_btn.config(state="disabled")
        self.laps_list.delete(0, tk.END)

    def add_minutes(self, mins):
        if self.tm_running:
            return
        try:
            cur_m = int(self.m_entry.get().strip() or "0")
            cur_h = int(self.h_entry.get().strip() or "0")
        except ValueError:
            cur_m, cur_h = 0, 0

        total_m = cur_m + mins
        add_h, new_m = divmod(total_m, 60)

        self.h_entry.delete(0, tk.END)
        self.h_entry.insert(0, f"{cur_h + add_h:02d}")
        self.m_entry.delete(0, tk.END)
        self.m_entry.insert(0, f"{new_m:02d}")

    def toggle_tm(self):
        if not self.tm_running:
            if self.tm_left == 0:
                try:
                    total = check_and_parse_time(
                        self.h_entry.get(),
                        self.m_entry.get(),
                        self.s_entry.get(),
                    )
                except TimeInputError as err:
                    messagebox.showwarning("Ошибка ввода", str(err))
                    return
                except Exception as err:
                    messagebox.showerror("Ошибка", f"Что-то пошло не так: {err}")
                    return

                self.tm_total = total
                self.tm_left = total
                self.progress["maximum"] = total
                self.progress["value"] = total

            self.tm_running = True
            self.tm_start_btn.config(text="Пауза")
            self.toggle_inputs("disabled")
            self.tm_label.config(text=format_timer(self.tm_left))
            self.tm_job = self.root.after(1000, self.tick_tm)
        else:
            self.tm_running = False
            self.tm_start_btn.config(text="Дальше")
            if self.tm_job:
                self.root.after_cancel(self.tm_job)

    def tick_tm(self):
        if not self.tm_running:
            return

        self.tm_left -= 1
        self.tm_label.config(text=format_timer(self.tm_left))
        self.progress["value"] = self.tm_left

        if self.tm_left > 0:
            self.tm_job = self.root.after(1000, self.tick_tm)
        else:
            self.tm_running = False
            self.tm_start_btn.config(text="Старт")
            self.toggle_inputs("normal")
            self.root.bell()
            messagebox.showinfo("Готово", "Время вышло!")

    def reset_tm(self):
        self.tm_running = False
        if self.tm_job:
            self.root.after_cancel(self.tm_job)
        self.tm_left = 0
        self.tm_total = 0
        self.progress["value"] = 0
        self.tm_label.config(text="00:00:00")
        self.tm_start_btn.config(text="Старт")
        self.toggle_inputs("normal")

    def toggle_inputs(self, state):
        self.h_entry.config(state=state)
        self.m_entry.config(state=state)
        self.s_entry.config(state=state)

    def save_laps(self):
        if not self.laps:
            messagebox.showinfo("Пусто", "Нет записанных кругов для сохранения.")
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Текстовый файл", "*.txt"), ("Все файлы", "*.*")],
            title="Куда сохранить результаты",
        )
        if not path:
            return

        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("Результаты секундомера:\n")
                for item in self.laps:
                    f.write(item + "\n")
            messagebox.showinfo("Сохранено", "Файл успешно записан!")
        except OSError as err:
            messagebox.showerror("Ошибка файла", f"Не удалось сохранить:\n{err}")

    def set_theme(self, mode):
        if mode == "dark":
            bg = "#2b2b2b"
            fg = "#ffffff"
            box_bg = "#3c3f41"
        else:
            bg = "#f0f0f0"
            fg = "#000000"
            box_bg = "#ffffff"

        self.root.configure(bg=bg)
        self.style.theme_use("clam")
        self.style.configure("TFrame", background=bg)
        self.style.configure("TLabelframe", background=bg, foreground=fg)
        self.style.configure("TLabelframe.Label", background=bg, foreground=fg)
        self.style.configure("TLabel", background=bg, foreground=fg)
        self.laps_list.configure(bg=box_bg, fg=fg)

    def on_resize(self, event):
        if event.widget == self.root:
            size = max(24, min(60, event.width // 13))
            self.sw_label.config(font=("Consolas", size, "bold"))
            self.tm_label.config(font=("Consolas", size, "bold"))

    def show_info(self):
        messagebox.showinfo(
            "О программе",
            "Таймер-секундомер\nЛабораторная работа № 3\nPython + Tkinter",
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
