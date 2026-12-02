import tkinter as tk
from tkinter import ttk


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Домашнее задание 1")
        self.geometry("400x400")

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True)

        tab_tovary = ttk.Frame(notebook)
        tab_uslugi = ttk.Frame(notebook)

        notebook.add(tab_tovary, text="Товары")
        notebook.add(tab_uslugi, text="Услуги")

        tree_tovary = ttk.Treeview(tab_tovary, columns=("name", "price"), show="headings")
        tree_tovary.heading("name", text="Наименование")
        tree_tovary.heading("price", text="Цена")
        tree_tovary.column("name", width=220)
        tree_tovary.column("price", width=120, anchor="e")
        tree_tovary.pack(fill="both", expand=True, padx=10, pady=10)

        for item in [
            ("Молоко", "90 ₽"),
            ("Хлеб", "55 ₽"),
            ("Сыр", "320 ₽"),
        ]:
            tree_tovary.insert("", "end", values=item)

        tree_uslugi = ttk.Treeview(tab_uslugi, columns=("name", "price"), show="headings")
        tree_uslugi.heading("name", text="Наименование")
        tree_uslugi.heading("price", text="Цена")
        tree_uslugi.column("name", width=220)
        tree_uslugi.column("price", width=120, anchor="e")
        tree_uslugi.pack(fill="both", expand=True, padx=10, pady=10)

        for item in [
            ("Доставка", "250 ₽"),
            ("Установка", "1 200 ₽"),
            ("Консультация", "500 ₽"),
        ]:
            tree_uslugi.insert("", "end", values=item)


if __name__ == "__main__":
    app = App()
    app.mainloop()