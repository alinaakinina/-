# -*- coding: utf-8 -*-
"""Модуль для привязки горячих клавиш и буфера обмена."""

import tkinter as tk


def bind_clipboard_shortcuts(root):
    """
    Привязывает Ctrl+C, Ctrl+V, Ctrl+X, Ctrl+A к стандартным действиям.
    Работает для всех виджетов внутри переданного окна (root).
    """
    # Копировать
    root.bind_all("<Control-c>", lambda e: _event_generate(e, "<<Copy>>"))
    root.bind_all("<Control-C>", lambda e: _event_generate(e, "<<Copy>>"))
    # Вставить
    root.bind_all("<Control-v>", lambda e: _event_generate(e, "<<Paste>>"))
    root.bind_all("<Control-V>", lambda e: _event_generate(e, "<<Paste>>"))
    # Вырезать
    root.bind_all("<Control-x>", lambda e: _event_generate(e, "<<Cut>>"))
    root.bind_all("<Control-X>", lambda e: _event_generate(e, "<<Cut>>"))
    # Выделить всё
    root.bind_all("<Control-a>", lambda e: _select_all(e))
    root.bind_all("<Control-A>", lambda e: _select_all(e))


def _event_generate(event, virtual_event):
    """Генерирует виртуальное событие (Copy/Paste/Cut) для виджета."""
    widget = event.widget
    try:
        widget.event_generate(virtual_event)
        return "break"  # Останавливаем дальнейшую обработку события
    except Exception:
        pass


def _select_all(event):
    """Выделяет весь текст в поле ввода (Entry или Text)."""
    widget = event.widget
    try:
        # Для ttk.Entry и tk.Entry
        if isinstance(widget, (tk.Entry, tk.Text)):
            widget.tag_add("sel", "1.0", "end") if isinstance(widget, tk.Text) else widget.select_range(0, tk.END)
            return "break"
        # Для ttk.Entry
        widget.selection_range(0, tk.END)
        return "break"
    except Exception:
        pass