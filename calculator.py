import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from datetime import datetime
import json
import os

class Calculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Калькулятор")
        self.root.geometry("350x450")
        self.root.resizable(False, False)
        
        # Переменная для хранения текущего выражения
        self.expression = ""
        
        # Единый файл данных
        self.data_file = "calculator.json"
        self.data = self.load_data()
        
        # История вычислений
        self.history = self.data.get("history", [])
        
        # История дат рождения
        self.birth_dates = self.data.get("birth_dates", [])
        
        # Позиции окон
        self.positions = self.data.get("positions", {"help": {}, "age": {}})
        
        # Создание поля истории
        history_frame = tk.Frame(root)
        history_frame.pack(expand=True, fill="both", padx=10, pady=(10, 0))
        
        tk.Label(history_frame, text="История:", font=("Arial", 10)).pack(anchor="w")
        
        self.history_combobox = ttk.Combobox(
            history_frame,
            font=("Arial", 10),
            state="readonly",
            values=self.history
        )
        self.history_combobox.pack(fill="x", pady=(0, 5))
        self.history_combobox.bind("<<ComboboxSelected>>", self.on_history_select)
        
        # Создание дисплея (Text для полноценного редактирования)
        display_frame = tk.Frame(root)
        display_frame.pack(expand=True, fill="both", padx=10, pady=10)
        
        # Горизонтальная полоса прокрутки
        scrollbar = tk.Scrollbar(display_frame, orient="horizontal")
        scrollbar.pack(side="bottom", fill="x")
        
        self.display = tk.Text(
            display_frame,
            font=("Arial", 16),
            relief="sunken",
            bd=5,
            height=2,
            wrap="none",
            xscrollcommand=scrollbar.set
        )
        self.display.pack(expand=True, fill="both")
        scrollbar.config(command=self.display.xview)
        
        self.display.insert("1.0", "0")
        
        # Привязка событий для редактирования
        self.display.bind('<KeyRelease>', self.on_display_change)
        
        # Создание кнопок
        buttons_frame = tk.Frame(root)
        buttons_frame.pack(expand=True, fill="both", padx=10, pady=(0, 10))
        
        # Определение кнопок (5 колонок)
        buttons = [
            ['C', '←', '±', '%', '/'],
            ['7', '8', '9', '*', '?'],
            ['4', '5', '6', '-', ''],
            ['1', '2', '3', '+', ''],
            ['0', '', '.', '=', 'возраст']
        ]
        
        # Создание кнопок
        for i, row in enumerate(buttons):
            for j, text in enumerate(row):
                if text == '':
                    continue
                elif text == '0':
                    btn = tk.Button(
                        buttons_frame,
                        text=text,
                        font=("Arial", 14),
                        command=lambda t=text: self.on_button_click(t)
                    )
                    btn.grid(row=i, column=j, columnspan=2, sticky="ew", padx=2, pady=2)
                elif text == '.':
                    btn = tk.Button(
                        buttons_frame,
                        text=text,
                        font=("Arial", 14),
                        command=lambda t=text: self.on_button_click(t)
                    )
                    btn.grid(row=i, column=j, sticky="ew", padx=2, pady=2)
                elif text == '←':  # Backspace - удаление последнего символа
                    btn = tk.Button(
                        buttons_frame,
                        text=text,
                        font=("Arial", 14),
                        bg="#e74c3c",
                        fg="white",
                        command=self.backspace
                    )
                    btn.grid(row=i, column=j, sticky="ew", padx=2, pady=2)
                elif text == '=':
                    btn = tk.Button(
                        buttons_frame,
                        text=text,
                        font=("Arial", 14),
                        bg="#f0a30a",
                        fg="white",
                        command=lambda t=text: self.on_button_click(t)
                    )
                    btn.grid(row=i, column=j, sticky="ew", padx=2, pady=2)
                elif text == 'возраст':
                    btn = tk.Button(
                        buttons_frame,
                        text=text,
                        font=("Arial", 12),
                        bg="#4CAF50",
                        fg="white",
                        command=self.calculate_age
                    )
                    btn.grid(row=i, column=j, sticky="ew", padx=2, pady=2)
                elif text == '?':  # Справка
                    btn = tk.Button(
                        buttons_frame,
                        text=text,
                        font=("Arial", 14),
                        bg="#3498db",
                        fg="white",
                        command=self.show_help
                    )
                    btn.grid(row=i, column=j, sticky="ew", padx=2, pady=2)
                else:
                    btn = tk.Button(
                        buttons_frame,
                        text=text,
                        font=("Arial", 14),
                        command=lambda t=text: self.on_button_click(t)
                    )
                    btn.grid(row=i, column=j, sticky="ew", padx=2, pady=2)
        
        # Настройка растягивания сетки (5 колонок)
        for i in range(5):
            buttons_frame.columnconfigure(i, weight=1)
        
        # Привязка клавиш клавиатуры
        self.root.bind('<Key>', self.on_key_press)
        self.root.focus_set()
    
    def get_display_text(self):
        """Получение текста из дисплея"""
        text = self.display.get("1.0", "end-1c")
        return text if text else "0"
    
    def set_display_text(self, text):
        """Установка текста дисплея"""
        self.display.delete("1.0", "end")
        self.display.insert("1.0", text)
    
    def on_button_click(self, char):
        if char == 'C':
            self.expression = ""
            self.set_display_text("0")
        elif char == '←':  # Backspace
            self.backspace()
        elif char == '=':
            try:
                # Вычисление выражения
                result = str(eval(self.expression))
                self.set_display_text(result)
                
                # Сохраняем в историю
                history_entry = f"{self.expression} = {result}"
                self.add_to_history(history_entry)
                
                self.expression = result
            except ZeroDivisionError:
                messagebox.showerror("Ошибка", "Деление на ноль!")
                self.expression = ""
                self.set_display_text("0")
            except Exception:
                messagebox.showerror("Ошибка", "Неверное выражение!")
                self.expression = ""
                self.set_display_text("0")
        elif char == '±':
            if self.expression:
                if self.expression.startswith('-'):
                    self.expression = self.expression[1:]
                else:
                    self.expression = '-' + self.expression
                self.set_display_text(self.expression)
        elif char == '%':
            try:
                result = str(eval(self.expression) / 100)
                self.set_display_text(result)
                self.expression = result
            except Exception:
                messagebox.showerror("Ошибка", "Неверное выражение!")
                self.expression = ""
                self.set_display_text("0")
        else:
            # Если текущее значение "0" или пустое - заменяем, иначе добавляем
            if self.expression == "0" or self.expression == "":
                self.expression = char
            else:
                self.expression += char
            self.set_display_text(self.expression)
    
    def on_key_press(self, event):
        key = event.char
        if key == '\x1b':  # Esc - выход
            self.root.destroy()
            return
        if key.isdigit() or key in '+-*/.%':
            self.on_button_click(key)
        elif key == '\r':  # Enter
            self.on_button_click('=')
        elif key == '\x08':  # Backspace
            self.backspace()
        elif key.lower() == 'c':
            self.on_button_click('C')
        elif event.keysym == 'Delete':  # Delete - удалить символ после курсора
            cursor_pos = self.display.index("insert")
            end_pos = self.display.index("end-1c")
            if cursor_pos != end_pos:
                self.display.delete(cursor_pos, f"{cursor_pos}+1c")
                self.expression = self.get_display_text()

    def backspace(self):
        """Удаление последнего символа"""
        # Получаем текущую позицию курсора
        cursor_pos = self.display.index("insert")
        
        # Если курсор в начале - ничего не делаем
        if cursor_pos == "1.0":
            return
        
        # Вычисляем позицию символа слева от курсора
        char_index = f"{cursor_pos}-1c"
        self.display.delete(char_index, cursor_pos)
        
        # Обновляем expression
        text = self.get_display_text()
        if text == "":
            self.expression = ""
            self.set_display_text("0")
        else:
            self.expression = text
    
    def on_display_change(self, event):
        """Обработка изменения текста в дисплее"""
        # Получаем текущий текст из дисплея
        text = self.get_display_text()
        
        # Если текст пустой, показываем 0
        if text == "":
            self.set_display_text("0")
            self.expression = ""
            return
        
        # Синхронизируем expression с дисплеем
        self.expression = text
        
        # Если дисплей показывает "0" и вводится цифра - заменяем 0
        if text != "0" and len(text) == 1 and text.isdigit():
            self.expression = text
        elif text == "0" and len(text) > 1:
            # Убираем лишний ноль в начале
            self.expression = text.lstrip('0') or "0"
            if self.expression != text:
                self.set_display_text(self.expression)
    
    def calculate_age(self):
        """Рассчёт возраста по дате рождения с историей и выбором даты"""
        # Создаём окно выбора даты
        age_window = tk.Toplevel(self.root)
        age_window.title("Расчёт возраста")
        age_window.geometry(self.get_window_geometry("age", "350x280"))
        age_window.resizable(False, False)
        
        # Сохраняем позицию при закрытии
        def on_close():
            self.save_window_position("age", age_window)
            age_window.destroy()
        
        # Закрытие по Esc
        age_window.bind('<Escape>', lambda e: on_close())
        
        # Заголовок
        tk.Label(age_window, text="Дата рождения:", font=("Arial", 10)).pack(pady=(10, 0))
        
        # Выпадающий список с историей
        combo = ttk.Combobox(age_window, font=("Arial", 12), state="readonly")
        combo.pack(fill="x", padx=20, pady=5)
        
        # Поле ввода даты рождения
        birth_entry_var = tk.StringVar()
        birth_entry = tk.Entry(age_window, font=("Arial", 14), textvariable=birth_entry_var)
        birth_entry.pack(fill="x", padx=20, pady=5)
        birth_entry.focus()
        
        # Заголовок для даты расчёта
        tk.Label(age_window, text="Дата расчёта (по умолчанию сегодня):", font=("Arial", 10)).pack(pady=(10, 0))
        
        # Поле ввода даты расчёта
        calc_entry_var = tk.StringVar()
        calc_entry = tk.Entry(age_window, font=("Arial", 14), textvariable=calc_entry_var)
        calc_entry.pack(fill="x", padx=20, pady=5)
        
        # Метка для результата
        result_label = tk.Label(age_window, text="", font=("Arial", 16, "bold"), fg="#4CAF50")
        result_label.pack(pady=10)
        
        # Обновляем выпадающий список
        if self.birth_dates:
            combo['values'] = self.birth_dates
            combo.current(0)
            birth_entry_var.set(self.birth_dates[0])
        
        def calculate():
            """Вычислить возраст"""
            birth_date = birth_entry_var.get().strip()
            calc_date_str = calc_entry_var.get().strip()
            
            if not birth_date:
                return
            
            try:
                birth = datetime.strptime(birth_date, "%d.%m.%Y")
                
                # Если дата расчёта не указана - используем сегодня
                if calc_date_str:
                    calc_date = datetime.strptime(calc_date_str, "%d.%m.%Y")
                else:
                    calc_date = datetime.now()
                
                age = calc_date.year - birth.year
                if (calc_date.month, calc_date.day) < (birth.month, birth.day):
                    age -= 1
                
                # Форматируем дату расчёта для отображения
                calc_date_str_formatted = calc_date.strftime("%d.%m.%Y")
                
                result_label.config(text=f"Возраст на {calc_date_str_formatted}: {age} лет")
                
                # Сохраняем дату в историю
                if birth_date not in self.birth_dates:
                    self.birth_dates.insert(0, birth_date)
                    if len(self.birth_dates) > 20:
                        self.birth_dates = self.birth_dates[:20]
                    combo['values'] = self.birth_dates
                    self.save_data()
                
                # Показываем результат на главном дисплее
                self.set_display_text(str(age))
                self.expression = str(age)
                
            except ValueError:
                result_label.config(text="Неверный формат! ДД.ММ.ГГГГ", fg="red")
        
        def on_combo_select(event):
            """При выборе из списка"""
            selected = combo.get()
            if selected:
                birth_entry_var.set(selected)
        
        def on_enter(event):
            """При нажатии Enter"""
            calculate()
        
        # Привязка событий
        combo.bind("<<ComboboxSelected>>", on_combo_select)
        birth_entry.bind("<Return>", on_enter)
        calc_entry.bind("<Return>", on_enter)
        
        # Кнопки
        btn_frame = tk.Frame(age_window)
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Рассчитать", font=("Arial", 12), 
                  bg="#4CAF50", fg="white", command=calculate).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="Закрыть", font=("Arial", 12), 
                  command=on_close).pack(side="left", padx=5)

    def show_help(self):
        """Показать справку из README"""
        help_text = """КАЛЬКУЛЯТОР - СПРАВКА

Особенности:
• Сложение, вычитание, умножение, деление
• Вычисление процента (%)
• Смена знака числа (±)
• Расчёт возраста по дате рождения

Управление:
• C - очистить
• ← - удалить символ
• возраст - рассчитать возраст
• ? - эта справка
• Esc - выход

Клавиатура:
• 0-9 - цифры
• + - * / - операции
• Enter - вычислить
• Backspace - удалить

Редактирование:
• Стрелки - перемещение курсора
• Ctrl+A - выделить всё
• Ctrl+C/V - копировать/вставить

Примеры:

Вычисление процента от числа:
Чтобы найти 3% от 111:
1. Введите: 111
2. Нажмите % (получите 1.11 - это 1%)
3. Нажмите * (умножить)
4. Введите 3
5. Нажмите = (получите 3.33)

Смена знака:
• Введите число, нажмите ± чтобы изменить знак
• 5 → ± → -5 → ± → 5"""
        
        # Создаём окно справки (модальное)
        help_window = tk.Toplevel(self.root)
        help_window.title("Справка")
        help_window.geometry(self.get_window_geometry("help", "900x1000"))
        help_window.resizable(True, True)
        
        # Делаем окно модальным - фокус только на нём
        help_window.transient(self.root)
        help_window.grab_set()
        
        # Сохраняем позицию при закрытии
        def on_help_close():
            self.save_window_position("help", help_window)
            help_window.destroy()
        
        # Закрытие по Esc только окна справки
        help_window.bind('<Escape>', lambda e: on_help_close())
        
        text_widget = tk.Text(help_window, font=("Arial", 11), wrap="word", padx=15, pady=15)
        text_widget.pack(expand=True, fill="both")
        text_widget.insert("1.0", help_text)
        text_widget.config(state="disabled")  # Только чтение
        
        # Кнопка закрытия
        tk.Button(help_window, text="Закрыть", font=("Arial", 12), 
                  command=on_help_close).pack(pady=5)

    def load_data(self):
        """Загрузка всех данных из единого файла"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {"history": [], "birth_dates": [], "positions": {"help": {}, "age": {}}}
        return {"history": [], "birth_dates": [], "positions": {"help": {}, "age": {}}}
    
    def save_data(self):
        """Сохранение всех данных в единый файл"""
        try:
            self.data = {
                "history": self.history,
                "birth_dates": self.birth_dates,
                "positions": self.positions
            }
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка сохранения данных: {e}")
    
    def save_window_position(self, window_name, window):
        """Сохранение позиции окна"""
        try:
            geometry = window.geometry()
            # Парсим геометрию (например, "900x1000+100+50" или "900x1000+-10+-5")
            if '+' in geometry:
                parts = geometry.split('+')
                if len(parts) >= 3:
                    size = parts[0]
                    x = parts[1]
                    y = parts[2]
                    width, height = size.split('x')
                    self.positions[window_name] = {
                        "width": int(width),
                        "height": int(height),
                        "x": int(x),
                        "y": int(y)
                    }
            else:
                # Только размер
                width, height = geometry.split('x')
                self.positions[window_name] = {
                    "width": int(width),
                    "height": int(height),
                    "x": None,
                    "y": None
                }
            self.save_data()
        except Exception as e:
            print(f"Ошибка сохранения позиции {window_name}: {e}")
    
    def get_window_geometry(self, window_name, default_geometry):
        """Получение геометрии окна с учётом сохранённой позиции"""
        if window_name in self.positions and self.positions[window_name]:
            pos = self.positions[window_name]
            if pos.get("x") is not None and pos.get("y") is not None:
                return f"{pos['width']}x{pos['height']}+{pos['x']}+{pos['y']}"
            else:
                return f"{pos['width']}x{pos['height']}"
        return default_geometry
    
    def add_to_history(self, entry):
        """Добавление записи в историю"""
        if entry not in self.history:
            self.history.insert(0, entry)
            # Ограничиваем историю 50 записями
            if len(self.history) > 50:
                self.history = self.history[:50]
            self.history_combobox['values'] = self.history
            self.save_data()
    
    def on_history_select(self, event):
        """Обработка выбора из истории"""
        selected = self.history_combobox.get()
        if selected:
            # Извлекаем выражение (до знака =)
            if ' = ' in selected:
                expression = selected.split(' = ')[0]
                self.expression = expression
                self.set_display_text(expression)

def main():
    root = tk.Tk()


    calc = Calculator(root)
    root.mainloop()

if __name__ == "__main__":
    main()