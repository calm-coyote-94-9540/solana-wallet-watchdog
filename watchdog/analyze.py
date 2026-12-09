"""Analysis: safety scoring, concentration, flags.

Every score/label here is computed by this agent from CoinGecko data.
They are NOT CoinGecko fields — the memo and HTML brief say so.
"""

from __future__ import annotations


def _authority_state(value) -> str:
    """Normalise mint/freeze authority across API shapes.

    Real CoinGecko token-info returns "yes" / "no" / "unknown";
    older fixtures used an authority address string or None.
    Returns "live", "none" or "unknown".
    """
    if value is None or value is False:
        return "none"
    if isinstance(value, str):
        v = value.strip().lower()
        if v in ("", "no", "false", "none", "null"):
            return "none"
        if v in ("unknown", "n/a"):
            return "unknown"
        return "live"  # "yes", "true", or an authority address
    return "live" if value else "none"


def _holders_count(value) -> int | None:
    """holders is {"count": N, ...} in the real API, an int in fixtures."""
    if isinstance(value, dict):
        value = value.get("count")
    try:
        return int(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def safety_score(token_info_attrs: dict, liquidity_usd: float | None = None) -> dict:
    """Score one token 0-100 and list the reasons. Higher = safer."""
    score = 100
    flags: list[str] = []
    gt = token_info_attrs.get("gt_score")
    if gt is not None:
        if gt < 25:
            score -= 40
            flags.append(f"GT Score very low ({gt:.0f}) — high-risk token")
        elif gt < 50:
            score -= 30
            flags.append(f"GT Score low ({gt:.0f})")
        elif gt < 75:
            score -= 10
    mint = _authority_state(token_info_attrs.get("mint_authority"))
    if mint == "live":
        score -= 25
        flags.append("Mint authority still live — supply can be inflated")
    elif mint == "unknown":
        flags.append("Mint authority unknown — verify before trusting supply")
    freeze = _authority_state(token_info_attrs.get("freeze_authority"))
    if freeze == "live":
        score -= 15
        flags.append("Freeze authority still live — holdings can be frozen")
    elif freeze == "unknown":
        flags.append("Freeze authority unknown — holdings may be freezable")
    holders = _holders_count(token_info_attrs.get("holders"))
    if holders is not None and holders < 1_000:
        score -= 10
        flags.append(f"Very few holders ({holders}) — thin distribution")
    if liquidity_usd is not None and liquidity_usd < 50_000:
        score -= 10
        flags.append(f"Thin liquidity (${liquidity_usd:,.0f})")
    score = max(0, min(100, score))
    label = "Safe" if score >= 75 else "Watch" if score >= 45 else "Avoid"
    return {"score": score, "label": label, "flags": flags}


def concentration(holdings: list[dict]) -> dict:
    """Share of the biggest holding + Herfindahl index of the wallet."""
    total = sum(h["value_usd"] for h in holdings if h.get("value_usd"))
    if total <= 0:
        return {"total_usd": 0.0, "top_share_pct": 0.0, "hhi": 0.0,
                "top_symbol": None, "flag": "Wallet has no priced holdings"}
    shares = sorted(
        ((h["value_usd"] / total, h.get("symbol", "?")) for h in holdings
         if h.get("value_usd")),
        reverse=True,
    )
    hhi = sum(s * s for s, _ in shares)
    top_share, top_symbol = shares[0]
    flag = None
    if top_share > 0.5:
        flag = (f"Concentration risk: {top_symbol} is "
                f"{top_share:.0%} of the wallet")
    elif top_share > 0.35:
        flag = f"{top_symbol} is {top_share:.0%} of the wallet — concentrated"
    return {"total_usd": total, "top_share_pct": top_share * 100,
            "hhi": round(hhi, 3), "top_symbol": top_symbol, "flag": flag}


def summarize_wallet(balances: list[dict], pnl: list[dict]) -> dict:
    """Totals, biggest 24h mover, total realized/unrealized PnL."""
    total = sum(h.get("value_usd", 0) for h in balances)
    movers = sorted(
        (h for h in balances if h.get("price_24h_change") is not None),
        key=lambda h: abs(float(h["price_24h_change"])),
        reverse=True,
    )
    realized = sum(float(p.get("realized_pnl_usd", 0) or 0) for p in pnl)
    unrealized = sum(float(p.get("unrealized_pnl_usd", 0) or 0) for p in pnl)
    return {
        "total_usd": total,
        "holdings_count": len(balances),
        "biggest_mover": (
            {"symbol": movers[0].get("symbol"),
             "change_24h_pct": float(movers[0]["price_24h_change"])}
            if movers else None
        ),
        "realized_pnl_usd": round(realized, 2),
        "unrealized_pnl_usd": round(unrealized, 2),
    }
