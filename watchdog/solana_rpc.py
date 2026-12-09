"""Solana public JSON-RPC client (no key needed).

Used to independently confirm a wallet's native SOL balance onchain,
so the agent's Solana integration does not depend only on CoinGecko.
"""

from __future__ import annotations

import httpx

from . import _http

TOKEN_PROGRAM_ID = "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
LAMPORTS_PER_SOL = 1_000_000_000


class SolanaRpcError(Exception):
    pass


class SolanaRpcClient:
    def __init__(self, rpc_url: str, timeout: float = 20.0):
        self.rpc_url = rpc_url
        self._client = _http.make_client(timeout=timeout)

    def _call(self, method: str, params: list) -> dict:
        resp = self._client.post(
            self.rpc_url,
            json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params},
        )
        if resp.status_code != 200:
            raise SolanaRpcError(f"RPC {method} -> HTTP {resp.status_code}")
        payload = resp.json()
        if "error" in payload:
            raise SolanaRpcError(f"RPC {method} error: {payload['error']}")
        return payload["result"]

    def get_sol_balance(self, address: str) -> float:
        """Native SOL balance of a wallet, in SOL."""
        result = self._call("getBalance", [address])
        return result["value"] / LAMPORTS_PER_SOL

    def get_token_accounts(self, address: str) -> list[dict]:
        """Parsed SPL token accounts owned by a wallet."""
        result = self._call(
            "getTokenAccountsByOwner",
            [address, {"programId": TOKEN_PROGRAM_ID},
             {"encoding": "jsonParsed"}],
        )
        accounts = []
        for item in result.get("value", []):
            info = item["account"]["data"]["parsed"]["info"]
            token_amount = info["tokenAmount"]
            accounts.append(
                {
                    "mint": info["mint"],
                    "amount": float(token_amount["uiAmount"] or 0),
                    "decimals": token_amount["decimals"],
                }
            )
        return accounts
