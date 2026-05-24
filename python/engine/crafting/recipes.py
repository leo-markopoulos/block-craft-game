from typing import Dict, List, Tuple

class Recipe:
    def __init__(self, output: str, ingredients: Dict[str, int]):
        self.output = output
        self.ingredients = ingredients

class RecipeManager:
    def __init__(self):
        self.recipes: List[Recipe] = []

    def add_recipe(self, output: str, ingredients: Dict[str, int]):
        recipe = Recipe(output, ingredients)
        self.recipes.append(recipe)

    def get_recipe(self, output: str) -> Tuple[str, Dict[str, int]]:
        for recipe in self.recipes:
            if recipe.output == output:
                return recipe.output, recipe.ingredients
        return None, {}

# Example usage
def initialize_recipes() -> RecipeManager:
    recipe_manager = RecipeManager()
    recipe_manager.add_recipe("planks", {"wood": 1})
    recipe_manager.add_recipe("sticks", {"planks": 2})
    recipe_manager.add_recipe("torch", {"sticks": 1, "coal": 1})
    return recipe_manager

# This function can be called to initialize the recipes when the game starts.