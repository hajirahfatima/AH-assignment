# ChefBot

An AI agent that **reads your pantry, finds matching recipes, and saves a meal plan**.
It is a model, three tools, and a loop.

## Files

| File | What it is |
|---|---|
| `agent.py` | The loop. **Read this first.** |
| `tools.py` | The three tools: read your pantry, search recipes, save a meal plan. |
| `profile.md` | Your available ingredients and food preferences. **Edit this one.** |
| `.env.example` | Template for your secret API key. |

## Run it

1. Get a free API key at [openrouter.ai/keys](https://openrouter.ai/keys). Groq works too, see `.env.example`.
2. In a terminal (VS Code: **Terminal → New Terminal**):
   ```bash
   git clone [https://github.com/hajirahfatima/AH-assignment.git](https://github.com/hajirahfatima/AH-assignment.git)
   cd AH-assignment
   cp .env.example .env     # Windows PowerShell: copy .env.example .env
   # open .env and paste your key
   uv sync                  # creates the environment and installs everything from uv.lock
   uv run agent.py          # runs the agent