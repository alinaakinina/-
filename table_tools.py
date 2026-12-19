# -*- coding: utf-8 -*-
"""Панель сортировки над Treeview."""

import tkinter as tk
from tkinter import ttk


class SortBar(tk.Frame):
    """Панель «Сортировать по / ▲ ▼ / Сортировать» над таблицей."""

    def __init__(self, parent, tree, columns, numeric_columns=None, bg=None):
        super().__init__(parent, bg=bg or "#f0f0f0")
        self.tree = tree
        self.columns = columns
        self.numeric_columns = numeric_columns or set()

        self.var_field = tk.StringVar(value=list(columns.values())[0])
        self.var_reverse = tk.BooleanVar(value=False)

        self._build(bg or "#f0f0f0")

    def _build(self, bg):
        tk.Label(self, text="Сортировать по:", bg=bg,
                 font=("Arial", 10)).pack(side="left", padx=(0, 5))
        self.cb = ttk.Combobox(self, textvariable=self.var_field,
                               state="readonly", width=22,
                               values=list(self.columns.values()))
        self.cb.pack(side="left", padx=(0, 10))

        tk.Radiobutton(self, text="▲ Возр.", variable=self.var_reverse,
                       value=False, bg=bg,
                       font=("Arial", 9)).pack(side="left")
        tk.Radiobutton(self, text="▼ Убыв.", variable=self.var_reverse,
                       value=True, bg=bg,
                       font=("Arial", 9)).pack(side="left", padx=(0, 10))

        tk.Button(self, text="🔀 Сортировать",
                  bg="#2e7d32", fg="white",
                  font=("Arial", 10), relief="flat", cursor="hand2",
                  command=self.apply).pack(side="left")

    def apply(self):
        title = self.var_field.get()
        col = None
        for cid, ctitle in self.columns.items():
            if ctitle == title:
                col = cid
                break
        if col is None:
            return

        reverse = self.var_reverse.get()

        saved = []
        for item in self.tree.get_children(""):
            values = self.tree.item(item, "values")
            tags = self.tree.item(item, "tags")
            saved.append((self.tree.set(item, col), values, tags))

        def key(entry):
            value = entry[0]
            if col in self.numeric_columns:
                try:
                    clean = str(value).replace(" ", "").replace(",", ".")
                    return float(clean) if clean else 0.0
                except (ValueError, TypeError):
                    return 0.0
            return str(value).lower()

        saved.sort(key=key, reverse=reverse)

        for item in self.tree.get_children(""):
            self.tree.delete(item)
        for _, values, tags in saved:
            self.tree.insert("", "end", values=values, tags=tags)