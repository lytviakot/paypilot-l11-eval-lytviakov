"""Unit тести для модуля app.engines.fx."""
import unittest
from unittest.mock import patch, MagicMock
from app.engines.fx import FxQuote, mid_rate, quote, transfer_fee


class TestFxQuote(unittest.TestCase):
    """Тести для FxQuote dataclass."""

    def test_fx_quote_creation(self):
        """Тест створення FxQuote."""
        q = FxQuote(
            from_currency="USD",
            to_currency="EUR",
            amount=100.0,
            mid_rate=0.92,
            tier="standard",
            spread_pct=1.5,
            allowance_total_eur=10000.0,
            allowance_used_before_eur=500.0,
            allowance_applied=True,
            gross_amount=92.0,
            spread_amount=1.38,
            final_amount=90.62
        )
        self.assertEqual(q.from_currency, "USD")
        self.assertEqual(q.to_currency, "EUR")
        self.assertEqual(q.amount, 100.0)
        self.assertEqual(q.mid_rate, 0.92)
        self.assertEqual(q.spread_pct, 1.5)

    def test_as_dict_basic(self):
        """Тест перетворення FxQuote в dict з округленням float."""
        q = FxQuote(
            from_currency="USD",
            to_currency="EUR",
            amount=100.123456789,
            mid_rate=0.923456789,
            tier="standard",
            spread_pct=1.567890123,
            allowance_total_eur=10000.987654,
            allowance_used_before_eur=500.123456,
            allowance_applied=True,
            gross_amount=92.345678,
            spread_amount=1.382111,
            final_amount=90.963567
        )
        result = q.as_dict()

        self.assertEqual(result["from_currency"], "USD")
        self.assertEqual(result["to_currency"], "EUR")
        self.assertEqual(result["amount"], 100.123457)
        self.assertEqual(result["mid_rate"], 0.923457)
        self.assertEqual(result["tier"], "standard")
        self.assertEqual(result["spread_pct"], 1.56789)
        self.assertEqual(result["allowance_total_eur"], 10000.987654)
        self.assertEqual(result["allowance_used_before_eur"], 500.123456)
        self.assertEqual(result["allowance_applied"], True)
        self.assertEqual(result["gross_amount"], 92.345678)
        self.assertEqual(result["spread_amount"], 1.382111)
        self.assertEqual(result["final_amount"], 90.963567)

    def test_as_dict_no_floats(self):
        """Тест перетворення з не-float значеннями."""
        q = FxQuote(
            from_currency="GBP",
            to_currency="JPY",
            amount=50.0,
            mid_rate=150.5,
            tier="premium",
            spread_pct=0.0,
            allowance_total_eur=50000.0,
            allowance_used_before_eur=1000.0,
            allowance_applied=False,
            gross_amount=7525.0,
            spread_amount=0.0,
            final_amount=7525.0
        )
        result = q.as_dict()
        self.assertIsInstance(result, dict)
        self.assertEqual(len(result), 12)


@patch('app.engines.fx.policy')
class TestMidRate(unittest.TestCase):
    """Тести для функції mid_rate."""

    def test_mid_rate_basic(self, mock_policy):
        """Тест розрахунку middle rate."""
        mock_policy.RATES_TO_EUR = {
            "USD": 1.1,
            "EUR": 1.0,
            "GBP": 0.85
        }

        result = mid_rate("USD", "EUR")
        self.assertAlmostEqual(result, 1.1, places=5)

    def test_mid_rate_gbp_to_usd(self, mock_policy):
        """Тест rate GBP -> USD."""
        mock_policy.RATES_TO_EUR = {
            "USD": 1.1,
            "EUR": 1.0,
            "GBP": 0.85
        }

        result = mid_rate("GBP", "USD")
        expected = 0.85 / 1.1
        self.assertAlmostEqual(result, expected, places=5)

    def test_mid_rate_same_currency(self, mock_policy):
        """Тест rate для однієї валюти."""
        mock_policy.RATES_TO_EUR = {"EUR": 1.0}

        result = mid_rate("EUR", "EUR")
        self.assertAlmostEqual(result, 1.0, places=5)

    def test_mid_rate_unknown_from_currency(self, mock_policy):
        """Тест помилки для невідомої вихідної валюти."""
        mock_policy.RATES_TO_EUR = {"EUR": 1.0, "USD": 1.1}

        with self.assertRaises(ValueError) as ctx:
            mid_rate("XXX", "EUR")
        self.assertIn("Unknown currency", str(ctx.exception))

    def test_mid_rate_unknown_to_currency(self, mock_policy):
        """Тест помилки для невідомої цільової валюти."""
        mock_policy.RATES_TO_EUR = {"EUR": 1.0, "USD": 1.1}

        with self.assertRaises(ValueError) as ctx:
            mid_rate("USD", "YYY")
        self.assertIn("Unknown currency", str(ctx.exception))


@patch('app.engines.fx.policy')
class TestQuote(unittest.TestCase):
    """Тести для функції quote."""

    def setUp(self):
        """Налаштування mock-даних."""
        self.mock_rates = {
            "USD": 1.1,
            "EUR": 1.0,
            "GBP": 0.85,
            "JPY": 110.0
        }

    def test_quote_within_allowance(self, mock_policy):
        """Тест котирування в межах лімітів."""
        mock_policy.RATES_TO_EUR = self.mock_rates
        mock_policy.TIERS = {"standard", "premium"}
        mock_policy.FX_FREE_MONTHLY_ALLOWANCE_EUR = {
            "standard": 10000.0,
            "premium": 50000.0
        }
        mock_policy.FX_SPREAD_PCT = {
            "standard": 1.5,
            "premium": 0.5
        }
        mock_policy.to_eur = lambda amount, cur: amount / self.mock_rates[cur]

        result = quote(
            amount=100.0,
            from_currency="USD",
            to_currency="EUR",
            tier="standard",
            allowance_used_eur=0.0
        )

        self.assertEqual(result.from_currency, "USD")
        self.assertEqual(result.to_currency, "EUR")
        self.assertEqual(result.amount, 100.0)
        self.assertEqual(result.tier, "standard")
        self.assertEqual(result.spread_pct, 0.0)
        self.assertEqual(result.allowance_applied, True)

    def test_quote_exceeds_allowance(self, mock_policy):
        """Тест котирування поза лімітами."""
        mock_policy.RATES_TO_EUR = self.mock_rates
        mock_policy.TIERS = {"standard", "premium"}
        mock_policy.FX_FREE_MONTHLY_ALLOWANCE_EUR = {
            "standard": 100.0,
            "premium": 50000.0
        }
        mock_policy.FX_SPREAD_PCT = {
            "standard": 1.5,
            "premium": 0.5
        }
        mock_policy.to_eur = lambda amount, cur: amount / self.mock_rates[cur]

        result = quote(
            amount=1000.0,
            from_currency="USD",
            to_currency="EUR",
            tier="standard",
            allowance_used_eur=90.0
        )

        self.assertEqual(result.spread_pct, 1.5)
        self.assertEqual(result.allowance_applied, False)
        self.assertGreater(result.spread_amount, 0.0)

    def test_quote_with_spread_override(self, mock_policy):
        """Тест котирування з перевизначенням спреду."""
        mock_policy.RATES_TO_EUR = self.mock_rates
        mock_policy.TIERS = {"standard"}
        mock_policy.FX_FREE_MONTHLY_ALLOWANCE_EUR = {"standard": 10000.0}
        mock_policy.FX_SPREAD_PCT = {"standard": 1.5}
        mock_policy.to_eur = lambda amount, cur: amount / self.mock_rates[cur]

        result = quote(
            amount=100.0,
            from_currency="USD",
            to_currency="EUR",
            tier="standard",
            spread_pct_override=2.5
        )

        self.assertEqual(result.spread_pct, 2.5)

    def test_quote_partial_allowance(self, mock_policy):
        """Тест partial_allowance - спред тільки на перевищену частину."""
        mock_policy.RATES_TO_EUR = self.mock_rates
        mock_policy.TIERS = {"standard"}
        mock_policy.FX_FREE_MONTHLY_ALLOWANCE_EUR = {"standard": 100.0}
        mock_policy.FX_SPREAD_PCT = {"standard": 1.0}
        mock_policy.to_eur = lambda amount, cur: amount / self.mock_rates[cur]

        result = quote(
            amount=1000.0,
            from_currency="USD",
            to_currency="EUR",
            tier="standard",
            allowance_used_eur=50.0,
            partial_allowance=True
        )

        # Залишок: 100 - 50 = 50 EUR
        # Розмір транзакції: 1000 USD ≈ 909.09 EUR
        # Заповнено спредом: 909.09 - 50 = 859.09 EUR
        # charged_share = 859.09 / 909.09 ≈ 0.9449
        expected_spread = result.gross_amount * (859.09 / 909.09) * 1.0 / 100.0
        self.assertAlmostEqual(result.spread_amount, expected_spread, places=1)

    def test_quote_partial_allowance_zero_amount(self, mock_policy):
        """Тест partial_allowance з нульовою сумою."""
        mock_policy.RATES_TO_EUR = self.mock_rates
        mock_policy.TIERS = {"standard"}
        mock_policy.FX_FREE_MONTHLY_ALLOWANCE_EUR = {"standard": 100.0}
        mock_policy.FX_SPREAD_PCT = {"standard": 1.5}
        mock_policy.to_eur = lambda amount, cur: 0.0 if amount == 0 else amount / self.mock_rates[cur]

        result = quote(
            amount=0.0,
            from_currency="USD",
            to_currency="EUR",
            tier="standard",
            partial_allowance=True
        )

        self.assertEqual(result.gross_amount, 0.0)
        self.assertEqual(result.spread_amount, 0.0)
        self.assertEqual(result.final_amount, 0.0)

    def test_quote_unknown_tier(self, mock_policy):
        """Тест помилки для невідомого тіру."""
        mock_policy.RATES_TO_EUR = self.mock_rates
        mock_policy.TIERS = {"standard", "premium"}

        with self.assertRaises(ValueError) as ctx:
            quote(100.0, "USD", "EUR", "unknown_tier")
        self.assertIn("Unknown tier", str(ctx.exception))

    def test_quote_calculation_accuracy(self, mock_policy):
        """Тест точності розрахунків."""
        mock_policy.RATES_TO_EUR = {"USD": 1.1, "EUR": 1.0}
        mock_policy.TIERS = {"standard"}
        mock_policy.FX_FREE_MONTHLY_ALLOWANCE_EUR = {"standard": 1000.0}
        mock_policy.FX_SPREAD_PCT = {"standard": 2.0}
        mock_policy.to_eur = lambda amount, cur: amount / 1.1

        result = quote(
            amount=100.0,
            from_currency="USD",
            to_currency="EUR",
            tier="standard"
        )

        # rate = 1.1 / 1.0 = 1.1
        # gross = 100 * 1.1 = 110
        # spread = 110 * 2.0 / 100 = 2.2
        # final = 110 - 2.2 = 107.8
        expected_gross = 110.0
        expected_spread = 2.2
        expected_final = 107.8

        self.assertAlmostEqual(result.gross_amount, expected_gross, places=5)
        self.assertAlmostEqual(result.spread_amount, expected_spread, places=5)
        self.assertAlmostEqual(result.final_amount, expected_final, places=5)


@patch('app.engines.fx.policy')
class TestTransferFee(unittest.TestCase):
    """Тести для функції transfer_fee."""

    def test_transfer_fee_basic(self, mock_policy):
        """Тест розрахунку комісії за переводи."""
        mock_policy.TRANSFER_FEES = {
            "sepa": (1.0, 0.1),
            "swift": (5.0, 0.2)
        }

        result = transfer_fee(1000.0, "sepa")

        self.assertEqual(result["transfer_type"], "sepa")
        self.assertEqual(result["amount_eur"], 1000.0)
        self.assertEqual(result["flat_fee_eur"], 1.0)
        self.assertEqual(result["percent_fee"], 0.1)
        self.assertEqual(result["total_fee_eur"], 1.0 + 1000.0 * 0.1 / 100.0)

    def test_transfer_fee_swift(self, mock_policy):
        """Тест комісії SWIFT."""
        mock_policy.TRANSFER_FEES = {
            "sepa": (1.0, 0.1),
            "swift": (5.0, 0.2)
        }

        result = transfer_fee(5000.0, "swift")

        expected = 5.0 + 5000.0 * 0.2 / 100.0
        self.assertEqual(result["total_fee_eur"], expected)
        self.assertEqual(result["percent_fee"], 0.2)

    def test_transfer_fee_zero_amount(self, mock_policy):
        """Тест комісії для нульової суми."""
        mock_policy.TRANSFER_FEES = {
            "sepa": (1.0, 0.1)
        }

        result = transfer_fee(0.0, "sepa")

        self.assertEqual(result["total_fee_eur"], 1.0)

    def test_transfer_fee_rounding(self, mock_policy):
        """Тест округлення комісії до 2 знаків."""
        mock_policy.TRANSFER_FEES = {
            "sepa": (0.5, 0.33)
        }

        result = transfer_fee(123.45, "sepa")

        # 0.5 + 123.45 * 0.33 / 100 = 0.5 + 0.407385 = 0.907385 → 0.91
        expected = round(0.5 + 123.45 * 0.33 / 100.0, 2)
        self.assertEqual(result["total_fee_eur"], expected)

    def test_transfer_fee_unknown_type(self, mock_policy):
        """Тест помилки для невідомого типу переводу."""
        mock_policy.TRANSFER_FEES = {
            "sepa": (1.0, 0.1),
            "swift": (5.0, 0.2)
        }

        with self.assertRaises(ValueError) as ctx:
            transfer_fee(1000.0, "unknown_type")
        self.assertIn("Unknown transfer type", str(ctx.exception))

    def test_transfer_fee_negative_amount(self, mock_policy):
        """Тест комісії для негативної суми (повернення)."""
        mock_policy.TRANSFER_FEES = {
            "sepa": (1.0, 0.1)
        }

        result = transfer_fee(-100.0, "sepa")

        expected = 1.0 + (-100.0) * 0.1 / 100.0
        self.assertEqual(result["total_fee_eur"], expected)


@patch('app.engines.fx.policy')
class TestQuoteIntegration(unittest.TestCase):
    """Інтеграційні тести для функції quote з різними сценаріями."""

    def setUp(self):
        """Налаштування mock-даних."""
        self.mock_rates = {
            "USD": 1.1,
            "EUR": 1.0,
            "GBP": 0.85,
            "CHF": 0.95,
            "JPY": 110.0
        }

    def test_multiple_conversions_sequence(self, mock_policy):
        """Тест послідовних конвертацій з урахуванням ліміту."""
        mock_policy.RATES_TO_EUR = self.mock_rates
        mock_policy.TIERS = {"standard"}
        mock_policy.FX_FREE_MONTHLY_ALLOWANCE_EUR = {"standard": 1000.0}
        mock_policy.FX_SPREAD_PCT = {"standard": 1.5}
        mock_policy.to_eur = lambda amount, cur: amount / self.mock_rates[cur]

        # Перша конвертація - в межах лімітів
        result1 = quote(100.0, "USD", "EUR", "standard", allowance_used_eur=0.0)
        self.assertEqual(result1.spread_pct, 0.0)

        # Друга конвертація - також в межах
        used_after_first = 100.0 / self.mock_rates["USD"]
        result2 = quote(500.0, "GBP", "USD", "standard", allowance_used_eur=used_after_first)
        self.assertEqual(result2.spread_pct, 0.0)

        # Третя конвертація - вже поза лімітами
        used_after_second = used_after_first + 500.0 / self.mock_rates["GBP"]
        result3 = quote(600.0, "CHF", "JPY", "standard", allowance_used_eur=used_after_second)
        self.assertEqual(result3.spread_pct, 1.5)

    def test_all_currencies_with_premium_tier(self, mock_policy):
        """Тест всіх валютних пар з premium тіром."""
        mock_policy.RATES_TO_EUR = self.mock_rates
        mock_policy.TIERS = {"premium"}
        mock_policy.FX_FREE_MONTHLY_ALLOWANCE_EUR = {"premium": 50000.0}
        mock_policy.FX_SPREAD_PCT = {"premium": 0.5}
        mock_policy.to_eur = lambda amount, cur: amount / self.mock_rates[cur]

        for from_cur in ["USD", "GBP", "CHF"]:
            for to_cur in ["EUR", "JPY"]:
                if from_cur != to_cur:
                    result = quote(100.0, from_cur, to_cur, "premium")
                    self.assertEqual(result.tier, "premium")
                    self.assertEqual(result.spread_pct, 0.0)


if __name__ == "__main__":
    unittest.main()
