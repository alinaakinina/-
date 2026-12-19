# -*- coding: utf-8 -*-
"""Расчётный модуль системы страховой компании."""

from typing import List
from models import Contract


class Calculator:

    # ------------------------------------------------------------
    #              РАСЧЁТ ПЛАТЕЖЕЙ И КОМИССИЙ
    # ------------------------------------------------------------
    @staticmethod
    def calculate_payment(sum_insured: float, tariff: float) -> float:
        """Страховой платёж = Страховая сумма × Тариф / 100."""
        return round(sum_insured * tariff / 100.0, 2)

    @staticmethod
    def calculate_commission(payment: float,
                              commission_percent: float) -> float:
        """Комиссия агента = Платёж × Процент комиссии / 100."""
        return round(payment * commission_percent / 100.0, 2)

    @staticmethod
    def agent_salary(agent_id: int,
                     contracts: List[Contract]) -> float:
        """Зарплата агента = сумма комиссий по его договорам."""
        return round(
            sum(c.commission for c in contracts
                if c.agent_id == agent_id),
            2
        )

    @staticmethod
    def branch_total(branch_id: int,
                     contracts: List[Contract]) -> float:
        """Суммарный платёж по филиалу."""
        return round(
            sum(c.payment for c in contracts
                if c.branch_id == branch_id),
            2
        )

    # ------------------------------------------------------------
    #              ПРОВЕРКА ВВОДА
    # ------------------------------------------------------------
    @staticmethod
    def validate_sum(value: str) -> float:
        """Проверяет корректность введённой суммы."""
        try:
            s = float(str(value).replace(",", ".").strip())
        except (ValueError, AttributeError):
            raise ValueError("Введите корректное число")
        if s <= 0:
            raise ValueError("Сумма должна быть положительной")
        return s

    # ------------------------------------------------------------
    #              ФОРМАТИРОВАНИЕ ДЕНЕГ
    # ------------------------------------------------------------
    @staticmethod
    def format_money(value: float) -> str:
        """Форматирует число как '1 000 000,00' (русский формат)."""
        s = f"{value:,.2f}"
        return s.replace(",", " ").replace(".", ",")

    # ------------------------------------------------------------
    #              ПРОПИСЬ СУММЫ СЛОВАМИ
    # ------------------------------------------------------------
    @staticmethod
    def _num_to_words(n: int, female: bool = False) -> str:
        """Преобразует целое число (0..999) в слова."""
        units_m = ["", "один", "два", "три", "четыре", "пять",
                   "шесть", "семь", "восемь", "девять"]
        units_f = ["", "одна", "две", "три", "четыре", "пять",
                   "шесть", "семь", "восемь", "девять"]
        teens = ["десять", "одиннадцать", "двенадцать",
                 "тринадцать", "четырнадцать", "пятнадцать",
                 "шестнадцать", "семнадцать", "восемнадцать",
                 "девятнадцать"]
        tens = ["", "", "двадцать", "тридцать", "сорок",
                "пятьдесят", "шестьдесят", "семьдесят",
                "восемьдесят", "девяносто"]
        hundreds = ["", "сто", "двести", "триста", "четыреста",
                    "пятьсот", "шестьсот", "семьсот",
                    "восемьсот", "девятьсот"]

        parts = []
        h = n // 100
        t = (n % 100) // 10
        u = n % 10

        if h:
            parts.append(hundreds[h])
        if t == 1:
            parts.append(teens[u])
        else:
            if t:
                parts.append(tens[t])
            if u:
                parts.append(units_f[u] if female else units_m[u])
        return " ".join(parts)

    @staticmethod
    def _decline(n: int, forms: tuple) -> str:
        """Выбирает правильную форму слова (1 / 2-4 / 5+)."""
        n_abs = abs(n) % 100
        if 11 <= n_abs <= 19:
            return forms[2]
        n_last = n_abs % 10
        if n_last == 1:
            return forms[0]
        if 2 <= n_last <= 4:
            return forms[1]
        return forms[2]

    @staticmethod
    def sum_to_words(amount: float) -> str:
        """
        Преобразует сумму в пропись.
        Пример: 25000.50 → 'Двадцать пять тысяч рублей 50 копеек'
        """
        rub = int(amount)
        kop = int(round((amount - rub) * 100))

        if rub == 0:
            rub_text = "Ноль"
        else:
            billions = rub // 1_000_000_000
            millions = (rub // 1_000_000) % 1000
            thousands = (rub // 1000) % 1000
            units = rub % 1000

            parts = []

            if billions:
                parts.append(Calculator._num_to_words(billions))
                parts.append(Calculator._decline(
                    billions,
                    ("миллиард", "миллиарда", "миллиардов")))
            if millions:
                parts.append(Calculator._num_to_words(millions))
                parts.append(Calculator._decline(
                    millions,
                    ("миллион", "миллиона", "миллионов")))
            if thousands:
                parts.append(Calculator._num_to_words(
                    thousands, female=True))
                parts.append(Calculator._decline(
                    thousands,
                    ("тысяча", "тысячи", "тысяч")))
            if units:
                parts.append(Calculator._num_to_words(units))

            rub_text = " ".join(parts)
            rub_text = rub_text[0].upper() + rub_text[1:]

        rub_form = Calculator._decline(
            rub, ("рубль", "рубля", "рублей"))
        kop_form = Calculator._decline(
            kop, ("копейка", "копейки", "копеек"))

        return f"{rub_text} {rub_form} {kop:02d} {kop_form}"