# -*- coding: utf-8 -*-
"""Слой хранения данных (JSON)."""

import json
import os
from datetime import datetime
from typing import List, Optional

from models import Client, Agent, Branch, Contract, InsuranceType
from calculator import Calculator

DATA_FILE = "data.json"


class DataManager:
    def __init__(self, path=DATA_FILE):
        self.path = path
        self.data = self._load()

    def _load(self):
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return self._default_data()

    def save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def _default_data(self):
        # ... (оставьте как было, я не трогаю дефолтные данные)
        return {
            "branches": {},
            "insurance_types": {},
            "agents": {},
            "clients": {},
            "contracts": [],
            "next_ids": {"branch": 1, "type": 1, "agent": 1,
                         "client": 1, "contract": 1}
        }

    # ------------------------------------------------------------------
    #                      ПЕРЕСЧЁТ СЧЁТЧИКОВ ID
    # ------------------------------------------------------------------
    def recalculate_next_ids(self):
        """Пересчитывает next_ids после импорта, чтобы не было дублей."""
        def _max(keys):
            try:
                return max(int(k) for k in keys) if keys else 0
            except (ValueError, TypeError):
                return 0

        self.data["next_ids"]["branch"] = _max(self.data.get("branches", {}).keys()) + 1
        self.data["next_ids"]["type"] = _max(self.data.get("insurance_types", {}).keys()) + 1
        self.data["next_ids"]["agent"] = _max(self.data.get("agents", {}).keys()) + 1
        self.data["next_ids"]["client"] = _max(self.data.get("clients", {}).keys()) + 1

        contracts = self.data.get("contracts", [])
        max_c = 0
        for c in contracts:
            try:
                max_c = max(max_c, int(c.get("id", 0)))
            except (ValueError, TypeError):
                pass
        self.data["next_ids"]["contract"] = max_c + 1
        self.save()

    # ------------------------------------------------------------------
    #                        ПРОВЕРКА ЦЕЛОСТНОСТИ
    # ------------------------------------------------------------------
    def check_integrity(self):
        """Возвращает список проблем ссылочной целостности."""
        problems = []
        agent_ids = set(self.data.get("agents", {}).keys())
        client_ids = set(self.data.get("clients", {}).keys())
        branch_ids = set(self.data.get("branches", {}).keys())
        type_ids = set(self.data.get("insurance_types", {}).keys())

        for aid, a in self.data.get("agents", {}).items():
            if str(a.get("branch_id")) not in branch_ids:
                problems.append(f"Агент ID {aid}: branch_id={a.get('branch_id')} не существует")

        for c in self.data.get("contracts", []):
            cid = c.get("id")
            if str(c.get("client_id")) not in client_ids:
                problems.append(f"Договор ID {cid}: client_id={c.get('client_id')} не существует")
            if str(c.get("agent_id")) not in agent_ids:
                problems.append(f"Договор ID {cid}: agent_id={c.get('agent_id')} не существует")
            if str(c.get("branch_id")) not in branch_ids:
                problems.append(f"Договор ID {cid}: branch_id={c.get('branch_id')} не существует")
            if str(c.get("insurance_type_id")) not in type_ids:
                problems.append(f"Договор ID {cid}: insurance_type_id={c.get('insurance_type_id')} не существует")
        return problems

    # --- ФИЛИАЛЫ ---
    def get_branches(self) -> List[Branch]:
        return [Branch.from_dict(b) for b in self.data["branches"].values()]

    def get_branch(self, bid) -> Optional[Branch]:
        d = self.data["branches"].get(str(bid))
        return Branch.from_dict(d) if d else None

    def add_branch(self, name, address, phone, manager_name, manager_phone):
        bid = self.data["next_ids"]["branch"]
        self.data["branches"][str(bid)] = {
            "id": bid, "name": name, "address": address, "phone": phone,
            "manager_name": manager_name, "manager_phone": manager_phone
        }
        self.data["next_ids"]["branch"] += 1
        self.save()
        return bid

    def update_branch(self, bid, name, address, phone, manager_name, manager_phone):
        if str(bid) in self.data["branches"]:
            self.data["branches"][str(bid)] = {
                "id": bid, "name": name, "address": address, "phone": phone,
                "manager_name": manager_name, "manager_phone": manager_phone
            }
            self.save()
            return True
        return False

    def delete_branch(self, bid):
        """Удаляет филиал только если нет зависимостей."""
        bid_str = str(bid)
        if bid_str not in self.data["branches"]:
            return False, "Филиал не найден"
        for aid, a in self.data["agents"].items():
            if str(a.get("branch_id")) == bid_str:
                return False, f"Нельзя удалить: к филиалу привязан агент ID {aid}"
        for c in self.data["contracts"]:
            if str(c.get("branch_id")) == bid_str:
                return False, f"Нельзя удалить: есть договор ID {c.get('id')} по этому филиалу"
        del self.data["branches"][bid_str]
        self.save()
        return True, "Филиал удалён"

    # --- ВИДЫ СТРАХОВАНИЯ (НОВОЕ) ---
    def get_types(self) -> List[InsuranceType]:
        return [InsuranceType.from_dict(t) for t in self.data["insurance_types"].values()]

    def get_type(self, tid) -> Optional[InsuranceType]:
        d = self.data["insurance_types"].get(str(tid))
        return InsuranceType.from_dict(d) if d else None

    def add_type(self, name, tariff, commission):
        tid = self.data["next_ids"]["type"]
        self.data["insurance_types"][str(tid)] = {
            "id": tid, "name": name, "tariff": float(tariff),
            "commission": float(commission)
        }
        self.data["next_ids"]["type"] += 1
        self.save()
        return tid

    def update_type(self, tid, name, tariff, commission):
        if str(tid) in self.data["insurance_types"]:
            self.data["insurance_types"][str(tid)] = {
                "id": tid, "name": name, "tariff": float(tariff),
                "commission": float(commission)
            }
            self.save()
            return True
        return False

    def delete_type(self, tid):
        """Нельзя удалить вид, если есть договоры с ним."""
        tid_str = str(tid)
        if tid_str not in self.data["insurance_types"]:
            return False, "Вид страхования не найден"
        for c in self.data["contracts"]:
            if str(c.get("insurance_type_id")) == tid_str:
                return False, f"Нельзя удалить: есть договор ID {c.get('id')} с этим видом"
        del self.data["insurance_types"][tid_str]
        self.save()
        return True, "Вид страхования удалён"

    # --- АГЕНТЫ ---
    def get_agents(self) -> List[Agent]:
        return [Agent.from_dict(a) for a in self.data["agents"].values()]

    def get_agent(self, aid) -> Optional[Agent]:
        d = self.data["agents"].get(str(aid))
        return Agent.from_dict(d) if d else None

    def add_agent(self, last_name, first_name, patronymic, address, phone, branch_id):
        aid = self.data["next_ids"]["agent"]
        self.data["agents"][str(aid)] = {
            "id": aid, "last_name": last_name, "first_name": first_name,
            "patronymic": patronymic, "address": address, "phone": phone,
            "branch_id": branch_id
        }
        self.data["next_ids"]["agent"] += 1
        self.save()
        return aid

    def update_agent(self, aid, last_name, first_name, patronymic, address, phone, branch_id):
        if str(aid) in self.data["agents"]:
            self.data["agents"][str(aid)].update({
                "last_name": last_name, "first_name": first_name,
                "patronymic": patronymic, "address": address, "phone": phone,
                "branch_id": branch_id
            })
            self.save()

    def delete_agent(self, aid):
        if str(aid) in self.data["agents"]:
            del self.data["agents"][str(aid)]
            self.data["contracts"] = [
                c for c in self.data["contracts"] if c["agent_id"] != int(aid)
            ]
            self.save()

    # --- КЛИЕНТЫ ---
    def get_clients(self) -> List[Client]:
        return [Client.from_dict(c) for c in self.data["clients"].values()]

    def get_client(self, cid) -> Optional[Client]:
        d = self.data["clients"].get(str(cid))
        return Client.from_dict(d) if d else None

    def add_client(self, last_name, first_name, patronymic, address, phone) -> int:
        cid = self.data["next_ids"]["client"]
        self.data["clients"][str(cid)] = {
            "id": cid, "last_name": last_name, "first_name": first_name,
            "patronymic": patronymic, "address": address, "phone": phone
        }
        self.data["next_ids"]["client"] += 1
        self.save()
        return cid

    def update_client(self, cid, last_name, first_name, patronymic, address, phone):
        if str(cid) in self.data["clients"]:
            self.data["clients"][str(cid)].update({
                "last_name": last_name, "first_name": first_name,
                "patronymic": patronymic, "address": address, "phone": phone
            })
            self.save()

    def delete_client(self, cid):
        if str(cid) in self.data["clients"]:
            del self.data["clients"][str(cid)]
            self.data["contracts"] = [
                c for c in self.data["contracts"] if c["client_id"] != int(cid)
            ]
            self.save()

    # --- ДОГОВОРЫ ---
    def get_contracts(self) -> List[Contract]:
        return [Contract.from_dict(c) for c in self.data["contracts"]]

    def add_contract(self, client_id, agent_id, branch_id,
                     insurance_type_id, sum_insured) -> Optional[Contract]:
        itype = self.get_type(insurance_type_id)
        if not itype:
            return None

        payment = Calculator.calculate_payment(sum_insured, itype.tariff)
        commission = Calculator.calculate_commission(payment, itype.commission)

        cid = self.data["next_ids"]["contract"]
        d = {
            "id": cid,
            "date": datetime.now().strftime("%d.%m.%Y"),
            "client_id": client_id,
            "agent_id": agent_id,
            "branch_id": branch_id,
            "insurance_type_id": insurance_type_id,
            "sum_insured": sum_insured,
            "tariff": itype.tariff,
            "payment": payment,
            "commission": commission
        }
        self.data["contracts"].append(d)
        self.data["next_ids"]["contract"] += 1
        self.save()
        return Contract.from_dict(d)