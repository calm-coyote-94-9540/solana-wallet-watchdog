"""Report rendering: plain-language text memo + HTML brief.

Attribution ("Data by CoinGecko API") is on every output, and every
score/label is marked as computed by this agent, not a CoinGecko field.
"""

from __future__ import annotations

import html
from datetime import datetime, timezone

ATTRIBUTION = "Data by CoinGecko API"
DISCLAIMER = ("Scores, labels and guidance are computed by Solana Wallet "
              "Watchdog and are not CoinGecko fields. Not financial advice.")


def render_memo_text(report: dict) -> str:
    lines = [
        f"Solana Wallet Watchdog — memo for {report['wallet']}",
        f"Generated {report['generated_at']} UTC · {ATTRIBUTION}",
        f"Mode: {report['mode']}"
        + (" (mock wallet data — offline demo fixtures, not live)"
           if report.get("mock") else ""),
        "",
        f"Total value: ${report['summary']['total_usd']:,.2f} "
        f"across {report['summary']['holdings_count']} holdings",
        f"Realized PnL: ${report['summary']['realized_pnl_usd']:,.2f} · "
        f"Unrealized PnL: ${report['summary']['unrealized_pnl_usd']:,.2f}",
    ]
    mover = report["summary"].get("biggest_mover")
    if mover:
        lines.append(
            f"Biggest 24h mover: {mover['symbol']} "
            f"{mover['change_24h_pct']:+.1f}%"
        )
    conc = report["concentration"]
    if conc.get("flag"):
        lines += ["", f"⚠ {conc['flag']}"]
    lines += ["", "Holdings:"]
    for h in report["holdings"]:
        lines.append(
            f"  - {h['symbol']}: ${h['value_usd']:,.2f} "
            f"({h['share_pct']:.1f}%) · 24h {h['change_24h_pct']:+.1f}% · "
            f"safety {h['safety']['score']}/100 ({h['safety']['label']})"
        )
        for flag in h["safety"]["flags"]:
            lines.append(f"      ! {flag}")
    lines += ["", DISCLAIMER]
    return "\n".join(lines)


def render_html(report: dict) -> str:
    rows = "".join(
        "<tr><td>{sym}</td><td>${val:,.2f}</td><td>{share:.1f}%</td>"
        "<td>{chg:+.1f}%</td><td>{score}/100 ({label})</td>"
        "<td>{flags}</td></tr>".format(
            sym=html.escape(str(h["symbol"])),
            val=h["value_usd"],
            share=h["share_pct"],
            chg=h["change_24h_pct"],
            score=h["safety"]["score"],
            label=h["safety"]["label"],
            flags=html.escape("; ".join(h["safety"]["flags"]) or "—"),
        )
        for h in report["holdings"]
    )
    wallet = html.escape(report["wallet"])
    conc_flag = html.escape(report["concentration"].get("flag") or "Diversified")
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Wallet Watchdog brief — {wallet}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:760px;margin:2em auto;
padding:0 1em;color:#111}}table{{border-collapse:collapse;width:100%}}
th,td{{border:1px solid #ccc;padding:6px 8px;text-align:left}}
th{{background:#f0f0f0}}.warn{{color:#a33;font-weight:bold}}
.small{{color:#666;font-size:.85em}}</style></head>
<body>
<h1>Solana Wallet Watchdog</h1>
<p>Wallet <code>{wallet}</code><br>
Generated {report['generated_at']} UTC · {ATTRIBUTION}<br>
Mode: {html.escape(report['mode'])}
{' (mock wallet data — offline demo fixtures, not live)' if report.get('mock') else ''}</p>
<h2>Summary</h2>
<p>Total value: <b>${report['summary']['total_usd']:,.2f}</b> across
{report['summary']['holdings_count']} holdings ·
Realized PnL ${report['summary']['realized_pnl_usd']:,.2f} ·
Unrealized PnL ${report['summary']['unrealized_pnl_usd']:,.2f}</p>
<p class="warn">{conc_flag}</p>
<h2>Holdings</h2>
<table><tr><th>Token</th><th>Value</th><th>Share</th><th>24h</th>
<th>Safety</th><th>Flags</th></tr>{rows}</table>
<p class="small">{DISCLAIMER}</p>
</body></html>"""


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
