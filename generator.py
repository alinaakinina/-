# -*- coding: utf-8 -*-
"""
Генератор тестовых данных для системы страховой компании.
С интерактивным меню: создать базу, пополнить, посмотреть статистику.
"""

import json
import random
import os
import shutil
import sys
from datetime import datetime, timedelta


# ============================================================
#                    СПРАВОЧНИКИ
# ============================================================

BRANCHES = [
    "Филиал «Центральный»",
    "Филиал «Северный»",
    "Филиал «Академгородок»",
    "Филиал «Солнечный»",
]

BRANCH_ADDRESSES = [
    "г. Красноярск, ул. Мира 10",
    "г. Красноярск, ул. Ленина 25",
    "г. Красноярск, пр. Свободный 79",
    "г. Красноярск, ул. 60 лет Октября 90",
]

BRANCH_PHONES = [
    "8(391)200-10-10",
    "8(391)200-20-20",
    "8(391)200-30-30",
    "8(391)200-40-40",
]

INSURANCE_TYPES = [
    ("Страхование автотранспорта от угона",      5.0, 10.0),
    ("Страхование домашнего имущества",          3.0,  8.0),
    ("Добровольное медицинское страхование",     4.0, 12.0),
    ("Страхование жизни",                        6.0, 15.0),
    ("Страхование от несчастных случаев",        2.5,  9.0),
    ("Страхование гражданской ответственности",  3.5, 11.0),
]

LAST_NAMES = [
    "Иванов", "Петров", "Сидоров", "Кузнецов", "Смирнов",
    "Попов", "Васильев", "Соколов", "Михайлов", "Новиков",
    "Фёдоров", "Морозов", "Волков", "Алексеев", "Лебедев",
    "Семёнов", "Егоров", "Павлов", "Козлов", "Степанов",
    "Николаев", "Орлов", "Андреев", "Макаров", "Никитин",
    "Захаров", "Зайцев", "Соловьёв", "Борисов", "Яковлев",
    "Григорьев", "Романов", "Воробьёв", "Сергеев", "Кузьмин",
    "Фролов", "Александров", "Дмитриев", "Королёв", "Гусев",
]

FIRST_NAMES_M = [
    "Иван", "Алексей", "Сергей", "Дмитрий", "Андрей",
    "Михаил", "Павел", "Олег", "Владимир", "Николай",
    "Максим", "Артём", "Роман", "Денис", "Игорь",
]

FIRST_NAMES_F = [
    "Анна", "Мария", "Екатерина", "Ольга", "Татьяна",
    "Елена", "Наталья", "Ирина", "Светлана", "Юлия",
    "Ксения", "Дарья", "Алина", "Виктория", "Полина",
]

PATRONYMIC_M = [
    "Иванович", "Алексеевич", "Сергеевич", "Дмитриевич",
    "Андреевич", "Михайлович", "Павлович", "Олегович",
    "Владимирович", "Николаевич",
]

PATRONYMIC_F = [
    "Ивановна", "Алексеевна", "Сергеевна", "Дмитриевна",
    "Андреевна", "Михайловна", "Павловна", "Олеговна",
    "Владимировна", "Николаевна",
]

STREETS = [
    "ул. Мира", "ул. Ленина", "ул. Свободный", "ул. Гагарина",
    "ул. Кирова", "ул. Партизана Железняка", "ул. Семафорная",
    "ул. 60 лет Октября", "ул. Академгородок", "ул. Солнечная",
    "пр. Мира", "пр. Красноярский рабочий", "ул. Щорса",
]
MANAGER_NAMES = [
    "Иванов Иван Иванович",
    "Смирнова Анна Сергеевна",
    "Кузнецов Дмитрий Алексеевич",
    "Попова Елена Владимировна",
    "Соколов Артем Игоревич",
    "Лебедева Ольга Николаевна",
    "Морозов Павел Андреевич",
    "Волкова Мария Дмитриевна"
]

BRANCH_STREETS = [
    "ул. Мира", "ул. Ленина", "пр. Свободный", "ул. Гагарина",
    "ул. Кирова", "пр. Красноярский рабочий", "ул. 60 лет Октября"
]

def gen_branch_address():
    """Генерирует красивый адрес филиала."""
    street = random.choice(BRANCH_STREETS)
    house = random.randint(1, 100)
    # Если улица начинается с "пр.", оставляем как есть, иначе добавляем "ул." (если нет)
    if not street.startswith(("ул.", "пр.")):
        street = "ул. " + street
    
    # Генерируем номер телефона в формате 8(391)XXX-XX-XX
    phone = f"8(391)2{random.randint(10,99)}-{random.randint(10,99)}-{random.randint(10,99)}"
    
    return f"г. Красноярск, {street} {house}", phone

DATA_FILE = "data.json"
BACKUP_FILE = "data_backup.json"


# ============================================================
#                    ГЕНЕРАТОРЫ ЗНАЧЕНИЙ
# ============================================================

def gen_phone():
    """Генерирует телефон в формате 8(912)897-09-98."""
    code = random.choice(["900", "901", "902", "903", "904",
                           "908", "912", "913", "923", "933", 
                           "960", "961", "962", "963", "964", "965"])
    # Генерируем 7 оставшихся цифр
    num = f"{random.randint(0, 9999999):07d}"
    
    # Форматируем в 8(XXX)XXX-XX-XX
    return f"8({code}){num[0:3]}-{num[3:5]}-{num[5:7]}"


def gen_address():
    street = random.choice(STREETS)
    house = random.randint(1, 150)
    flat = random.randint(1, 300)
    return f"{street} {house}, кв. {flat}"


def gen_name(gender):
    if gender == "m":
        return (random.choice(LAST_NAMES),
                random.choice(FIRST_NAMES_M),
                random.choice(PATRONYMIC_M))
    else:
        return (random.choice(LAST_NAMES) + "а",
                random.choice(FIRST_NAMES_F),
                random.choice(PATRONYMIC_F))


def gen_date(start_year=2025):
    start = datetime(start_year, 1, 1)
    end = datetime(2026, 10, 1)
    delta = end - start
    rnd = random.randint(0, delta.days)
    return (start + timedelta(days=rnd)).strftime("%d.%m.%Y")


# ============================================================
#                    ГЕНЕРАЦИЯ С НУЛЯ
# ============================================================

def generate_full(agents_count=8, clients_count=20, contracts_count=60):
    """Создаёт полный набор данных с нуля."""

def generate_full(agents_count=8, clients_count=20, contracts_count=60):
    """Создаёт полный набор данных с нуля."""

    # Филиалы
    branches = {}
    used_managers = set()
    
    for i, name in enumerate(BRANCHES, start=1):
        # Выбираем уникального руководителя
        while True:
            manager = random.choice(MANAGER_NAMES)
            if manager not in used_managers:
                used_managers.add(manager)
                break
        
        # Генерируем адрес и телефон
        address, phone = gen_branch_address()
        
        branches[str(i)] = {
            "id": i, 
            "name": name,
            "address": address, 
            "phone": phone,
            "manager_name": manager,
            "manager_phone": gen_phone()
        }



    # Виды страхования
    insurance_types = {}
    for i, (name, tariff, commission) in enumerate(
            INSURANCE_TYPES, start=1):
        insurance_types[str(i)] = {
            "id": i, "name": name,
            "tariff": tariff, "commission": commission,
        }

    # Агенты
    agents = {}
    used = set()
    for i in range(1, agents_count + 1):
        while True:
            gender = random.choice(["m", "f"])
            last, first, patr = gen_name(gender)
            key = (last, first, patr)
            if key not in used:
                used.add(key)
                break
        agents[str(i)] = {
            "id": i,
            "last_name": last,
            "first_name": first,
            "patronymic": patr,
            "address": gen_address(),
            "phone": gen_phone(),
            "branch_id": random.randint(1, 4),
        }

    # Клиенты
    clients = {}
    used.clear()
    for i in range(1, clients_count + 1):
        while True:
            gender = random.choice(["m", "f"])
            last, first, patr = gen_name(gender)
            key = (last, first, patr)
            if key not in used:
                used.add(key)
                break
        clients[str(i)] = {
            "id": i,
            "last_name": last,
            "first_name": first,
            "patronymic": patr,
            "address": gen_address(),
            "phone": gen_phone(),
        }

    # Договоры
    contracts = []
    for i in range(1, contracts_count + 1):
        agent_id = random.randint(1, agents_count)
        agent = agents[str(agent_id)]
        branch_id = agent["branch_id"]

        itype_id = random.randint(1, 6)
        itype = insurance_types[str(itype_id)]

        sum_insured = random.choice([
            100000, 150000, 200000, 250000, 300000,
            400000, 500000, 600000, 700000, 800000,
            1000000, 1200000, 1500000,
        ])

        payment = round(sum_insured * itype["tariff"] / 100.0, 2)
        commission = round(payment * itype["commission"] / 100.0, 2)

        contracts.append({
            "id": i,
            "date": gen_date(),
            "client_id": random.randint(1, clients_count),
            "agent_id": agent_id,
            "branch_id": branch_id,
            "insurance_type_id": itype_id,
            "sum_insured": sum_insured,
            "tariff": itype["tariff"],
            "payment": payment,
            "commission": commission,
        })

    return {
        "branches": branches,
        "insurance_types": insurance_types,
        "agents": agents,
        "clients": clients,
        "contracts": contracts,
        "next_ids": {
            "branch": 5,
            "type": 7,
            "agent": agents_count + 1,
            "client": clients_count + 1,
            "contract": contracts_count + 1,
        },
        "settings": {
            "theme": "Зелёная (по умолчанию)",
        },
    }


# ============================================================
#                    ПОПОЛНЕНИЕ
# ============================================================

def load_data():
    if not os.path.exists(DATA_FILE):
        print(f"[!] Файл {DATA_FILE} не найден. Сначала создайте базу.")
        return None
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def backup():
    if os.path.exists(DATA_FILE):
        shutil.copy(DATA_FILE, BACKUP_FILE)
        print(f"[OK] Резервная копия: {BACKUP_FILE}")


def add_agents(data, count):
    next_id = data["next_ids"]["agent"]
    for _ in range(count):
        gender = random.choice(["m", "f"])
        last, first, patr = gen_name(gender)
        data["agents"][str(next_id)] = {
            "id": next_id,
            "last_name": last,
            "first_name": first,
            "patronymic": patr,
            "address": gen_address(),
            "phone": gen_phone(),
            "branch_id": random.randint(1, 4),
        }
        next_id += 1
    data["next_ids"]["agent"] = next_id
    print(f"[OK] Добавлено агентов: {count}")


def add_clients(data, count):
    next_id = data["next_ids"]["client"]
    for _ in range(count):
        gender = random.choice(["m", "f"])
        last, first, patr = gen_name(gender)
        data["clients"][str(next_id)] = {
            "id": next_id,
            "last_name": last,
            "first_name": first,
            "patronymic": patr,
            "address": gen_address(),
            "phone": gen_phone(),
        }
        next_id += 1
    data["next_ids"]["client"] = next_id
    print(f"[OK] Добавлено клиентов: {count}")


def add_contracts(data, count):
    agent_ids = list(data["agents"].keys())
    client_ids = list(data["clients"].keys())

    if not agent_ids or not client_ids:
        print("[!] Нельзя добавить договоры: нет агентов или клиентов.")
        return

    next_id = data["next_ids"]["contract"]
    for _ in range(count):
        agent_id = int(random.choice(agent_ids))
        agent = data["agents"][str(agent_id)]
        branch_id = agent["branch_id"]

        itype_id = random.choice(list(data["insurance_types"].keys()))
        itype = data["insurance_types"][itype_id]

        sum_insured = random.choice([
            100000, 150000, 200000, 250000, 300000,
            400000, 500000, 600000, 700000, 800000,
            1000000, 1200000, 1500000,
        ])

        payment = round(sum_insured * itype["tariff"] / 100.0, 2)
        commission = round(payment * itype["commission"] / 100.0, 2)

        data["contracts"].append({
            "id": next_id,
            "date": gen_date(),
            "client_id": int(random.choice(client_ids)),
            "agent_id": agent_id,
            "branch_id": branch_id,
            "insurance_type_id": int(itype_id),
            "sum_insured": sum_insured,
            "tariff": itype["tariff"],
            "payment": payment,
            "commission": commission,
        })
        next_id += 1

    data["next_ids"]["contract"] = next_id
    print(f"[OK] Добавлено договоров: {count}")


# ============================================================
#                    СТАТИСТИКА
# ============================================================

def show_stats():
    data = load_data()
    if not data:
        return

    print("\n" + "=" * 50)
    print("        СТАТИСТИКА БАЗЫ ДАННЫХ")
    print("=" * 50)
    print(f"  Филиалов:       {len(data['branches'])}")
    print(f"  Видов страх.:   {len(data['insurance_types'])}")
    print(f"  Агентов:        {len(data['agents'])}")
    print(f"  Клиентов:       {len(data['clients'])}")
    print(f"  Договоров:      {len(data['contracts'])}")

    total_pay = sum(c["payment"] for c in data["contracts"])
    total_com = sum(c["commission"] for c in data["contracts"])
    print(f"  Платежи:        {total_pay:,.2f} руб.")
    print(f"  Комиссии:       {total_com:,.2f} руб.")
    print("=" * 50 + "\n")


# ============================================================
#                    МЕНЮ
# ============================================================

def menu():
    while True:
        print("\n" + "=" * 50)
        print("   ГЕНЕРАТОР ДАННЫХ — СИСТЕМА СТРАХОВОЙ КОМПАНИИ")
        print("=" * 50)
        print("  1. Создать базу с нуля (полная перегенерация)")
        print("  2. Пополнить базу (добавить записи)")
        print("  3. Показать статистику")
        print("  4. Восстановить из резервной копии")
        print("  0. Выход")
        print("=" * 50)

        choice = input("Ваш выбор: ").strip()

        if choice == "1":
            try:
                n_agents = int(input("Сколько агентов? [8]: ") or "8")
                n_clients = int(input("Сколько клиентов? [20]: ") or "20")
                n_contracts = int(input("Сколько договоров? [60]: ") or "60")
            except ValueError:
                print("[!] Введите числа.")
                continue

            backup()
            data = generate_full(n_agents, n_clients, n_contracts)
            save_data(data)
            print(f"\n[OK] База создана заново.")
            print(f"     Агентов:   {n_agents}")
            print(f"     Клиентов:  {n_clients}")
            print(f"     Договоров: {n_contracts}")

        elif choice == "2":
            data = load_data()
            if not data:
                continue

            while True:
                print("\n  Что добавить?")
                print("    1. Агентов")
                print("    2. Клиентов")
                print("    3. Договоров")
                print("    0. Назад")
                sub = input("  Ваш выбор: ").strip()

                if sub == "1":
                    try:
                        n = int(input("  Сколько агентов: "))
                    except ValueError:
                        print("  [!] Введите число.")
                        continue
                    backup()
                    add_agents(data, n)
                    save_data(data)

                elif sub == "2":
                    try:
                        n = int(input("  Сколько клиентов: "))
                    except ValueError:
                        print("  [!] Введите число.")
                        continue
                    backup()
                    add_clients(data, n)
                    save_data(data)

                elif sub == "3":
                    try:
                        n = int(input("  Сколько договоров: "))
                    except ValueError:
                        print("  [!] Введите число.")
                        continue
                    backup()
                    add_contracts(data, n)
                    save_data(data)

                elif sub == "0":
                    break
                else:
                    print("  [!] Неверный выбор.")

        elif choice == "3":
            show_stats()

        elif choice == "4":
            if os.path.exists(BACKUP_FILE):
                shutil.copy(BACKUP_FILE, DATA_FILE)
                print(f"[OK] Восстановлено из {BACKUP_FILE}")
            else:
                print("[!] Резервной копии нет.")

        elif choice == "0":
            print("\nДо свидания!")
            sys.exit(0)

        else:
            print("[!] Неверный выбор.")


# ============================================================
#                    ЗАПУСК
# ============================================================

if __name__ == "__main__":
    menu()