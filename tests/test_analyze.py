"""Unit tests for the analysis module (no network needed)."""

import unittest

from watchdog import analyze


class TestSafetyScore(unittest.TestCase):
    def test_healthy_token_scores_high(self):
        result = analyze.safety_score(
            {"gt_score": 92.5, "mint_authority": None,
             "freeze_authority": None, "holders": 1_250_431}
        )
        self.assertEqual(result["label"], "Safe")
        self.assertGreaterEqual(result["score"], 90)
        self.assertEqual(result["flags"], [])

    def test_live_mint_authority_is_flagged(self):
        result = analyze.safety_score(
            {"gt_score": 18.2, "mint_authority": "SomeAuthority",
             "freeze_authority": "SomeAuthority", "holders": 842}
        )
        self.assertEqual(result["label"], "Avoid")
        self.assertLess(result["score"], 45)
        self.assertTrue(any("Mint authority" in f for f in result["flags"]))
        self.assertTrue(any("Freeze authority" in f for f in result["flags"]))

    def test_low_gt_score_penalised(self):
        result = analyze.safety_score({"gt_score": 30.0})
        self.assertEqual(result["label"], "Watch")


class TestConcentration(unittest.TestCase):
    def test_top_heavy_wallet_flagged(self):
        result = analyze.concentration([
            {"value_usd": 900, "symbol": "MOON"},
            {"value_usd": 100, "symbol": "SOL"},
        ])
        self.assertEqual(result["top_symbol"], "MOON")
        self.assertAlmostEqual(result["top_share_pct"], 90.0)
        self.assertIn("Concentration risk", result["flag"])

    def test_empty_wallet(self):
        result = analyze.concentration([])
        self.assertEqual(result["total_usd"], 0.0)


class TestSummarizeWallet(unittest.TestCase):
    def test_totals_and_mover(self):
        summary = analyze.summarize_wallet(
            [{"value_usd": 100, "symbol": "A", "price_24h_change": 5.0},
             {"value_usd": 200, "symbol": "B", "price_24h_change": -12.0}],
            [{"realized_pnl_usd": 10, "unrealized_pnl_usd": -5}],
        )
        self.assertEqual(summary["total_usd"], 300)
        self.assertEqual(summary["biggest_mover"]["symbol"], "B")
        self.assertEqual(summary["realized_pnl_usd"], 10)


if __name__ == "__main__":
    unittest.main()


class TestRealApiShapes(unittest.TestCase):
    """Field shapes verified against CoinGecko docs 2026-12-09."""

    def test_authority_no_is_not_live(self):
        result = analyze.safety_score(
            {"gt_score": 92.5, "mint_authority": "no",
             "freeze_authority": "no", "holders": {"count": 1_250_431}})
        self.assertEqual(result["label"], "Safe")
        self.assertEqual(result["flags"], [])

    def test_authority_yes_and_holders_object(self):
        result = analyze.safety_score(
            {"gt_score": 18.2, "mint_authority": "yes",
             "freeze_authority": "yes", "holders": {"count": 842}})
        self.assertEqual(result["label"], "Avoid")
        self.assertTrue(any("Mint authority" in f for f in result["flags"]))
        self.assertTrue(any("Very few holders" in f for f in result["flags"]))

    def test_extract_real_balances_and_pnl(self):
        from watchdog.cli import _extract_balances, _extract_pnl, \
            _holdings_from_balances
        balances = _extract_balances({"data": {"attributes": {"balances": [
            {"address": "A", "symbol": "SOL", "name": "Solana",
             "balance": None, "balance_raw": "1500000000", "decimals": 9,
             "value_usd": "90.0", "h24_price_change_percentage": "-2.5",
             "total_reserve_in_usd": "1000000"},
            {"address": "B", "symbol": "DUST", "name": "Dust",
             "balance": "5", "value_usd": None,
             "h24_price_change_percentage": None},
        ]}}})
        holdings = _holdings_from_balances(balances)
        self.assertEqual(holdings[0]["symbol"], "SOL")
        self.assertEqual(holdings[0]["balance"], "1.5")
        self.assertEqual(holdings[0]["change_24h_pct"], -2.5)
        self.assertEqual(holdings[1]["value_usd"], 0.0)
        stats, totals = _extract_pnl({"data": {"attributes": {
            "total_realized_pnl_usd": "10.5",
            "total_unrealized_pnl_usd": "-2.25",
            "token_stats": [{"symbol": "SOL",
                             "realized_pnl_usd": "10.5",
                             "unrealized_pnl_usd": None}]}}})
        self.assertEqual(len(stats), 1)
        self.assertEqual(totals, {"realized_pnl_usd": 10.5,
                                  "unrealized_pnl_usd": -2.25})

    def test_null_symbol_dust_token(self):
        # Live 2026-12-09: unknown dust tokens have symbol/name null;
        # they must not render as "None" or crash the HTML brief.
        from watchdog.cli import _holdings_from_balances
        from watchdog import memo
        holdings = _holdings_from_balances([
            {"address": "2MRv5bPobdZHr3tSBKRzgtMkhSd2QeJyZ9jfUjDrmSzh",
             "symbol": None, "name": None, "value_usd": None,
             "h24_price_change_percentage": None, "token_type": "spl"}])
        self.assertTrue(holdings[0]["symbol"].startswith("Unknown (2MRv"))
        holdings[0].update(share_pct=0.0, safety={
            "score": 50, "label": "Watch", "flags": []})
        html = memo.render_html({
            "wallet": "W", "generated_at": "t", "mode": "pro",
            "mock": False,
            "summary": {"total_usd": 0, "holdings_count": 1,
                        "realized_pnl_usd": 0, "unrealized_pnl_usd": 0,
                        "biggest_mover": None},
            "concentration": {"flag": None}, "holdings": holdings})
        self.assertIn("Unknown (2MRv", html)
