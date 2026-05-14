import json
import os
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox

DATA_FILE = "weather_entries.json"
DATE_FORMAT = "%Y-%m-%d"


class WeatherDiaryApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Weather Diary")
        self.root.geometry("1000x650")

        self.entries = []

        self.date_var = tk.StringVar()
        self.temp_var = tk.StringVar()
        self.desc_var = tk.StringVar()
        self.rain_var = tk.BooleanVar(value=False)

        self.filter_date_var = tk.StringVar()
        self.filter_temp_var = tk.StringVar(value="10")
        self.temp_filter_enabled_var = tk.BooleanVar(value=False)

        self._build_ui()
        self.load_data(show_message=False)

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=12)
        main.pack(fill="both", expand=True)

        form = ttk.LabelFrame(main, text="Добавить запись", padding=10)
        form.pack(fill="x")

        ttk.Label(form, text="Дата (YYYY-MM-DD):").grid(row=0, column=0, padx=4, pady=4, sticky="w")
        ttk.Entry(form, textvariable=self.date_var, width=24).grid(row=0, column=1, padx=4, pady=4)

        ttk.Label(form, text="Температура (°C):").grid(row=0, column=2, padx=4, pady=4, sticky="w")
        ttk.Entry(form, textvariable=self.temp_var, width=24).grid(row=0, column=3, padx=4, pady=4)

        ttk.Label(form, text="Описание:").grid(row=1, column=0, padx=4, pady=4, sticky="w")
        ttk.Entry(form, textvariable=self.desc_var, width=55).grid(row=1, column=1, columnspan=2, padx=4, pady=4, sticky="we")

        ttk.Checkbutton(form, text="Осадки", variable=self.rain_var).grid(row=1, column=3, padx=4, pady=4, sticky="w")

        ttk.Button(form, text="Добавить запись", command=self.add_entry).grid(row=2, column=0, columnspan=4, pady=(8, 2))

        filters = ttk.LabelFrame(main, text="Фильтрация", padding=10)
        filters.pack(fill="x", pady=(10, 0))

        ttk.Label(filters, text="По дате (YYYY-MM-DD):").grid(row=0, column=0, padx=4, pady=4, sticky="w")
        ttk.Entry(filters, textvariable=self.filter_date_var, width=22).grid(row=0, column=1, padx=4, pady=4)

        ttk.Checkbutton(
            filters,
            text="Температура выше",
            variable=self.temp_filter_enabled_var,
            command=self.apply_filters,
        ).grid(row=0, column=2, padx=(16, 4), pady=4, sticky="w")
        ttk.Entry(filters, textvariable=self.filter_temp_var, width=10).grid(row=0, column=3, padx=4, pady=4)
        ttk.Label(filters, text="°C").grid(row=0, column=4, padx=2, pady=4, sticky="w")

        ttk.Button(filters, text="Применить", command=self.apply_filters).grid(row=0, column=5, padx=8, pady=4)
        ttk.Button(filters, text="Сброс", command=self.reset_filters).grid(row=0, column=6, padx=4, pady=4)

        table_wrap = ttk.LabelFrame(main, text="Записи погоды", padding=10)
        table_wrap.pack(fill="both", expand=True, pady=(10, 0))

        columns = ("date", "temperature", "description", "rain")
        self.tree = ttk.Treeview(table_wrap, columns=columns, show="headings", height=16)

        self.tree.heading("date", text="Дата")
        self.tree.heading("temperature", text="Температура (°C)")
        self.tree.heading("description", text="Описание")
        self.tree.heading("rain", text="Осадки")

        self.tree.column("date", width=150, anchor="center")
        self.tree.column("temperature", width=150, anchor="center")
        self.tree.column("description", width=500)
        self.tree.column("rain", width=120, anchor="center")

        scroll = ttk.Scrollbar(table_wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        controls = ttk.Frame(main)
        controls.pack(fill="x", pady=(10, 0))

        ttk.Button(controls, text="Сохранить JSON", command=self.save_data).pack(side="left", padx=4)
        ttk.Button(controls, text="Загрузить JSON", command=self.load_data).pack(side="left", padx=4)
        ttk.Button(controls, text="Удалить выбранную", command=self.remove_selected).pack(side="left", padx=4)

    def _is_valid_date(self, value: str) -> bool:
        try:
            datetime.strptime(value, DATE_FORMAT)
            return True
        except ValueError:
            return False

    def add_entry(self):
        date_text = self.date_var.get().strip()
        temp_text = self.temp_var.get().strip().replace(",", ".")
        description = self.desc_var.get().strip()
        has_rain = self.rain_var.get()

        if not date_text or not temp_text or not description:
            messagebox.showerror("Ошибка", "Все поля должны быть заполнены (кроме чекбокса осадков).")
            return

        if not self._is_valid_date(date_text):
            messagebox.showerror("Ошибка", "Дата должна быть в формате YYYY-MM-DD.")
            return

        try:
            temperature = float(temp_text)
        except ValueError:
            messagebox.showerror("Ошибка", "Температура должна быть числом.")
            return

        self.entries.append(
            {
                "date": date_text,
                "temperature": temperature,
                "description": description,
                "rain": bool(has_rain),
            }
        )

        self.date_var.set("")
        self.temp_var.set("")
        self.desc_var.set("")
        self.rain_var.set(False)

        self.apply_filters()

    def apply_filters(self):
        filtered = list(self.entries)

        date_filter = self.filter_date_var.get().strip()
        temp_filter_enabled = self.temp_filter_enabled_var.get()
        temp_filter_text = self.filter_temp_var.get().strip().replace(",", ".")

        if date_filter:
            if not self._is_valid_date(date_filter):
                messagebox.showerror("Ошибка", "Фильтр по дате должен быть в формате YYYY-MM-DD.")
                return
            filtered = [row for row in filtered if row["date"] == date_filter]

        if temp_filter_enabled:
            try:
                threshold = float(temp_filter_text)
            except ValueError:
                messagebox.showerror("Ошибка", "Порог температуры должен быть числом.")
                return
            filtered = [row for row in filtered if row["temperature"] > threshold]

        self._render_table(filtered)

    def _render_table(self, rows):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for row in rows:
            self.tree.insert(
                "",
                "end",
                values=(
                    row["date"],
                    f"{row['temperature']:.1f}",
                    row["description"],
                    "Да" if row["rain"] else "Нет",
                ),
            )

    def reset_filters(self):
        self.filter_date_var.set("")
        self.filter_temp_var.set("10")
        self.temp_filter_enabled_var.set(False)
        self.apply_filters()

    def remove_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Сначала выберите запись.")
            return

        values = self.tree.item(selected[0], "values")
        if not values:
            return

        date = str(values[0])
        temp = float(values[1])
        description = str(values[2])
        rain = str(values[3]) == "Да"

        for i, row in enumerate(self.entries):
            if (
                row["date"] == date
                and abs(row["temperature"] - temp) < 1e-9
                and row["description"] == description
                and row["rain"] == rain
            ):
                del self.entries[i]
                break

        self.apply_filters()

    def save_data(self):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.entries, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Успех", f"Данные сохранены в {os.path.abspath(DATA_FILE)}")
        except OSError as err:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {err}")

    def load_data(self, show_message=True):
        if not os.path.exists(DATA_FILE):
            self.entries = []
            self.apply_filters()
            if show_message:
                messagebox.showwarning("Внимание", "Файл weather_entries.json не найден.")
            return

        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, list):
                raise ValueError("Некорректный формат weather_entries.json")

            validated = []
            for item in data:
                if not isinstance(item, dict):
                    continue

                date = str(item.get("date", "")).strip()
                description = str(item.get("description", "")).strip()
                temperature = item.get("temperature")
                rain = item.get("rain")

                if (
                    self._is_valid_date(date)
                    and description
                    and isinstance(temperature, (int, float))
                    and isinstance(rain, bool)
                ):
                    validated.append(
                        {
                            "date": date,
                            "temperature": float(temperature),
                            "description": description,
                            "rain": rain,
                        }
                    )

            self.entries = validated
            self.apply_filters()
            if show_message:
                messagebox.showinfo("Успех", "Данные загружены.")
        except (OSError, json.JSONDecodeError, ValueError) as err:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {err}")


if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiaryApp(root)
    root.mainloop()
