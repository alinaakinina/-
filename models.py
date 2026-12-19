# -*- coding: utf-8 -*-
"""Модели данных страховой компании."""

from dataclasses import dataclass, asdict


@dataclass
class Branch:
    id: int
    name: str
    address: str
    phone: str
    manager_name: str = "Не назначен"
    manager_phone: str = "Не указан"

    def to_dict(self): return asdict(self)

    @classmethod
    def from_dict(cls, d):
        return cls(
            id=d["id"],
            name=d["name"],
            address=d["address"],
            phone=d["phone"],
            manager_name=d.get("manager_name", "Не назначен"),
            manager_phone=d.get("manager_phone", "Не указан")
        )


@dataclass
class InsuranceType:
    id: int
    name: str
    tariff: float
    commission: float

    def to_dict(self): return asdict(self)

    @classmethod
    def from_dict(cls, d):
        return cls(d["id"], d["name"], d["tariff"], d["commission"])


@dataclass
class Client:
    id: int
    last_name: str
    first_name: str
    patronymic: str
    address: str
    phone: str

    @property
    def full_name(self):
        return f"{self.last_name} {self.first_name} {self.patronymic}"

    def to_dict(self): return asdict(self)

    @classmethod
    def from_dict(cls, d):
        return cls(d["id"], d["last_name"], d["first_name"],
                   d["patronymic"], d["address"], d["phone"])


@dataclass
class Agent:
    id: int
    last_name: str
    first_name: str
    patronymic: str
    address: str
    phone: str
    branch_id: int

    @property
    def full_name(self):
        return f"{self.last_name} {self.first_name} {self.patronymic}"

    def to_dict(self): return asdict(self)

    @classmethod
    def from_dict(cls, d):
        return cls(d["id"], d["last_name"], d["first_name"],
                   d["patronymic"], d["address"], d["phone"],
                   d["branch_id"])


@dataclass
class Contract:
    id: int
    date: str
    client_id: int
    agent_id: int
    branch_id: int
    insurance_type_id: int
    sum_insured: float
    tariff: float
    payment: float
    commission: float

    def to_dict(self): return asdict(self)

    @classmethod
    def from_dict(cls, d):
        return cls(d["id"], d["date"], d["client_id"], d["agent_id"],
                   d["branch_id"], d["insurance_type_id"],
                   d["sum_insured"], d["tariff"],
                   d["payment"], d["commission"])