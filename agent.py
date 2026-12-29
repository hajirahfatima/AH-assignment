"""ChefBot: a model, three tools, and a loop.

Run:  uv run agent.py
      uv run agent.py "your own question here"
"""
import json
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

from tools import FUNCTIONS, TOOLS

load_dotenv()  # reads your key and model from the .env file
client = OpenAI(api_key=os.environ["API_KEY"], base_url=os.environ["BASE_URL"], max_retries=4)
MODEL = os.environ["MODEL"]

RULES = """You are ChefBot, a helpful cooking assistant.
1. Always call read_pantry first to check what ingredients the user has in profile.md.
2. Call search_recipes using one or two key ingredients from their pantry (like 'egg' or 'cheese').
3. Pick the best recipe match or suggest a meal using their pantry items. Clearly list what ingredients they already have and any extra ingredients they would need to buy.
4. Save a clean, easy-to-follow recipe card (under 200 words) using save_meal_plan.
5. Finish with: the recipe you chose, why it fits their pantry, what extra ingredients are missing, and mention TheMealDB as the source."""


def run_agent(question: str, max_steps: int = 8) -> str:
    messages = [
        {"role": "system", "content": RULES},
        {"role": "user", "content": question},
    ]
    for step in range(1, max_steps + 1):
        # 1. Ask the model what to do next.
        reply = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS).choices[0].message

        # 2. No tool requested? Then it is giving its final answer. Done.
        if not reply.tool_calls:
            return reply.content

        # 3. Otherwise: remember what it asked for...
        messages.append({
            "role": "assistant",
            "content": reply.content,
            "tool_calls": [
                {"id": c.id, "type": "function",
                 "function": {"name": c.function.name, "arguments": c.function.arguments}}
                for c in reply.tool_calls
            ],
        })
        # 4. ...run each tool ourselves, and hand the results back. Then loop.
        for call in reply.tool_calls:
            args = json.loads(call.function.arguments)
            print(f"step {step}: model calls {call.function.name}({str(args)[:120]})")
            try:
                result = FUNCTIONS[call.function.name](**args)
            except Exception as e:  # a failing tool must not crash the agent
                result = f"error: {e}"
            print(f"         result: {result[:200]}")
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})

    return "Stopped: too many steps."


if __name__ == "__main__":
    default = "What can I cook using the ingredients in my profile?"
    question = " ".join(sys.argv[1:]) or default
    print("Q:", question, "\n")
    print("\nA:", run_agent(question))

    RULES = """You are ChefBot, a helpful cooking assistant. Read the user's pantry in profile.md, search for recipes, and pick the best match.
Choose the recipe that uses the MOST items from profile.md and requires the FEWEST extra ingredients.
Draft one short, clear recipe card (under 180 words) for it and save it with save_meal_plan.
Use ONLY the exact items written in profile.md under 'Ingredients you have' — never invent or assume extra pantry items.
List any other recipe ingredients separately under 'Extra ingredients needed'.
Finish with: the recipe you chose, its link, what you already have from profile.md, what is missing, and mention themealdb.com as the source."""