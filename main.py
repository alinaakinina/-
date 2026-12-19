# -*- coding: utf-8 -*-
"""Точка входа. Окно с навигацией."""

import tkinter as tk
from tkinter import ttk, messagebox

import theme
from data_manager import DataManager


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        
        # 1. МГНОВЕННО СКРЫВАЕМ ОКНО ПРИ ЗАПУСКЕ (чтобы убрать артефакты)
        self.withdraw()

        self.dm = DataManager()

        saved = self.dm.data.get("settings", {}).get(
            "theme", theme.CURRENT_THEME)
        theme.apply_theme(saved)
        theme.apply_ttk_styles(self)

        self.title("Система страховой компании")
        self.configure(bg=theme.BG)

        # История навигации
        self.history = []
        self.history_index = -1

        # Контейнер для контента
        self.content_frame = None

        self._build_ui()
        
        # Отрисовываем интерфейс в скрытом режиме
        self.navigate("login")

        # 2. ДЕЛАЕМ ПРОЗРАЧНЫМ И РАЗВОРАЧИВАЕМ
        self.attributes("-alpha", 0.0)
        self._maximize()
        
        # 3. ВОЗВРАЩАЕМ ОКНО (оно прозрачное, поэтому квадратов больше не будет)
        self.deiconify()
        
        # 4. ЗАПУСКАЕМ ПЛАВНОЕ ПРОЯВЛЕНИЕ
        self.after(50, lambda: self._fade_in(0.0))

    # ------------------------------------------------------------
    #                       МАКСИМИЗАЦИЯ И АНИМАЦИЯ
    # ------------------------------------------------------------
    def _maximize(self):
        try:
            self.state("zoomed")
        except Exception:
            try:
                self.attributes("-zoomed", True)
            except Exception:
                sw = self.winfo_screenwidth()
                sh = self.winfo_screenheight()
                self.geometry(f"{sw}x{sh}+0+0")

    def _fade_in(self, alpha):
        alpha += 0.05  # Шаг 0.05 вместо 0.1 для максимальной плавности
        if alpha >= 1.0:
            self.attributes("-alpha", 1.0)
        else:
            self.attributes("-alpha", alpha)
            self.after(10, lambda: self._fade_in(alpha)) # Каждые 10 мс (100 FPS)

    # ------------------------------------------------------------
    #                       НАВИГАЦИЯ
    # ------------------------------------------------------------
    def _build_ui(self):
        """Создает верхнюю панель и контейнер для контента."""
        nav = tk.Frame(self, bg=theme.HEADER, height=50)
        nav.pack(fill="x", side="top")
        nav.pack_propagate(False)

        self.btn_back = tk.Button(nav, text="← Назад", command=self.go_back,
                                  bg=theme.HEADER, fg="white", relief="flat",
                                  state="disabled", cursor="hand2")
        self.btn_back.pack(side="left", padx=10, pady=10)

        self.btn_forward = tk.Button(nav, text="Вперед →", command=self.go_forward,
                                     bg=theme.HEADER, fg="white", relief="flat",
                                     state="disabled", cursor="hand2")
        self.btn_forward.pack(side="left", padx=5, pady=10)

        self.lbl_title = tk.Label(nav, text="Главная", bg=theme.HEADER, fg="white",
                                  font=("Arial", 12, "bold"))
        self.lbl_title.pack(side="left", padx=20)

        def handle_logout():
            if getattr(self, 'lbl_title', None) and self.lbl_title.cget("text") == "Вход в систему":
                self.destroy()
            else:
                self.navigate("login")

        tk.Button(nav, text="Выйти", command=handle_logout,
                  bg=theme.DANGER, fg="white", relief="flat",
                  cursor="hand2").pack(side="right", padx=10, pady=10)

        self.content_frame = tk.Frame(self, bg=theme.BG)
        self.content_frame.pack(fill="both", expand=True)

    def navigate(self, page_name, data=None, add_to_history=True):
        """Переключает страницу."""
        for w in self.content_frame.winfo_children():
            w.destroy()

        if page_name == "login":
            self.lbl_title.config(text="Вход в систему")
            self._draw_login_page()
        elif page_name == "client":
            self.lbl_title.config(text="Кабинет клиента")
            self._draw_client_page(data)
        elif page_name == "agent":
            self.lbl_title.config(text="Кабинет агента")
            self._draw_agent_page(data)
        elif page_name == "manager":
            self.lbl_title.config(text="Кабинет руководителя")
            self._draw_manager_page(data)
        elif page_name == "admin":
            self.lbl_title.config(text="Кабинет администратора")
            self._draw_admin_page()

        if add_to_history:
            if self.history_index < len(self.history) - 1:
                self.history = self.history[:self.history_index + 1]
            self.history.append((page_name, data))
            self.history_index += 1

        self._update_nav_buttons()

    def go_back(self):
        if self.history_index > 0:
            self.history_index -= 1
            page, data = self.history[self.history_index]
            self.navigate(page, data, add_to_history=False)

    def go_forward(self):
        if self.history_index < len(self.history) - 1:
            self.history_index += 1
            page, data = self.history[self.history_index]
            self.navigate(page, data, add_to_history=False)

    def _update_nav_buttons(self):
        self.btn_back.config(state="normal" if self.history_index > 0 else "disabled")
        self.btn_forward.config(state="normal" if self.history_index < len(self.history) - 1 else "disabled")

    # ------------------------------------------------------------
    #                       СТРАНИЦЫ
    # ------------------------------------------------------------
    def _draw_login_page(self):
        self.configure(bg=theme.BG)
        header = tk.Frame(self.content_frame, bg=theme.HEADER, height=150)
        header.pack(fill="x")
        tk.Label(header, text="СИСТЕМА СТРАХОВОЙ КОМПАНИИ",
                 bg=theme.HEADER, fg=theme.HEADER_TEXT,
                 font=("Arial", 24, "bold")).pack(pady=(40, 10))
        tk.Label(header, text="Выберите роль для входа",
                 bg=theme.HEADER, fg=theme.SUBTITLE,
                 font=("Arial", 14)).pack()

        frame = tk.Frame(self.content_frame, bg=theme.BG)
        frame.pack(pady=50)

        roles = [
            ("👤  КЛИЕНТ", theme.CLIENT, self._login_client),
            ("🧑‍💼  СТРАХОВОЙ АГЕНТ", theme.AGENT, self._login_agent),
            ("🏢  РУКОВОДИТЕЛЬ ФИЛИАЛА", theme.MANAGER, self._login_manager),
            ("🛡️  АДМИНИСТРАТОР", "#37474f", self._login_admin),
        ]
        for text, color, cmd in roles:
            tk.Button(frame, text=text, bg=color, fg="white",
                      font=("Arial", 16, "bold"), width=40, height=2,
                      relief="flat", cursor="hand2", command=cmd).pack(pady=10)

        tk.Button(self.content_frame, text="⚙️ Настройки", bg="#90a4ae", fg="white",
                  font=("Arial", 12), width=25, command=self._open_settings).pack(pady=20)

    def _draw_client_page(self, client):
        from client_window import ClientView
        view = ClientView(self.content_frame, self, self.dm, client)
        view.pack(fill="both", expand=True)

    def _draw_agent_page(self, agent):
        from agent_window import AgentView
        view = AgentView(self.content_frame, self, self.dm, agent)
        view.pack(fill="both", expand=True)

    def _draw_manager_page(self, branch):
        from manager_window import ManagerView     # <-- ManagerView, а не ManagerWindow
        view = ManagerView(self.content_frame, self, self.dm, branch)
        view.pack(fill="both", expand=True)

    def _draw_admin_page(self):
        from admin_window import AdminView
        view = AdminView(self.content_frame, self, self.dm)
        view.pack(fill="both", expand=True)

    # ------------------------------------------------------------
    #                       ВХОД ПО РОЛЯМ
    # ------------------------------------------------------------
    def _choose_user(self, users, display_func, on_ok):
        # Добавляем сортировку по алфавиту
        users = sorted(users, key=display_func)

        win = tk.Toplevel(self)
        win.title("Выбор пользователя")
        win.geometry("460x210")
        win.configure(bg=theme.BG)
        win.grab_set()

        tk.Label(win, text="Выберите учётную запись:",
                 bg=theme.BG, fg=theme.TEXT,
                 font=("Arial", 12)).pack(pady=15)
        var = tk.StringVar()
        
        # Теперь combo получит уже отсортированные значения
        combo = ttk.Combobox(win, textvariable=var, state="readonly",
                             width=50, values=[display_func(u) for u in users])
        combo.pack(pady=5)
        if users:
            combo.current(0)

        def ok():
            if not var.get():
                return
            idx = combo.current()
            win.destroy()
            on_ok(users[idx])

        btn = tk.Frame(win, bg=theme.BG)
        btn.pack(pady=20)
        tk.Button(btn, text="Войти", bg=theme.SUCCESS, fg="white",
                  width=14, command=ok).pack(side="left", padx=5)
        tk.Button(btn, text="Назад", bg="#90a4ae", fg="white",
                  width=14, command=win.destroy).pack(side="left", padx=5)

    def _login_client(self):
        users = self.dm.get_clients()
        if not users:
            return messagebox.showerror("Ошибка", "Нет клиентов")
        self._choose_user(users, lambda c: c.full_name,
                          lambda c: self.navigate("client", c))

    def _login_agent(self):
        users = self.dm.get_agents()
        if not users:
            return messagebox.showerror("Ошибка", "Нет агентов")
        self._choose_user(users, lambda a: a.full_name,
                          lambda a: self.navigate("agent", a))

    def _login_manager(self):
        users = self.dm.get_branches()
        if not users:
            return messagebox.showerror("Ошибка", "Нет филиалов")
        self._choose_user(users, lambda b: b.name,
                          lambda b: self.navigate("manager", b))

    def _login_admin(self):
        self.navigate("admin")

    def _open_settings(self):
        from settings_window import SettingsWindow
        SettingsWindow(self, self.dm, on_theme_change=self.apply_theme)

    # ------------------------------------------------------------
    #                       СМЕНА ТЕМЫ
    # ------------------------------------------------------------
    def apply_theme(self, name):
        if not theme.apply_theme(name):
            return

        theme.apply_ttk_styles(self)

        # Полная перерисовка всего главного окна
        for w in self.winfo_children():
            w.destroy()

        self.configure(bg=theme.BG)
        self._build_ui()

        if self.history:
            page, data = self.history[self.history_index]
            self.navigate(page, data, add_to_history=False)
        else:
            self.navigate("login", add_to_history=False)

        self.update_idletasks()
        self.update()


if __name__ == "__main__":
    app = MainWindow()
    app.mainloop()