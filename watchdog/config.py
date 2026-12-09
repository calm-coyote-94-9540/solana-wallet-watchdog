"""Settings: env loading + pro/demo mode selection."""

from __future__ import annotations

import os
from dataclasses import dataclass

from .coingecko import DEMO_BASE, PRO_BASE

DEFAULT_SOLANA_RPC = "https://api.mainnet-beta.solana.com"


@dataclass
class Settings:
    api_key: str | None
    base_url: str
    mode: str  # "pro" | "demo"
    use_mock: bool
    solana_rpc_url: str

    @classmethod
    def from_env(cls, use_mock: bool = False) -> "Settings":
        key = os.getenv("COINGECKO_API_KEY") or None
        return cls(
            api_key=key,
            base_url=PRO_BASE if key else DEMO_BASE,
            mode="pro" if key else "demo",
            use_mock=use_mock,
            solana_rpc_url=os.getenv("SOLANA_RPC_URL", DEFAULT_SOLANA_RPC),
        )
