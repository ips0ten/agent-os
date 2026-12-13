"""Behavioral checks for a synthetic finance model; no files, network, or live data."""
from dataclasses import dataclass
import math
import unittest


@dataclass(frozen=True)
class Assumptions:
    currency: str = "USD"
    monthly_fixed_cost: float = 1200
    unit_price: float = 100
    variable_cost_per_unit: float = 40
    starting_cash: float = 5000
    units_per_month: int = 20


def break_even(a: Assumptions):
    contribution = a.unit_price - a.variable_cost_per_unit
    if contribution <= 0:
        raise ValueError("contribution must be positive")
    units = math.ceil(a.monthly_fixed_cost / contribution)
    return units, units * a.unit_price


def forecast(a: Assumptions):
    result = {}
    for name, factor in (("low", 0.8), ("base", 1.0), ("high", 1.2)):
        cash = a.starting_cash
        months = []
        for month in range(1, 13):
            units = round(a.units_per_month * factor)
            receipts = units * a.unit_price
            payments = a.monthly_fixed_cost + units * a.variable_cost_per_unit
            net = receipts - payments
            cash += net
            months.append({"month": month, "units": units, "receipts": receipts,
                           "payments": payments, "net": net, "closing_cash": cash})
        result[name] = months
    return result


def reconcile(bank_rows, ledger_rows):
    """Match exact synthetic transaction IDs and amounts; return unmatched rows."""
    ledger = {row["id"]: row["amount"] for row in ledger_rows}
    matched, unmatched = [], []
    for row in bank_rows:
        if ledger.get(row["id"]) == row["amount"]:
            matched.append(row["id"])
        else:
            unmatched.append(row)
    seen = set(matched)
    unmatched.extend({"id": key, "amount": amount, "source": "ledger"}
                     for key, amount in ledger.items() if key not in seen)
    return matched, unmatched, sum(row["amount"] for row in unmatched)


class FinanceModelTests(unittest.TestCase):
    def test_twelve_months_three_scenarios_and_cash_rollforward(self):
        a = Assumptions()
        models = forecast(a)
        self.assertEqual(set(models), {"low", "base", "high"})
        for months in models.values():
            self.assertEqual(len(months), 12)
            self.assertEqual([m["month"] for m in months], list(range(1, 13)))
            for before, after in zip(months, months[1:]):
                self.assertEqual(after["closing_cash"], before["closing_cash"] + after["net"])
        self.assertLess(models["low"][-1]["closing_cash"], models["base"][-1]["closing_cash"])
        self.assertLess(models["base"][-1]["closing_cash"], models["high"][-1]["closing_cash"])

    def test_break_even_uses_contribution_and_rounds_units_up(self):
        self.assertEqual(break_even(Assumptions()), (20, 2000))
        with self.assertRaisesRegex(ValueError, "contribution"):
            break_even(Assumptions(unit_price=40, variable_cost_per_unit=40))

    def test_reconciliation_exposes_unmatched_difference(self):
        bank = [{"id": "a", "amount": 100}, {"id": "b", "amount": 25}]
        ledger = [{"id": "a", "amount": 100}, {"id": "c", "amount": 30}]
        matched, unmatched, difference = reconcile(bank, ledger)
        self.assertEqual(matched, ["a"])
        self.assertEqual({row["id"] for row in unmatched}, {"b", "c"})
        self.assertEqual(difference, 55)


if __name__ == "__main__":
    unittest.main()
