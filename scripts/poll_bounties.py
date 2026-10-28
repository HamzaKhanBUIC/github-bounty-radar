#!/usr/bin/env python3
"""
GitHub Bounty & Vulnerability First-Mover Radar
-----------------------------------------------
Zero-dependency Python 3.12 script designed for GitHub Actions & local CLI execution.
Strictly Read-Only: Polls GitHub Search API politely (4 requests/run), filters out
crowded issues, runs optional Gemini Flash senior-engineer triage, and sends
instant alerts to Telegram (and/or Discord) with 1-click Codespaces links.
"""

from __future__ import annotations

import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CACHE_FILE = Path(".cache/seen_issues.json")
MAX_ALERTS_PER_RUN = 2  # Strict cap: Only send the top 1-2 highest-quality, funded bounties per run

# Preferred tech stack keywords to boost relevance score
PREFERRED_STACK = {
    "python", "typescript", "javascript", "fastapi", "nextjs", "react",
    "cli", "agent", "mcp", "llm", "gemini", "openai", "security",
    "docker", "bash", "automation", "scraper", "playwright", "semgrep",
}

# Excluded domains to save 100% of LLM tokens and keep Discord actionable
EXCLUDED_STACK_KEYWORDS = {
    "solidity", "smart contract", "c++", "rust", "kernel", "swift",
    "ios", "flutter", "dart", "kotlin", "embedded", "firmware",
}

# Known spam, scrapers, and game-lore repos to eliminate false positives
BLOCKED_REPOS = {
    "bug-bounty", "bountyscout", "bounty-plaza", "crown-and-bounty",
    "twilights-eve-wow", "securebananalabs"
}

def is_spam_or_proposal(issue: dict) -> bool:
    """Filters out aggregators, game lore, and contributor invoices asking maintainers for money."""
    title = issue.get("title", "").lower()
    repo = issue.get("repository_url", "").lower()

    if any(b in repo for b in BLOCKED_REPOS):
        return True

    # Block contributor invoice proposals (e.g. "[Bounty Proposal] ... ($50 proposed)")
    if "bounty proposal" in title or "proposed)" in title or "proposed" in title:
        return True

    return False

def is_domain_relevant(issue: dict) -> bool:
    """Checks if issue is in our active domain (Python/TS/JS/CLI/AI/Sec) to avoid token waste."""
    if is_spam_or_proposal(issue):
        return False

    repo = issue.get("repository_url", "").lower()
    if "expensify/app" in repo:
        return True

    text = f"{issue.get('title', '')} {issue.get('body', '')} {issue.get('repository_url', '')}".lower()
    
    # Check positive match
    has_preferred = any(kw in text for kw in PREFERRED_STACK)
    # Check hard exclusion
    has_excluded = any(kw in text for kw in EXCLUDED_STACK_KEYWORDS)
    
    # If it has excluded languages and no preferred stack, reject
    if has_excluded and not has_preferred:
        return False
    return has_preferred


def load_seen_issues() -> set[str]:
    if CACHE_FILE.exists():
        try:
            data = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
            return set(data.get("seen_ids", []))
        except Exception:
            return set()
    return set()


def save_seen_issues(seen_ids: set[str]) -> None:
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    # Keep only the most recent 2,000 issue IDs so cache stays tiny (<40 KB)
    trimmed = sorted(list(seen_ids))[-2000:]
    CACHE_FILE.write_text(
        json.dumps({"updated_at": datetime.datetime.now(datetime.UTC).isoformat(), "seen_ids": trimmed}, indent=2),
        encoding="utf-8",
    )


def github_search_issues(query: str, token: str | None) -> list[dict]:
    encoded_q = urllib.parse.quote(query)
    url = f"https://api.github.com/search/issues?q={encoded_q}&sort=created&order=desc&per_page=15"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "HamzaKhanBUIC-BountyRadar/1.0",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            return payload.get("items", [])
    except urllib.error.HTTPError as e:
        print(f"[WARN] GitHub Search HTTP {e.code} for query: {query}")
        return []
    except Exception as e:
        print(f"[WARN] GitHub Search error: {e}")
        return []


def extract_reward_amount(issue: dict, track_name: str = "") -> str:
    """Extracts verified dollar bounty value from labels, title, or issue body."""
    repo = issue.get("repository_url", "").lower()
    
    # Dedicated track for Expensify
    if "expensify/app" in repo:
        title = issue.get("title", "")
        m = re.search(r"\[\$(\d+)\]", title)
        if m:
            return f"${m.group(1)}"
        return "$175-$250"

    texts = [issue.get("title", "") or "", issue.get("body", "") or ""]
    for lbl in issue.get("labels", []):
        texts.append(lbl.get("name", ""))

    combined = " ".join(texts)
    matches = re.findall(r"\$\s?(\d{2,5}(?:,\d{3})?)", combined)
    if matches:
        # Return highest detected dollar figure
        nums = [int(m.replace(",", "")) for m in matches if 15 <= int(m.replace(",", "")) <= 25000]
        if nums:
            return f"${max(nums):,}"
            
    # Do NOT label non-monetary issues as paid to prevent misleading alerts
    return "🛡️ Rep / Unfunded"


def is_mostly_english(text: str) -> bool:
    if not text:
        return True
    ascii_chars = sum(1 for c in text if ord(c) < 128)
    return (ascii_chars / max(len(text), 1)) >= 0.85


def score_issue_relevance(issue: dict, reward_str: str, track_name: str) -> tuple[int, list[str]]:
    """Scores an issue based on verified USD reward, stack match, and low competition."""
    text = f"{issue.get('title', '')} {issue.get('body', '')} {issue.get('repository_url', '')}".lower()
    matched_keywords = sorted([kw for kw in PREFERRED_STACK if kw in text])
    score = len(matched_keywords) * 12

    # Strongly prioritize verified dollar bounties ($50 - $5,000+)
    if reward_str.startswith("$"):
        score += 100
    elif "Bounty" in track_name:
        score += 40

    comments = issue.get("comments", 0)
    if comments == 0:
        score += 25
    elif comments <= 2:
        score += 15
    return score, matched_keywords[:5]


def groq_triage(prompt: str, groq_key: str) -> str:
    """Fast Groq LPU triage using openai/gpt-oss-120b or qwen/qwen3.8-27b."""
    url = "https://api.groq.com/openai/v1/chat/completions"
    payload = json.dumps({
        "model": "openai/gpt-oss-120b",
        "messages": [
            {"role": "system", "content": "You are a senior full-stack & security software engineer. Provide concise, expert triage for open-source GitHub bounty issues without AI fluff."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.2,
        "max_tokens": 200,
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json", "User-Agent": "HamzaKhanBUIC-BountyRadar/1.0"},
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()


def ai_triage(issue: dict, groq_key: str | None, gemini_key: str | None) -> str:
    """Triage using Groq LPU (lightning fast) with Gemini fallback, gated by domain match."""
    if not (groq_key or gemini_key):
        return ""
        
    # Domain Gate: Don't burn tokens on out-of-domain repos
    if not is_domain_relevant(issue):
        return ""

    title = issue.get("title", "")
    body = (issue.get("body") or "")[:1200]
    repo_url = issue.get("repository_url", "").replace("https://api.github.com/repos/", "")

    prompt = (
        f"Issue on {repo_url}: {title}\n"
        f"Description: {body}\n\n"
        f"Respond in 3 concise bullet points (max 75 words total, zero AI fluff):\n"
        f"1. Feasibility (1-10) & Language: Can an intermediate Python/TS developer solve this fast?\n"
        f"2. Core Bug / Target File: What specifically broke or needs changing?\n"
        f"3. Human Claim Draft: A natural, 1-sentence human engineer comment to claim the issue (mentioning reproduction or test case, never sound like a bot)."
    )

    # 1. Try Groq First (Instant 500+ tokens/sec)
    if groq_key:
        try:
            return groq_triage(prompt, groq_key)
        except Exception as e:
            print(f"[INFO] Groq triage failed, trying Gemini: {e}")

    # 2. Try Gemini Fallback
    if gemini_key:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gemini_key}"
            payload = json.dumps({
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.2, "maxOutputTokens": 200},
            }).encode("utf-8")
            req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                candidates = data.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    if parts:
                        return parts[0].get("text", "").strip()
        except Exception as e:
            print(f"[INFO] Gemini triage skipped: {e}")

    return ""


def send_telegram_alert(bot_token: str, chat_id: str, message: str) -> bool:
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = json.dumps({
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status == 200
    except Exception as e:
        print(f"[WARN] Telegram delivery failed: {e}")
        return False


def send_discord_alert(
    webhook_url: str,
    track_name: str,
    reward: str,
    repo_full: str,
    title: str,
    html_url: str,
    codespace_url: str,
    comments: int,
    stack_str: str,
    triage_notes: str,
) -> bool:
    """Sends a rich Discord Embed card with 1-click Issue + Codespace links and AI triage."""
    color = 0x10B981 if reward.startswith("$") else 0x3B82F6
    description = (
        f"**Repository:** `{repo_full}`\n"
        f"**Comments:** `{comments}` *(Low Competition)* | **Stack:** `{stack_str}`\n"
        f"🔗 **[Open Issue on GitHub]({html_url})**  •  ☁️ **[Launch Free Codespace]({codespace_url})**"
    )
    if triage_notes:
        description += f"\n\n🧠 **AI Triage & Senior Claim Draft:**\n```text\n{triage_notes[:900]}\n```"

    embed = {
        "title": f"{reward} — {title[:200]}",
        "url": html_url,
        "color": color,
        "description": description,
        "footer": {"text": f"{track_name} • Hamza Bounty Radar"},
        "timestamp": datetime.datetime.now(datetime.UTC).isoformat(),
    }
    payload = json.dumps({
        "username": "Bounty & Sec Radar",
        "embeds": [embed],
    }).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": "HamzaKhanBUIC-BountyRadar/1.0"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status in (200, 204)
    except Exception as e:
        print(f"[WARN] Discord delivery failed: {e}")
        return False


def html_escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def main() -> None:
    gh_token = os.environ.get("GH_PAT") or os.environ.get("GITHUB_TOKEN")
    tg_token = os.environ.get("TELEGRAM_BOT_TOKEN")
    tg_chat = os.environ.get("TELEGRAM_CHAT_ID")
    gemini_key = os.environ.get("GEMINI_API_KEY")
    groq_key = os.environ.get("GROQ_API_KEY")
    discord_webhook = os.environ.get("DISCORD_WEBHOOK_URL")

    # Freshness gates: repo must be active in last 30 days, issue created in last 7 days
    pushed_since = (datetime.datetime.now(datetime.UTC) - datetime.timedelta(days=30)).strftime("%Y-%m-%d")
    since_date = (datetime.datetime.now(datetime.UTC) - datetime.timedelta(days=7)).strftime("%Y-%m-%d")

    queries = [
        ("💵 Expensify Cash Bounty ($175-$250)", f'repo:Expensify/App is:issue is:open label:External no:assignee created:>={since_date}'),
        ("💎 Algora Escrow Bounty", f'is:issue is:open commenter:algora-pbc[bot] no:assignee created:>={since_date} pushed:>={pushed_since}'),
        ("💰 Labeled GitHub Bounty", f'is:issue is:open label:bounty no:assignee created:>={since_date} pushed:>={pushed_since}'),
        ("⚡ Cash Command Bounty", f'is:issue is:open "/bounty $" no:assignee created:>={since_date} pushed:>={pushed_since}'),
    ]

    seen_ids = load_seen_issues()
    candidates: list[tuple[int, str, dict, list[str]]] = []

    for track_name, q in queries:
        print(f"[*] Polling track: {track_name}")
        items = github_search_issues(q, gh_token)
        for item in items:
            issue_id = str(item.get("id"))
            if issue_id in seen_ids:
                continue

            # Gate 1: Reject if already assigned or claimed (zero-competition first-mover guarantee)
            if item.get("assignee") is not None or item.get("assignees"):
                seen_ids.add(issue_id)
                continue

            # Gate 2: Reject if pull request is linked or already open
            if "pull_request" in item:
                seen_ids.add(issue_id)
                continue

            # Gate 3: Strict spam & proposal filter
            if is_spam_or_proposal(item):
                seen_ids.add(issue_id)
                continue

            # Gate 4: Strictly enforce domain relevance (Python/TS/JS/Web/CLI/AI/Sec only)
            if not is_domain_relevant(item):
                seen_ids.add(issue_id)
                continue

            # Gate 5: Strict first-mover competition ceiling (<= 3 comments for Expensify, <= 2 for others)
            max_allowed_comments = 3 if "Expensify" in track_name else 2
            if item.get("comments", 0) > max_allowed_comments or not is_mostly_english(item.get("title", "")):
                seen_ids.add(issue_id)
                continue

            # Gate 6: Strictly require a verified monetary reward ($15 - $25,000)
            reward = extract_reward_amount(item, track_name)
            if not reward.startswith("$"):
                # Discard unfunded issues: Bounty radar only alerts on verified cash bounties!
                seen_ids.add(issue_id)
                continue

            score, matched_kw = score_issue_relevance(item, reward, track_name)
            if "Expensify" in track_name:
                score += 120
            candidates.append((score, track_name, item, matched_kw))
            seen_ids.add(issue_id)

        # Polite 2-second pause between GitHub Search API queries
        time.sleep(2)

    # Sort highest relevance score first, capping at max 2 issues per repository for diversity
    candidates.sort(key=lambda x: x[0], reverse=True)
    selected = []
    repo_counts: dict[str, int] = {}
    for item_tuple in candidates:
        repo_name = item_tuple[2].get("repository_url", "")
        if repo_counts.get(repo_name, 0) >= 2:
            continue
        repo_counts[repo_name] = repo_counts.get(repo_name, 0) + 1
        selected.append(item_tuple)
        if len(selected) >= MAX_ALERTS_PER_RUN:
            break

    print(f"[+] Found {len(candidates)} unseen low-competition issues. Sending top {len(selected)} alerts.")

    for score, track_name, item, matched_kw in selected:
        repo_full = item.get("repository_url", "").replace("https://api.github.com/repos/", "")
        html_url = item.get("html_url", "")
        title = item.get("title", "Untitled")
        comments = item.get("comments", 0)
        reward = extract_reward_amount(item, track_name)
        codespace_url = f"https://codespaces.new/{repo_full}"
        stack_str = ", ".join(matched_kw) if matched_kw else "General"

        triage_notes = ai_triage(item, groq_key, gemini_key)

        msg_html = (
            f"🎯 <b>{html_escape(track_name)}</b> | 💰 <b>{html_escape(reward)}</b>\n"
            f"📦 <b>Repo:</b> <code>{html_escape(repo_full)}</code>\n"
            f"📌 <b>Issue:</b> {html_escape(title)}\n"
            f"💬 <b>Comments:</b> {comments} (Low Competition) | 🛠️ <b>Stack:</b> {html_escape(stack_str)}\n"
            f"🔗 <a href=\"{html_url}\">Open Issue</a>  |  ☁️ <a href=\"{codespace_url}\">Launch in Free Codespace</a>"
        )
        if triage_notes:
            msg_html += f"\n\n🧠 <b>AI Triage & Claim Draft:</b>\n<pre>{html_escape(triage_notes)}</pre>"

        print("\n------------------------------------------------------------")
        print(f"[{track_name}] {repo_full} - {title} ({reward}) -> {html_url}")
        if triage_notes:
            print(f"Triage:\n{triage_notes}")

        if tg_token and tg_chat:
            send_telegram_alert(tg_token, tg_chat, msg_html)
        if discord_webhook:
            send_discord_alert(
                discord_webhook,
                track_name=track_name,
                reward=reward,
                repo_full=repo_full,
                title=title,
                html_url=html_url,
                codespace_url=codespace_url,
                comments=comments,
                stack_str=stack_str,
                triage_notes=triage_notes,
            )

    save_seen_issues(seen_ids)


if __name__ == "__main__":
    main()
