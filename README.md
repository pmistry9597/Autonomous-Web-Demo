# Autonomous-Web-Demo

A web-browsing AI agent that pursues goals by perceiving, reasoning, and acting in a loop. A good way to show that I understand how agentic apps work without any fancy libraries like LangChain or LangGraph abstracting it away for me.

## What It Does

Give it a natural-language goal — it drives a real browser, reads pages via ARIA snapshots, decides actions, and iterates until done.

**Example goals included:**

- `google-search-test` — research a topic, return explanations with sources
- `isaac-arthur-book-search` — explore a site, curate structured recommendations
- `library-search` — interact with forms, extract tabular availability data

## Tech Stack

| Layer | Choice | Why |
|-------|--------|-----|
| **Browser** | Playwright (Chromium) | Reliable automation, ARIA snapshots |
| **LLM** | OpenRouter (Nemotron-3-Ultra) | Free tier, reasoning tokens |
| **Orchestration** | Pure Python `asyncio` | No framework lock-in, transparent loop |
| **Perception** | Playwright ARIA snapshots (`mode="ai"`) | Semantic, token-efficient page representation |
| **Config** | `.env` + Markdown prompt files | Simple, human-readable |

## Architecture

```
┌─────────────────────┐
│  WebAgentController │  ◄── Main loop (max_steps)
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐     ┌──────────────────┐
│  BrowserController  │────►│  Playwright/     │
│  (navigate, click,  │     │  Chromium        │
│   ARIA snapshots)   │     └──────────────────┘
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐     ┌──────────────────┐
│    ToolRegistry     │────►│  6 tools:        │
│  (navigate, click,  │     │  navigate, click,│
│   fill_text, inspect,│     │  inspect,      │
│   back, done)       │     │  fill_text, back,│
└─────────┬───────────┘     │  done            │
          │                └──────────────────┘
          ▼
┌─────────────────────┐
│      WebAgent       │  ◄── LLM reasoning + streaming
│  (decide, stream)   │
└─────────────────────┘
```

**The loop:** Controller builds state (ARIA snapshot + last result) → WebAgent streams reasoning + decision → ToolRegistry executes action → result feeds next iteration.

**Key design choices:**

- **ARIA over raw DOM** — semantic, accessible, ~10x fewer tokens - and perfect for LLM consumption
- **Tool registry pattern** — add tools without tight coupling with loop
<!-- - **Error-as-state** — failed actions become context for next decision - allows LLM to correct itself -->
- **Result as state**
    - Includes current browser state + action result for complete view of app state
    - Failed actions become context for next decision - allows LLM to correct itself
- **Prompt construction via Markdown** — Markdown is more intuitive for natural language, and can easily separate into different tasks

## Commit History Note

This began as a private learning project - it doesn't actually show my full development process! It was only once I completed the prompt loading did I realize I added enough features for it to be considered a standalone project.

## Quick Start

```bash
# Install
pip install playwright openai python-dotenv
playwright install chromium

# Configure
cp .env.example .env   # add OPENROUTER_API_KEY

# Run a demo goal
python run_web_agent.py
# Edit run_web_agent.py to change goal_name
```

## Project Structure

```
autonomous-web/
├── browser_controller.py   # Playwright wrapper + ARIA
├── web_agent.py            # LLM interfacing
├── tool_registry.py        # Tool definitions + handlers
├── web_agent_controller.py # Main loop + state management
├── run_web_agent.py        # Entry point (edit goal here)
├── util.py                 # Result helpers
├── disk_read.py            # Prompt loader
└── prompt-infos/           # Info to construct the full system prompt
    ├── assistant-overview.md
    └── goals/
        ├── google-search-test.md
        ├── isaac-arthur-book-search.md
        └── library-search.md
```

## Limitations

- Single-model, single-provider (OpenRouter)
- No checkpointing — crash = restart
- ARIA trimming is regex-based (brittle)
- `fill_text` handler expects parsed dict, others expect string
- Hardcoded timeouts, no CLI