# -*- coding: utf-8 -*-
"""Модуль импорта и экспорта данных."""

import json
import csv
import os
from datetime import datetime

from models import Client, Agent, Contract


# ============================================================
#                          JSON
# ============================================================

def export_json(data_manager, filename="data_export.json"):
    """Полный дамп базы в JSON с метаинформацией."""
    data = dict(data_manager.data)  # неглубокая копия верхнего уровня

    data["export_info"] = {
        "created_at": datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
        "version": "1.1",
        "source": "Система страховой компании"
    }

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return filename


def import_json(data_manager, filename):
    """
    Импорт базы из JSON.
    После загрузки:
      - пересчитываются счётчики ID (recalculate_next_ids);
      - проверяется ссылочная целостность (check_integrity).
    Возвращает (ok: bool, message: str).
    """
    if not os.path.exists(filename):
        return False, "Файл не найден"

    try:
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        return False, f"Ошибка чтения: {e}"

    # Проверка обязательных ключей
    required = ["branches", "insurance_types", "agents", "clients", "contracts"]
    for key in required:
        if key not in data:
            return False, f"В JSON отсутствует раздел '{key}'"

    # Дополняем недостающие разделы, чтобы система не падала
    data.setdefault("next_ids", {})
    data.setdefault("settings", {"theme": "Зелёная (по умолчанию)"})

    data_manager.data = data

    # Пересчёт счётчиков ID
    data_manager.recalculate_next_ids()

    # Проверка ссылочной целостности
    problems = data_manager.check_integrity()
    if problems:
        head = problems[:10]
        tail = "" if len(problems) <= 10 else f"\n... и ещё {len(problems) - 10}"
        return True, ("Импорт выполнен, но обнаружены проблемы:\n"
                      + "\n".join(head) + tail)

    return True, "Импорт выполнен успешно"


# ============================================================
#                       CSV: КЛИЕНТЫ
# ============================================================

def export_clients_csv(data_manager, filename="out_clients.csv"):
    """Экспорт клиентов в CSV."""
    with open(filename, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["id", "last_name", "first_name", "patronymic", "address", "phone"])
        for c in data_manager.get_clients():
            w.writerow([c.id, c.last_name, c.first_name, c.patronymic, c.address, c.phone])
    return filename


def import_clients_csv(data_manager, filename):
    """
    Импорт клиентов из CSV (режим MERGE: обновление существующих + добавление новых).
    Возвращает (ok: bool, message: str).
    """
    if not os.path.exists(filename):
        return False, "Файл не найден"

    added = 0
    updated = 0
    skipped = 0

    with open(filename, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter=";")
        for row in reader:
            try:
                cid = int(row.get("id", 0))
                if cid <= 0:
                    skipped += 1
                    continue

                # Обязательные поля
                if not row.get("last_name") or not row.get("first_name"):
                    skipped += 1
                    continue

                existing = data_manager.data["clients"].get(str(cid))
                if existing:
                    data_manager.data["clients"][str(cid)].update({
                        "last_name": row.get("last_name", "").strip(),
                        "first_name": row.get("first_name", "").strip(),
                        "patronymic": row.get("patronymic", "").strip(),
                        "address": row.get("address", "").strip(),
                        "phone": row.get("phone", "").strip(),
                    })
                    updated += 1
                else:
                    data_manager.data["clients"][str(cid)] = {
                        "id": cid,
                        "last_name": row.get("last_name", "").strip(),
                        "first_name": row.get("first_name", "").strip(),
                        "patronymic": row.get("patronymic", "").strip(),
                        "address": row.get("address", "").strip(),
                        "phone": row.get("phone", "").strip(),
                    }
                    added += 1
            except Exception:
                skipped += 1
                continue

    # Пересчитываем счётчики, чтобы новые ID не конфликтовали
    data_manager.recalculate_next_ids()

    return True, f"Добавлено: {added}, обновлено: {updated}, пропущено: {skipped}"


# ============================================================
#                       CSV: ДОГОВОРЫ
# ============================================================

def export_contracts_csv(data_manager, filename="out_contracts.csv"):
    """Экспорт договоров в CSV."""
    with open(filename, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["id", "date", "client_id", "agent_id", "branch_id",
                    "insurance_type_id", "sum_insured", "tariff", "payment", "commission"])
        for c in data_manager.get_contracts():
            w.writerow([c.id, c.date, c.client_id, c.agent_id, c.branch_id,
                        c.insurance_type_id, c.sum_insured, c.tariff,
                        c.payment, c.commission])
    return filename


# ============================================================
#                       CSV: ВИДЫ СТРАХОВАНИЯ (НОВОЕ)
# ============================================================

def export_types_csv(data_manager, filename="out_types.csv"):
    """Экспорт видов страхования в CSV."""
    with open(filename, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["id", "name", "tariff", "commission"])
        for t in data_manager.get_types():
            w.writerow([t.id, t.name, t.tariff, t.commission])
    return filename


def import_types_csv(data_manager, filename):
    """Импорт видов страхования из CSV (MERGE)."""
    if not os.path.exists(filename):
        return False, "Файл не найден"

    added = 0
    updated = 0
    skipped = 0

    with open(filename, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter=";")
        for row in reader:
            try:
                tid = int(row.get("id", 0))
                if tid <= 0:
                    skipped += 1
                    continue

                name = (row.get("name") or "").strip()
                if not name:
                    skipped += 1
                    continue

                tariff = float(str(row.get("tariff", 0)).replace(",", "."))
                commission = float(str(row.get("commission", 0)).replace(",", "."))
                if tariff <= 0 or commission < 0:
                    skipped += 1
                    continue

                existing = data_manager.data["insurance_types"].get(str(tid))
                if existing:
                    data_manager.data["insurance_types"][str(tid)].update({
                        "name": name, "tariff": tariff, "commission": commission
                    })
                    updated += 1
                else:
                    data_manager.data["insurance_types"][str(tid)] = {
                        "id": tid, "name": name,
                        "tariff": tariff, "commission": commission
                    }
                    added += 1
            except Exception:
                skipped += 1
                continue

    data_manager.recalculate_next_ids()
    return True, f"Добавлено: {added}, обновлено: {updated}, пропущено: {skipped}"


# ============================================================
#                       TXT: ОТЧЁТ
# ============================================================

def export_report_txt(data_manager, filename="report.txt"):
    """Текстовый отчёт по базе."""
    lines = [
        "=" * 60,
        "ОТЧЁТ ПО СИСТЕМЕ СТРАХОВОЙ КОМПАНИИ",
        f"Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}",
        "=" * 60, "",
    ]

    branches = data_manager.get_branches()
    lines.append(f"ФИЛИАЛЫ ({len(branches)}):")
    for b in branches:
        lines.append(f"  [{b.id}] {b.name} — {b.address}")
    lines.append("")

    types = data_manager.get_types()
    lines.append(f"ВИДЫ СТРАХОВАНИЯ ({len(types)}):")
    for t in types:
        lines.append(f"  [{t.id}] {t.name} — тариф {t.tariff}%, комиссия {t.commission}%")
    lines.append("")

    agents = data_manager.get_agents()
    lines.append(f"АГЕНТЫ ({len(agents)}):")
    for a in agents:
        lines.append(f"  [{a.id}] {a.full_name} (филиал {a.branch_id})")
    lines.append("")

    clients = data_manager.get_clients()
    lines.append(f"КЛИЕНТЫ ({len(clients)}):")
    for c in clients:
        lines.append(f"  [{c.id}] {c.full_name} — {c.phone}")
    lines.append("")

    contracts = data_manager.get_contracts()
    total_payment = sum(c.payment for c in contracts)
    total_commission = sum(c.commission for c in contracts)
    lines.append(f"ДОГОВОРЫ ({len(contracts)}):")
    lines.append(f"  Сумма платежей:   {total_payment:,.2f} руб.")
    lines.append(f"  Сумма комиссий:   {total_commission:,.2f} руб.")
    lines.append("")

    # Проверка ссылочной целостности в отчёте
    problems = data_manager.check_integrity()
    if problems:
        lines.append(f"⚠ ПРОБЛЕМЫ ЦЕЛОСТНОСТИ ({len(problems)}):")
        for p in problems[:20]:
            lines.append(f"  - {p}")
        if len(problems) > 20:
            lines.append(f"  ... и ещё {len(problems) - 20}")
    else:
        lines.append("✅ Ссылочная целостность: проблем не обнаружено")

    with open(filename, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return filename


# ============================================================
#                       ЭКСПОРТ ВСЕГО
# ============================================================

def export_all(data_manager, folder="export"):
    """Экспорт всех форматов в папку."""
    if not os.path.exists(folder):
        os.makedirs(folder)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    results = {}

    results["json"] = export_json(
        data_manager, os.path.join(folder, f"full_{stamp}.json"))
    results["clients"] = export_clients_csv(
        data_manager, os.path.join(folder, f"clients_{stamp}.csv"))
    results["contracts"] = export_contracts_csv(
        data_manager, os.path.join(folder, f"contracts_{stamp}.csv"))
    results["types"] = export_types_csv(
        data_manager, os.path.join(folder, f"types_{stamp}.csv"))
    results["report"] = export_report_txt(
        data_manager, os.path.join(folder, f"report_{stamp}.txt"))

    return results