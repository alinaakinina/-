# -*- coding: utf-8 -*-
"""Окно клиента (встроено в главное окно)."""

import tkinter as tk
from tkinter import ttk, messagebox

import theme
from calculator import Calculator
from table_tools import SortBar
from data_validator import validate_contract_manual


class ClientView(tk.Frame):
    def __init__(self, parent, app, dm, client):
        super().__init__(parent, bg=theme.BG)
        self.app = app
        self.dm = dm
        self.client = client
        self._build_all()

    def _build_all(self):
        self._build_header()
        self._build_tabs()
        self._build_apply()
        self._build_my_contracts()
        self._refresh_my_contracts()

    def rebuild(self):
        for w in self.winfo_children():
            w.destroy()
        self.configure(bg=theme.BG)
        self._build_all()

    def _build_header(self):
        h = tk.Frame(self, bg=theme.CLIENT, height=80)
        h.pack(fill="x")
        h.pack_propagate(False)

        tk.Label(h, text=f"👤 {self.client.full_name}",
                 bg=theme.CLIENT, fg="white",
                 font=("Arial", 14, "bold")).pack(
            anchor="w", padx=15, pady=(10, 0))

        tk.Label(h, text=f"Телефон: {self.client.phone}",
                 bg=theme.CLIENT, fg="white",
                 font=("Arial", 10)).pack(anchor="w", padx=15)

    def _build_tabs(self):
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_apply = tk.Frame(self.nb, bg=theme.BG)
        self.tab_mine = tk.Frame(self.nb, bg=theme.BG)

        self.nb.add(self.tab_apply, text="📝 Подать заявку")
        self.nb.add(self.tab_mine, text="📄 Мои договоры")

    # ---------------- ПОДАЧА ЗАЯВКИ ----------------
    def _build_apply(self):
        container = tk.Frame(self.tab_apply, bg=theme.BG)
        container.pack(fill="both", expand=True)

        # Делаем внутренние отступы чуть компактнее и прижимаем форму к верху (anchor="n")
        f = tk.Frame(container, bg=theme.CARD_BG, padx=30, pady=30)
        f.pack(pady=40, anchor="n") 
        f.columnconfigure(1, weight=1)

        tk.Label(f, text="ПОДАЧА ЗАЯВКИ НА СТРАХОВАНИЕ",
                 bg=theme.CARD_BG, fg=theme.HEADER,
                 font=("Arial", 16, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(0, 15))

        tk.Label(f, text="Вид страхования:", bg=theme.CARD_BG,
                 fg=theme.TEXT, font=("Arial", 11)).grid(
            row=1, column=0, sticky="w", pady=8, padx=(0, 15))

        self.types = self.dm.get_types()
        type_names = [f"{t.id} - {t.name} (тариф {t.tariff}%)" for t in self.types]
        
        # РАСШИРЯЕМ ВЫПАДАЮЩИЙ СПИСОК (width=75 вместо 45)
        self.cb_type = ttk.Combobox(f, values=type_names,
                                    state="readonly", width=75)
        if type_names:
            self.cb_type.current(0)
        self.cb_type.grid(row=1, column=1, pady=8, sticky="ew")

        tk.Label(f, text="Страховая сумма (руб.):", bg=theme.CARD_BG,
                 fg=theme.TEXT, font=("Arial", 11)).grid(
            row=2, column=0, sticky="w", pady=8, padx=(0, 15))

        # Расширяем поле ввода для симметрии
        self.ent_sum = ttk.Entry(f, width=75)
        self.ent_sum.grid(row=2, column=1, pady=8, sticky="ew")

        self.lbl_preview = tk.Label(f, text="", bg=theme.CARD_BG,
                                    fg=theme.ACCENT,
                                    font=("Arial", 11, "italic"),
                                    justify="left", anchor="w")
        self.lbl_preview.grid(row=3, column=0, columnspan=2,
                              sticky="w", pady=10)

        self.ent_sum.bind("<KeyRelease>", self._preview_payment)
        self.cb_type.bind("<<ComboboxSelected>>", self._preview_payment)

        tk.Button(f, text="📤 Отправить заявку", bg=theme.SUCCESS, fg="white",
                  font=("Arial", 11), width=22, relief="flat",
                  cursor="hand2", command=self._submit_application).grid(
            row=4, column=0, columnspan=2, pady=15)

    def _selected_type(self):
        if not self.types:
            return None
        idx = self.cb_type.current()
        if idx < 0:
            return None
        return self.types[idx]

    def _preview_payment(self, event=None):
        t = self._selected_type()
        if not t:
            return
        raw = self.ent_sum.get().strip().replace(",", ".")
        if not raw:
            self.lbl_preview.config(text="")
            return
        try:
            s = float(raw)
        except ValueError:
            self.lbl_preview.config(text="Введите корректную сумму")
            return
        if s <= 0:
            self.lbl_preview.config(text="Сумма должна быть положительной")
            return
        payment = Calculator.calculate_payment(s, t.tariff)
        commission = Calculator.calculate_commission(payment, t.commission)
        self.lbl_preview.config(
            text=(f"Платёж: {Calculator.format_money(payment)} руб.\n"
                  f"Комиссия агента: {Calculator.format_money(commission)} руб.")
        )

    def _submit_application(self):
        t = self._selected_type()
        if not t:
            messagebox.showerror("Ошибка", "Нет доступных видов страхования",
                                 parent=self)
            return

        try:
            sum_insured = Calculator.validate_sum(self.ent_sum.get())
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e), parent=self)
            return

        agents = self.dm.get_agents()
        if not agents:
            messagebox.showerror("Ошибка", "Нет доступных агентов",
                                 parent=self)
            return

        agent = agents[0]
        branch_id = agent.branch_id

        result = validate_contract_manual(
            sum_insured, self.client.id, agent.id, branch_id, t.id
        )
        if not result.is_valid():
            messagebox.showerror("Ошибка", "\n".join(result.errors), parent=self)
            return

        contract = self.dm.add_contract(
            client_id=self.client.id,
            agent_id=agent.id,
            branch_id=branch_id,
            insurance_type_id=t.id,
            sum_insured=sum_insured
        )
        if contract:
            messagebox.showinfo(
                "Успех",
                f"Договор №{contract.id} оформлен.\n"
                f"Платёж: {Calculator.format_money(contract.payment)} руб.",
                parent=self)
            self.ent_sum.delete(0, tk.END)
            self.lbl_preview.config(text="")
            self._refresh_my_contracts()
        else:
            messagebox.showerror("Ошибка", "Не удалось оформить договор",
                                 parent=self)

    # ---------------- МОИ ДОГОВОРЫ ----------------
    def _build_my_contracts(self):
        top = tk.Frame(self.tab_mine, bg=theme.BG)
        top.pack(fill="x", padx=5, pady=5)

        tk.Button(top, text="🔄 Обновить", bg=theme.CLIENT, fg="white",
                  command=self._refresh_my_contracts).pack(side="left")

        sort_frame = tk.Frame(self.tab_mine, bg=theme.BG)
        sort_frame.pack(fill="x", padx=5, pady=(0, 5))

        frame = tk.Frame(self.tab_mine, bg=theme.BG,
                         highlightbackground=theme.TREE_SEL,
                         highlightthickness=1)
        frame.pack(fill="both", expand=True, padx=5, pady=5)

        cols = ("id", "date", "type", "sum", "payment")
        headers = ["№", "Дата", "Вид страхования", "Сумма", "Платёж"]
        widths = [60, 100, 320, 140, 140]

        scroll = ttk.Scrollbar(frame, orient="vertical")
        scroll.pack(side="right", fill="y")

        self.tree = ttk.Treeview(frame, columns=cols, show="headings",
                                 yscrollcommand=scroll.set)
        for c, h, w in zip(cols, headers, widths):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=w, anchor="center")
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.tree.yview)

        SortBar(sort_frame, self.tree, {
            "id": "№",
            "date": "Дата",
            "type": "Вид страхования",
            "sum": "Сумма",
            "payment": "Платёж",
        }, numeric_columns={"id", "sum", "payment"}, bg=theme.BG)

    def _refresh_my_contracts(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        rows = []
        for c in self.dm.get_contracts():
            if c.client_id != self.client.id:
                continue
            t = self.dm.get_type(c.insurance_type_id)
            rows.append((
                c.id, c.date,
                t.name if t else "—",
                f"{c.sum_insured:,.0f}",
                f"{c.payment:,.2f}"
            ))
        rows.sort(key=lambda r: r[1], reverse=True)
        for r in rows:
            self.tree.insert("", "end", values=r, tags=("row",))