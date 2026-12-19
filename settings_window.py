# -*- coding: utf-8 -*-
"""Окно настроек системы."""

import tkinter as tk
from tkinter import ttk, messagebox
from hotkeys import bind_clipboard_shortcuts

import theme


class SettingsWindow(tk.Toplevel):
    def __init__(self, master, dm, on_theme_change=None):
        super().__init__(master)
        bind_clipboard_shortcuts(self)
        self.app = master
        self.dm = dm
        self.on_theme_change = on_theme_change
        self.title("Настройки системы")
        self.configure(bg=theme.BG)
        self.resizable(False, False)
        self.grab_set()

        self.theme_var = tk.StringVar(
            value=self.dm.data.get("settings", {}).get(
                "theme", theme.CURRENT_THEME))

        w, h = 480, 250
        px = master.winfo_rootx() + (master.winfo_width() - w) // 2
        py = master.winfo_rooty() + (master.winfo_height() - h) // 2
        self.geometry(f"{w}x{h}+{px}+{py}")

        self._build()

    def _build(self):
        """Полностью перерисовывает окно настроек с актуальными цветами."""
        for w in self.winfo_children():
            w.destroy()
        self.configure(bg=theme.BG)

        h = tk.Frame(self, bg=theme.HEADER, height=60)
        h.pack(fill="x")
        tk.Label(h, text="НАСТРОЙКИ СИСТЕМЫ",
                 bg=theme.HEADER, fg=theme.HEADER_TEXT,
                 font=("Arial", 14, "bold")).pack(pady=15)

        f = tk.Frame(self, bg=theme.CARD_BG, padx=20, pady=20)
        f.pack(fill="both", expand=True, padx=15, pady=15)

        tk.Label(f, text="Тема оформления:",
                 bg=theme.CARD_BG, fg=theme.TEXT,
                 font=("Arial", 11)).grid(
            row=0, column=0, sticky="w", pady=10)

        self.cb_theme = ttk.Combobox(
            f, textvariable=self.theme_var, state="readonly", width=30,
            values=theme.AVAILABLE_THEMES)
        self.cb_theme.grid(row=0, column=1, sticky="w", pady=10)
        self.cb_theme.bind("<<ComboboxSelected>>", self._on_theme_selected)

        tk.Label(f, text="(тема меняется автоматически)",
                 bg=theme.CARD_BG, fg="#777",
                 font=("Arial", 9, "italic")).grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(0, 5))

        btn = tk.Frame(self, bg=theme.BG)
        btn.pack(pady=10)

        tk.Button(btn, text="💾 Сохранить", bg=theme.SUCCESS, fg="white",
                  width=15, relief="flat", cursor="hand2",
                  command=self._save).pack(side="left", padx=5)
        tk.Button(btn, text="Закрыть", bg="#90a4ae", fg="white",
                  width=15, relief="flat", cursor="hand2",
                  command=self.destroy).pack(side="left", padx=5)

    def _on_theme_selected(self, event=None):
        name = self.theme_var.get()

        # 1. Снимаем grab, чтобы главное окно смогло перерисоваться
        self.grab_release()

        # 2. Применяем тему (глобальные переменные)
        theme.apply_theme(name)

        # 3. Сохраняем в настройки
        self.dm.data.setdefault("settings", {})
        self.dm.data["settings"]["theme"] = name
        self.dm.save()

        # 4. Перерисовываем главное окно
        if self.on_theme_change:
            self.on_theme_change(name)

        # 5. Перерисовываем сами себя
        self._build()
        self.theme_var.set(name)
        self.cb_theme.set(name)

        # 6. Возвращаем grab
        self.grab_set()

    def _save(self):
        self.dm.data.setdefault("settings", {})
        self.dm.data["settings"]["theme"] = self.theme_var.get()
        self.dm.save()
        messagebox.showinfo("Настройки",
                            f"Тема сохранена: «{self.theme_var.get()}».",
                            parent=self)