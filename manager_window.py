# -*- coding: utf-8 -*-
"""Окно руководителя филиала (встроено в главное окно)."""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
from datetime import datetime
import theme
from calculator import Calculator
from hotkeys import bind_clipboard_shortcuts
from table_tools import SortBar  # <-- ИЗМЕНЕНО: используем SortBar
from data_io import (
    export_json, import_json,
    export_clients_csv, import_clients_csv,
    export_contracts_csv, export_report_txt
)

class ManagerView(tk.Frame):
    def __init__(self, parent, app, dm, branch):
        super().__init__(parent, bg=theme.BG)
        bind_clipboard_shortcuts(self)
        self.app = app
        self.dm = dm
        self.branch = branch
        self._build_all()

    def _build_all(self):
        self._build_header()
        self._build_tabs()
        self._build_contracts()
        self._build_salary()
        self._build_report()
        self._build_io()
        self._refresh_all()

    def rebuild(self):
        for w in self.winfo_children():
            w.destroy()
        self.configure(bg=theme.BG)
        self._build_all()

    def _build_header(self):
        h = tk.Frame(self, bg=theme.MANAGER, height=80)
        h.pack(fill="x")
        h.pack_propagate(False)

        tk.Label(h, text=f"🏢 {self.branch.name}",
                 bg=theme.MANAGER, fg="white",
                 font=("Arial", 14, "bold")).pack(
            anchor="w", padx=15, pady=(10, 0))

        tk.Label(h, text=f"Руководитель: {self.branch.manager_name}",
                 bg=theme.MANAGER, fg="white",
                 font=("Arial", 11)).pack(anchor="w", padx=15)

        tk.Label(h, text=f"Адрес: {self.branch.address} | Тел: {self.branch.phone}",
                 bg=theme.MANAGER, fg="white",
                 font=("Arial", 10)).pack(anchor="w", padx=15)

    def _build_tabs(self):
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_contracts = tk.Frame(self.nb, bg=theme.BG)
        self.tab_salary = tk.Frame(self.nb, bg=theme.BG)
        self.tab_report = tk.Frame(self.nb, bg=theme.BG)
        self.tab_io = tk.Frame(self.nb, bg=theme.BG)

        self.nb.add(self.tab_contracts, text="📄 Договоры филиала")
        self.nb.add(self.tab_salary, text="💰 Зарплата агентов")
        self.nb.add(self.tab_report, text="📊 Отчёты")
        self.nb.add(self.tab_io, text="💾 Импорт/Экспорт")

    # ---------------- Договоры ----------------
    def _build_contracts(self):
        top = tk.Frame(self.tab_contracts, bg=theme.BG)
        top.pack(fill="x", padx=5, pady=5)

        tk.Button(top, text="🔄 Обновить", bg=theme.AGENT, fg="white",
                  command=self._refresh_all).pack(side="left")
        tk.Button(top, text="📤 Экспорт в CSV", bg=theme.ACCENT, fg="white",
                  command=self._export_csv).pack(side="left", padx=5)

        sort_frame = tk.Frame(self.tab_contracts, bg=theme.BG)
        sort_frame.pack(fill="x", padx=5, pady=(0, 5))

        frame = tk.Frame(self.tab_contracts, bg=theme.BG,
                         highlightbackground=theme.TREE_SEL,
                         highlightthickness=1)
        frame.pack(fill="both", expand=True, padx=5, pady=5)

        cols = ("id", "date", "client", "agent", "type", "sum", "payment")
        headers = ["№", "Дата", "Клиент", "Агент", "Вид", "Сумма", "Платёж"]
        widths = [50, 90, 180, 180, 220, 100, 100]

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
            "agent": "Агент",
            "type": "Вид",
            "sum": "Сумма",
            "payment": "Платёж"
        }, numeric_columns={"id", "sum", "payment"}, bg=theme.BG)

    def _refresh_contracts(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        rows = []
        for c in self.dm.get_contracts():
            if c.branch_id != self.branch.id:
                continue
            cl = self.dm.get_client(c.client_id)
            a = self.dm.get_agent(c.agent_id)
            t = self.dm.get_type(c.insurance_type_id)
            rows.append((
                c.id, c.date,
                cl.full_name if cl else "—",
                a.full_name if a else "—",
                t.name if t else "—",
                f"{c.sum_insured:,.0f}", f"{c.payment:,.2f}"
            ))
        rows.sort(key=lambda r: r[1], reverse=True) # новые сверху
        for r in rows:
            self.tree.insert("", "end", values=r, tags=("row",))

    # ---------------- Зарплата ----------------
    def _build_salary(self):
        sort_frame = tk.Frame(self.tab_salary, bg=theme.BG)
        sort_frame.pack(fill="x", padx=5, pady=(5, 0))

        frame = tk.Frame(self.tab_salary, bg=theme.BG,
                         highlightbackground=theme.TREE_SEL,
                         highlightthickness=1)
        frame.pack(fill="both", expand=True, padx=5, pady=5)

        cols = ("agent", "contracts", "total_payment", "salary")
        headers = ["Агент", "Договоров", "Сумма платежей", "Зарплата"]
        widths = [300, 120, 180, 180]

        scroll = ttk.Scrollbar(frame, orient="vertical")
        scroll.pack(side="right", fill="y")

        self.tree_salary = ttk.Treeview(frame, columns=cols, show="headings",
                                        yscrollcommand=scroll.set)
        for c, h, w in zip(cols, headers, widths):
            self.tree_salary.heading(c, text=h)
            self.tree_salary.column(c, width=w, anchor="center")
        self.tree_salary.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.tree_salary.yview)

        # ИЗМЕНЕНО: Вместо make_sortable используем SortBar
        SortBar(sort_frame, self.tree_salary, {
            "agent": "Агент",
            "contracts": "Договоров",
            "total_payment": "Сумма платежей",
            "salary": "Зарплата"
        }, numeric_columns={"contracts", "total_payment", "salary"}, bg=theme.BG)

    def _refresh_salary(self):
        for row in self.tree_salary.get_children():
            self.tree_salary.delete(row)
        all_contracts = self.dm.get_contracts()
        agents = [a for a in self.dm.get_agents() if a.branch_id == self.branch.id]
        agents.sort(key=lambda a: (a.last_name.lower(), a.first_name.lower()))
        for a in agents:
            agent_contracts = [c for c in all_contracts if c.agent_id == a.id]
            total_pay = sum(c.payment for c in agent_contracts)
            salary = Calculator.agent_salary(a.id, all_contracts)
            self.tree_salary.insert("", "end", values=(
                a.full_name, len(agent_contracts),
                f"{total_pay:,.2f}", f"{salary:,.2f}"
            ), tags=("row",))

    # ---------------- Отчёт ----------------
    def _build_report(self):
        container = tk.Frame(self.tab_report, bg=theme.BG)
        container.pack(fill="both", expand=True)
        f = tk.Frame(container, bg=theme.CARD_BG, padx=40, pady=40)
        f.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(f, text="СВОДНЫЙ ОТЧЁТ ПО ФИЛИАЛУ",
                 bg=theme.CARD_BG, fg=theme.HEADER,
                 font=("Arial", 16, "bold")).pack(pady=15)
        self.lbl_report = tk.Label(f, text="", bg=theme.CARD_BG,
                                   font=("Arial", 12), fg=theme.TEXT,
                                   justify="left", anchor="w", wraplength=700)
        self.lbl_report.pack(pady=10, fill="x")

    def _refresh_report(self):
        contracts = [c for c in self.dm.get_contracts()
                     if c.branch_id == self.branch.id]
        total_payment = sum(c.payment for c in contracts)
        total_commission = sum(c.commission for c in contracts)
        agents_count = sum(1 for a in self.dm.get_agents()
                           if a.branch_id == self.branch.id)
        clients_count = len({c.client_id for c in contracts})
        text = (
            f"Филиал: {self.branch.name}\n"
            f"Адрес: {self.branch.address}\n"
            f"Телефон: {self.branch.phone}\n\n"
            f"Всего договоров: {len(contracts)}\n"
            f"Уникальных клиентов: {clients_count}\n"
            f"Агентов в филиале: {agents_count}\n\n"
            f"Суммарный страховой платёж:\n"
            f"{Calculator.format_money(total_payment)} руб.\n"
            f"{Calculator.sum_to_words(total_payment)}\n\n"
            f"Суммарная комиссия агентам:\n"
            f"{Calculator.format_money(total_commission)} руб.\n"
            f"{Calculator.sum_to_words(total_commission)}"
        )
        self.lbl_report.config(text=text)

    # ---------------- Импорт/Экспорт ----------------
    def _build_io(self):
        container = tk.Frame(self.tab_io, bg=theme.BG)
        container.pack(fill="both", expand=True)
        f = tk.Frame(container, bg=theme.CARD_BG, padx=40, pady=40)
        f.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(f, text="ИМПОРТ / ЭКСПОРТ ДАННЫХ",
                 bg=theme.CARD_BG, fg=theme.HEADER,
                 font=("Arial", 16, "bold")).pack(pady=15)

        tk.Label(f, text="Экспорт:", bg=theme.CARD_BG, fg=theme.TEXT,
                 font=("Arial", 12, "bold")).pack(anchor="w", pady=(10, 5))
        btns_export = tk.Frame(f, bg=theme.CARD_BG)
        btns_export.pack(fill="x", pady=5)
        for txt, cmd in [
            ("JSON", self._export_json),
            ("CSV клиентов", self._export_clients_csv),
            ("CSV договоров", self._export_contracts_csv),
            ("TXT отчёт", self._export_report_txt),
        ]:
            tk.Button(btns_export, text=txt, bg=theme.SUCCESS, fg="white",
                      width=18, command=cmd).pack(side="left", padx=5)

        tk.Label(f, text="Импорт:", bg=theme.CARD_BG, fg=theme.TEXT,
                 font=("Arial", 12, "bold")).pack(anchor="w", pady=(20, 5))
        btns_import = tk.Frame(f, bg=theme.CARD_BG)
        btns_import.pack(fill="x", pady=5)
        for txt, cmd in [
            ("JSON", self._import_json),
            ("CSV клиентов", self._import_clients_csv),
        ]:
            tk.Button(btns_import, text=txt, bg=theme.ACCENT, fg="white",
                      width=18, command=cmd).pack(side="left", padx=5)

    def _export_json(self):
        f = export_json(self.dm, "export_data.json")
        messagebox.showinfo("Экспорт", f"Сохранено в {f}", parent=self)

    def _export_clients_csv(self):
        f = export_clients_csv(self.dm, "export_clients.csv")
        messagebox.showinfo("Экспорт", f"Сохранено в {f}", parent=self)

    def _export_contracts_csv(self):
        f = export_contracts_csv(self.dm, "export_contracts.csv")
        messagebox.showinfo("Экспорт", f"Сохранено в {f}", parent=self)

    def _export_report_txt(self):
        f = export_report_txt(self.dm, "export_report.txt")
        messagebox.showinfo("Экспорт", f"Сохранено в {f}", parent=self)

    def _import_json(self):
        filename = filedialog.askopenfilename(
            title="Выберите JSON", filetypes=[("JSON", "*.json")])
        if not filename:
            return
        ok, msg = import_json(self.dm, filename)
        (messagebox.showinfo if ok else messagebox.showerror)("Импорт", msg, parent=self)
        if ok:
            self._refresh_all()

    def _import_clients_csv(self):
        filename = filedialog.askopenfilename(
            title="Выберите CSV клиентов", filetypes=[("CSV", "*.csv")])
        if not filename:
            return
        ok, msg = import_clients_csv(self.dm, filename)
        (messagebox.showinfo if ok else messagebox.showerror)("Импорт", msg, parent=self)
        if ok:
            self._refresh_all()

    def _refresh_all(self):
        self._refresh_contracts()
        self._refresh_salary()
        self._refresh_report()

    def _export_csv(self):
        filename = (f"report_branch_{self.branch.id}_"
                    f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
        try:
            with open(filename, "w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f, delimiter=";")
                w.writerow(["№", "Дата", "Клиент", "Агент",
                            "Вид", "Сумма", "Платёж", "Комиссия"])
                for c in self.dm.get_contracts():
                    if c.branch_id != self.branch.id:
                        continue
                    cl = self.dm.get_client(c.client_id)
                    a = self.dm.get_agent(c.agent_id)
                    t = self.dm.get_type(c.insurance_type_id)
                    w.writerow([
                        c.id, c.date,
                        cl.full_name if cl else "—",
                        a.full_name if a else "—",
                        t.name if t else "—",
                        c.sum_insured, c.payment, c.commission
                    ])
            messagebox.showinfo("Экспорт", f"Файл сохранён:\n{filename}", parent=self)
        except Exception as e:
            messagebox.showerror("Ошибка", str(e), parent=self)