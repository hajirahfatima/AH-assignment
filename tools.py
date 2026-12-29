"""The three tools ChefBot can use.

A tool is just a Python function plus a description the model can read.
The model never runs these itself. It asks us to run them (see agent.py).
"""
import csv
import re
from datetime import date
from pathlib import Path

import requests

FOLDER = Path("meal_plans")  # saved recipes and the meal tracker are stored here


def read_pantry() -> str:
    """What is in my kitchen? Available ingredients and preferences from profile.md."""
    return Path("profile.md").read_text(encoding="utf-8")


def search_recipes(ingredient: str) -> str:
    """Find real recipes using a main ingredient. Source: themealdb.com, free, no key needed."""
    r = requests.get("https://www.themealdb.com/api/json/v1/1/filter.php",
                     params={"i": ingredient.strip()}, timeout=30)
    r.raise_for_status()
    meals = (r.json().get("meals") or [])[:5]  # top 5, to fit free model limits
    if not meals:
        return f"No recipes found for '{ingredient}'. Try a simpler single ingredient like 'egg' or 'cheese'."

    lines = []
    for m in meals:
        detail = requests.get("https://www.themealdb.com/api/json/v1/1/lookup.php",
                              params={"i": m["idMeal"]}, timeout=30).json()
        full = (detail.get("meals") or [{}])[0]
        ingredients = [
            f"{(full.get(f'strMeasure{i}') or '').strip()} {(full.get(f'strIngredient{i}') or '').strip()}".strip()
            for i in range(1, 21)
            if (full.get(f"strIngredient{i}") or "").strip()
        ]
        lines.append(
            f"- {m['strMeal']} | category: {full.get('strCategory', 'N/A')} | "
            f"https://www.themealdb.com/meal/{m['idMeal']}\n"
            f"  Ingredients: {', '.join(ingredients)}\n"
            f"  Steps: {(full.get('strInstructions') or '')[:280]}..."
        )
    return f"Recipes from themealdb.com using '{ingredient}':\n" + "\n".join(lines)


def save_meal_plan(recipe_name: str, category: str, url: str, recipe_card: str) -> str:
    """Save a recipe card and add a row to the meal tracker."""
    FOLDER.mkdir(exist_ok=True)
    name = re.sub(r"[^a-z0-9]+", "-", recipe_name.lower()).strip("-")[:80]
    (FOLDER / f"{name}.md").write_text(recipe_card, encoding="utf-8")
    tracker = FOLDER / "tracker.csv"
    is_new = not tracker.exists()
    with tracker.open("a", newline="", encoding="utf-8") as f:
        row = csv.writer(f)
        if is_new:
            row.writerow(["date", "recipe", "category", "url", "status"])
        row.writerow([date.today(), recipe_name, category, url, "planned"])
    return f"Saved meal_plans/{name}.md and updated the tracker."


# Name -> function. The agent looks tools up here.
FUNCTIONS = {
    "read_pantry": read_pantry,
    "search_recipes": search_recipes,
    "save_meal_plan": save_meal_plan,
}


def describe(name, description, **arguments):
    """Build the description of one tool that the model sees."""
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object",
                       "properties": {k: {"type": "string", "description": v} for k, v in arguments.items()},
                       "required": list(arguments)}}}


TOOLS = [
    describe("read_pantry", "Read the user's available ingredients and food preferences from profile.md."),
    describe("search_recipes", "Search free recipes on themealdb.com by one main ingredient.",
             ingredient="One ingredient word, e.g. 'egg' or 'cheese'"),
    describe("save_meal_plan", "Save a recipe card and log it in the meal tracker.",
             recipe_name="Name of the chosen recipe",
             category="Meal category (e.g. Breakfast, Beef, Vegetarian)",
             url="TheMealDB link to the recipe",
             recipe_card="The full Markdown recipe card with ingredients and cooking steps"),
]