import sqlite3
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

BASE_DIR = Path(__file__).resolve().parent
DB_NAME = str(BASE_DIR / "magazin.db")


def init_db(db_path: str = DB_NAME) -> sqlite3.Connection:
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS tovar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL
        );
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS tovar_buy (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tovar_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            total_price REAL NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (tovar_id) REFERENCES tovar(id) ON DELETE CASCADE
        );
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS tovar_sell (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tovar_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            total_price REAL NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (tovar_id) REFERENCES tovar(id) ON DELETE CASCADE
        );
        """
    )

    conn.commit()
    return conn


class MagazinApp(tk.Tk):
    def __init__(self, conn: sqlite3.Connection):
        super().__init__()
        self.conn = conn
        self.cursor = self.conn.cursor()

        self.title("Мастер на все лапки")
        self.geometry("900x400")
        self.resizable(False, False)

        self.sort_reverse = {}
        self.tovar_map = {}

        self._setup_styles()
        self._build_ui()
        self.update_tables()

    def _setup_styles(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=24, font=("TkDefaultFont", 10))
        style.configure("Treeview.Heading", font=("TkDefaultFont", 10, "bold"))

    def _build_ui(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=8, pady=8)

        self.tab_tovary = ttk.Frame(self.notebook)
        self.tab_buy = ttk.Frame(self.notebook)
        self.tab_sell = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_tovary, text="Товары")
        self.notebook.add(self.tab_buy, text="Купить")
        self.notebook.add(self.tab_sell, text="Продать")

        self._build_tovary_tab()
        self._build_buy_tab()
        self._build_sell_tab()

    def _build_tovary_tab(self):
        left = ttk.Frame(self.tab_tovary, padding=10)
        left.pack(side="left", fill="y")

        right = ttk.Frame(self.tab_tovary, padding=10)
        right.pack(side="right", fill="both", expand=True)

        ttk.Label(left, text="Управление товарами", font=("TkDefaultFont", 11, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 8)
        )

        ttk.Label(left, text="ID:").grid(row=1, column=0, sticky="w", pady=4)
        self.tov_id_entry = ttk.Entry(left, width=22, state="readonly")
        self.tov_id_entry.grid(row=1, column=1, pady=4, padx=(6, 0))

        ttk.Label(left, text="Название:").grid(row=2, column=0, sticky="w", pady=4)
        self.tov_name_entry = ttk.Entry(left, width=22)
        self.tov_name_entry.grid(row=2, column=1, pady=4, padx=(6, 0))

        ttk.Label(left, text="Цена:").grid(row=3, column=0, sticky="w", pady=4)
        self.tov_price_entry = ttk.Entry(left, width=22)
        self.tov_price_entry.grid(row=3, column=1, pady=4, padx=(6, 0))

        btn_frame = ttk.Frame(left)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=12, sticky="ew")

        ttk.Button(btn_frame, text="Добавить", command=self.insert_tov).pack(fill="x", pady=2)
        ttk.Button(btn_frame, text="Изменить", command=self.update_tov).pack(fill="x", pady=2)
        ttk.Button(btn_frame, text="Удалить", command=self.delete_tov).pack(fill="x", pady=2)
        ttk.Button(btn_frame, text="Очистить форму", command=self.clear_tov_form).pack(fill="x", pady=2)

        self.cat_btn = ttk.Button(left, text="=^.^=", command=self.animate_cat)
        self.cat_btn.grid(row=5, column=0, columnspan=2, pady=(10, 0), sticky="ew")

        columns = ("id", "name", "price")
        self.tov_tree = ttk.Treeview(right, columns=columns, show="headings", height=13)
        self.tov_tree.heading("id", text="ID", command=lambda: self.sort_by_column(self.tov_tree, "id", True))
        self.tov_tree.heading(
            "name", text="Наименование", command=lambda: self.sort_by_column(self.tov_tree, "name", False)
        )
        self.tov_tree.heading(
            "price", text="Цена", command=lambda: self.sort_by_column(self.tov_tree, "price", True)
        )

        self.tov_tree.column("id", width=60, anchor="center")
        self.tov_tree.column("name", width=340)
        self.tov_tree.column("price", width=130, anchor="e")

        self.tov_tree.pack(fill="both", expand=True)
        self.tov_tree.bind("<<TreeviewSelect>>", self.on_tov_select)

    def on_tov_select(self, _event=None):
        selected = self.tov_tree.selection()
        if not selected:
            return
        values = self.tov_tree.item(selected[0], "values")
        if not values:
            return
        self._set_readonly(self.tov_id_entry, str(values[0]))
        self.tov_name_entry.delete(0, "end")
        self.tov_name_entry.insert(0, str(values[1]))
        self.tov_price_entry.delete(0, "end")
        self.tov_price_entry.insert(0, str(values[2]))

    def clear_tov_form(self):
        self._set_readonly(self.tov_id_entry, "")
        self.tov_name_entry.delete(0, "end")
        self.tov_price_entry.delete(0, "end")
        self.tov_tree.selection_remove(self.tov_tree.selection())

    def _set_readonly(self, entry: ttk.Entry, value: str):
        entry.configure(state="normal")
        entry.delete(0, "end")
        entry.insert(0, value)
        entry.configure(state="readonly")

    def _parse_tov_inputs(self):
        name = self.tov_name_entry.get().strip()
        raw_price = self.tov_price_entry.get().strip().replace(",", ".")
        if not name:
            messagebox.showwarning("Ошибка ввода", "Укажите название товара.")
            return None
        try:
            price = float(raw_price)
            if price < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Ошибка ввода", "Цена должна быть неотрицательным числом.")
            return None
        return name, price

    def insert_tov(self):
        parsed = self._parse_tov_inputs()
        if not parsed:
            return
        name, price = parsed
        self.cursor.execute("INSERT INTO tovar (name, price) VALUES (?, ?);", (name, price))
        self.conn.commit()
        self.clear_tov_form()
        self.update_tables()

    def update_tov(self):
        tov_id_str = self.tov_id_entry.get().strip()
        if not tov_id_str:
            messagebox.showwarning("Внимание", "Выберите товар в таблице для изменения.")
            return
        parsed = self._parse_tov_inputs()
        if not parsed:
            return
        name, price = parsed
        self.cursor.execute(
            "UPDATE tovar SET name = ?, price = ? WHERE id = ?;",
            (name, price, int(tov_id_str)),
        )
        self.conn.commit()
        self.update_tables()

    def delete_tov(self):
        tov_id_str = self.tov_id_entry.get().strip()
        if not tov_id_str:
            messagebox.showwarning("Внимание", "Выберите товар в таблице для удаления.")
            return
        if not messagebox.askyesno("Подтверждение", "Удалить выбранный товар?"):
            return
        self.cursor.execute("DELETE FROM tovar WHERE id = ?;", (int(tov_id_str),))
        self.conn.commit()
        self.clear_tov_form()
        self.update_tables()

    def animate_cat(self):
        frames = ["=^.^=", "=o.o=", "=^w^=", "(=^･ω･^=)"]
        for idx, frame in enumerate(frames):
            self.after(idx * 140, lambda f=frame: self.cat_btn.configure(text=f))
        self.after(len(frames) * 140, lambda: self.cat_btn.configure(text="=^.^="))

    def _build_buy_tab(self):
        top = ttk.Frame(self.tab_buy, padding=10)
        top.pack(fill="x")

        ttk.Label(top, text="Товар:").pack(side="left")
        self.buy_tov_combo = ttk.Combobox(top, state="readonly", width=32)
        self.buy_tov_combo.pack(side="left", padx=(6, 14))

        ttk.Label(top, text="Количество:").pack(side="left")
        self.buy_qty_entry = ttk.Entry(top, width=10)
        self.buy_qty_entry.insert(0, "1")
        self.buy_qty_entry.pack(side="left", padx=(6, 14))

        ttk.Button(top, text="Купить", command=self.buy_tov).pack(side="left")

        self.wrench_btn = ttk.Button(top, text="🔧", width=4, command=self.animate_wrench)
        self.wrench_btn.pack(side="right")

        bottom = ttk.Frame(self.tab_buy, padding=(10, 0, 10, 10))
        bottom.pack(fill="both", expand=True)

        cols = ("id", "name", "qty", "total", "date")
        self.buy_tree = ttk.Treeview(bottom, columns=cols, show="headings", height=12)
        self.buy_tree.heading("id", text="ID")
        self.buy_tree.heading("name", text="Товар")
        self.buy_tree.heading("qty", text="Кол-во")
        self.buy_tree.heading("total", text="Сумма")
        self.buy_tree.heading("date", text="Дата")

        self.buy_tree.column("id", width=55, anchor="center")
        self.buy_tree.column("name", width=300)
        self.buy_tree.column("qty", width=90, anchor="e")
        self.buy_tree.column("total", width=130, anchor="e")
        self.buy_tree.column("date", width=180, anchor="center")

        self.buy_tree.pack(fill="both", expand=True)

    def buy_tov(self):
        label = self.buy_tov_combo.get().strip()
        if not label or label not in self.tovar_map:
            messagebox.showwarning("Внимание", "Выберите товар из списка.")
            return
        try:
            qty = int(self.buy_qty_entry.get().strip())
            if qty <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Ошибка ввода", "Количество должно быть целым числом больше 0.")
            return

        tovar_id, price = self.tovar_map[label]
        total_price = round(price * qty, 2)
        self.cursor.execute(
            "INSERT INTO tovar_buy (tovar_id, quantity, total_price) VALUES (?, ?, ?);",
            (tovar_id, qty, total_price),
        )
        self.conn.commit()
        self.update_tables()

    def animate_wrench(self):
        icons = ["🔧", "🛠️", "⚙️", "🔧"]
        for idx, icon in enumerate(icons):
            self.after(idx * 130, lambda ic=icon: self.wrench_btn.configure(text=ic))

    def _build_sell_tab(self):
        top = ttk.Frame(self.tab_sell, padding=10)
        top.pack(fill="x")

        ttk.Label(top, text="Товар:").pack(side="left")
        self.sell_tov_combo = ttk.Combobox(top, state="readonly", width=32)
        self.sell_tov_combo.pack(side="left", padx=(6, 14))

        ttk.Label(top, text="Количество:").pack(side="left")
        self.sell_qty_entry = ttk.Entry(top, width=10)
        self.sell_qty_entry.insert(0, "1")
        self.sell_qty_entry.pack(side="left", padx=(6, 14))

        ttk.Button(top, text="Продать", command=self.sell_tov).pack(side="left")

        bottom = ttk.Frame(self.tab_sell, padding=(10, 0, 10, 10))
        bottom.pack(fill="both", expand=True)

        cols = ("id", "name", "qty", "total", "date")
        self.sell_tree = ttk.Treeview(bottom, columns=cols, show="headings", height=12)
        self.sell_tree.heading("id", text="ID")
        self.sell_tree.heading("name", text="Товар")
        self.sell_tree.heading("qty", text="Кол-во")
        self.sell_tree.heading("total", text="Сумма")
        self.sell_tree.heading("date", text="Дата")

        self.sell_tree.column("id", width=55, anchor="center")
        self.sell_tree.column("name", width=300)
        self.sell_tree.column("qty", width=90, anchor="e")
        self.sell_tree.column("total", width=130, anchor="e")
        self.sell_tree.column("date", width=180, anchor="center")

        self.sell_tree.pack(fill="both", expand=True)

    def sell_tov(self):
        label = self.sell_tov_combo.get().strip()
        if not label or label not in self.tovar_map:
            messagebox.showwarning("Внимание", "Выберите товар из списка.")
            return
        try:
            qty = int(self.sell_qty_entry.get().strip())
            if qty <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Ошибка ввода", "Количество должно быть целым числом больше 0.")
            return

        tovar_id, price = self.tovar_map[label]
        total_price = round(price * qty, 2)
        self.cursor.execute(
            "INSERT INTO tovar_sell (tovar_id, quantity, total_price) VALUES (?, ?, ?);",
            (tovar_id, qty, total_price),
        )
        self.conn.commit()
        self.update_tables()

    def sort_by_column(self, tree: ttk.Treeview, col: str, is_numeric: bool):
        key_id = (id(tree), col)
        reverse = self.sort_reverse.get(key_id, False)

        rows = [(tree.set(item_id, col), item_id) for item_id in tree.get_children("")]
        if is_numeric:
            rows.sort(key=lambda pair: float(pair[0]) if pair[0] else 0.0, reverse=reverse)
        else:
            rows.sort(key=lambda pair: pair[0].lower(), reverse=reverse)

        for index, (_, item_id) in enumerate(rows):
            tree.move(item_id, "", index)

        self.sort_reverse[key_id] = not reverse

    def update_tables(self):
        self.tov_tree.delete(*self.tov_tree.get_children())
        self.cursor.execute("SELECT id, name, price FROM tovar ORDER BY id;")
        tov_rows = self.cursor.fetchall()

        self.tovar_map.clear()
        combo_values = []
        for tov_id, name, price in tov_rows:
            self.tov_tree.insert("", "end", values=(tov_id, name, price))
            label = f"{tov_id}: {name} ({price})"
            self.tovar_map[label] = (tov_id, float(price))
            combo_values.append(label)

        self.buy_tov_combo["values"] = combo_values
        self.sell_tov_combo["values"] = combo_values
        if combo_values and not self.buy_tov_combo.get():
            self.buy_tov_combo.current(0)
        if combo_values and not self.sell_tov_combo.get():
            self.sell_tov_combo.current(0)

        self.buy_tree.delete(*self.buy_tree.get_children())
        self.cursor.execute(
            """
            SELECT b.id, t.name, b.quantity, b.total_price, b.created_at
            FROM tovar_buy b
            JOIN tovar t ON t.id = b.tovar_id
            ORDER BY b.id DESC;
            """
        )
        for row in self.cursor.fetchall():
            self.buy_tree.insert("", "end", values=row)

        self.sell_tree.delete(*self.sell_tree.get_children())
        self.cursor.execute(
            """
            SELECT s.id, t.name, s.quantity, s.total_price, s.created_at
            FROM tovar_sell s
            JOIN tovar t ON t.id = s.tovar_id
            ORDER BY s.id DESC;
            """
        )
        for row in self.cursor.fetchall():
            self.sell_tree.insert("", "end", values=row)


if __name__ == "__main__":
    connection = init_db(DB_NAME)
    try:
        app = MagazinApp(connection)
        app.mainloop()
    finally:
        connection.close()