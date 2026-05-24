from typing import Dict, List, Tuple

class CraftingSystem:
    def __init__(self):
        self.recipes: Dict[str, List[Tuple[str, int]]] = {}

    def add_recipe(self, output: str, ingredients: List[Tuple[str, int]]):
        """Add a crafting recipe."""
        self.recipes[output] = ingredients

    def craft(self, output: str, inventory: Dict[str, int]) -> bool:
        """Attempt to craft an item based on the recipe."""
        if output not in self.recipes:
            return False

        required_ingredients = self.recipes[output]
        for ingredient, amount in required_ingredients:
            if inventory.get(ingredient, 0) < amount:
                return False

        # Deduct the ingredients from the inventory
        for ingredient, amount in required_ingredients:
            inventory[ingredient] -= amount

        return True

    def get_recipes(self) -> Dict[str, List[Tuple[str, int]]]:
        """Return all available recipes."""
        return self.recipes

# Example usage
if __name__ == "__main__":
    crafting_system = CraftingSystem()
    crafting_system.add_recipe("torch", [("stick", 1), ("coal", 1)])
    crafting_system.add_recipe("planks", [("wood", 1)])

    inventory = {
        "stick": 2,
        "coal": 1,
        "wood": 3
    }

    if crafting_system.craft("torch", inventory):
        print("Crafted a torch!")
    else:
        print("Not enough ingredients to craft a torch.")

    print("Current inventory:", inventory)