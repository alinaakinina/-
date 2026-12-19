# -*- coding: utf-8 -*-
"""Цветовые схемы приложения + переключение темы."""

import tkinter as tk
from tkinter import ttk


THEMES = {
    "Зелёная (по умолчанию)": {
        "BG": "#f1f8e9", "HEADER": "#1b5e20", "HEADER_TEXT": "#ffffff",
        "SUBTITLE": "#c8e6c9", "CLIENT": "#00695c", "AGENT": "#2e7d32",
        "MANAGER": "#33691e", "DANGER": "#c62828", "ACCENT": "#f9a825",
        "TEXT": "#1b1b1b", "CARD_BG": "#ffffff", "SUCCESS": "#2e7d32",
        "TREE_BG": "#ffffff", "TREE_FG": "#1b1b1b",
        "TREE_SEL": "#a5d6a7", "TREE_HEAD": "#c8e6c9",
        "GRID": "#d0d0d0",
    },
    "Синяя корпоративная": {
        "BG": "#eceff1", "HEADER": "#1a237e", "HEADER_TEXT": "#ffffff",
        "SUBTITLE": "#cfd8dc", "CLIENT": "#00897b", "AGENT": "#2e7d32",
        "MANAGER": "#ef6c00", "DANGER": "#c62828", "ACCENT": "#1976d2",
        "TEXT": "#212121", "CARD_BG": "#ffffff", "SUCCESS": "#2e7d32",
        "TREE_BG": "#ffffff", "TREE_FG": "#212121",
        "TREE_SEL": "#90caf9", "TREE_HEAD": "#cfd8dc",
        "GRID": "#b0bec5",
    },
    "Фиолетово-бирюзовая": {
        "BG": "#f5f7fa", "HEADER": "#4a148c", "HEADER_TEXT": "#ffffff",
        "SUBTITLE": "#e1bee7", "CLIENT": "#00acc1", "AGENT": "#7b1fa2",
        "MANAGER": "#d81b60", "DANGER": "#e53935", "ACCENT": "#039be5",
        "TEXT": "#212121", "CARD_BG": "#ffffff", "SUCCESS": "#43a047",
        "TREE_BG": "#ffffff", "TREE_FG": "#212121",
        "TREE_SEL": "#ce93d8", "TREE_HEAD": "#e1bee7",
        "GRID": "#d1c4e9",
    },
    "Тёмная": {
        "BG": "#2b2b2b", "HEADER": "#1e1e2e", "HEADER_TEXT": "#ffffff",
        "SUBTITLE": "#b0bec5", "CLIENT": "#4fc3f7", "AGENT": "#aed581",
        "MANAGER": "#ffb74d", "DANGER": "#ef5350", "ACCENT": "#81d4fa",
        "TEXT": "#ffffff", "CARD_BG": "#3a3a3a", "SUCCESS": "#aed581",
        "TREE_BG": "#3a3a3a", "TREE_FG": "#ffffff",
        "TREE_SEL": "#546e7a", "TREE_HEAD": "#4a4a4a",
        "GRID": "#555555",
    },
    "Классическая светлая": {
        "BG": "#f0f0f0", "HEADER": "#2c3e50", "HEADER_TEXT": "#ffffff",
        "SUBTITLE": "#bdc3c7", "CLIENT": "#3498db", "AGENT": "#27ae60",
        "MANAGER": "#e67e22", "DANGER": "#e74c3c", "ACCENT": "#f39c12",
        "TEXT": "#212121", "CARD_BG": "#ffffff", "SUCCESS": "#27ae60",
        "TREE_BG": "#ffffff", "TREE_FG": "#212121",
        "TREE_SEL": "#bdc3c7", "TREE_HEAD": "#d5d8dc",
        "GRID": "#cccccc",
    },
}

AVAILABLE_THEMES = list(THEMES.keys())
CURRENT_THEME = "Зелёная (по умолчанию)"

BG          = THEMES[CURRENT_THEME]["BG"]
HEADER      = THEMES[CURRENT_THEME]["HEADER"]
HEADER_TEXT = THEMES[CURRENT_THEME]["HEADER_TEXT"]
SUBTITLE    = THEMES[CURRENT_THEME]["SUBTITLE"]
CLIENT      = THEMES[CURRENT_THEME]["CLIENT"]
AGENT       = THEMES[CURRENT_THEME]["AGENT"]
MANAGER     = THEMES[CURRENT_THEME]["MANAGER"]
DANGER      = THEMES[CURRENT_THEME]["DANGER"]
ACCENT      = THEMES[CURRENT_THEME]["ACCENT"]
TEXT        = THEMES[CURRENT_THEME]["TEXT"]
CARD_BG     = THEMES[CURRENT_THEME]["CARD_BG"]
SUCCESS     = THEMES[CURRENT_THEME]["SUCCESS"]

TREE_BG     = THEMES[CURRENT_THEME]["TREE_BG"]
TREE_FG     = THEMES[CURRENT_THEME]["TREE_FG"]
TREE_SEL    = THEMES[CURRENT_THEME]["TREE_SEL"]
TREE_HEAD   = THEMES[CURRENT_THEME]["TREE_HEAD"]
GRID        = THEMES[CURRENT_THEME]["GRID"]


def apply_theme(name):
    global CURRENT_THEME
    global BG, HEADER, HEADER_TEXT, SUBTITLE
    global CLIENT, AGENT, MANAGER, DANGER, ACCENT
    global TEXT, CARD_BG, SUCCESS
    global TREE_BG, TREE_FG, TREE_SEL, TREE_HEAD, GRID

    if name not in THEMES:
        return False
    p = THEMES[name]
    BG = p["BG"]; HEADER = p["HEADER"]; HEADER_TEXT = p["HEADER_TEXT"]
    SUBTITLE = p["SUBTITLE"]; CLIENT = p["CLIENT"]; AGENT = p["AGENT"]
    MANAGER = p["MANAGER"]; DANGER = p["DANGER"]; ACCENT = p["ACCENT"]
    TEXT = p["TEXT"]; CARD_BG = p["CARD_BG"]; SUCCESS = p["SUCCESS"]
    TREE_BG = p["TREE_BG"]; TREE_FG = p["TREE_FG"]
    TREE_SEL = p["TREE_SEL"]; TREE_HEAD = p["TREE_HEAD"]; GRID = p["GRID"]
    CURRENT_THEME = name
    return True


def apply_ttk_styles(root):
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    # --- Notebook ---
    style.configure("TNotebook", background=BG, borderwidth=0)
    style.configure("TNotebook.Tab",
                    background=CARD_BG, foreground=TEXT,
                    padding=(14, 7), font=("Arial", 10))
    style.map("TNotebook.Tab",
              background=[("selected", HEADER), ("active", TREE_SEL)],
              foreground=[("selected", HEADER_TEXT), ("active", TEXT)])

    # --- Treeview ---
    # НЕ переопределяем layout — иначе пропадают рамки и скролл
    style.configure("Treeview",
                    background=TREE_BG, foreground=TREE_FG,
                    fieldbackground=TREE_BG,
                    rowheight=28,
                    font=("Arial", 10),
                    borderwidth=1, relief="solid",
                    bordercolor=GRID)
    style.map("Treeview",
              background=[("selected", TREE_SEL)],
              foreground=[("selected", TREE_FG)])

    style.configure("Treeview.Heading",
                    background=TREE_HEAD, foreground=TEXT,
                    font=("Arial", 10, "bold"),
                    relief="flat", borderwidth=1)
    style.map("Treeview.Heading",
              background=[("active", TREE_SEL)])

    # --- Combobox ---
    style.configure("TCombobox",
                    fieldbackground=CARD_BG, background=CARD_BG,
                    foreground=TEXT, arrowcolor=TEXT,
                    bordercolor=GRID, padding=3)
    style.map("TCombobox",
              fieldbackground=[("readonly", CARD_BG), ("disabled", BG)],
              foreground=[("readonly", TEXT), ("disabled", "#888888")],
              background=[("readonly", CARD_BG), ("active", TREE_SEL)],
              arrowcolor=[("readonly", TEXT), ("active", HEADER_TEXT)])

    root.option_add('*TCombobox*Listbox.background', CARD_BG)
    root.option_add('*TCombobox*Listbox.foreground', TEXT)
    root.option_add('*TCombobox*Listbox.selectBackground', HEADER)
    root.option_add('*TCombobox*Listbox.selectForeground', HEADER_TEXT)
    root.option_add('*TCombobox*Listbox.font', ("Arial", 10))

    # --- Entry ---
    style.configure("TEntry",
                    fieldbackground=CARD_BG, foreground=TEXT,
                    insertcolor=TEXT, bordercolor=GRID, padding=3)
    style.map("TEntry",
              fieldbackground=[("readonly", CARD_BG), ("disabled", BG)],
              foreground=[("readonly", TEXT), ("disabled", "#888888")],
              bordercolor=[("focus", HEADER)])

    # --- Frame ---
    style.configure("TFrame", background=BG)
    style.configure("TLabelframe", background=BG, foreground=TEXT)
    style.configure("TLabelframe.Label", background=BG, foreground=TEXT)

    # --- Scrollbar ---
    style.configure("Vertical.TScrollbar",
                    background=CARD_BG, troughcolor=BG,
                    arrowcolor=TEXT, bordercolor=BG)
    style.map("Vertical.TScrollbar",
              background=[("active", TREE_SEL), ("pressed", HEADER)])

    try:
        root.update_idletasks()
    except tk.TclError:
        pass