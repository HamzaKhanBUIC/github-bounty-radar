# 🎯 GitHub Bounty & Vulnerability First-Mover Radar

> **Visibility:** 100% Private (`--private`) on `HamzaKhanBUIC/github-bounty-radar`  
> **Profile Hygiene:** `actions/cache@v4` state persistence (**0 automated commits**, **0 fake contribution squares**)  
> **Anti-Ban Architecture:** Read-Only polite search (4 queries / 15 mins with 2s spacing) + Human-in-the-Loop dispatch

---

## 🏛️ Complete System Architecture Diagram

```mermaid
flowchart TD
    subgraph S1["1. Cloud Autonomous Ingestion (GitHub Actions)"]
        Cron["GitHub Actions Cron<br/>(Every 15 Mins / $0 Cost)"] --> Poll["poll_bounties.py<br/>(Search API Scanner)"]
        Poll --> T1["Track A: Algora & Labels<br/>(💎 Bounty, bounty, etc.)"]
        Poll --> T2["Track B: Cash Commands<br/>('/bounty $', opire, etc.)"]
        Poll --> T3["Track C: Fresh 0-2 Comment Bugs<br/>(AI/MCP/Sec Ecosystems)"]
    end

    subgraph S2["2. Zero-Token Deterministic Filter Gate"]
        T1 & T2 & T3 --> CacheCheck{"Already Seen in<br/>actions/cache?"}
        CacheCheck -- Yes --> Drop1["Discard (0 Tokens Used)"]
        CacheCheck -- No --> DomainGate{"Domain Filter Gate<br/>In-Scope: Python/TS/JS/AI/CLI/Sec?<br/>Excludes: C++/Rust/Kernel/Solidity"}
        DomainGate -- No --> RawAlert["Score & Send Raw (No LLM Call)"]
        DomainGate -- Yes --> AIReady["Pass to Groq LPU (~300 Tokens)"]
    end

    subgraph S3["3. Fast AI Inference Engine"]
        AIReady --> Groq["Groq LPU Inference<br/>(openai/gpt-oss-120b @ 500+ tok/s)"]
        Groq -- Fail / 429 --> GemFallback["Gemini Flash Fallback"]
        Groq & GemFallback --> TriageOutput["Structured Intelligence:<br/>• Feasibility Score (1-10)<br/>• Likely Root Cause & Target Files<br/>• Senior Human Claim Comment Draft"]
    end

    subgraph S4["4. Command Center Dispatch"]
        TriageOutput --> DiscordHook["Discord Webhook<br/>(#general Hamza Command Center)"]
        RawAlert --> DiscordHook
        DiscordHook --> Card["Rich Embed Card Delivered:<br/>💰 Reward Badge + Stack Tags<br/>🧠 Root Cause & Human Draft<br/>🔗 1-Click GitHub Issue<br/>☁️ 1-Click Launch Codespaces"]
    end

    subgraph S5["5. Human-in-the-Loop & Execution"]
        Card --> Review["Hamza Reviews on Phone/PC<br/>(5 Seconds)"]
        Review --> Post["Post Human Claim Comment<br/>from @HamzaKhanBUIC<br/>(Maintainers Trust Verified Student)"]
        Post --> FixMethod{"Choose Fixing Environment"}
        FixMethod -- Cloud --> Codespaces["GitHub Codespaces<br/>(180 Free Hrs/mo - 0 MB Local SSD)"]
        FixMethod -- Local Deep Audit --> LocalAudit["vuln-hunter-pro<br/>(Semgrep v1.181.0 + Taint Trace)"]
    end

    subgraph S6["6. Verification & Cash Payout"]
        Codespaces & LocalAudit --> PR["Submit Minimal PR + Test Case<br/>(Passes All Existing CI Checks)"]
        PR --> Merge["Maintainer Merges PR 🎉"]
        Merge --> Cashout["Direct Bankable Payout:<br/>• SadaPay / Payoneer (US ACH)<br/>• USDC (Binance/OKX P2P)"]
    end

    classDef cloud fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#f8fafc;
    classDef gate fill:#0f172a,stroke:#f59e0b,stroke-width:2px,color:#f8fafc;
    classDef ai fill:#312e81,stroke:#818cf8,stroke-width:2px,color:#f8fafc;
    classDef discord fill:#1e1b4b,stroke:#5865F2,stroke-width:2px,color:#f8fafc;
    classDef human fill:#064e3b,stroke:#10b981,stroke-width:2px,color:#f8fafc;
    classDef payout fill:#14532d,stroke:#22c55e,stroke-width:2px,color:#f8fafc;

    class Cron,Poll,T1,T2,T3 cloud;
    class CacheCheck,DomainGate,Drop1,RawAlert,AIReady gate;
    class Groq,GemFallback,TriageOutput ai;
    class DiscordHook,Card discord;
    class Review,Post,FixMethod,Codespaces,LocalAudit human;
    class PR,Merge,Cashout payout;
```

---

## ⚡ 6 Key Layers of the Architecture

### Layer 1: Ingestion & Cloud Radar (GitHub Actions)
* **Schedule:** Runs every 15 minutes using your **GitHub Student Pro 3,000 free minutes/month**.
* **Zero Host Cost:** Requires 0% of your PC's CPU, RAM, or SSD. Runs while your PC is off.
* **3 Search Vectors:**
  1. `💎 Bounty` & `bounty` labeled issues created/updated in the last 7 days.
  2. Comment-triggered rewards (`/bounty $50–$1,000+`).
  3. Fresh, unassigned bug reports (0–2 comments) in high-value AI agent/security ecosystems (`mcp`, `langchain`, `fastapi`, `playwright`, `semgrep`).

### Layer 2: Deterministic Domain Gate (Zero Token Waste)
* **State Cache:** Uses `actions/cache@v4` to remember seen issues. Zero automated Git commits are made to your repository, keeping your GitHub contribution graph 100% clean.
* **Domain Pre-Filter:** Before touching any LLM API, regex rules verify that the issue touches **Python, TypeScript, JavaScript, Web/CLI, AI/MCP, or Security**. Out-of-scope issues (`Rust`, `C++`, `Solidity`, `Kernel`, `Swift`) are rejected without spending a single token.

### Layer 3: Groq LPU High-Speed Triage
* **Model:** `openai/gpt-oss-120b` running on Groq LPUs at **500+ tokens/second**.
* **Token Throttling:** Issue bodies are truncated to the first 1,200 characters (~300 tokens total cost per triage).
* **Intelligence Generated:**
  1. *Feasibility Score (1–10)* for an intermediate developer.
  2. *Core Bug / Target File* breakdown.
  3. *Human Claim Comment Draft* (written like a calm, senior human engineer).

### Layer 4: Command Center Dispatch (Discord)
* Sends formatted Discord Embed Cards directly to your private `#general` channel.
* Color-coded: **Green** for verified USD cash bounties, **Blue** for fresh 0-comment AI/security issues.
* Contains 1-click links:
  * **Open Issue on GitHub**
  * **Launch Free Codespace** (`https://codespaces.new/owner/repo`)

### Layer 5: Human-in-the-Loop Protocol (Anti-Ban Guarantee)
* **The Bot NEVER posts on GitHub.** It only whispers to you in Discord.
* You inspect the card (5 seconds), copy the drafted claim comment, tweak it if desired, and post it manually from your verified **`HamzaKhanBUIC`** student profile.
* Maintainers see an intelligent, professional developer claiming their issue, building immediate trust.

### Layer 6: Fast Cloud Execution & Local Security Auditing
* **For Open-Source Bug Bounties:** Click **Launch Free Codespace** to spin up an 8-core cloud VM on GitHub. Fix the bug, run existing tests, and open a PR with zero local disk usage.
* **For Vulnerability Hunting:** Run `vuln-hunter-pro` locally (`Semgrep v1.181.0` + differential commit review) to trace unauthenticated user inputs to dangerous sinks.
* **Payout:** Cash settles directly into **SadaPay**, **Payoneer (US ACH)**, or **USDC**.
