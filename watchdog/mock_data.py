"""Offline fixtures.

Used when the agent runs without an Analyst key: wallet balances, PnL
and top-holder data are Analyst-only endpoints, so demo mode falls back
to these fixtures (clearly labelled as mock data in every output).
Shapes mirror the real CoinGecko responses (verified against docs
2026-12-09: data.attributes.balances / token_stats, holders as
{"count": N}, mint/freeze authority as "yes"/"no").
"""

from __future__ import annotations

# A real, valid Solana address (the example wallet from Solana docs),
# used as the demo wallet so the onchain RPC check can run for real.
MOCK_WALLET = "4uQeVj5tqViQh7yWWGStvkEG1Zmhx6uasJtWCJziofM"

MOCK_BALANCES = {
    "data": {"id": MOCK_WALLET, "type": "wallet_balance", "attributes": {
        "wallet_address": MOCK_WALLET, "total_value_usd": "1452.63",
        "total_holdings": 3, "balances": [
        {
            "address": "So11111111111111111111111111111111111111112",
            "name": "Wrapped SOL",
            "symbol": "SOL",
            "balance": "12.5",
            "price_usd": "60.21",
            "value_usd": "752.63",
            "h24_price_change_percentage": "-4.03",
            "total_reserve_in_usd": "900000000",
        },
        {
            "address": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
            "name": "USD Coin",
            "symbol": "USDC",
            "balance": "400.0",
            "price_usd": "1.0",
            "value_usd": "400.00",
            "h24_price_change_percentage": "0.01",
            "total_reserve_in_usd": "800000000",
        },
        {
            "address": "Meme111111111111111111111111111111111111111",
            "name": "MoonDoge",
            "symbol": "MOON",
            "balance": "2500000.0",
            "price_usd": "0.00012",
            "value_usd": "300.00",
            "h24_price_change_percentage": "38.5",
            "total_reserve_in_usd": "12000",
        },
        ]}},
}

MOCK_PNL = {
    "data": {"id": MOCK_WALLET, "type": "wallet_pnl", "attributes": {
        "wallet_address": MOCK_WALLET,
        "total_realized_pnl_usd": "165.20",
        "total_unrealized_pnl_usd": "55.30", "total_tokens": 3,
        "token_stats": [
        {
            "address": "So11111111111111111111111111111111111111112",
            "symbol": "SOL",
            "realized_pnl_usd": "45.20",
            "unrealized_pnl_usd": "-30.10",
        },
        {
            "address": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
            "symbol": "USDC",
            "realized_pnl_usd": "0.0",
            "unrealized_pnl_usd": "0.0",
        },
        {
            "address": "Meme111111111111111111111111111111111111111",
            "symbol": "MOON",
            "realized_pnl_usd": "120.00",
            "unrealized_pnl_usd": "85.40",
        },
        ]}},
}

MOCK_TOKEN_INFO = {
    # Wrapped SOL — healthy token.
    "So11111111111111111111111111111111111111112": {
        "data": {
            "attributes": {
                "name": "Wrapped SOL",
                "symbol": "SOL",
                "gt_score": 92.5,
                "mint_authority": None,
                "freeze_authority": None,
                "holders": 1250431,
            }
        }
    },
    # Memecoin with live mint authority and few holders — risky.
    "Meme111111111111111111111111111111111111111": {
        "data": {
            "attributes": {
                "name": "MoonDoge",
                "symbol": "MOON",
                "gt_score": 18.2,
                "mint_authority": "yes",
                "freeze_authority": "yes",
                "holders": {"count": 842},
            }
        }
    },
}

MOCK_TRENDING_POOLS = {
    "data": [
        {
            "id": "solana_demo1",
            "attributes": {
                "name": "SOL / USDC",
                "base_token_price_usd": "60.21",
                "volume_usd": {"h24": "125000000"},
            },
        },
        {
            "id": "solana_demo2",
            "attributes": {
                "name": "MOON / SOL",
                "base_token_price_usd": "0.00012",
                "volume_usd": {"h24": "840000"},
            },
        },
    ]
}
