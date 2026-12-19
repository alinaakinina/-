# -*- coding: utf-8 -*-
"""Окно администратора (встроено в главное окно)."""

import tkinter as tk
from tkinter import ttk, messagebox

import theme
from hotkeys import bind_clipboard_shortcuts
from table_tools import SortBar


class AdminView(tk.Frame):
    def __init__(self, parent, app, dm):
        super().__init__(parent, bg=theme.BG)
        bind_clipboard_shortcuts(self)
        self.app = app
        self.dm = dm
        self._build_all()

    def _build_all(self):
        self._build_header()
        self._build_tabs()
        self._build_branches_tab()
        self._build_types_tab()
        self._build_clients_tab()
        self._build_agents_tab()
        self._refresh_all()

    def rebuild(self):
        for w in self.winfo_children():
            w.destroy()
        self.configure(bg=theme.BG)
        self._build_all()

    def _refresh_all(self):
        self._refresh_branches()
        self._refresh_types()
        self._refresh_clients()
        self._refresh_agents()

    # ---------------- ШАПКА ----------------
    def _build_header(self):
        h = tk.Frame(self, bg="#37474f", height=80)
        h.pack(fill="x")
        h.pack_propagate(False)

        tk.Label(h, text="🛡️ АДМИНИСТРАТОР СИСТЕМЫ",
                 bg="#37474f", fg="white",
                 font=("Arial", 14, "bold")).pack(
            anchor="w", padx=15, pady=(15, 0))

        tk.Button(h, text="🔍 Проверить целостность", command=self._check_integrity,
                  bg=theme.ACCENT, fg="white", relief="flat",
                  cursor="hand2").place(relx=1.0, x=-160, y=15, anchor="ne")

        tk.Button(h, text="Выйти", command=self._logout,
                  bg=theme.DANGER, fg="white", relief="flat",
                  cursor="hand2").place(relx=1.0, x=-10, y=15, anchor="ne")

    def _check_integrity(self):
        problems = self.dm.check_integrity()
        if not problems:
            messagebox.showinfo("Целостность", "✅ Проблем не найдено", parent=self)
        else:
            messagebox.showwarning(
                "Целостность",
                "Найдены проблемы:\n" + "\n".join(problems[:20]),
                parent=self)

    def _logout(self):
        if messagebox.askyesno("Подтверждение", "Выйти из системы?", parent=self):
            self.app.navigate("login")

    # ---------------- ВКЛАДКИ ----------------
    def _build_tabs(self):
        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_branches = tk.Frame(self.nb, bg=theme.BG)
        self.tab_types = tk.Frame(self.nb, bg=theme.BG)
        self.tab_clients = tk.Frame(self.nb, bg=theme.BG)
        self.tab_agents = tk.Frame(self.nb, bg=theme.BG)

        self.nb.add(self.tab_branches, text="🏢 Филиалы")
        self.nb.add(self.tab_types, text="📑 Виды страхования")
        self.nb.add(self.tab_clients, text="👤 Клиенты")
        self.nb.add(self.tab_agents, text="🧑‍💼 Агенты")

    # ---------------- ФИЛИАЛЫ ----------------
    def _build_branches_tab(self):
        top = tk.Frame(self.tab_branches, bg=theme.BG)
        top.pack(fill="x", padx=5, pady=5)
        tk.Button(top, text="➕ Добавить филиал", bg=theme.SUCCESS, fg="white",
                  command=self._add_branch_dialog).pack(side="left", padx=5)
        tk.Button(top, text="✏️ Редактировать", bg=theme.ACCENT, fg="white",
                  command=self._edit_branch_dialog).pack(side="left", padx=5)
        tk.Button(top, text="🗑 Удалить", bg=theme.DANGER, fg="white",
                  command=self._delete_branch).pack(side="left", padx=5)

        sort_frame = tk.Frame(self.tab_branches, bg=theme.BG)
        sort_frame.pack(fill="x", padx=5, pady=(0, 5))

        frame = tk.Frame(self.tab_branches, bg=theme.BG,
                         highlightbackground=theme.TREE_SEL,
                         highlightthickness=1)
        frame.pack(fill="both", expand=True, padx=5, pady=5)

        cols = ("id", "name", "address", "phone", "manager_name", "manager_phone")
        headers = ["ID", "Филиал", "Адрес", "Тел. филиала", "Руководитель", "Тел. руководителя"]
        widths = [40, 200, 250, 150, 220, 150]

        scroll = ttk.Scrollbar(frame, orient="vertical")
        scroll.pack(side="right", fill="y")

        self.tree_branches = ttk.Treeview(frame, columns=cols, show="headings",
                                          yscrollcommand=scroll.set)
        for c, h, w in zip(cols, headers, widths):
            self.tree_branches.heading(c, text=h)
            self.tree_branches.column(c, width=w, anchor="center")
        self.tree_branches.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.tree_branches.yview)

        SortBar(sort_frame, self.tree_branches, {
            "id": "ID",
            "name": "Филиал",
            "address": "Адрес",
            "phone": "Тел. филиала",
            "manager_name": "Руководитель",
            "manager_phone": "Тел. руководителя",
        }, numeric_columns={"id"}, bg=theme.BG)

    def _refresh_branches(self):
        for row in self.tree_branches.get_children():
            self.tree_branches.delete(row)
        branches = sorted(self.dm.get_branches(), key=lambda b: b.name.lower())
        for b in branches:
            self.tree_branches.insert("", "end", values=(
                b.id, b.name, b.address, b.phone, b.manager_name, b.manager_phone
            ), tags=("row",))

    def _add_branch_dialog(self):
        self._branch_form_dialog()

    def _edit_branch_dialog(self):
        sel = self.tree_branches.selection()
        if not sel:
            messagebox.showwarning("Внимание", "Выберите филиал", parent=self)
            return
        bid = self.tree_branches.item(sel[0])["values"][0]
        self._branch_form_dialog(bid)

    def _branch_form_dialog(self, bid=None):
        win = tk.Toplevel(self)
        win.title("Филиал")
        win.geometry("500x450")
        win.configure(bg=theme.BG)
        win.grab_set()

        f = tk.Frame(win, bg=theme.CARD_BG, padx=20, pady=20)
        f.pack(fill="both", expand=True, padx=15, pady=15)
        f.columnconfigure(1, weight=1)

        entries = {}
        labels = ["Название:", "Телефон:", "Город:", "Улица:", "Дом:", "ФИО рук-ля:", "Тел. рук-ля:"]
        current_values = ["", "", "", "", "", "", ""]
        old_address = ""
        if bid:
            b = self.dm.get_branch(bid)
            if b:
                old_address = b.address
                current_values = [b.name, b.phone, "", "", "", b.manager_name, b.manager_phone]

        for i, lab in enumerate(labels):
            tk.Label(f, text=lab, bg=theme.CARD_BG, fg=theme.TEXT).grid(
                row=i, column=0, sticky="w", pady=5)
            e = ttk.Entry(f, width=35)
            e.insert(0, current_values[i])
            e.grid(row=i, column=1, pady=5, sticky="ew")
            entries[lab] = e

        def save():
            name = entries["Название:"].get().strip()
            phone = entries["Телефон:"].get().strip()
            city = entries["Город:"].get().strip()
            street = entries["Улица:"].get().strip()
            house = entries["Дом:"].get().strip()
            man_name = entries["ФИО рук-ля:"].get().strip()
            man_phone = entries["Тел. рук-ля:"].get().strip()

            if not name:
                messagebox.showerror("Ошибка", "Введите название", parent=win)
                return
            if not name.lower().startswith("филиал"):
                name = f"Филиал «{name.strip('«»')}»"

            if city or street or house:
                parts = []
                if city:
                    parts.append(f"г. {city}" if not city.startswith("г.") else city)
                if street:
                    parts.append(f"ул. {street}" if not street.startswith(("ул.", "пр.")) else street)
                if house:
                    parts.append(f"д. {house}")
                address = ", ".join(parts)
            else:
                address = old_address

            if bid:
                self.dm.update_branch(bid, name, address, phone, man_name, man_phone)
            else:
                self.dm.add_branch(name, address, phone, man_name, man_phone)
            self._refresh_branches()
            win.destroy()

        tk.Button(f, text="💾 Сохранить", bg=theme.SUCCESS, fg="white",
                  command=save).grid(row=len(labels), column=0, columnspan=2, pady=15)

    def _delete_branch(self):
        sel = self.tree_branches.selection()
        if not sel:
            return
        bid = self.tree_branches.item(sel[0])["values"][0]
        if messagebox.askyesno("Удалить", "Удалить филиал?", parent=self):
            ok, msg = self.dm.delete_branch(bid)
            if ok:
                self._refresh_branches()
            else:
                messagebox.showerror("Ошибка", msg, parent=self)

    # ---------------- ВИДЫ СТРАХОВАНИЯ ----------------
    def _build_types_tab(self):
        top = tk.Frame(self.tab_types, bg=theme.BG)
        top.pack(fill="x", padx=5, pady=5)
        tk.Button(top, text="➕ Добавить вид", bg=theme.SUCCESS, fg="white",
                  command=self._add_type_dialog).pack(side="left", padx=5)
        tk.Button(top, text="✏️ Редактировать", bg=theme.ACCENT, fg="white",
                  command=self._edit_type_dialog).pack(side="left", padx=5)
        tk.Button(top, text="🗑 Удалить", bg=theme.DANGER, fg="white",
                  command=self._delete_type).pack(side="left", padx=5)

        sort_frame = tk.Frame(self.tab_types, bg=theme.BG)
        sort_frame.pack(fill="x", padx=5, pady=(0, 5))

        frame = tk.Frame(self.tab_types, bg=theme.BG,
                         highlightbackground=theme.TREE_SEL,
                         highlightthickness=1)
        frame.pack(fill="both", expand=True, padx=5, pady=5)

        cols = ("id", "name", "tariff", "commission")
        headers = ["ID", "Вид страхования", "Тариф, %", "Комиссия, %"]
        widths = [50, 450, 120, 120]

        scroll = ttk.Scrollbar(frame, orient="vertical")
        scroll.pack(side="right", fill="y")

        self.tree_types = ttk.Treeview(frame, columns=cols, show="headings",
                                       yscrollcommand=scroll.set)
        for c, h, w in zip(cols, headers, widths):
            self.tree_types.heading(c, text=h)
            self.tree_types.column(c, width=w, anchor="center")
        self.tree_types.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.tree_types.yview)

        SortBar(sort_frame, self.tree_types, {
            "id": "ID",
            "name": "Вид страхования",
            "tariff": "Тариф, %",
            "commission": "Комиссия, %",
        }, numeric_columns={"id", "tariff", "commission"}, bg=theme.BG)

    def _refresh_types(self):
        for row in self.tree_types.get_children():
            self.tree_types.delete(row)
        types = sorted(self.dm.get_types(), key=lambda t: t.name.lower())
        for t in types:
            self.tree_types.insert("", "end", values=(
                t.id, t.name, f"{t.tariff:.2f}", f"{t.commission:.2f}"
            ), tags=("row",))

    def _add_type_dialog(self):
        self._type_form_dialog()

    def _edit_type_dialog(self):
        sel = self.tree_types.selection()
        if not sel:
            messagebox.showwarning("Внимание", "Выберите вид", parent=self)
            return
        tid = self.tree_types.item(sel[0])["values"][0]
        self._type_form_dialog(tid)

    def _type_form_dialog(self, tid=None):
        win = tk.Toplevel(self)
        win.title("Вид страхования")
        win.geometry("450x280")
        win.configure(bg=theme.BG)
        win.grab_set()

        f = tk.Frame(win, bg=theme.CARD_BG, padx=20, pady=20)
        f.pack(fill="both", expand=True, padx=15, pady=15)
        f.columnconfigure(1, weight=1)

        entries = {}
        labels = ["Название:", "Тариф, %:", "Комиссия, %:"]
        current = ["", "", ""]
        if tid:
            t = self.dm.get_type(tid)
            if t:
                current = [t.name, str(t.tariff), str(t.commission)]

        for i, lab in enumerate(labels):
            tk.Label(f, text=lab, bg=theme.CARD_BG, fg=theme.TEXT).grid(
                row=i, column=0, sticky="w", pady=5)
            e = ttk.Entry(f, width=30)
            e.insert(0, current[i])
            e.grid(row=i, column=1, pady=5, sticky="ew")
            entries[lab] = e

        def save():
            name = entries["Название:"].get().strip()
            if not name:
                messagebox.showerror("Ошибка", "Введите название", parent=win)
                return
            try:
                tariff = float(entries["Тариф, %:"].get().replace(",", "."))
                comm = float(entries["Комиссия, %:"].get().replace(",", "."))
            except ValueError:
                messagebox.showerror("Ошибка", "Тариф и комиссия должны быть числами", parent=win)
                return
            if tariff <= 0 or comm < 0:
                messagebox.showerror("Ошибка", "Тариф > 0, комиссия ≥ 0", parent=win)
                return

            if tid:
                self.dm.update_type(tid, name, tariff, comm)
            else:
                self.dm.add_type(name, tariff, comm)
            self._refresh_types()
            win.destroy()

        tk.Button(f, text="💾 Сохранить", bg=theme.SUCCESS, fg="white",
                  command=save).grid(row=len(labels), column=0, columnspan=2, pady=15)

    def _delete_type(self):
        sel = self.tree_types.selection()
        if not sel:
            return
        tid = self.tree_types.item(sel[0])["values"][0]
        if messagebox.askyesno("Удалить", "Удалить вид страхования?", parent=self):
            ok, msg = self.dm.delete_type(tid)
            if ok:
                self._refresh_types()
            else:
                messagebox.showerror("Ошибка", msg, parent=self)

    # ---------------- КЛИЕНТЫ ----------------
    def _build_clients_tab(self):
        top = tk.Frame(self.tab_clients, bg=theme.BG)
        top.pack(fill="x", padx=5, pady=5)
        tk.Button(top, text="➕ Добавить клиента", bg=theme.SUCCESS, fg="white",
                  command=lambda: self._client_form_dialog()).pack(side="left", padx=5)
        tk.Button(top, text="✏️ Редактировать", bg=theme.ACCENT, fg="white",
                  command=self._edit_client).pack(side="left", padx=5)
        tk.Button(top, text="🗑 Удалить", bg=theme.DANGER, fg="white",
                  command=self._delete_client).pack(side="left", padx=5)

        sort_frame = tk.Frame(self.tab_clients, bg=theme.BG)
        sort_frame.pack(fill="x", padx=5, pady=(0, 5))

        frame = tk.Frame(self.tab_clients, bg=theme.BG,
                         highlightbackground=theme.TREE_SEL,
                         highlightthickness=1)
        frame.pack(fill="both", expand=True, padx=5, pady=5)

        cols = ("id", "last_name", "first_name", "patronymic", "phone", "address")
        headers = ["ID", "Фамилия", "Имя", "Отчество", "Телефон", "Адрес"]

        scroll = ttk.Scrollbar(frame, orient="vertical")
        scroll.pack(side="right", fill="y")
        self.tree_clients = ttk.Treeview(frame, columns=cols, show="headings",
                                         yscrollcommand=scroll.set)
        for c, h in zip(cols, headers):
            self.tree_clients.heading(c, text=h)
            self.tree_clients.column(c, width=150, anchor="center")
        self.tree_clients.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.tree_clients.yview)

        SortBar(sort_frame, self.tree_clients, {
            "id": "ID",
            "last_name": "Фамилия",
            "first_name": "Имя",
            "patronymic": "Отчество",
            "phone": "Телефон",
            "address": "Адрес",
        }, numeric_columns={"id"}, bg=theme.BG)

    def _refresh_clients(self):
        for row in self.tree_clients.get_children():
            self.tree_clients.delete(row)
        clients = sorted(self.dm.get_clients(),
                         key=lambda c: (c.last_name.lower(), c.first_name.lower()))
        for c in clients:
            self.tree_clients.insert("", "end", values=(
                c.id, c.last_name, c.first_name, c.patronymic, c.phone, c.address
            ), tags=("row",))

    def _edit_client(self):
        sel = self.tree_clients.selection()
        if not sel:
            return
        cid = self.tree_clients.item(sel[0])["values"][0]
        self._client_form_dialog(cid)

    def _client_form_dialog(self, cid=None):
        win = tk.Toplevel(self)
        win.title("Клиент")
        win.geometry("400x400")
        win.configure(bg=theme.BG)
        win.grab_set()

        f = tk.Frame(win, bg=theme.CARD_BG, padx=20, pady=20)
        f.pack(fill="both", expand=True, padx=15, pady=15)
        f.columnconfigure(1, weight=1)

        entries = {}
        labels = ["Фамилия:", "Имя:", "Отчество:", "Телефон:", "Адрес:"]
        current = [""] * 5
        if cid:
            c = self.dm.get_client(cid)
            if c:
                current = [c.last_name, c.first_name, c.patronymic, c.phone, c.address]

        for i, lab in enumerate(labels):
            tk.Label(f, text=lab, bg=theme.CARD_BG, fg=theme.TEXT).grid(
                row=i, column=0, sticky="w", pady=5)
            e = ttk.Entry(f, width=30)
            e.insert(0, current[i])
            e.grid(row=i, column=1, pady=5, sticky="ew")
            entries[lab] = e

        def save():
            vals = [entries[l].get().strip() for l in labels]
            if not vals[0] or not vals[1]:
                messagebox.showerror("Ошибка", "Фамилия и Имя обязательны", parent=win)
                return
            if cid:
                self.dm.update_client(cid, *vals)
            else:
                self.dm.add_client(*vals)
            self._refresh_clients()
            win.destroy()

        tk.Button(f, text="💾 Сохранить", bg=theme.SUCCESS, fg="white",
                  command=save).grid(row=len(labels), column=0, columnspan=2, pady=15)

    def _delete_client(self):
        sel = self.tree_clients.selection()
        if not sel:
            return
        cid = self.tree_clients.item(sel[0])["values"][0]
        if messagebox.askyesno("Удалить", "Удалить клиента и его договоры?", parent=self):
            self.dm.delete_client(cid)
            self._refresh_clients()

    # ---------------- АГЕНТЫ ----------------
    def _build_agents_tab(self):
        top = tk.Frame(self.tab_agents, bg=theme.BG)
        top.pack(fill="x", padx=5, pady=5)
        tk.Button(top, text="➕ Добавить агента", bg=theme.SUCCESS, fg="white",
                  command=lambda: self._agent_form_dialog()).pack(side="left", padx=5)
        tk.Button(top, text="✏️ Редактировать", bg=theme.ACCENT, fg="white",
                  command=self._edit_agent).pack(side="left", padx=5)
        tk.Button(top, text="🗑 Удалить", bg=theme.DANGER, fg="white",
                  command=self._delete_agent).pack(side="left", padx=5)

        sort_frame = tk.Frame(self.tab_agents, bg=theme.BG)
        sort_frame.pack(fill="x", padx=5, pady=(0, 5))

        frame = tk.Frame(self.tab_agents, bg=theme.BG,
                         highlightbackground=theme.TREE_SEL,
                         highlightthickness=1)
        frame.pack(fill="both", expand=True, padx=5, pady=5)

        cols = ("id", "last_name", "first_name", "patronymic", "phone", "branch_id")
        headers = ["ID", "Фамилия", "Имя", "Отчество", "Телефон", "ID Филиала"]

        scroll = ttk.Scrollbar(frame, orient="vertical")
        scroll.pack(side="right", fill="y")
        self.tree_agents = ttk.Treeview(frame, columns=cols, show="headings",
                                        yscrollcommand=scroll.set)
        for c, h in zip(cols, headers):
            self.tree_agents.heading(c, text=h)
            self.tree_agents.column(c, width=150, anchor="center")
        self.tree_agents.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.tree_agents.yview)

        SortBar(sort_frame, self.tree_agents, {
            "id": "ID",
            "last_name": "Фамилия",
            "first_name": "Имя",
            "patronymic": "Отчество",
            "phone": "Телефон",
            "branch_id": "ID Филиала",
        }, numeric_columns={"id", "branch_id"}, bg=theme.BG)

    def _refresh_agents(self):
        for row in self.tree_agents.get_children():
            self.tree_agents.delete(row)
        agents = sorted(self.dm.get_agents(),
                        key=lambda a: (a.last_name.lower(), a.first_name.lower()))
        for a in agents:
            self.tree_agents.insert("", "end", values=(
                a.id, a.last_name, a.first_name, a.patronymic, a.phone, a.branch_id
            ), tags=("row",))

    def _edit_agent(self):
        sel = self.tree_agents.selection()
        if not sel:
            return
        aid = self.tree_agents.item(sel[0])["values"][0]
        self._agent_form_dialog(aid)

    def _agent_form_dialog(self, aid=None):
        win = tk.Toplevel(self)
        win.title("Агент")
        win.geometry("400x480")
        win.configure(bg=theme.BG)
        win.grab_set()

        f = tk.Frame(win, bg=theme.CARD_BG, padx=20, pady=20)
        f.pack(fill="both", expand=True, padx=15, pady=15)
        f.columnconfigure(1, weight=1)

        entries = {}
        labels = ["Фамилия:", "Имя:", "Отчество:", "Телефон:", "Адрес:", "Филиал:"]
        current = [""] * 6
        if aid:
            a = self.dm.get_agent(aid)
            if a:
                current = [a.last_name, a.first_name, a.patronymic, a.phone, a.address, ""]

        for i, lab in enumerate(labels):
            tk.Label(f, text=lab, bg=theme.CARD_BG, fg=theme.TEXT).grid(
                row=i, column=0, sticky="w", pady=5)

            if lab == "Филиал:":
                branches = self.dm.get_branches()
                branch_names = [f"{b.id} - {b.name}" for b in branches]
                cb = ttk.Combobox(f, values=branch_names, state="readonly", width=28)
                cb.grid(row=i, column=1, pady=5, sticky="ew")

                if aid and a:
                    for idx, b in enumerate(branches):
                        if b.id == a.branch_id:
                            cb.current(idx)
                            break
                elif branches:
                    cb.current(0)
                entries[lab] = cb
            else:
                e = ttk.Entry(f, width=30)
                e.insert(0, current[i])
                e.grid(row=i, column=1, pady=5, sticky="ew")
                entries[lab] = e

        def save():
            vals = []
            for l in ["Фамилия:", "Имя:", "Отчество:", "Телефон:", "Адрес:"]:
                vals.append(entries[l].get().strip())

            if not vals[0] or not vals[1]:
                messagebox.showerror("Ошибка", "Фамилия и Имя обязательны", parent=win)
                return

            branch_str = entries["Филиал:"].get()
            if not branch_str:
                messagebox.showerror("Ошибка", "Выберите филиал", parent=win)
                return
            try:
                bid = int(branch_str.split(" - ")[0])
            except:
                bid = 1

            if aid:
                self.dm.update_agent(aid, vals[0], vals[1], vals[2], vals[4], vals[3], bid)
            else:
                self.dm.add_agent(vals[0], vals[1], vals[2], vals[4], vals[3], bid)

            self._refresh_agents()
            win.destroy()

        tk.Button(f, text="💾 Сохранить", bg=theme.SUCCESS, fg="white",
                  command=save).grid(row=len(labels), column=0, columnspan=2, pady=15)

    def _delete_agent(self):
        sel = self.tree_agents.selection()
        if not sel:
            return
        aid = self.tree_agents.item(sel[0])["values"][0]
        if messagebox.askyesno("Удалить", "Удалить агента и его договоры?", parent=self):
            self.dm.delete_agent(aid)
            self._refresh_agents()