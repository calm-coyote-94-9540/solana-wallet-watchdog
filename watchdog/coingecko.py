"""Solana Wallet Watchdog — CoinGecko API client.

Two modes, chosen automatically:
- Pro mode (COINGECKO_API_KEY set): https://pro-api.coingecko.com/api/v3
  with the `x-cg-pro-api-key` header. Unlocks Analyst endpoints
  (wallet balances / PnL / top holders / megafilter / news / insights).
- Demo mode (no key): https://api.coingecko.com/api/v3 — CoinGecko's
  public demo API. Free endpoints work (simple price, markets, token
  info, token price by address, trending pools, OHLCV). Analyst-only
  endpoints return 401/403 and raise AnalystRequiredError, so callers
  can fall back to mock data instead of crashing.
"""

from __future__ import annotations

import httpx

from . import _http

PRO_BASE = "https://pro-api.coingecko.com/api/v3"
DEMO_BASE = "https://api.coingecko.com/api/v3"
SOLANA_NETWORK = "solana"
WRAPPED_SOL = "So11111111111111111111111111111111111111112"


class CoinGeckoError(Exception):
    """Any non-OK response from the CoinGecko API."""


class AnalystRequiredError(CoinGeckoError):
    """Endpoint needs a paid/Analyst plan — demo key can't use it."""


class CoinGeckoClient:
    def __init__(self, api_key: str | None = None, timeout: float = 20.0):
        self.api_key = api_key
        self.base_url = PRO_BASE if api_key else DEMO_BASE
        self.mode = "pro" if api_key else "demo"
        self._client = _http.make_client(
            base_url=self.base_url,
            timeout=timeout,
            headers={"x-cg-pro-api-key": api_key} if api_key else {},
        )

    # -- low level -----------------------------------------------------
    def _get(self, path: str, params: dict | None = None) -> dict | list:
        resp = self._client.get(path, params=params or {})
        if resp.status_code in (401, 403):
            raise AnalystRequiredError(
                f"{path} needs an Analyst (paid) plan key "
                f"(HTTP {resp.status_code})."
            )
        if resp.status_code == 429:
            raise CoinGeckoError(f"Rate limited on {path} (HTTP 429).")
        if resp.status_code != 200:
            raise CoinGeckoError(f"{path} -> HTTP {resp.status_code}: {resp.text[:200]}")
        return resp.json()

    # -- free endpoints (work in demo mode too) ------------------------
    def ping(self) -> dict:
        return self._get("/ping")  # type: ignore[return-value]

    def simple_price(self, coin_ids: list[str], vs: str = "usd") -> dict:
        return self._get(  # type: ignore[return-value]
            "/simple/price",
            {"ids": ",".join(coin_ids), "vs_currencies": vs,
             "include_24hr_change": "true"},
        )

    def coin_markets(self, coin_ids: list[str], vs: str = "usd") -> list:
        return self._get(  # type: ignore[return-value]
            "/coins/markets",
            {"ids": ",".join(coin_ids), "vs_currency": vs,
             "price_change_percentage": "24h"},
        )

    def trending_pools(self, network: str = SOLANA_NETWORK) -> dict:
        return self._get(f"/onchain/networks/{network}/trending_pools")  # type: ignore[return-value]

    def new_pools(self, network: str = SOLANA_NETWORK) -> dict:
        return self._get(f"/onchain/networks/{network}/new_pools")  # type: ignore[return-value]

    def token_price_by_address(
        self, addresses: list[str], network: str = SOLANA_NETWORK
    ) -> dict:
        joined = ",".join(addresses)
        return self._get(  # type: ignore[return-value]
            f"/onchain/simple/networks/{network}/token_price/{joined}",
            {"include_24hr_change": "true", "include_market_cap": "true"},
        )

    def token_info(self, address: str, network: str = SOLANA_NETWORK) -> dict:
        """Name, logo, GT Score, mint/freeze authority, holders, links."""
        return self._get(f"/onchain/networks/{network}/tokens/{address}/info")  # type: ignore[return-value]

    def token_market(self, address: str, network: str = SOLANA_NETWORK) -> dict:
        """Market data + top pools for a token address."""
        return self._get(  # type: ignore[return-value]
            f"/onchain/networks/{network}/tokens/{address}",
            {"include": "top_pools"},
        )

    def pool_ohlcv(
        self, pool_address: str, timeframe: str = "day",
        network: str = SOLANA_NETWORK,
    ) -> dict:
        return self._get(  # type: ignore[return-value]
            f"/onchain/networks/{network}/pools/{pool_address}/ohlcv/{timeframe}"
        )

    # -- Analyst+ endpoints (need the hackathon Analyst key) -----------
    def wallet_balances(self, address: str) -> dict:
        """Top 50 holdings by value for a wallet (Solana supported)."""
        return self._get(  # type: ignore[return-value]
            f"/onchain/wallets/{address}/balances", {"networks": "solana"}
        )

    def wallet_pnl(self, address: str) -> dict:
        """Realized + unrealized PnL per token for a wallet."""
        return self._get(  # type: ignore[return-value]
            f"/onchain/wallets/{address}/pnl", {"networks": "solana"}
        )

    def top_holders(self, address: str, network: str = SOLANA_NETWORK) -> dict:
        return self._get(  # type: ignore[return-value]
            f"/onchain/networks/{network}/tokens/{address}/top_holders"
        )
