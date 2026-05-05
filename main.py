import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os

# ------------------ РАБОТА С JSON (история) ------------------
def load_history():
    """Загружает историю цитат из файла quotes.json"""
    if os.path.exists("quotes.json"):
        with open("quotes.json", "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_history(history):
    """Сохраняет историю цитат в файл quotes.json"""
    with open("quotes.json", "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=4)

# ------------------ БАЗА ЦИТАТ (предопределённые) ------------------
# Каждая цитата: текст, автор, тема
QUOTES = [
    ("Будь собой; все остальные роли уже заняты.", "Оскар Уайльд", "Мотивация"),
    ("Жизнь – это то, что с тобой происходит, пока ты строишь планы.", "Джон Леннон", "Жизнь"),
    ("Сложнее всего начать действовать, остальное зависит только от упорства.", "Амелия Эрхарт", "Действие"),
    ("Если ты можешь мечтать, ты можешь и осуществить свои мечты.", "Уолт Дисней", "Мечты"),
    ("Единственный способ делать великую работу – любить то, что ты делаешь.", "Стив Джобс", "Работа"),
    ("Не ошибается лишь тот, кто ничего не делает.", "Теодор Рузвельт", "Ошибки"),
    ("Ваше время ограничено, не тратьте его, живя чужой жизнью.", "Стив Джобс", "Жизнь"),
    ("Успех – это способность идти от неудачи к неудаче, не теряя энтузиазма.", "Уинстон Черчилль", "Успех"),
]

# ------------------ ФУНКЦИИ ПРОГРАММЫ ------------------
class QuoteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Quote Generator")
        self.root.geometry("700x550")
        self.root.resizable(True, True)

        # Загружаем историю
        self.history = load_history()

        # Переменные для фильтров
        self.author_filter = tk.StringVar()
        self.topic_filter = tk.StringVar()

        # Создаём интерфейс
        self.create_widgets()

        # Обновляем фильтры (уникальные авторы / темы)
        self.update_filter_options()

        # При закрытии окна сохраняем историю
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def create_widgets(self):
        # ----- Фрейм для генерации цитаты -----
        gen_frame = ttk.LabelFrame(self.root, text="Генерация цитаты", padding=10)
        gen_frame.pack(fill="x", padx=10, pady=5)

        self.quote_label = tk.Text(gen_frame, height=5, wrap=tk.WORD, font=("Arial", 12))
        self.quote_label.pack(fill="x", pady=(0, 10))
        self.quote_label.config(state=tk.DISABLED)  # только для чтения

        btn_generate = ttk.Button(gen_frame, text="Сгенерировать цитату", command=self.generate_quote)
        btn_generate.pack()

        # ----- Фрейм фильтрации -----
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация истории", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        # Автор
        ttk.Label(filter_frame, text="Автор:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.author_combo = ttk.Combobox(filter_frame, textvariable=self.author_filter, state="readonly")
        self.author_combo.grid(row=0, column=1, sticky="ew", padx=5, pady=5)
        self.author_combo.bind("<<ComboboxSelected>>", lambda e: self.update_history_display())

        # Тема
        ttk.Label(filter_frame, text="Тема:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.topic_combo = ttk.Combobox(filter_frame, textvariable=self.topic_filter, state="readonly")
        self.topic_combo.grid(row=0, column=3, sticky="ew", padx=5, pady=5)
        self.topic_combo.bind("<<ComboboxSelected>>", lambda e: self.update_history_display())

        # Кнопка сброса фильтров
        btn_reset = ttk.Button(filter_frame, text="Сбросить фильтры", command=self.reset_filters)
        btn_reset.grid(row=0, column=4, padx=10, pady=5)

        # Настройка весов столбцов
        filter_frame.columnconfigure(1, weight=1)
        filter_frame.columnconfigure(3, weight=1)

        # ----- Фрейм истории -----
        history_frame = ttk.LabelFrame(self.root, text="История цитат", padding=10)
        history_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Список истории с прокруткой
        self.history_listbox = tk.Listbox(history_frame, font=("Arial", 10))
        scrollbar = ttk.Scrollbar(history_frame, orient="vertical", command=self.history_listbox.yview)
        self.history_listbox.configure(yscrollcommand=scrollbar.set)
        self.history_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Заполняем историю
        self.update_history_display()

    def update_filter_options(self):
        """Обновляет список авторов и тем на основе всех цитат + истории"""
        all_authors = set()
        all_topics = set()

        # Добавляем авторов и темы из предопределенных цитат
        for _, author, topic in QUOTES:
            all_authors.add(author)
            all_topics.add(topic)

        # Добавляем авторов и темы из истории (на случай добавленных новых)
        for item in self.history:
            if isinstance(item, dict):
                all_authors.add(item.get("author", ""))
                all_topics.add(item.get("topic", ""))
            elif isinstance(item, tuple) and len(item) == 3:
                all_authors.add(item[1])
                all_topics.add(item[2])

        # Сортируем для удобства
        authors = sorted(all_authors)
        topics = sorted(all_topics)

        self.author_combo["values"] = ["Все"] + authors
        self.topic_combo["values"] = ["Все"] + topics

        # Если текущие фильтры не в списке – сбросить
        if self.author_filter.get() not in self.author_combo["values"]:
            self.author_filter.set("Все")
        if self.topic_filter.get() not in self.topic_combo["values"]:
            self.topic_filter.set("Все")

    def generate_quote(self):
        """Выбирает случайную цитату из QUOTES и добавляет в историю"""
        if not QUOTES:
            messagebox.showwarning("Нет цитат", "Список цитат пуст. Добавьте новые цитаты через код.")
            return

        quote = random.choice(QUOTES)
        text, author, topic = quote

        # Сохраняем в историю (в виде словаря для удобства)
        self.history.append({
            "text": text,
            "author": author,
            "topic": topic
        })

        # Отображаем в текстовом поле
        self.quote_label.config(state=tk.NORMAL)
        self.quote_label.delete(1.0, tk.END)
        self.quote_label.insert(tk.END, f"«{text}»\n\n— {author}\n\nТема: {topic}")
        self.quote_label.config(state=tk.DISABLED)

        # Обновляем список истории
        self.update_history_display()
        # Обновляем фильтры (на случай новых авторов/тем – хотя здесь их нет, но на будущее)
        self.update_filter_options()

    def update_history_display(self):
        """Обновляет список истории с учетом фильтров по автору и теме"""
        self.history_listbox.delete(0, tk.END)

        # Получаем выбранные фильтры
        author_f = self.author_filter.get()
        topic_f = self.topic_filter.get()

        filtered = []
        for item in self.history:
            # Поддержка словаря
            if isinstance(item, dict):
                item_author = item.get("author", "")
                item_topic = item.get("topic", "")
                display_text = f"{item['text']} — {item_author} ({item_topic})"
            else:  # на случай старого формата – не должно быть, но для надёжности
                continue

            # Применяем фильтры
            if author_f != "Все" and item_author != author_f:
                continue
            if topic_f != "Все" and item_topic != topic_f:
                continue

            filtered.append(display_text)

        # Добавляем в список
        for line in filtered:
            self.history_listbox.insert(tk.END, line)

    def reset_filters(self):
        """Сбрасывает фильтры на 'Все' и обновляет отображение"""
        self.author_filter.set("Все")
        self.topic_filter.set("Все")
        self.update_history_display()

    def on_close(self):
        """Сохранение истории перед закрытием"""
        save_history(self.history)
        self.root.destroy()

# ------------------ ЗАПУСК ПРИЛОЖЕНИЯ ------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = QuoteApp(root)
    root.mainloop()