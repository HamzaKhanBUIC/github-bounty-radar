# 🎯 GitHub Bounty & Vulnerability First-Mover Radar (Private)

> **Visibility:** 100% Private (`--private`) — Invisible on public GitHub profile.  
> **Profile Hygiene:** Uses `actions/cache@v4` for state deduplication (**0 automated commits**, **0 fake contribution squares**).  
> **Anti-Ban Guardrails:** Strictly Read-Only (4 polite Search API queries every 15 minutes with `2s` spacing). Never auto-comments or spams repositories.

---

## ⚡ 2-Minute Telegram Setup Guide

Once your Telegram app finishes downloading:

1. **Create Your Personal Alert Bot (30 seconds):**
   * Open Telegram and search for **`@BotFather`** (verified blue checkmark).
   * Send `/newbot`, name it `Hamza Bounty Radar`, and give it a username like `hamza_bounty_radar_bot`.
   * Copy the **HTTP API Token** it gives you (looks like `123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ`).

2. **Get Your Personal Chat ID (20 seconds):**
   * Open your new bot in Telegram and click **Start** (or send `/start`).
   * In Telegram, message **`@userinfobot`** (or visit `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates` in your browser) and copy your numeric **`Id`** (e.g., `987654321`).

3. **Add Secrets to This Private GitHub Repo (30 seconds):**
   * Go to `https://github.com/HamzaKhanBUIC/github-bounty-radar/settings/secrets/actions`
   * Click **New repository secret** and add:
     * `TELEGRAM_BOT_TOKEN` $\rightarrow$ Your `@BotFather` token
     * `TELEGRAM_CHAT_ID` $\rightarrow$ Your numeric Chat ID
     * `GEMINI_API_KEY` *(Optional)* $\rightarrow$ Your free Google AI Studio API key (enables automatic Feasibility 1–10 scoring & senior-engineer claim comment drafting inside every Telegram alert).

4. **Test It Immediately (1 Click):**
   * Go to the **Actions** tab $\rightarrow$ **Bounty & Vulnerability Radar** $\rightarrow$ Click **Run workflow**.
   * Within 15 seconds, your phone will buzz with the top 6 fresh, low-competition bounties!
