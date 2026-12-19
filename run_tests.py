# -*- coding: utf-8 -*-
"""
Комплект модульных тестов (unittest) для информационной системы страховой компании.
Включает проверки базовой логики и тесты граничных случаев для выявления реальных ошибок в коде.
Запуск: python run_tests.py
"""

import csv
import json
import os
import sys
import tempfile
import unittest

import theme
from calculator import Calculator
from data_io import (
    export_all,
    export_clients_csv,
    export_contracts_csv,
    export_json,
    export_report_txt,
    export_types_csv,
    import_clients_csv,
    import_json,
    import_types_csv,
)
from data_manager import DataManager
from data_validator import (
    validate_agent_manual,
    validate_and_fix_client_row,
    validate_and_fix_date,
    validate_and_fix_sum,
    validate_client_manual,
    validate_client_row_auto,
    validate_contract_manual,
    validate_contract_row_auto,
    validate_json_structure_auto,
)
from models import Agent, Branch, Client, Contract


def create_sample_dm(db_path: str) -> DataManager:
    """Создаёт изолированную тестовую базу данных в указанном файле."""
    dm = DataManager(db_path)
    dm.data = {
        "branches": {
            "1": {
                "id": 1,
                "name": "Филиал «Центральный»",
                "address": "г. Красноярск, ул. Мира 10",
                "phone": "8(391)200-10-10",
                "manager_name": "Иванов Иван Иванович",
                "manager_phone": "89001112233",
            }
        },
        "insurance_types": {
            "1": {
                "id": 1,
                "name": "Страхование автотранспорта от угона",
                "tariff": 5.0,
                "commission": 10.0,
            }
        },
        "agents": {
            "1": {
                "id": 1,
                "last_name": "Борисов",
                "first_name": "Сергей",
                "patronymic": "Олегович",
                "address": "ул. Гагарина 16",
                "phone": "89031616144",
                "branch_id": 1,
            }
        },
        "clients": {
            "1": {
                "id": 1,
                "last_name": "Макаров",
                "first_name": "Сергей",
                "patronymic": "Иванович",
                "address": "пр. Мира 10",
                "phone": "89627183933",
            }
        },
        "contracts": [
            {
                "id": 1,
                "date": "15.01.2026",
                "client_id": 1,
                "agent_id": 1,
                "branch_id": 1,
                "insurance_type_id": 1,
                "sum_insured": 500000.0,
                "tariff": 5.0,
                "payment": 25000.0,
                "commission": 2500.0,
            }
        ],
        "next_ids": {
            "branch": 2,
            "type": 2,
            "agent": 2,
            "client": 2,
            "contract": 2,
        },
        "settings": {"theme": "Зелёная (по умолчанию)"},
    }
    dm.save()
    return dm


class BaseDBTestCase(unittest.TestCase):
    """Базовый класс с временной директорией — основная база data.json не затрагивается."""

    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp_dir.name, "test_data.json")
        self.dm = create_sample_dm(self.db_path)

    def tearDown(self):
        self.tmp_dir.cleanup()


class TestCalculator(unittest.TestCase):
    """1. Тесты расчётного модуля (calculator.py)."""

    def test_01_calculate_payment(self):
        """Расчёт страхового платежа по сумме и тарифу"""
        self.assertEqual(
            Calculator.calculate_payment(500000, 5.0),
            25000.0,
            msg="Неверный расчёт платежа для суммы 500 000 руб. и тарифа 5%",
        )
        self.assertEqual(
            Calculator.calculate_payment(150000, 2.5),
            3750.0,
            msg="Неверный расчёт платежа для суммы 150 000 руб. и тарифа 2.5%",
        )

    def test_02_calculate_commission(self):
        """Расчёт комиссионного вознаграждения агента"""
        self.assertEqual(
            Calculator.calculate_commission(25000.0, 10.0),
            2500.0,
            msg="Неверный расчёт комиссии 10% от 25 000 руб.",
        )
        self.assertEqual(
            Calculator.calculate_commission(3750.0, 9.0),
            337.5,
            msg="Неверный расчёт комиссии 9% от 3 750 руб.",
        )

    def test_03_agent_salary_and_branch_total(self):
        """Агрегация зарплаты агента и суммарных платежей филиала"""
        contracts = [
            Contract(1, "15.01.2026", 1, 1, 1, 1, 500000, 5.0, 25000.0, 2500.0),
            Contract(2, "20.01.2026", 1, 1, 1, 2, 100000, 3.0, 3000.0, 240.0),
            Contract(3, "25.01.2026", 2, 2, 2, 1, 200000, 5.0, 10000.0, 1000.0),
        ]
        self.assertEqual(
            Calculator.agent_salary(1, contracts),
            2740.0,
            msg="Неверная итоговая зарплата агента ID=1",
        )
        self.assertEqual(
            Calculator.branch_total(1, contracts),
            28000.0,
            msg="Неверная сумма платежей по филиалу ID=1",
        )

    def test_04_validate_sum(self):
        """Проверка корректного и ошибочного ввода страховой суммы"""
        self.assertEqual(
            Calculator.validate_sum("150000,50"),
            150000.5,
            msg="Сумма с запятой должна корректно преобразовываться в float",
        )
        with self.assertRaises(ValueError, msg="Отрицательная сумма должна вызывать ValueError"):
            Calculator.validate_sum("-500")
        with self.assertRaises(ValueError, msg="Текст вместо числа должен вызывать ValueError"):
            Calculator.validate_sum("abc")

    def test_05_format_money_and_words(self):
        """Форматирование денежной суммы и перевод в пропись"""
        self.assertEqual(Calculator.format_money(25000.5), "25 000,50")
        self.assertEqual(
            Calculator.sum_to_words(25000.50),
            "Двадцать пять тысяч рублей 50 копеек",
        )
        self.assertEqual(Calculator.sum_to_words(0), "Ноль рублей 00 копеек")


class TestModels(unittest.TestCase):
    """2. Тесты моделей данных (models.py)."""

    def test_06_branch_defaults_and_serialization(self):
        """Сериализация Branch и значения по умолчанию для руководителя"""
        raw = {"id": 1, "name": "Центральный", "address": "ул. Мира 10", "phone": "200-10-10"}
        branch = Branch.from_dict(raw)
        self.assertEqual(branch.manager_name, "Не назначен")
        self.assertEqual(branch.manager_phone, "Не указан")
        self.assertEqual(branch.to_dict()["name"], "Центральный")

    def test_07_client_and_agent_full_name(self):
        """Формирование свойства full_name у Client и Agent"""
        client = Client(1, "Иванов", "Иван", "Иванович", "ул. Мира 1", "89001234567")
        agent = Agent(2, "Петрова", "Анна", "Сергеевна", "ул. Ленина 2", "89007654321", 1)
        self.assertEqual(client.full_name, "Иванов Иван Иванович")
        self.assertEqual(agent.full_name, "Петрова Анна Сергеевна")


class TestBranchesAndTypesCRUD(BaseDBTestCase):
    """3. Тесты CRUD для филиалов и видов страхования (data_manager.py)."""

    def test_08_add_and_update_branch(self):
        """Добавление и редактирование филиала"""
        bid = self.dm.add_branch(
            "Филиал «Северный»", "ул. Ленина 25", "8(391)200-20-20", "Петров П.П.", "89002223344"
        )
        self.assertEqual(bid, 2)
        ok = self.dm.update_branch(
            bid, "Филиал «Северный-2»", "ул. Ленина 27", "8(391)200-20-21", "Петров П.П.", "89002223344"
        )
        self.assertTrue(ok)
        self.assertEqual(self.dm.get_branch(bid).name, "Филиал «Северный-2»")

    def test_09_delete_branch_protected_and_free(self):
        """Защита от удаления занятого филиала и удаление свободного"""
        ok_used, _ = self.dm.delete_branch(1)
        self.assertFalse(ok_used)

        free_bid = self.dm.add_branch("Филиал «Тест»", "ул. Тестовая 1", "8(391)000-00-00", "—", "—")
        ok_free, _ = self.dm.delete_branch(free_bid)
        self.assertTrue(ok_free)
        self.assertIsNone(self.dm.get_branch(free_bid))

    def test_10_add_and_update_insurance_type(self):
        """Добавление и обновление вида страхования"""
        tid = self.dm.add_type("Страхование жизни", 6.0, 15.0)
        self.assertEqual(tid, 2)
        ok = self.dm.update_type(tid, "Страхование жизни Плюс", 6.5, 14.0)
        self.assertTrue(ok)
        self.assertEqual(self.dm.get_type(tid).tariff, 6.5)

    def test_11_delete_insurance_type_protected_and_free(self):
        """Запрет удаления вида страхования с договорами и удаление свободного"""
        ok_used, _ = self.dm.delete_type(1)
        self.assertFalse(ok_used)

        free_tid = self.dm.add_type("Временный вид", 2.0, 5.0)
        ok_free, _ = self.dm.delete_type(free_tid)
        self.assertTrue(ok_free)
        self.assertIsNone(self.dm.get_type(free_tid))


class TestClientsAgentsContracts(BaseDBTestCase):
    """4. Тесты клиентов, агентов, договоров и целостности БД (data_manager.py)."""

    def test_12_client_crud_and_cascade_delete(self):
        """Добавление, редактирование и каскадное удаление клиента с договорами"""
        cid = self.dm.add_client("Орлов", "Артём", "Владимирович", "ул. Мира 12", "89088252356")
        self.dm.update_client(cid, "Орлов", "Артём", "Владимирович", "ул. Мира 15", "89088252356")
        self.assertEqual(self.dm.get_client(cid).address, "ул. Мира 15")

        self.dm.delete_client(1)
        self.assertIsNone(self.dm.get_client(1))
        self.assertEqual(len(self.dm.get_contracts()), 0)

    def test_13_agent_crud_and_cascade_delete(self):
        """Добавление, редактирование и каскадное удаление агента"""
        aid = self.dm.add_agent("Козлова", "Екатерина", "Сергеевна", "ул. Ленина 5", "89336529509", 1)
        self.dm.update_agent(aid, "Козлова", "Екатерина", "Сергеевна", "ул. Ленина 8", "89336529509", 1)
        self.assertEqual(self.dm.get_agent(aid).address, "ул. Ленина 8")

        self.dm.delete_agent(1)
        self.assertIsNone(self.dm.get_agent(1))
        self.assertEqual(len(self.dm.get_contracts()), 0)

    def test_14_add_contract_and_invalid_type(self):
        """Оформление договора с авторасчётом и отказ при неверном виде страхования"""
        contract = self.dm.add_contract(
            client_id=1, agent_id=1, branch_id=1, insurance_type_id=1, sum_insured=200000
        )
        self.assertIsNotNone(contract)
        self.assertEqual(contract.payment, 10000.0)
        self.assertEqual(contract.commission, 1000.0)

        bad_contract = self.dm.add_contract(
            client_id=1, agent_id=1, branch_id=1, insurance_type_id=999, sum_insured=200000
        )
        self.assertIsNone(bad_contract)

    def test_15_check_integrity(self):
        """Проверка ссылочной целостности: чистая база и «висячие» ссылки"""
        self.assertEqual(self.dm.check_integrity(), [])

        self.dm.data["contracts"].append({
            "id": 99,
            "date": "01.02.2026",
            "client_id": 777,
            "agent_id": 888,
            "branch_id": 1,
            "insurance_type_id": 1,
            "sum_insured": 100000,
            "tariff": 5.0,
            "payment": 5000.0,
            "commission": 500.0,
        })
        problems = self.dm.check_integrity()
        self.assertEqual(len(problems), 2)

    def test_16_recalculate_next_ids(self):
        """Пересчёт счётчиков next_ids после внешнего импорта"""
        self.dm.data["clients"]["50"] = {
            "id": 50, "last_name": "Тест", "first_name": "Иван",
            "patronymic": "", "address": "", "phone": "",
        }
        self.dm.recalculate_next_ids()
        self.assertEqual(self.dm.data["next_ids"]["client"], 51)


class TestDataIO(BaseDBTestCase):
    """5. Тесты импорта и экспорта данных (data_io.py)."""

    def test_17_json_export_and_import(self):
        """Полный экспорт и импорт базы данных в JSON"""
        out_json = os.path.join(self.tmp_dir.name, "dump.json")
        export_json(self.dm, out_json)
        self.assertTrue(os.path.exists(out_json))

        ok, _ = import_json(self.dm, out_json)
        self.assertTrue(ok)
        self.assertEqual(len(self.dm.get_clients()), 1)

    def test_18_import_json_missing_file(self):
        """Обработка попытки импорта несуществующего JSON-файла"""
        ok, msg = import_json(self.dm, os.path.join(self.tmp_dir.name, "no_file.json"))
        self.assertFalse(ok)
        self.assertIn("не найден", msg)

    def test_19_clients_csv_export_and_merge_import(self):
        """Экспорт и MERGE-импорт клиентов из CSV"""
        csv_path = os.path.join(self.tmp_dir.name, "clients.csv")
        export_clients_csv(self.dm, csv_path)

        with open(csv_path, "a", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["10", "Новиков", "Дмитрий", "Сергеевич", "ул. Кирова 5", "89005556677"])

        ok, _ = import_clients_csv(self.dm, csv_path)
        self.assertTrue(ok)
        self.assertIsNotNone(self.dm.get_client(10))
        self.assertEqual(self.dm.data["next_ids"]["client"], 11)

    def test_20_types_csv_export_and_merge_import(self):
        """Экспорт и MERGE-импорт видов страхования из CSV"""
        csv_path = os.path.join(self.tmp_dir.name, "types.csv")
        export_types_csv(self.dm, csv_path)

        with open(csv_path, "a", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["5", "Страхование путешествий", "2.0", "10.0"])

        ok, _ = import_types_csv(self.dm, csv_path)
        self.assertTrue(ok)
        self.assertIsNotNone(self.dm.get_type(5))

    def test_21_contracts_csv_txt_report_and_export_all(self):
        """Экспорт договоров CSV, TXT-отчёта и пакетная выгрузка export_all"""
        c_csv = export_contracts_csv(self.dm, os.path.join(self.tmp_dir.name, "contracts.csv"))
        r_txt = export_report_txt(self.dm, os.path.join(self.tmp_dir.name, "report.txt"))
        self.assertTrue(os.path.exists(c_csv))
        self.assertTrue(os.path.exists(r_txt))

        with open(r_txt, "r", encoding="utf-8") as f:
            txt = f.read()
        self.assertIn("ФИЛИАЛЫ", txt)
        self.assertIn("ДОГОВОРЫ", txt)

        export_dir = os.path.join(self.tmp_dir.name, "bundle")
        res = export_all(self.dm, export_dir)
        self.assertEqual(len(res), 5)
        for path in res.values():
            self.assertTrue(os.path.exists(path))


class TestValidation(unittest.TestCase):
    """6. Тесты валидации в трёх режимах (data_validator.py)."""

    def test_22_manual_client_valid_and_invalid(self):
        """Ручной режим: корректный клиент, пустые поля и цифры в ФИО"""
        ok = validate_client_manual("Иванов", "Иван", "Иванович", "ул. Мира 1", "89001234567")
        self.assertTrue(ok.is_valid())
        self.assertEqual(len(ok.warnings), 0)

        empty = validate_client_manual("", "", "", "", "")
        digits = validate_client_manual("Иванов123", "Иван", "", "ул. Мира 1", "89001234567")
        self.assertFalse(empty.is_valid())
        self.assertEqual(len(empty.errors), 2)
        self.assertFalse(digits.is_valid())

    def test_23_manual_agent_and_contract(self):
        """Ручной режим: валидация агента и договора"""
        self.assertTrue(validate_agent_manual("Смирнов", "Олег", "Петрович", 1).is_valid())
        self.assertFalse(validate_agent_manual("", "Олег", "", None).is_valid())
        self.assertTrue(validate_contract_manual(500000, 1, 1, 1, 1).is_valid())
        self.assertFalse(validate_contract_manual(-100, 1, 1, 1, 1).is_valid())

    def test_24_auto_csv_and_json_structure(self):
        """Автоматический режим: строки CSV и структура JSON"""
        r_cl = validate_client_row_auto(
            {"id": "1", "last_name": "Петров", "first_name": "Иван", "phone": "89001112233"}, 2
        )
        self.assertTrue(r_cl.is_valid())

        r_ct = validate_contract_row_auto(
            {"sum_insured": "100000", "client_id": "99", "agent_id": "99", "insurance_type_id": "1"},
            row_num=3,
            known_clients={"1"},
            known_agents={"1"},
            known_types={"1"},
        )
        self.assertFalse(r_ct.is_valid())
        self.assertEqual(len(r_ct.errors), 2)
        self.assertFalse(validate_json_structure_auto({"branches": {}}).is_valid())

    def test_25_semi_auto_client_normalization(self):
        """Полуавтоматический режим: нормализация ФИО, телефона и пустого адреса"""
        raw = {
            "id": "6",
            "last_name": "НОВИКОВ",
            "first_name": "дмитрий",
            "patronymic": "СЕРГЕЕВИЧ",
            "address": "",
            "phone": "+7(900)123-45-67",
        }
        fixed, r = validate_and_fix_client_row(raw, 2)
        self.assertEqual(fixed["last_name"], "Новиков")
        self.assertEqual(fixed["first_name"], "Дмитрий")
        self.assertEqual(fixed["phone"], "89001234567")
        self.assertEqual(fixed["address"], "Не указан")
        self.assertGreaterEqual(len(r.fixed), 4)

    def test_26_semi_auto_dates_and_sums(self):
        """Полуавтоматический режим: нормализация дат и числовых сумм"""
        d1, _ = validate_and_fix_date("2026-03-15")
        d2, _ = validate_and_fix_date("15/03/2026")
        _, r_bad_date = validate_and_fix_date("март 2026")
        self.assertEqual(d1, "15.03.2026")
        self.assertEqual(d2, "15.03.2026")
        self.assertEqual(len(r_bad_date.warnings), 1)

        s1, _ = validate_and_fix_sum("500000,5")
        s2, r_neg = validate_and_fix_sum("-100")
        _, r_nan = validate_and_fix_sum("много")
        self.assertEqual(s1, 500000.5)
        self.assertEqual(s2, 0.0)
        self.assertEqual(len(r_neg.warnings), 1)
        self.assertFalse(r_nan.is_valid())


class TestTheme(unittest.TestCase):
    """7. Тесты модуля тем оформления (theme.py)."""

    def test_27_apply_valid_and_invalid_theme(self):
        """Переключение темы оформления и обработка неизвестного названия"""
        original = theme.CURRENT_THEME
        try:
            self.assertTrue(theme.apply_theme("Тёмная"))
            self.assertEqual(theme.CURRENT_THEME, "Тёмная")
            self.assertEqual(theme.BG, theme.THEMES["Тёмная"]["BG"])
            self.assertFalse(theme.apply_theme("Несуществующая тема"))
        finally:
            theme.apply_theme(original)


class TestDefectDetection(BaseDBTestCase):
    """8. Поиск реальных дефектов и граничных ошибок в текущей реализации ПО."""

    def test_28_sum_to_words_kopecks_overflow(self):
        """[calculator.py] Переполнение копеек при округлении 10.996 -> 11 руб. 00 коп."""
        self.assertEqual(
            Calculator.sum_to_words(10.996),
            "Одиннадцать рублей 00 копеек",
            msg="Ошибка округления копеек: 100 копеек должны переноситься в +1 рубль",
        )

    def test_29_validate_agent_rejects_digits_in_name(self):
        """[data_validator.py] Запрет цифр в фамилии и имени агента"""
        res = validate_agent_manual("Смирнов123", "Олег", "Петрович", 1)
        self.assertFalse(
            res.is_valid(),
            msg="validate_agent_manual пропускает цифры в фамилии агента («Смирнов123»)",
        )

    def test_30_add_contract_rejects_negative_sum_and_missing_links(self):
        """[data_manager.py] Запрет создания договора с отрицательной суммой и несуществующими ID"""
        contract = self.dm.add_contract(
            client_id=999, agent_id=888, branch_id=777, insurance_type_id=1, sum_insured=-50000
        )
        self.assertIsNone(
            contract,
            msg="add_contract создал некорректный договор с отрицательной суммой и «висячими» ID",
        )

    def test_31_import_clients_csv_rejects_whitespace_names(self):
        """[data_io.py] Пропуск строк CSV, где фамилия состоит только из пробелов"""
        csv_path = os.path.join(self.tmp_dir.name, "bad_clients.csv")
        with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["id", "last_name", "first_name", "patronymic", "address", "phone"])
            w.writerow(["77", "   ", "Иван", "Иванович", "ул. Мира 1", "89001112233"])

        import_clients_csv(self.dm, csv_path)
        self.assertIsNone(
            self.dm.get_client(77),
            msg="import_clients_csv сохранил клиента с пустой фамилией (из пробелов)",
        )

    def test_32_import_json_invalid_section_types(self):
        """[data_io.py] Корректный отказ при неверном типе раздела branches (list вместо dict)"""
        bad_json = os.path.join(self.tmp_dir.name, "bad_types.json")
        with open(bad_json, "w", encoding="utf-8") as f:
            json.dump(
                {"branches": [], "insurance_types": {}, "agents": {}, "clients": {}, "contracts": []},
                f,
            )
        ok, msg = import_json(self.dm, bad_json)
        self.assertFalse(
            ok,
            msg=f"import_json должен вернуть (False, сообщение), а не падать с исключением: {msg}",
        )


if __name__ == "__main__":
    suite = unittest.TestLoader().loadTestsFromModule(__import__(__name__))
    runner = unittest.TextTestRunner(stream=sys.stdout, verbosity=2)
    result = runner.run(suite)

    total = result.testsRun
    errors = len(result.errors)
    failures = len(result.failures)
    passed = total - errors - failures

    print("\n" + "=" * 70)
    print("  РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ")
    print("=" * 70)
    print(f"  Запущено тестов:  {total}")
    print(f"  Успешно:          {passed}")
    print(f"  Провалено (FAIL): {failures}")
    print(f"  Ошибок (ERROR):   {errors}")
    print("=" * 70)

    if result.failures:
        print("\n  НАЙДЕННЫЕ ДЕФЕКТЫ (FAIL):")
        for test, trace in result.failures:
            lines = [ln.strip() for ln in trace.strip().splitlines() if ln.strip()]
            reason = next((ln for ln in lines if ln.startswith("AssertionError:")), lines[-1])
            if lines[-1].startswith(":"):
                reason = f"{reason} {lines[-1]}"
            print(f"  [FAIL] {test.shortDescription()}")
            print(f"         -> {reason}")

    if result.errors:
        print("\n  КРИТИЧЕСКИЕ СБОИ / ИСКЛЮЧЕНИЯ (ERROR):")
        for test, trace in result.errors:
            last_line = trace.strip().splitlines()[-1]
            print(f"  [ERR]  {test.shortDescription()}")
            print(f"         -> {last_line}")

    if errors == 0 and failures == 0:
        print("  ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")