"""Solana Wallet Watchdog — command line interface.

Usage:
  python -m watchdog.cli ping
  python -m watchdog.cli watch [--mock] <wallet-address>
  python -m watchdog.cli token [--mock] <token-address>
  python -m watchdog.cli trending [--mock]

Without COINGECKO_API_KEY the agent runs in demo mode: free CoinGecko
endpoints are called live, and Analyst-only endpoints (wallet balances
/ PnL) fall back to clearly-labelled mock data. With a key it uses the
Pro API and live wallet data.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from . import analyze, memo
from .coingecko import (
    WRAPPED_SOL,
    AnalystRequiredError,
    CoinGeckoClient,
    CoinGeckoError,
)
from .config import Settings
from .mock_data import (
    MOCK_BALANCES,
    MOCK_PNL,
    MOCK_TOKEN_INFO,
    MOCK_TRENDING_POOLS,
    MOCK_WALLET,
)
from .solana_rpc import SolanaRpcClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BRIEFS_DIR = PROJECT_ROOT / "briefs"


def _load_dotenv() -> None:
    env_file = PROJECT_ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, _, value = line.partition("=")
                os.environ.setdefault(key.strip(), value.strip())


def _extract_balances(payload: dict) -> list[dict]:
    """Real API: data.attributes.balances[]; fixtures may use data[]."""
    data = payload.get("data") if isinstance(payload, dict) else None
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        attrs = data.get("attributes") or {}
        if isinstance(attrs.get("balances"), list):
            return attrs["balances"]
    return []


def _extract_pnl(payload: dict) -> tuple[list[dict], dict | None]:
    """Real API: data.attributes.token_stats[] + total_*_pnl_usd fields."""
    data = payload.get("data") if isinstance(payload, dict) else None
    if isinstance(data, list):
        return data, None
    if isinstance(data, dict):
        attrs = data.get("attributes") or {}
        stats = attrs.get("token_stats")
        totals = None
        if attrs.get("total_realized_pnl_usd") is not None:
            try:
                totals = {
                    "realized_pnl_usd": round(
                        float(attrs["total_realized_pnl_usd"]), 2),
                    "unrealized_pnl_usd": round(
                        float(attrs.get("total_unrealized_pnl_usd") or 0), 2),
                }
            except (TypeError, ValueError):
                totals = None
        return (stats if isinstance(stats, list) else []), totals
    return [], None


def _holdings_from_balances(balances: list[dict]) -> list[dict]:
    out = []
    for b in balances:
        if not isinstance(b, dict):
            continue
        try:
            value = float(b.get("value_usd") or 0)
            # Real field is h24_price_change_percentage; fixture used
            # price_24h_change. value_usd/change may be null (unpriced).
            change = float(
                b.get("h24_price_change_percentage")
                if b.get("h24_price_change_percentage") is not None
                else b.get("price_24h_change") or 0
            )
            reserve = b.get("total_reserve_in_usd")
            liquidity = float(reserve) if reserve is not None else None
        except (TypeError, ValueError):
            value, change, liquidity = 0.0, 0.0, None
        balance = b.get("balance")
        if balance is None and b.get("balance_raw") is not None:
            # balance can be null; balance_raw + decimals is the fallback
            try:
                balance = str(
                    int(b["balance_raw"]) / 10 ** int(b.get("decimals") or 0))
            except (TypeError, ValueError):
                balance = ""
        address = b.get("address") or ""
        # Real API returns symbol/name = null for unknown dust tokens.
        symbol = b.get("symbol") or b.get("name") or (
            f"Unknown ({address[:4]}…{address[-4:]})" if address else "?")
        out.append(
            {
                "address": address,
                "symbol": symbol,
                "name": b.get("name") or "",
                "balance": balance or "",
                "value_usd": value,
                "change_24h_pct": change,
                "liquidity_usd": liquidity,
                "token_type": b.get("token_type", ""),
            }
        )
    out.sort(key=lambda h: h["value_usd"], reverse=True)
    return out


def build_wallet_report(
    client: CoinGeckoClient, rpc: SolanaRpcClient, wallet: str, use_mock: bool
) -> dict:
    """Fetch + analyse a wallet. Returns the report dict used by memo.py."""
    mock_used = use_mock
    pnl_totals = None
    if use_mock:
        balances_raw = _extract_balances(MOCK_BALANCES)
        pnl_raw, pnl_totals = _extract_pnl(MOCK_PNL)
        token_infos = MOCK_TOKEN_INFO
    else:
        try:
            balances_raw = _extract_balances(client.wallet_balances(wallet))
        except AnalystRequiredError:
            print("! Wallet balances need an Analyst key — using mock data.",
                  file=sys.stderr)
            balances_raw = _extract_balances(MOCK_BALANCES)
            mock_used = True
        try:
            pnl_raw, pnl_totals = _extract_pnl(client.wallet_pnl(wallet))
        except AnalystRequiredError:
            pnl_raw, pnl_totals = _extract_pnl(MOCK_PNL)
            mock_used = True
        # When wallet data fell back to mock, token safety data must
        # come from the mock fixtures too (live token-info is 401
        # without an Analyst key).
        if mock_used:
            token_infos = MOCK_TOKEN_INFO
    holdings = _holdings_from_balances(balances_raw)
    total = sum(h["value_usd"] for h in holdings) or 1.0
    for i, h in enumerate(holdings):
        h["share_pct"] = h["value_usd"] / total * 100
        if use_mock or mock_used:
            info = token_infos.get(h["address"], {}).get("data", {}).get(
                "attributes", {})
            if not info and h["symbol"] == "USDC":
                info = {"gt_score": 95.0, "mint_authority": "no",
                        "freeze_authority": "no",
                        "holders": {"count": 1_000_000}}
            h["safety"] = analyze.safety_score(info, h.get("liquidity_usd"))
        elif h.get("token_type") == "native":
            # Native SOL has no mint/freeze authority and no token-info
            # record; scoring it "Watch / unavailable" would mislead.
            h["safety"] = {"score": 100, "label": "Safe",
                           "flags": ["Native SOL — no mint/freeze "
                                     "authority risk"]}
        elif i >= 20:
            # Cap token-info calls on dust-heavy wallets (top 20 by value
            # are scored; the rest are labelled, not silently skipped).
            h["safety"] = {"score": 50, "label": "Watch",
                           "flags": ["Not scored (outside top 20 holdings)"]}
        else:
            try:
                attrs = client.token_info(h["address"])["data"]["attributes"]
                h["safety"] = analyze.safety_score(
                    attrs, h.get("liquidity_usd"))
            except CoinGeckoError:
                h["safety"] = {"score": 50, "label": "Watch",
                               "flags": ["Token info unavailable"]}
    summary = analyze.summarize_wallet(
        [{"value_usd": h["value_usd"], "symbol": h["symbol"],
          "price_24h_change": h["change_24h_pct"]} for h in holdings],
        [{"realized_pnl_usd": p.get("realized_pnl_usd", 0),
          "unrealized_pnl_usd": p.get("unrealized_pnl_usd", 0)}
         for p in pnl_raw],
    )
    if pnl_totals:
        # API totals cover all traded tokens, token_stats is one page.
        summary.update(pnl_totals)
    try:
        sol_balance = rpc.get_sol_balance(wallet)
    except Exception as exc:  # RPC hiccup must not kill the memo
        sol_balance = None
        print(f"! Solana RPC check failed: {exc}", file=sys.stderr)
    return {
        "wallet": wallet,
        "generated_at": memo.now_utc(),
        "mode": client.mode,
        "mock": mock_used,
        "summary": summary,
        "concentration": analyze.concentration(
            [{"value_usd": h["value_usd"], "symbol": h["symbol"]}
             for h in holdings]),
        "holdings": holdings,
        "sol_balance_onchain": sol_balance,
    }


def cmd_ping(client: CoinGeckoClient) -> int:
    print(f"CoinGecko mode: {client.mode} (base: {client.base_url})")
    print("ping:", json.dumps(client.ping()))
    prices = client.simple_price(["solana", "bitcoin"])
    print("SOL price:", prices["solana"]["usd"],
          "USD, 24h:", prices["solana"].get("usd_24h_change"))
    return 0


def cmd_watch(args, client: CoinGeckoClient, rpc: SolanaRpcClient) -> int:
    report = build_wallet_report(client, rpc, args.wallet, args.mock)
    print(memo.render_memo_text(report))
    if report["sol_balance_onchain"] is not None:
        print(f"\nOnchain SOL balance (Solana RPC): "
              f"{report['sol_balance_onchain']:.4f} SOL")
    BRIEFS_DIR.mkdir(exist_ok=True)
    out = BRIEFS_DIR / f"{args.wallet[:12]}.html"
    out.write_text(memo.render_html(report))
    print(f"\nHTML brief saved: {out}")
    return 0


def cmd_token(args, client: CoinGeckoClient) -> int:
    if args.mock:
        info = MOCK_TOKEN_INFO.get(args.address, {}).get("data", {}).get(
            "attributes", {})
        print(f"Token {args.address} (mock)")
    else:
        try:
            info = client.token_info(args.address)["data"]["attributes"]
            price = client.token_price_by_address([args.address])
            print(f"Token {args.address}")
            print("Live price data:", json.dumps(price, indent=2)[:800])
        except AnalystRequiredError:
            # Verified 2026-12-07: on the free demo API (no key) the
            # token info / token price endpoints return 401 — they need
            # at least a paid plan key. Show what demo mode can do.
            print(f"Token {args.address}")
            print("! Token info needs an Analyst (paid) plan key — "
                  "the free demo API returns 401 for it.")
            print("  Live data available without a key: /simple/price, "
                  "/coins/markets, trending/new pools.")
            if args.address == WRAPPED_SOL:
                sol = client.simple_price(["solana"])
                print("  SOL live price:",
                      json.dumps(sol["solana"]))
            print("  Re-run with --mock for an offline safety demo, "
                  "or add COINGECKO_API_KEY for live token data.")
            return 0
    result = analyze.safety_score(info)
    print(f"Name: {info.get('name')} ({info.get('symbol')})")
    holders = info.get("holders")
    if isinstance(holders, dict):
        holders = holders.get("count")
    gt = info.get("gt_score")
    print(f"GT Score: {gt:.0f} · Holders: {holders}" if gt is not None
          else f"GT Score: n/a · Holders: {holders}")
    print(f"Mint authority: {info.get('mint_authority')} · "
          f"Freeze authority: {info.get('freeze_authority')}")
    print(f"Safety: {result['score']}/100 ({result['label']})")
    for flag in result["flags"]:
        print(f"  ! {flag}")
    if not result["flags"]:
        print("  No red flags found.")
    return 0


def cmd_trending(args, client: CoinGeckoClient) -> int:
    data = MOCK_TRENDING_POOLS if args.mock else client.trending_pools()
    for pool in data["data"][:10]:
        attrs = pool["attributes"]
        try:
            price = float(attrs.get("base_token_price_usd"))
            price_s = f"${price:,.6g}"
        except (TypeError, ValueError):
            price_s = "$?"
        try:
            vol_s = f"${float((attrs.get('volume_usd') or {}).get('h24')):,.0f}"
        except (TypeError, ValueError):
            vol_s = "$?"
        print(f"- {attrs.get('name')}: {price_s} · 24h vol {vol_s}")
    return 0


def main(argv: list[str] | None = None) -> int:
    _load_dotenv()
    parser = argparse.ArgumentParser(prog="watchdog",
                                     description="Solana Wallet Watchdog")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("ping", help="Check CoinGecko API connectivity + mode")

    p_watch = sub.add_parser("watch", help="Due-diligence memo for a wallet")
    p_watch.add_argument("wallet", nargs="?", default=MOCK_WALLET)
    p_watch.add_argument("--mock", action="store_true",
                         help="Use offline fixtures instead of live API")

    p_token = sub.add_parser("token", help="Due-diligence for one token")
    p_token.add_argument("address", nargs="?", default=WRAPPED_SOL)
    p_token.add_argument("--mock", action="store_true")

    p_trend = sub.add_parser("trending", help="Trending Solana pools")
    p_trend.add_argument("--mock", action="store_true")

    args = parser.parse_args(argv)
    settings = Settings.from_env()
    client = CoinGeckoClient(api_key=settings.api_key)
    rpc = SolanaRpcClient(settings.solana_rpc_url)
    try:
        if args.command == "ping":
            return cmd_ping(client)
        if args.command == "watch":
            return cmd_watch(args, client, rpc)
        if args.command == "token":
            return cmd_token(args, client)
        if args.command == "trending":
            return cmd_trending(args, client)
    except (CoinGeckoError, Exception) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
