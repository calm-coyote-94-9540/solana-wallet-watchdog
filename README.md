# CoinGecko Long Tail Hackathon — AI Agents track

**Project: Solana Wallet Watchdog** — a due-diligence agent for Solana
wallets, built on CoinGecko API data.

Status (2026-12-09): research verified against the live listing page +
Builder Kit; code built and run end-to-end in mock mode, 9/9 unit
tests pass. Superteam Earn profile `olive-inner-19` is complete. The
free CoinGecko Analyst API key (email received 2026-12-08 01:17 CST,
Analyst access until 2026-12-31) is stored only in the local
git-ignored `.env` (mode 600) — never committed or shared. Real-API
field shapes were verified against the CoinGecko docs on 2026-12-09
and the parsers fixed to match (see below); the first live wallet run
is still pending. No submission made yet, no money spent. Next: live
wallet run on a public example wallet, push the public GitHub repo,
record the ≤3-minute demo, post build-in-public updates on X, and
submit by 2026-12-15 23:59 UTC. The Raenest writing bounty is
blocked (Raenest's residence list has no China), so this is the main
Superteam Earn shot.

## 1. Research notes (verified 2026-12-08)

### Hackathon
- Listing: https://superteam.fun/earn/listing/long-tail-ai-agents-with-coingecko-data/
- Hackathon page: https://superteam.fun/earn/hackathon/long-tail
- Builder Kit: https://faint-thicket-5vqq.here.now/KIT.md
  (recipes: https://github.com/cg-growth/content/tree/main/hackathon-kits/long-tail-builder-kit)
- Build window: 1–15 Dec 2026. **Submissions close 15 Dec 2026, 23:59 UTC**
  (= 16 Dec 07:59 CST). Winners announced 22 Dec.
- Four tracks (Consumer, AI Agents, Trading, Analytics) + a Seeker mobile
  track added later. One project, one track; can win once per track.
- Projects must be built during the hackathon (1 Dec onwards).

### AI Agents track — what judges look for
1. **Usefulness** — a real problem for a specific user; would someone use
   it next week?
2. **CoinGecko data at work** — data drives the product, used well.
3. **Execution** — works end to end, judge can run it from the README.
4. **Solana integration** — onchain data, wallets, payments, programs,
   Actions/Blinks.
5. **Design and demo** — clear UX and a clear 3-minute story.
- Track lens: does it act reliably on its own, and are its answers
  grounded in data? (Research/monitoring/reporting agents are as welcome
  as trading agents; the agent does **not** have to trade.)

### Prizes (AI Agents track)
- 1st: $3,000 USDC + 1-year CoinGecko API Lite plan (worth $5,988)
- 2nd: $2,000 USDC + 1-year Lite plan
- 3rd: $1,250 USDC + 1-year Lite plan
- 4th–5th: 1-year Analyst plan (worth $1,548) — **no cash**
- Only top 3 pay USDC. USDC paid by Superteam through Earn.
- Slides / mock-ups / concept video without a working build are not
  considered. Reskinned Builder Kit recipes are not considered.
  Leaked API keys or fabricated results disqualify the entry.

### What to submit
- Link to live app/demo (or repo link for agent/bot) + **public GitHub repo**
- Demo video ≤ 3 min (YouTube, Loom or X), viewable by anyone with link
- README with setup steps, `.env.example` (no real keys), "How CoinGecko
  API is used" + "How Solana is used" sections, 2–4 screenshots/GIFs
- CoinGecko data attributed wherever shown ("Data by CoinGecko API")
- Any scores/labels/trading decisions you compute are yours, not
  CoinGecko fields — say so in the UI.

### Eligibility / rules that affect the code
- Open worldwide, subject to Superteam Earn terms + CoinGecko regional
  eligibility requirements.
- CoinGecko API data must be a core part of the product.
- Project must use Solana: onchain data, wallet connect, signed
  transaction, payment, or a program.
- Never commit API keys.

### Free Analyst API key — how to claim (NOT done yet, needs user decision)
1. Open the access form: **https://tally.so/r/4arjxO**
2. Fill it in — it asks for your Superteam Earn profile (so a Superteam
   Earn account is needed first; register with wzc19920608@gmail.com).
3. **Deadline: 12 Dec 2026, 23:59 UTC** (= 13 Dec 07:59 CST).
4. CoinGecko emails you an API key with **Analyst plan access: 500k
   calls, 500 RPM, free until 31 Dec 2026**. Base URL
   `https://pro-api.coingecko.com/api/v3`, header
   `x-cg-pro-api-key: <key>`.
5. No CoinGecko account is needed to claim — the form is how you get the
   key. (The 1-year prize plan, if won, is applied to a CoinGecko
   account you name later.)
6. Access terms: key is for your own hackathon project only; don't share
   or publish it; no reselling data; CoinGecko can revoke for abuse.
   Webhooks are NOT included (email support@coingecko.com with subject
   "[Hackathon] Webhook access" if needed — not needed for this project).

### Endpoint plan map (from the Builder Kit)
| Need | Endpoint | Plan |
| --- | --- | --- |
| Token price / 24h change / liquidity by address | `/onchain/simple/networks/{network}/token_price/{addresses}` | Paid |
| Token name, logo, GT Score, mint/freeze authority, holders | `/onchain/networks/{network}/tokens/{address}/info` | Paid |
| Token market data + top pools | `/onchain/networks/{network}/tokens/{address}` | Paid |
| Trending / new pools | `/onchain/networks/{network}/trending_pools`, `/new_pools` | Paid |
| Screen pools | `/onchain/pools/megafilter` | Analyst+ |
| Pool candles | `/onchain/networks/{network}/pools/{pool}/ohlcv/{timeframe}` | Paid |
| Top holders / holder history | `.../tokens/{address}/top_holders`, `/holders_chart` | Analyst+ |
| Wallet PnL / trades / balances / transfers | `/onchain/wallets/{address}/...` | Analyst+ |
| Coin prices, markets, price history | `/simple/price`, `/coins/markets`, `/coins/{id}/market_chart` | Paid |
| News and insights | `/news`, `/insights` | Analyst+ |

**Verified 2026-12-08 against the free demo API (no key):** "Paid" in the
Kit means paid plans, NOT the free demo. Without a key, these work:
`/ping`, `/simple/price`, `/coins/markets`, `/onchain/.../trending_pools`,
`/onchain/.../new_pools`. These return **401**: token price by address,
token info, token market, wallet balances/PnL. So the Analyst key is
required for the wallet/token due-diligence features — which is why this
scaffold runs in two modes (demo + mock fallback) until the key is claimed.

### Build in public
- Share progress on X and tag **@coingecko_api** and **@superteam**.
  User's X: **@9ByR38DCid84692**.
- Help: builders Telegram group https://t.me/+uEoXo_kXpe84NjM9 ;
  API questions: docs AI assistant or support@coingecko.com.

## 2. Product plan — Solana Wallet Watchdog

### The problem
Anyone holding Solana tokens has the same question: "Is what's in my
wallet actually safe?" A token can look fine on price while its mint
authority is still live (supply can be inflated), its freeze authority
is live (holdings can be frozen), its holders are 800 people, or one
memecoin is half the portfolio. Checking that by hand means opening
five different explorers. Nobody does it.

### The product
Give the agent a Solana wallet address. It fetches holdings + PnL +
per-token safety data from CoinGecko, checks the native SOL balance
directly against Solana public RPC, and writes a plain-language risk
memo where every number is traceable to its CoinGecko endpoint — plus
an HTML brief you can open in a browser.

### Feature list (v0.1 — built)
- `watch <wallet>` — full wallet memo: total value, holding count,
  realized/unrealized PnL, biggest 24h mover, concentration flag,
  per-holding safety score (0–100, Safe/Watch/Avoid) with reasons,
  onchain SOL balance check via Solana RPC, HTML brief saved to `briefs/`.
- `token <address>` — single-token due diligence: GT Score, holders,
  mint/freeze authority, safety score + flags.
- `trending` — live trending Solana pools (works without a key).
- `ping` — connectivity + mode check.
- Two modes: **demo** (public API, no key) and **pro** (Analyst key,
  live wallet/token data). Analyst-only calls fall back to clearly
  labelled mock data instead of crashing.
- Safety scoring: GT Score bands, live mint authority (−25), live
  freeze authority (−15), <1,000 holders (−10), thin liquidity (−10).
  Concentration: top-holding share + Herfindahl index, flag >50%.
- Attribution "Data by CoinGecko API" on every output; disclaimer that
  scores/labels are computed by this agent, not CoinGecko fields.

### Not yet built (after the key is claimed)
- Live wallet run against a real wallet (needs Analyst key).
- Alert rules: re-run on a schedule (hourly), alert when a holding
  drops >15% in 24h, when a new token enters the wallet, or when a
  holding's mint authority is live.
- Watchlist file (multiple wallets, one command).
- X posting: publish the daily brief as a thread via @9ByR38DCid84692
  (build-in-public requirement).
- Push the repo to GitHub (public) under calm-coyote-94-9540.
- Screenshots/GIFs for the README + the ≤3-min demo video.

### Why this can win (honest assessment)
- Matches the track lens directly: acts on its own (one command → full
  memo), every number grounded in CoinGecko data.
- Distinct from the reference recipe (the kit's `market-agent` is a
  news/movers brief; this is wallet due diligence + safety scoring).
- Real user, real problem; judge can run it from the README in 2 minutes.
- Weakness: only top 3 pay cash and competition will be strong; the
  demo video and the X build-in-public thread matter as much as the code.

### Tech stack
Python 3.12, `httpx` only (no heavy framework — a judge can run it with
`pip install -r requirements.txt`). Stdlib `argparse` CLI, `unittest`
tests. Solana public JSON-RPC for the independent SOL balance check.

## 3. Code structure

```
coingecko-agent/
├── README.md                  # this file
├── requirements.txt           # httpx only
├── .env.example               # COINGECKO_API_KEY= (never commit a real key)
├── .gitignore                 # .env, .venv, briefs, __pycache__
├── watchdog/
│   ├── __init__.py
│   ├── cli.py                 # watch / token / trending / ping
│   ├── config.py              # pro vs demo base URL, env loading
│   ├── coingecko.py           # CoinGecko API client (pro + demo modes)
│   ├── _http.py               # httpx factory (proxy + CA bundle workaround)
│   ├── solana_rpc.py          # Solana public JSON-RPC client
│   ├── mock_data.py           # offline fixtures for demo / tests
│   ├── analyze.py             # safety scoring, concentration, flags
│   └── memo.py                # text memo + HTML brief rendering
├── tests/
│   └── test_analyze.py        # 9 unit tests, no network
└── briefs/
    └── 4uQeVj5tqViQ.html      # sample generated brief (mock data)
```

### Run it
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
.venv/bin/python -m watchdog.cli ping          # live check, no key needed
.venv/bin/python -m watchdog.cli watch --mock  # full memo, mock wallet
.venv/bin/python -m watchdog.cli trending      # live trending pools
# With Analyst key: cp .env.example .env, add key, then
.venv/bin/python -m watchdog.cli watch <wallet-address>
```

### Verified runs (2026-12-08, no key)
- `ping`: OK — SOL $60.29, 24h −3.8% (live demo API).
- `watch --mock` (re-run 2026-12-09): OK — memo + HTML brief; MOON
  flagged 0/100 Avoid (live mint+freeze authority, GT 18.2, 842
  holders, $12k liquidity); SOL 52% concentration flagged; onchain
  SOL balance via RPC confirmed (0.0024 SOL on the example wallet).
  Draft outputs/screenshots in `submission-assets/` (labelled mock).
- Real-API shapes verified against docs 2026-12-09 and parsers fixed:
  balances live at `data.attributes.balances[]` with
  `h24_price_change_percentage` / `total_reserve_in_usd` (nulls
  possible, `balance_raw`+`decimals` fallback); PnL at
  `data.attributes.token_stats[]` with `total_*_pnl_usd` totals;
  token-info `holders` is `{"count": N}` and mint/freeze authority
  are `"yes"`/`"no"`/`"unknown"` strings. Mock fixtures now use these
  exact shapes, and 3 unit tests cover them.
- `token --mock`: OK. `token` live without key: clean 401 message +
  live SOL price fallback (exit 0, no crash).
- `trending`: OK — live pools (Blip/WBTC, QI/SOL, QBTC/SOL…).
- Unit tests: 10/10 pass (2026-12-09).
- **Live run with Analyst key (2026-12-09)**: `watch
  4uQeVj5tqViQh7yWWGStvkEG1Zmhx6uasJtWCJziofM` (public Solana docs
  example wallet) returned real data in pro mode — 6 holdings,
  $0.68 total, $Grind 73% concentration flagged (safety 50/100 Watch:
  GT Score 48, 180 holders, $1,465 liquidity), native SOL 100/100
  Safe, RNLD 80/100 Safe, PnL $0.00, onchain SOL 0.0024 cross-checked
  via Solana RPC. Live `token` and `trending` also verified. Outputs
  and screenshots in `submission-assets/` (`*-live*`, dated
  2026-12-09). Live-only fixes from this run: null symbol/name dust
  tokens render as `Unknown (xxxx…xxxx)` instead of crashing the HTML
  brief; native SOL is scored Safe instead of "token info
  unavailable"; GT Score and trending price/volume are rounded for
  display.
- Two sandbox quirks fixed in `watchdog/_http.py`: httpx crashes on the
  sandbox `no_proxy` value (`[::1]`) and the egress proxy's TLS CA is
  not in certifi — the client passes the proxy explicitly and verifies
  against the system CA bundle.

## 4. Demo video outline (≤ 3 min, to record after the key is claimed)
1. (0:00–0:20) The problem: "What's actually in your Solana wallet —
   and is it safe?" Show a wallet address going in.
2. (0:20–1:20) Run `watch <wallet>`: live fetch, memo appears, MOON
   flagged Avoid with reasons, concentration warning, HTML brief opens.
3. (1:20–2:10) Run `token <memecoin address>`: safety score breakdown.
   Show `trending` for contrast.
4. (2:10–2:50) Why it matters: every number traced to CoinGecko
   endpoints; Solana RPC cross-check; scores are the agent's, not
   CoinGecko's.
5. (2:50–3:00) Repo link + "Data by CoinGecko API".

## 5. What is still needed (updated 2026-12-09)
Done: Superteam Earn profile `olive-inner-19` complete; Analyst API key
claimed (email received 2026-12-08 01:17 CST, access until 2026-12-31)
and stored in local git-ignored `.env` (600; key never committed or
shared, leak scan clean 2026-12-09); real-API parsers fixed;
**live `watch`/`token`/`trending` verified with real data
2026-12-09** (see Verified runs); X account @9ByR38DCid84692 ready;
10/10 unit tests pass; live outputs + screenshots in
`submission-assets/` (`*-live*`).
Still to do, in order (details + X drafts in SUBMISSION.md):
1. **GitHub**: push this folder to a new public repo under
   calm-coyote-94-9540 (needed for submission); check `.env` is ignored.
2. **X build-in-public**: post progress tagging @coingecko_api and
   @superteam from @9ByR38DCid84692 (drafts ready in SUBMISSION.md;
   cloud browsers cannot open x.com, so the user posts from his phone).
3. **Record the demo video** (≤3 min, outline in section 4) with live
   data.
4. **Submit by 15 Dec 23:59 UTC** (= 16 Dec 07:59 CST) on the
   Superteam Earn listing with repo link + demo video + README sections.

## 6. How CoinGecko API is used (for the submission README)
- `/simple/price`, `/coins/markets` — live prices and 24h moves.
- `/onchain/networks/solana/trending_pools`, `/new_pools` — trending pools.
- `/onchain/networks/solana/tokens/{address}/info` — GT Score,
  mint/freeze authority, holders (Analyst key).
- `/onchain/simple/networks/solana/token_price/{addresses}` — per-token
  price/market cap (Analyst key).
- `/onchain/wallets/{address}/balances`, `/onchain/wallets/{address}/pnl`
  — holdings + PnL (Analyst key).

## 7. How Solana is used (for the submission README)
- Wallet addresses are Solana addresses; balances/PnL are Solana onchain
  data via CoinGecko's Solana network endpoints.
- Native SOL balance is independently verified against Solana public
  JSON-RPC (`getBalance`), and SPL token accounts can be listed via
  `getTokenAccountsByOwner`.
