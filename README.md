# 🎯 GitHub Bounty & Vulnerability First-Mover Radar (Private)

> **Visibility:** 100% Private (`--private`) — Invisible on public GitHub profile.  
> **Profile Hygiene:** Uses `actions/cache@v4` for state deduplication (**0 automated commits**, **0 fake contribution squares**).  
> **Anti-Ban Guardrails:** Strictly Read-Only (4 polite Search API queries every 15 minutes with `2s` spacing). Never auto-comments or spams repositories.

---

## ⚡ 1-Minute Discord Webhook Setup Guide (No VPN Needed in Pakistan)

Discord is even cleaner than Telegram because it uses a single **Webhook URL** and renders rich, color-coded Embed cards with clickable **Open Issue** and **Launch Free Codespace** links.

### Step 1: Create Your Private Server & Webhook (30 Seconds)
1. Open **Discord** (Web or App) and click the **`+` (Add a Server)** button on the left sidebar.
2. Click **Create My Own** $\rightarrow$ **For me and my friends** $\rightarrow$ Name it **`Hamza Command Center`**.
3. Next to the `#general` text channel, click the **⚙️ Edit Channel (Gear Icon)**.
4. Click **Integrations** $\rightarrow$ **Webhooks** $\rightarrow$ **New Webhook**.
5. Click **Copy Webhook URL** (it looks like `https://discord.com/api/webhooks/123456789/...`).

### Step 2: Connect It to Your Private Repo
You can either **paste the Webhook URL into Antigravity chat** (and I will wire it into GitHub Secrets & fire a live test alert to your Discord immediately!), OR add it manually at:
* `https://github.com/HamzaKhanBUIC/github-bounty-radar/settings/secrets/actions`
  * **`DISCORD_WEBHOOK_URL`** $\rightarrow$ Paste your Discord Webhook URL
  * **`GEMINI_API_KEY`** *(Optional)* $\rightarrow$ Your free Google AI Studio key (adds Feasibility 1–10 score + senior-engineer claim comment draft inside every Discord card).
