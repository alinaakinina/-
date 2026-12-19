# -*- coding: utf-8 -*-
"""Окно страхового агента (встроено в главное окно)."""

import tkinter as tk
from tkinter import ttk, messagebox

import theme
from calculator import Calculator
from data_validator import validate_client_manual
from table_tools import SortBar  # <-- ИЗМЕНЕНО: используем SortBar

class AgentView(tk.Frame):
    def __init__(self, parent, app, dm, agent):
        super().__init__(parent, bg=theme.BG)
        self.app = app
        self.dm = dm
        self.agent = agent
        self._build_all()

    def _build_all(self):
        self._build_header()
        self._build_tabs()
        self._build_my_contracts()
        self._build_salary()
        self._build_new_client()
        self._refresh_my_contracts()
        self._refresh_salary()

    def rebuild(self):
        for w in self.winfo_children():
            w.destroy()
        self.configure(bg=theme.BG)
        self._build_all()

    def _build_header(self):
        h = tk.Frame(self, bg=theme.AGENT, height=80)
        h.pack(fill="x")

        tk.Label(h, text=f"🧑‍💼 {self.agent.full_name}",
                 bg=theme.AGENT, fg="white",
                 font=("Arial", 14, "bold")).pack(
            anchor="w", padx=15, pady=(10, 0))

        b = self.dm.get_branch(self.agent.branch_id)
        tk.Label(h, text=f"Филиал: {b.name if b else '—'}",
                 bg=theme.AGENT, fg="white",
                 font=("Arial", 10)).pack(anchor="w", padx=15)

    def _build_tabs(self):
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_mine = tk.Frame(self.nb, bg=theme.BG)
        self.tab_salary = tk.Frame(self.nb, bg=theme.BG)
        self.tab_new = tk.Frame(self.nb, bg=theme.BG)

        self.nb.add(self.tab_mine, text="📄 Мои договоры")
        self.nb.add(self.tab_salary, text="💰 Моя зарплата")
        self.nb.add(self.tab_new, text="➕ Новый клиент")

    def _build_my_contracts(self):
        top = tk.Frame(self.tab_mine, bg=theme.BG)
        top.pack(fill="x", padx=5, pady=5)
        
        # Панель сортировки
        sort_frame = tk.Frame(self.tab_mine, bg=theme.BG)
        sort_frame.pack(fill="x", padx=5, pady=(0, 5))

        frame = tk.Frame(self.tab_mine, bg=theme.BG)
        frame.pack(fill="both", expand=True, padx=5, pady=5)

        cols = ("id", "date", "client", "type", "sum", "payment", "commission")
        headers = ["№", "Дата", "Клиент", "Вид", "Сумма", "Платёж", "Комиссия"]
        widths = [50, 90, 200, 200, 100, 100, 100]

        scroll = ttk.Scrollbar(frame, orient="vertical")
        scroll.pack(side="right", fill="y")

        self.tree = ttk.Treeview(frame, columns=cols, show="headings",
                                 yscrollcommand=scroll.set)
        for c, h, w in zip(cols, headers, widths):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=w, anchor="center")
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.tree.yview)

        # ИЗМЕНЕНО: Вместо make_sortable используем SortBar
        SortBar(sort_frame, self.tree, {
            "id": "№",
            "date": "Дата",
            "client": "Клиент",
            "type": "Вид",
            "sum": "Сумма",
            "payment": "Платёж",
            "commission": "Комиссия"
        }, numeric_columns={"id", "sum", "payment", "commission"}, bg=theme.BG)

    def _refresh_my_contracts(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        rows = []
        for c in self.dm.get_contracts():
            if c.agent_id != self.agent.id:
                continue
            cl = self.dm.get_client(c.client_id)
            t = self.dm.get_type(c.insurance_type_id)
            rows.append((
                c.id, c.date, cl.full_name if cl else "—",
                t.name if t else "—", f"{c.sum_insured:,.0f}",
                f"{c.payment:,.2f}", f"{c.commission:,.2f}"
            ))
        rows.sort(key=lambda r: r[1], reverse=True)  # новые сверху
        for r in rows:
            self.tree.insert("", "end", values=r, tags=("row",))

    def _build_salary(self):
        container = tk.Frame(self.tab_salary, bg=theme.BG)
        container.pack(fill="both", expand=True)

        f = tk.Frame(container, bg=theme.CARD_BG, padx=30, pady=30)
        f.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.85, relheight=0.85)

        tk.Label(f, text="РАСЧЁТ ЗАРАБОТНОЙ ПЛАТЫ",
                 bg=theme.CARD_BG, fg=theme.HEADER,
                 font=("Arial", 16, "bold")).pack(pady=(0, 15))

        self.lbl_salary = tk.Label(f, text="", bg=theme.CARD_BG,
                                    font=("Arial", 16, "bold"), fg=theme.SUCCESS, justify="left")
        self.lbl_salary.pack(pady=10)

        tk.Label(f, text="Детализация по договорам:", bg=theme.CARD_BG, 
                 fg=theme.TEXT, font=("Arial", 12, "bold"), anchor="w").pack(fill="x", pady=(20, 5))

        text_frame = tk.Frame(f, bg=theme.CARD_BG)
        text_frame.pack(fill="both", expand=True)

        scroll = ttk.Scrollbar(text_frame, orient="vertical")
        scroll.pack(side="right", fill="y")

        self.txt_details = tk.Text(text_frame, bg=theme.CARD_BG, fg=theme.TEXT,
                                    font=("Arial", 11), wrap="word", 
                                    relief="flat", highlightthickness=0,
                                    yscrollcommand=scroll.set)
        self.txt_details.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.txt_details.yview)

        self.txt_details.tag_configure("bullet", foreground=theme.ACCENT)
        self.txt_details.tag_configure("contract", font=("Arial", 11, "bold"))
        self.txt_details.tag_configure("commission", foreground=theme.SUCCESS, font=("Arial", 11, "bold"))
        
        self.txt_details.config(state="disabled")

    def _refresh_salary(self):
        total = Calculator.agent_salary(self.agent.id, self.dm.get_contracts())
        total_words = Calculator.sum_to_words(total)

        self.lbl_salary.config(
            text=(f"Итого к выплате:\n"
                  f"{Calculator.format_money(total)} руб.\n"
                  f"{total_words}")
        )

        self.txt_details.config(state="normal")
        self.txt_details.delete("1.0", tk.END)

        agent_contracts = [c for c in self.dm.get_contracts()
                           if c.agent_id == self.agent.id]
        agent_contracts.sort(key=lambda c: c.date, reverse=True)

        has_contracts = False
        for c in agent_contracts:
            has_contracts = True
            t = self.dm.get_type(c.insurance_type_id)
            t_name = t.name if t else "—"
            self.txt_details.insert(tk.END, "  • ", "bullet")
            self.txt_details.insert(tk.END, f"Договор №{c.id}", "contract")
            self.txt_details.insert(tk.END, f" ({c.date}): {t_name} — комиссия ")
            self.txt_details.insert(tk.END, f"{Calculator.format_money(c.commission)} руб.", "commission")
            self.txt_details.insert(tk.END, "\n")

        if not has_contracts:
            self.txt_details.insert(tk.END, "  (нет договоров)", "bullet")

        self.txt_details.config(state="disabled")
        self.txt_details.yview_moveto(0)

    def _build_new_client(self):
        container = tk.Frame(self.tab_new, bg=theme.BG)
        container.pack(fill="both", expand=True)

        f = tk.Frame(container, bg=theme.CARD_BG, padx=40, pady=40)
        f.place(relx=0.5, rely=0.5, anchor="center")
        f.columnconfigure(1, weight=1)

        tk.Label(f, text="РЕГИСТРАЦИЯ НОВОГО КЛИЕНТА",
                 bg=theme.CARD_BG, fg=theme.HEADER,
                 font=("Arial", 16, "bold")).grid(row=0, column=0, columnspan=2, pady=15)

        labels = ["Фамилия:", "Имя:", "Отчество:", "Адрес:", "Телефон:"]
        self.entries = {}

        for i, lab in enumerate(labels, start=1):
            tk.Label(f, text=lab, bg=theme.CARD_BG, fg=theme.TEXT, font=("Arial", 11)).grid(
                row=i, column=0, sticky="w", pady=8, padx=(0, 15))
            e = ttk.Entry(f, width=35)
            e.grid(row=i, column=1, pady=8, sticky="ew")
            self.entries[lab] = e

        tk.Button(f, text="💾 Сохранить", bg=theme.SUCCESS, fg="white",
                  font=("Arial", 11), width=20, height=1, relief="flat", cursor="hand2",
                  command=self._save_client).grid(row=6, column=0, columnspan=2, pady=20)

    def _save_client(self):
        last_name = self.entries["Фамилия:"].get().strip()
        first_name = self.entries["Имя:"].get().strip()
        patronymic = self.entries["Отчество:"].get().strip()
        address = self.entries["Адрес:"].get().strip()
        phone = self.entries["Телефон:"].get().strip()

        result = validate_client_manual(last_name, first_name, patronymic, address, phone)

        if not result.is_valid():
            messagebox.showerror("Ошибка", "\n".join(result.errors), parent=self)
            return

        if result.warnings:
            messagebox.showwarning("Предупреждение", "\n".join(result.warnings), parent=self)

        cid = self.dm.add_client(last_name, first_name, patronymic, address, phone)
        messagebox.showinfo("Успех", f"Клиент добавлен (ID {cid})", parent=self)
        for e in self.entries.values(): e.delete(0, tk.END)