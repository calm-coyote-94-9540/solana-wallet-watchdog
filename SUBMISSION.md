# CoinGecko Long Tail — submission checklist (updated 2026-12-09)

Deadline: submit by 2026-12-15 23:59 UTC (= 2026-12-16 07:59 CST).
Track: AI Agents. Prizes: 1st $3,000 / 2nd $2,000 / 3rd $1,250 USDC
(4th–5th Analyst plan, no cash). Superteam profile: olive-inner-19.
X: @9ByR38DCid84692. GitHub: calm-coyote-94-9540.
Analyst API key: claimed, email received 2026-12-08 01:17 CST, access
until 2026-12-31. The key itself is never written here, in chat, or in
the repo — it goes only into the local `.env` (git-ignored).

## Remaining (updated 2026-12-09 evening, user confirmed)
1. X Post 1: POSTED by user 2026-12-09 evening (shortened version).
2. Push public GitHub repo calm-coyote-94-9540/solana-wallet-watchdog:
   local repo ready (main, commit 9f784bd, tests 10/10 in .venv,
   .env/briefs/*.mp4 ignored, secret scan clean) but NOT pushed yet —
   GitHub connector not connected, no local gh credentials.
   Needs: connect GitHub connector OR browser push with saved login.
3. Demo link (temporary): https://muse.ai/files/1505620829301066/1488883893344294/agv1gbiw54dccitb97o7sl71/demo-solana-wallet-watchdog.mp4
   EXPIRES 2026-12-11 21:13 CST — before deadline; re-upload or attach
   to GitHub Release once repo is pushed for a permanent link.
4. X Post 2 / Post 3 below (user posts from phone, links filled once
   repo/demo permanent links exist).
5. Submit on Superteam Earn before 2026-12-15 23:59 UTC — awaiting
   user's final confirmation, do not submit yet.
Re-verified 2026-12-09 evening: tests 10/10, `.gitignore` covers
`.env` + `briefs/` (+ `*.mp4`), repo secret scan no hits, `.env` 600.

## Checklist
- [x] Live run DONE 2026-12-09 (user approved in main chat): key
      valid, pro mode. `watch 4uQeVj5tqViQh7yWWGStvkEG1Zmhx6uasJtWCJziofM`
      (public example wallet) → 6 holdings, $0.68 total, $Grind 73%
      concentration (50/100 Watch), native SOL 100/100 Safe, RNLD
      80/100 Safe, PnL $0.00, RPC SOL 0.0024. Live `token`/`trending`
      also OK. Fixes from live run: null-symbol dust tokens, native
      SOL scoring, number rounding. Tests 10/10.
- [ ] Push public GitHub repo (local commit ready, push blocked: no GitHub auth) under calm-coyote-94-9540; confirm `.env`
      and briefs with real data are not committed; README sections 6–7
      ("How CoinGecko API is used" / "How Solana is used") present;
      "Data by CoinGecko API" attribution shown.
- [x] Screenshots from live output (2026-12-09) in
      `submission-assets/`: screenshot-watch-live.png,
      screenshot-token-live.png, brief-live.html, watch/token/
      trending-live-output.txt. Mock drafts kept alongside, labelled.
- [x] X Post 1 posted by user 2026-12-09 evening. Post 2/3 pending repo/demo links.
- [x] Demo video DONE 2026-12-09 evening:
      `submission-assets/demo-solana-wallet-watchdog.mp4`, 1:52
      (111.7s, ≤3 min), 1920x1080, English narration + captions,
      built from the live screenshots/outputs above (6 holdings,
      $Grind 73% concentration). Frames checked, no API key on
      screen. `*.mp4` added to `.gitignore` (video is hosted
      separately, not committed).
- [x] Demo uploaded to Muse file storage 2026-12-09 (link above,
      expires 2026-12-11 21:13 CST). Permanent link still needed:
      GitHub Release after push, or re-upload near submission.
- [ ] Submit on Superteam Earn listing before the deadline; user
      confirms before final submit. No money spent at any step.

## X post drafts (English, ready to copy)
Post 1 (today, after live run works):
Building Solana Wallet Watchdog for the @coingecko_api Long Tail
hackathon (AI Agents track) 🐶

Paste a Solana wallet -> get a plain-language risk memo: holdings, PnL,
concentration warnings, and per-token safety flags (mint/freeze
authority, holders, GT Score), cross-checked against Solana RPC.

Data by CoinGecko API. Demo + repo coming this week. @superteam

Post 2 (repo public):
Repo is live 👇 [repo link]
One command: `watch <wallet>` -> memo + HTML brief.
Every number traces to a CoinGecko endpoint; safety scores are the
agent's own, not CoinGecko fields. Built for the Long Tail hackathon.
@coingecko_api @superteam

Post 3 (demo day):
Demo is up 🎬 [video link]
Wallet Watchdog flags a 73% single-asset concentration ($Grind,
50/100 Watch) and breaks down per-token safety in under a minute.
Submitting to the @coingecko_api Long Tail hackathon, AI Agents track.
@superteam

## Demo narration (≤3 min, matches README section 4)
0:00 "What's actually in your Solana wallet — and is it safe?"
0:20 Run watch on the example wallet; walk the memo top to bottom:
     6 holdings ($0.68), PnL, the 73% $Grind concentration warning
     (50/100 Watch) vs native SOL 100/100 Safe.
1:20 Run token on one memecoin; show the safety-score breakdown.
     Quick trending pools for contrast.
2:10 "Every number comes from CoinGecko endpoints; the SOL balance is
     independently checked on Solana RPC. Scores are ours, not
     CoinGecko's."
2:50 Repo link + "Data by CoinGecko API".
