import tkinter as tk
from tkinter import messagebox, ttk


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("домашнее задание 2")
        self.geometry("400x400")

        self.tree = ttk.Treeview(self, columns=("name", "price"), show="headings", height=10)
        self.tree.heading("name", text="Наименование")
        self.tree.heading("price", text="Цена")
        self.tree.column("name", width=220)
        self.tree.column("price", width=120, anchor="e")
        self.tree.pack(fill="x", padx=10, pady=(10, 5))

        form_frame = ttk.Frame(self)
        form_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(form_frame, text="Наименование:").grid(row=0, column=0, sticky="w", pady=3)
        self.name_entry = ttk.Entry(form_frame, width=28)
        self.name_entry.grid(row=0, column=1, sticky="ew", padx=(5, 0), pady=3)

        ttk.Label(form_frame, text="Цена:").grid(row=1, column=0, sticky="w", pady=3)
        self.price_entry = ttk.Entry(form_frame, width=28)
        self.price_entry.grid(row=1, column=1, sticky="ew", padx=(5, 0), pady=3)

        form_frame.columnconfigure(1, weight=1)

        buy_btn = ttk.Button(self, text="Купить", command=self.buy)
        buy_btn.pack(pady=10)

    def buy(self):
        name = self.name_entry.get().strip()
        price = self.price_entry.get().strip()

        if not name or not price:
            messagebox.showwarning("Внимание", "Введите наименование и цену.")
            return

        self.tree.insert("", "end", values=(name, price))
        self.name_entry.delete(0, "end")
        self.price_entry.delete(0, "end")
        self.name_entry.focus_set()


if __name__ == "__main__":
    app = App()
    app.mainloop()