# -*- coding: utf-8 -*-
"""Модуль валидации данных."""

import re
from datetime import datetime


class ValidationResult:
    """Результат валидации."""

    def __init__(self):
        self.errors = []
        self.warnings = []
        self.fixed = []

    def is_valid(self):
        return len(self.errors) == 0

    def add_error(self, msg):
        self.errors.append(msg)

    def add_warning(self, msg):
        self.warnings.append(msg)

    def add_fixed(self, msg):
        self.fixed.append(msg)


# ============================================================
#                  ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ============================================================

def _is_valid_phone(phone: str) -> bool:
    digits = re.sub(r"\D", "", str(phone))
    return 7 <= len(digits) <= 11


def _normalize_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", str(phone))
    if len(digits) == 11 and digits.startswith("7"):
        digits = "8" + digits[1:]
    elif len(digits) == 10:
        digits = "8" + digits
    return digits


def _normalize_name(name: str) -> str:
    if not name:
        return ""
    return name.strip().title()


def _safe_int(value, default=0):
    try:
        return int(float(str(value).replace(",", ".")))
    except (ValueError, TypeError):
        return default


# ============================================================
#                   РЕЖИМ 1: РУЧНОЙ ВВОД
# ============================================================

def validate_client_manual(last_name, first_name, patronymic,
                           address, phone) -> ValidationResult:
    """Валидация клиента из формы GUI."""
    r = ValidationResult()

    # Фамилия
    if not last_name or not last_name.strip():
        r.add_error("Фамилия обязательна")
    elif not re.fullmatch(r"[А-Яа-яЁё\-]+", last_name.strip()):
        r.add_error("Фамилия: только буквы и дефис")

    # Имя
    if not first_name or not first_name.strip():
        r.add_error("Имя обязательно")
    elif not re.fullmatch(r"[А-Яа-яЁё\-]+", first_name.strip()):
        r.add_error("Имя: только буквы и дефис")

    # Отчество
    if patronymic and not re.fullmatch(r"[А-Яа-яЁё\-]+", patronymic.strip()):
        r.add_warning("Отчество содержит нестандартные символы")

    # Адрес
    if not address or not address.strip():
        r.add_warning("Адрес не заполнен")

    # Телефон
    if not _is_valid_phone(phone):
        r.add_warning("Нестандартный формат телефона")

    return r


def validate_agent_manual(last_name, first_name, patronymic,
                          branch_id) -> ValidationResult:
    """Валидация агента."""
    r = ValidationResult()

    if not last_name or not last_name.strip():
        r.add_error("Фамилия обязательна")
    if not first_name or not first_name.strip():
        r.add_error("Имя обязательно")
    if not branch_id:
        r.add_error("Не указан филиал")

    return r


def validate_contract_manual(sum_insured, client_id, agent_id,
                             branch_id, type_id) -> ValidationResult:
    """Валидация договора."""
    r = ValidationResult()

    # Сумма
    try:
        s = float(sum_insured)
        if s <= 0:
            r.add_error("Сумма должна быть положительной")
    except (ValueError, TypeError):
        r.add_error("Сумма должна быть числом")

    if not client_id:
        r.add_error("Не указан клиент")
    if not agent_id:
        r.add_error("Не указан агент")
    if not branch_id:
        r.add_error("Не указан филиал")
    if not type_id:
        r.add_error("Не указан вид страхования")

    return r


# ============================================================
#                  РЕЖИМ 2: АВТОМАТИЧЕСКИЙ
# ============================================================

def validate_client_row_auto(row, row_num) -> ValidationResult:
    """Валидация строки CSV клиента."""
    r = ValidationResult()

    # id
    try:
        cid = int(row.get("id", 0))
        if cid <= 0:
            r.add_error(f"Строка {row_num}: некорректный id")
    except (ValueError, TypeError):
        r.add_error(f"Строка {row_num}: некорректный id")

    # Фамилия
    if not row.get("last_name", "").strip():
        r.add_error(f"Строка {row_num}: пустая фамилия")

    # Имя
    if not row.get("first_name", "").strip():
        r.add_error(f"Строка {row_num}: пустое имя")

    # Телефон
    if not _is_valid_phone(row.get("phone", "")):
        r.add_warning(f"Строка {row_num}: нестандартный телефон")

    return r


def validate_contract_row_auto(row, row_num, known_clients, known_agents, known_types) -> ValidationResult:
    """Валидация строки CSV договора."""
    r = ValidationResult()

    # Сумма
    try:
        s = float(row.get("sum_insured", 0))
        if s <= 0:
            r.add_error(f"Строка {row_num}: сумма ≤ 0")
    except (ValueError, TypeError):
        r.add_error(f"Строка {row_num}: сумма не число")

    # Ссылочная целостность
    try:
        cid = int(row.get("client_id", 0))
        if str(cid) not in known_clients:
            r.add_error(f"Строка {row_num}: client_id={cid} не существует")
    except (ValueError, TypeError):
        r.add_error(f"Строка {row_num}: некорректный client_id")

    try:
        aid = int(row.get("agent_id", 0))
        if str(aid) not in known_agents:
            r.add_error(f"Строка {row_num}: agent_id={aid} не существует")
    except (ValueError, TypeError):
        r.add_error(f"Строка {row_num}: некорректный agent_id")

    try:
        tid = int(row.get("insurance_type_id", 0))
        if str(tid) not in known_types:
            r.add_error(f"Строка {row_num}: insurance_type_id={tid} не существует")
    except (ValueError, TypeError):
        r.add_error(f"Строка {row_num}: некорректный insurance_type_id")

    return r


def validate_json_structure_auto(data) -> ValidationResult:
    """Проверка структуры JSON."""
    r = ValidationResult()

    required = ["branches", "insurance_types", "agents", "clients", "contracts"]
    for key in required:
        if key not in data:
            r.add_error(f"Отсутствует раздел '{key}'")

    if "branches" in data and not isinstance(data["branches"], dict):
        r.add_error("Раздел 'branches' должен быть словарём")

    if "contracts" in data and not isinstance(data["contracts"], list):
        r.add_error("Раздел 'contracts' должен быть списком")

    return r


# ============================================================
#                  РЕЖИМ 3: ПОЛУАВТОМАТИЧЕСКИЙ
# ============================================================

def validate_and_fix_client_row(raw, row_num) -> tuple[dict, ValidationResult]:
    """Нормализация данных клиента из внешнего источника."""
    r = ValidationResult()
    fixed = {}

    # id
    try:
        fixed["id"] = int(raw.get("id", 0))
    except (ValueError, TypeError):
        fixed["id"] = 0
        r.add_error(f"Строка {row_num}: id не число")

    # ФИО — Title Case
    for key in ["last_name", "first_name", "patronymic"]:
        original = raw.get(key, "")
        normalized = _normalize_name(original)
        fixed[key] = normalized
        if original != normalized and original:
            r.add_fixed(f"«{original}» → «{normalized}» ({key})")

    # Адрес
    fixed["address"] = raw.get("address", "").strip() or "Не указан"

    # Телефон
    phone = raw.get("phone", "")
    if phone:
        normalized_phone = _normalize_phone(phone)
        fixed["phone"] = normalized_phone
        if phone != normalized_phone:
            r.add_fixed(f"«{phone}» → «{normalized_phone}» (телефон)")
    else:
        fixed["phone"] = ""
        r.add_warning(f"Строка {row_num}: телефон не указан")

    return fixed, r


def validate_and_fix_date(value) -> tuple[str, ValidationResult]:
    """Нормализация формата даты."""
    r = ValidationResult()
    value = str(value).strip()

    # YYYY-MM-DD
    try:
        d = datetime.strptime(value, "%Y-%m-%d")
        normalized = d.strftime("%d.%m.%Y")
        r.add_fixed(f"«{value}» → «{normalized}»")
        return normalized, r
    except ValueError:
        pass

    # DD/MM/YYYY
    try:
        d = datetime.strptime(value, "%d/%m/%Y")
        normalized = d.strftime("%d.%m.%Y")
        r.add_fixed(f"«{value}» → «{normalized}»")
        return normalized, r
    except ValueError:
        pass

    # DD.MM.YYYY — уже в нужном формате
    try:
        d = datetime.strptime(value, "%d.%m.%Y")
        return value, r
    except ValueError:
        pass

    r.add_warning(f"Дата «{value}» не распознана, оставлена как есть")
    return value, r


def validate_and_fix_sum(value, field_name="Сумма") -> tuple[float, ValidationResult]:
    """Нормализация числовых значений."""
    r = ValidationResult()
    original = value

    try:
        v = float(str(value).replace(",", "."))
        if v < 0:
            r.add_warning(f"{field_name}: отрицательное значение «{original}» → 0")
            return 0.0, r
        if v != original:
            r.add_fixed(f"«{original}» → {v}")
        return v, r
    except (ValueError, TypeError):
        r.add_error(f"{field_name}: «{original}» не является числом")
        return 0.0, r