# -*- coding: utf-8 -*-
"""Тестирование модулей data_io и data_validator."""

import os
import csv
from data_manager import DataManager
from data_io import (
    export_json, import_json,
    export_clients_csv, import_clients_csv,
    export_contracts_csv,
    export_report_txt, export_all
)
from data_validator import (
    validate_client_manual,
    validate_contract_manual,
    validate_client_row_auto,
    validate_contract_row_auto,
    validate_json_structure_auto,
    validate_and_fix_client_row,
    validate_and_fix_date,
    validate_and_fix_sum,
)


def banner(text):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def main():
    dm = DataManager("data_test.json")

    passed = 0
    failed = 0

    def check(name, condition):
        nonlocal passed, failed
        if condition:
            print(f"  ✅ {name}")
            passed += 1
        else:
            print(f"  ❌ {name}")
            failed += 1

    # ------------------------------------------------------------
    banner("1. Экспорт JSON")
    # ------------------------------------------------------------
    f = export_json(dm, "test_out.json")
    check("Файл создан", os.path.exists(f))
    check("В файле есть export_info",
          '"export_info"' in open(f, encoding="utf-8").read())

    # ------------------------------------------------------------
    banner("2. Импорт JSON")
    # ------------------------------------------------------------
    ok, msg = import_json(dm, "test_out.json")
    check("Импорт успешен", ok)
    check("Клиентов восстановлено", len(dm.get_clients()) > 0)

    # ------------------------------------------------------------
    banner("3. CSV клиентов")
    # ------------------------------------------------------------
    f = export_clients_csv(dm, "test_clients.csv")
    check("Файл создан", os.path.exists(f))

    # Добавим нового клиента
    with open("test_new_clients.csv", "w", encoding="utf-8-sig", newline="") as fp:
        w = csv.writer(fp, delimiter=";")
        w.writerow(["id", "last_name", "first_name", "patronymic", "address", "phone"])
        w.writerow(["100", "Тестов", "Тест", "Тестович", "ул. Тестовая 1", "89001234567"])

    before = len(dm.get_clients())
    ok, msg = import_clients_csv(dm, "test_new_clients.csv")
    after = len(dm.get_clients())
    check("Импорт клиента успешен", ok)
    check("Клиентов стало больше", after > before)

    # ------------------------------------------------------------
    banner("4. CSV договоров")
    # ------------------------------------------------------------
    f = export_contracts_csv(dm, "test_contracts.csv")
    check("Файл создан", os.path.exists(f))

    # ------------------------------------------------------------
    banner("5. TXT отчёт")
    # ------------------------------------------------------------
    f = export_report_txt(dm, "test_report.txt")
    check("Файл создан", os.path.exists(f))
    content = open(f, encoding="utf-8").read()
    check("Содержит 'ФИЛИАЛЫ'", "ФИЛИАЛЫ" in content)
    check("Содержит 'АГЕНТЫ'", "АГЕНТЫ" in content)
    check("Содержит 'ДОГОВОРЫ'", "ДОГОВОРЫ" in content)

    # ------------------------------------------------------------
    banner("6. export_all")
    # ------------------------------------------------------------
    results = export_all(dm, "test_export")
    check("JSON создан", os.path.exists(results["json"]))
    check("CSV клиентов создан", os.path.exists(results["clients"]))
    check("CSV договоров создан", os.path.exists(results["contracts"]))
    check("TXT создан", os.path.exists(results["report"]))

    # ------------------------------------------------------------
    banner("7. Валидация клиента — корректные данные")
    # ------------------------------------------------------------
    r = validate_client_manual(
        "Иванов", "Иван", "Иванович",
        "ул. Ленина 1", "89001234567"
    )
    check("Ошибок нет", r.is_valid())
    check("Предупреждений нет", len(r.warnings) == 0)

    # ------------------------------------------------------------
    banner("8. Валидация клиента — пустые поля")
    # ------------------------------------------------------------
    r = validate_client_manual("", "", "", "", "")
    check("Есть ошибки", not r.is_valid())
    check("Ошибок 2 (Фамилия, Имя)", len(r.errors) == 2)

    # ------------------------------------------------------------
    banner("9. Валидация клиента — цифры в фамилии")
    # ------------------------------------------------------------
    r = validate_client_manual("Иванов123", "Иван", "", "", "8900")
    check("Есть ошибки", not r.is_valid())

    # ------------------------------------------------------------
    banner("10. Валидация договора — корректно")
    # ------------------------------------------------------------
    r = validate_contract_manual(500000, 1, 1, 1, 1)
    check("Ошибок нет", r.is_valid())

    # ------------------------------------------------------------
    banner("11. Валидация договора — отрицательная сумма")
    # ------------------------------------------------------------
    r = validate_contract_manual(-100, 1, 1, 1, 1)
    check("Есть ошибки", not r.is_valid())

    # ------------------------------------------------------------
    banner("12. Автоматический режим — строка клиента")
    # ------------------------------------------------------------
    row = {"id": "1", "last_name": "Иванов", "first_name": "Иван",
           "patronymic": "Иванович", "phone": "89001234567"}
    r = validate_client_row_auto(row, row_num=2)
    check("Ошибок нет", r.is_valid())

    # ------------------------------------------------------------
    banner("13. Автоматический режим — пустая фамилия")
    # ------------------------------------------------------------
    row = {"id": "2", "last_name": "", "first_name": "Иван",
           "patronymic": "", "phone": "89001234567"}
    r = validate_client_row_auto(row, row_num=3)
    check("Есть ошибки", not r.is_valid())

    # ------------------------------------------------------------
    banner("14. Автоматический режим — ссылочная целостность")
    # ------------------------------------------------------------
    row = {"id": "5", "sum_insured": "100000", "client_id": "999",
           "agent_id": "999", "insurance_type_id": "1"}
    r = validate_contract_row_auto(row, row_num=4,
                                     known_clients={"1", "2"},
                                     known_agents={"1", "2"},
                                     known_types={"1", "2", "3"})
    check("Ошибок 2 (client_id, agent_id)", len(r.errors) == 2)

    # ------------------------------------------------------------
    banner("15. Автоматический режим — JSON структура")
    # ------------------------------------------------------------
    data = {"branches": {}, "insurance_types": {},
            "agents": {}, "clients": [], "contracts": []}
    r = validate_json_structure_auto(data)
    check("Ошибок нет", r.is_valid())

    data = {"branches": {}}  # не хватает ключей
    r = validate_json_structure_auto(data)
    check("Есть ошибки", not r.is_valid())

    # ------------------------------------------------------------
    banner("16. Полуавтоматический режим — клиент")
    # ------------------------------------------------------------
    raw = {"id": "6", "last_name": "НОВИКОВ",
           "first_name": "дмитрий", "patronymic": "СЕРГЕЕВИЧ",
           "address": "", "phone": "+7(900)123-45-67"}
    fixed, r = validate_and_fix_client_row(raw, row_num=2)
    check("Фамилия Title Case", fixed["last_name"] == "Новиков")
    check("Имя Title Case", fixed["first_name"] == "Дмитрий")
    check("Телефон нормализован", fixed["phone"].startswith("8"))
    check("Адрес — дефолт", fixed["address"] == "Не указан")
    check("Есть исправления", len(r.fixed) >= 3)

    # ------------------------------------------------------------
    banner("17. Полуавтоматический режим — даты")
    # ------------------------------------------------------------
    d, r = validate_and_fix_date("2026-01-15")
    check("Дата нормализована", d == "15.01.2026")

    d, r = validate_and_fix_date("15/01/2026")
    check("Дата нормализована", d == "15.01.2026")

    d, r = validate_and_fix_date("январь 2026")
    check("Дата не распознана → предупреждение", len(r.warnings) == 1)

    # ------------------------------------------------------------
    banner("18. Полуавтоматический режим — суммы")
    # ------------------------------------------------------------
    v, r = validate_and_fix_sum("500000.0")
    check("Сумма нормализована", v == 500000.0)

    v, r = validate_and_fix_sum("-100")
    check("Отрицательная → 0 + warning", v == 0.0 and len(r.warnings) == 1)

    v, r = validate_and_fix_sum("много")
    check("Нечисло → ошибка", not r.is_valid())

    # ------------------------------------------------------------
    banner("ИТОГО")
    # ------------------------------------------------------------
    total = passed + failed
    print(f"\n  Пройдено:   {passed}/{total}")
    print(f"  Провалено:  {failed}/{total}")
    print(f"  Статус:     {'✅ ВСЁ ХОРОШО' if failed == 0 else '❌ ЕСТЬ ОШИБКИ'}")

    # Уборка
    for f in ["test_out.json", "test_clients.csv", "test_new_clients.csv",
              "test_contracts.csv", "test_report.txt"]:
        if os.path.exists(f):
            os.remove(f)

    print(f"\n  Файлы экспорта в папке 'test_export/' — оставлены.")


if __name__ == "__main__":
    main()